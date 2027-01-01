#!/usr/bin/env python3
"""Wiki health check & structural lint (Karpathy LLM Wiki 'Lint' layer).

Inspects canonical Markdown records and Wiki/inbox/ without external dependencies:
  - orphan_records          : non-project records with zero graph edges (inbound + outbound)
  - snapshot_drift          : PRJ-* snapshots older than newer accepted decisions in the same project
  - stale_inbox             : Wiki/inbox/ items left unpromoted past inbox_stale_days
  - stale_proposals         : proposed/draft records older than stale_days
  - potential_contradictions: same-project accepted decision pairs with high lexical overlap and no relation edge
  - embedding_gaps          : records missing from, or outdated in, the optional embedding store (empty when none is built)
"""
import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import sqlite3
import unicodedata

from wiki_validate import RECORD_FOLDERS, RELATIONS, ROOT, WIKI, frontmatter, list_ids, configure_utf8_output
try:
    import wiki_embed
    import wiki_index
except ImportError:
    wiki_embed = None
    wiki_index = None

TOKEN_RE = re.compile(r"[^\W_]{2,}")
DATE_IN_NAME_RE = re.compile(r"(20\d{2}-\d{2}-\d{2})")
STOP_TOKENS = {
    "및", "또는", "위한", "대한", "기반", "중심", "방식", "기준", "원칙", "결정",
    "설계", "운영", "구조", "단계", "프로젝트", "사용", "적용", "유지", "분리",
    "the", "and", "for", "with", "from", "into", "that", "this", "use", "using",
}


def _norm(text):
    return unicodedata.normalize("NFKC", text).casefold()


def _title_tokens(title):
    return {t for t in TOKEN_RE.findall(_norm(title)) if t not in STOP_TOKENS}


def _load_records(wiki_dir=WIKI, root=ROOT):
    records = {}
    for folder in RECORD_FOLDERS:
        folder_path = wiki_dir / folder
        if not folder_path.exists():
            continue
        for path in sorted(folder_path.rglob("*.md")):
            fields, text = frontmatter(path)
            heading = re.search(r"^# (.+)$", text, flags=re.M)
            rid = fields["id"]
            records[rid] = {
                "id": rid,
                "type": fields["type"],
                "project": fields["project"],
                "status": fields["status"],
                "evidence_level": fields["evidence_level"],
                "created_at": fields["created_at"],
                "updated_at": fields["updated_at"],
                "path": path.relative_to(root).as_posix() if path.is_relative_to(root) else path.as_posix(),
                "title": heading[1].strip() if heading else rid,
                "depends_on": list_ids(fields.get("depends_on", "")),
                "supersedes": list_ids(fields.get("supersedes", "")),
                "related_to": list_ids(fields.get("related_to", "")),
                "text": text,
            }
    return records


def _inbox_item_date(path):
    match = DATE_IN_NAME_RE.search(path.name)
    if match:
        try:
            return date.fromisoformat(match.group(1))
        except ValueError:
            pass
    text = path.read_text(encoding="utf-8", errors="replace")[:600]
    match = DATE_IN_NAME_RE.search(text)
    if match:
        try:
            return date.fromisoformat(match.group(1))
        except ValueError:
            pass
    return datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc).date()


def _semantic_contradictions(by_project, connected_pairs, db_path, threshold=0.92):
    if wiki_embed is None or db_path is None or not Path(db_path).is_file():
        return []
    conn = sqlite3.connect(str(db_path))
    try:
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        if "chunk_embeddings" not in tables:
            return []
        rows = conn.execute(
            "SELECT doc_id, vector FROM chunk_embeddings WHERE scope = 'records' AND chunk_id LIKE '%#0'"
        ).fetchall()
    except sqlite3.DatabaseError:
        return []
    finally:
        conn.close()

    vecs = {doc_id: wiki_embed.unpack_vector(blob) for doc_id, blob in rows}
    findings = []
    for proj, proj_recs in sorted(by_project.items()):
        acc = sorted(
            [r for r in proj_recs if r["type"] == "decision" and r["status"] == "accepted" and r["id"] in vecs],
            key=lambda x: x["id"],
        )
        for i in range(len(acc)):
            r1 = acc[i]
            v1 = vecs[r1["id"]]
            for j in range(i + 1, len(acc)):
                r2 = acc[j]
                if tuple(sorted((r1["id"], r2["id"]))) in connected_pairs:
                    continue
                v2 = vecs[r2["id"]]
                if len(v1) != len(v2):
                    continue
                sim = wiki_embed.dot_product(v1, v2)
                if sim >= threshold:
                    findings.append(
                        {
                            "project": proj,
                            "a_id": r1["id"],
                            "a_title": r1["title"],
                            "b_id": r2["id"],
                            "b_title": r2["title"],
                            "cosine": round(sim, 4),
                        }
                    )
    findings.sort(key=lambda item: (-item["cosine"], item["a_id"], item["b_id"]))
    return findings


def lint_wiki(
    wiki_dir=WIKI,
    root=ROOT,
    project=None,
    as_of=None,
    stale_days=30,
    inbox_stale_days=14,
    contradiction_threshold=0.45,
    semantic=False,
    semantic_threshold=0.92,
    db_path=None,
):
    as_of = as_of or date.today()
    all_records = _load_records(wiki_dir=wiki_dir, root=root)
    scoped = {
        rid: rec for rid, rec in all_records.items()
        if project is None or rec["project"] == project
    }

    # Build full adjacency (using all_records so cross-project edges still count!)
    inbound = {rid: set() for rid in all_records}
    outbound = {rid: set() for rid in all_records}
    connected_pairs = set()
    for rid, rec in all_records.items():
        for rel in RELATIONS:
            for target in rec[rel]:
                outbound[rid].add(target)
                if target in inbound:
                    inbound[target].add(rid)
                pair = tuple(sorted((rid, target)))
                connected_pairs.add(pair)

    # 1. Orphan records (non-project records with 0 inbound and 0 outbound edges)
    orphan_records = []
    for rid, rec in sorted(scoped.items()):
        if rec["type"] == "project":
            continue
        if not inbound.get(rid) and not outbound.get(rid):
            orphan_records.append(
                {
                    "id": rid,
                    "project": rec["project"],
                    "type": rec["type"],
                    "status": rec["status"],
                    "updated_at": rec["updated_at"],
                    "path": rec["path"],
                    "title": rec["title"],
                }
            )

    # 2. Snapshot drift (PRJ-* updated_at < newer accepted decisions not referenced by snapshot)
    snapshot_drift = []
    by_project = {}
    for rec in scoped.values():
        by_project.setdefault(rec["project"], []).append(rec)

    for proj, proj_recs in sorted(by_project.items()):
        snaps = [r for r in proj_recs if r["type"] == "project"]
        accepted = [r for r in proj_recs if r["type"] == "decision" and r["status"] == "accepted"]
        for snap in snaps:
            snap_date = date.fromisoformat(snap["updated_at"])
            snap_refs = set(snap["related_to"]) | set(snap["depends_on"]) | set(
                re.findall(r"\b[A-Z][A-Z0-9]+-[A-Z0-9-]+\b", snap["text"])
            )
            newer_unreferenced = [
                {
                    "id": d["id"],
                    "updated_at": d["updated_at"],
                    "title": d["title"],
                }
                for d in sorted(accepted, key=lambda x: (x["updated_at"], x["id"]), reverse=True)
                if date.fromisoformat(d["updated_at"]) > snap_date and d["id"] not in snap_refs
            ]
            if newer_unreferenced:
                snapshot_drift.append(
                    {
                        "project": proj,
                        "snapshot_id": snap["id"],
                        "snapshot_updated_at": snap["updated_at"],
                        "unreferenced_newer_decisions": newer_unreferenced,
                    }
                )

    # 3. Stale inbox files
    stale_inbox = []
    inbox_dir = wiki_dir / "inbox"
    if inbox_dir.exists():
        for path in sorted(inbox_dir.rglob("*.md")):
            if path.name.lower() == "readme.md":
                continue
            item_date = _inbox_item_date(path)
            age_days = (as_of - item_date).days
            if age_days > inbox_stale_days:
                rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else path.as_posix()
                stale_inbox.append(
                    {
                        "path": rel,
                        "detected_date": item_date.isoformat(),
                        "age_days": age_days,
                    }
                )

    # 4. Stale proposals / drafts
    stale_proposals = []
    for rid, rec in sorted(scoped.items()):
        if rec["status"] not in {"proposed", "draft"}:
            continue
        age_days = (as_of - date.fromisoformat(rec["updated_at"])).days
        if age_days > stale_days:
            stale_proposals.append(
                {
                    "id": rid,
                    "project": rec["project"],
                    "type": rec["type"],
                    "status": rec["status"],
                    "updated_at": rec["updated_at"],
                    "age_days": age_days,
                    "title": rec["title"],
                }
            )

    # 5. Potential lexical contradiction / duplicate candidates (same project, both accepted, no edge)
    potential_contradictions = []
    for proj, proj_recs in sorted(by_project.items()):
        acc = sorted(
            [r for r in proj_recs if r["type"] == "decision" and r["status"] == "accepted"],
            key=lambda x: x["id"],
        )
        token_sets = [(r, _title_tokens(r["title"])) for r in acc]
        for i in range(len(token_sets)):
            r1, t1 = token_sets[i]
            if len(t1) < 2:
                continue
            for j in range(i + 1, len(token_sets)):
                r2, t2 = token_sets[j]
                if len(t2) < 2:
                    continue
                if tuple(sorted((r1["id"], r2["id"]))) in connected_pairs:
                    continue
                inter = t1 & t2
                if len(inter) < 2:
                    continue
                jaccard = len(inter) / len(t1 | t2)
                if jaccard >= contradiction_threshold:
                    potential_contradictions.append(
                        {
                            "project": proj,
                            "a_id": r1["id"],
                            "a_title": r1["title"],
                            "b_id": r2["id"],
                            "b_title": r2["title"],
                            "jaccard": round(jaccard, 3),
                            "shared_terms": sorted(inter),
                        }
                    )
    potential_contradictions.sort(key=lambda item: (-item["jaccard"], item["a_id"], item["b_id"]))

    semantic_contradictions = []
    if semantic:
        target_db = Path(db_path) if db_path else (wiki_index.DEFAULT_DB if wiki_index else None)
        semantic_contradictions = _semantic_contradictions(
            by_project, connected_pairs, target_db, threshold=semantic_threshold
        )

    embedding_gaps = {"missing": [], "outdated": []}
    # The default DB describes the default Wiki only; other roots must name their own DB.
    if wiki_index is not None and (db_path or Path(wiki_dir) == WIKI):
        coverage = wiki_index.embedding_coverage(db_path=db_path or wiki_index.DEFAULT_DB, root=root, wiki_dir=wiki_dir)
        for key in embedding_gaps:
            embedding_gaps[key] = [d for d in coverage.get(f"{key}_docs", []) if project is None or d in scoped]

    return {
        "as_of": as_of.isoformat(),
        "project_filter": project,
        "summary": {
            "scanned_records": len(scoped),
            "orphan_records": len(orphan_records),
            "snapshot_drift": len(snapshot_drift),
            "stale_inbox": len(stale_inbox),
            "stale_proposals": len(stale_proposals),
            "potential_contradictions": len(potential_contradictions),
            "semantic_contradictions": len(semantic_contradictions),
            "embedding_gaps": sum(len(ids) for ids in embedding_gaps.values()),
        },
        "orphan_records": orphan_records,
        "snapshot_drift": snapshot_drift,
        "stale_inbox": stale_inbox,
        "stale_proposals": stale_proposals,
        "potential_contradictions": potential_contradictions,
        "semantic_contradictions": semantic_contradictions,
        "embedding_gaps": embedding_gaps,
    }


def format_markdown(report):
    s = report["summary"]
    lines = [
        f"# Wiki Lint Report ({report['as_of']})",
        f"- Scanned records: {s['scanned_records']}",
        f"- Orphan records: {s['orphan_records']}",
        f"- Snapshot drift: {s['snapshot_drift']}",
        f"- Stale inbox (>14d): {s['stale_inbox']}",
        f"- Stale proposals/drafts (>30d): {s['stale_proposals']}",
        f"- Potential contradiction/duplicate candidates: {s['potential_contradictions']}",
    ]
    if report.get("semantic_contradictions"):
        lines.append(f"- Semantic contradiction/duplicate candidates: {s.get('semantic_contradictions', 0)}")
    if s["embedding_gaps"]:
        gaps = report["embedding_gaps"]
        lines.append(
            f"- Embedding gaps: {len(gaps['missing'])} missing, {len(gaps['outdated'])} outdated "
            f"(details: `python scripts/wiki_index.py check`)"
        )
    if report["snapshot_drift"]:
        lines += ["", "## Snapshot Drift"]
        for item in report["snapshot_drift"]:
            ids = ", ".join(d["id"] for d in item["unreferenced_newer_decisions"][:5])
            lines.append(
                f"- `{item['project']}` ({item['snapshot_id']}, {item['snapshot_updated_at']}): "
                f"{len(item['unreferenced_newer_decisions'])} newer unreferenced decision(s) [{ids}]"
            )
    if report["potential_contradictions"]:
        lines += ["", "## Potential Contradictions / Duplicates (top 10)"]
        for item in report["potential_contradictions"][:10]:
            lines.append(
                f"- `{item['project']}` {item['a_id']} <-> {item['b_id']} "
                f"(jaccard={item['jaccard']}, terms={','.join(item['shared_terms'])})"
            )
    if report.get("semantic_contradictions"):
        lines += ["", "## Semantic Contradictions / Duplicates (top 10)"]
        for item in report["semantic_contradictions"][:10]:
            lines.append(
                f"- `{item['project']}` {item['a_id']} <-> {item['b_id']} "
                f"(cosine={item['cosine']}): {item['a_title']} | {item['b_title']}"
            )
    if report["orphan_records"]:
        lines += ["", "## Orphan Records (top 15)"]
        for item in report["orphan_records"][:15]:
            lines.append(f"- [{item['id']}] ({item['project']}, {item['status']}) {item['title']}")
    if report["stale_inbox"]:
        lines += ["", "## Stale Inbox Items"]
        for item in report["stale_inbox"][:15]:
            lines.append(f"- `{item['path']}` ({item['age_days']}d old, date={item['detected_date']})")
    if report["stale_proposals"]:
        lines += ["", "## Stale Proposals / Drafts (top 15)"]
        for item in report["stale_proposals"][:15]:
            lines.append(f"- [{item['id']}] ({item['project']}, {item['status']}, {item['age_days']}d) {item['title']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", help="Filter findings to a single project slug")
    parser.add_argument("--as-of", type=date.fromisoformat, default=date.today())
    parser.add_argument("--stale-days", type=int, default=30)
    parser.add_argument("--inbox-stale-days", type=int, default=14)
    parser.add_argument("--contradiction-threshold", type=float, default=0.45)
    parser.add_argument("--semantic", action="store_true", help="Include vector-based contradiction detection")
    parser.add_argument("--semantic-threshold", type=float, default=0.92)
    parser.add_argument("--db", type=Path)
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = parser.parse_args()
    report = lint_wiki(
        project=args.project,
        as_of=args.as_of,
        stale_days=args.stale_days,
        inbox_stale_days=args.inbox_stale_days,
        contradiction_threshold=args.contradiction_threshold,
        semantic=args.semantic,
        semantic_threshold=args.semantic_threshold,
        db_path=args.db,
    )
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(report))
    return 0


if __name__ == "__main__":
    configure_utf8_output()
    raise SystemExit(main())
