#!/usr/bin/env python3
"""Search canonical Markdown (with SQLite FTS5 derived index), inspect relations, and evaluate retrieval."""
import argparse
from collections import Counter
from dataclasses import dataclass
from datetime import date
import json
import math
from pathlib import Path
import re
import sqlite3
import sys
import time
import unicodedata

from wiki_validate import RECORD_FOLDERS, RELATIONS, ROOT, WIKI, frontmatter, list_ids, configure_utf8_output

try:
    import wiki_index
except ImportError:
    wiki_index = None


@dataclass
class Record:
    fields: dict
    path: str
    title: str
    text: str
    index_entry: str = ""

    @property
    def id(self):
        return self.fields["id"]


def normalize(text):
    return unicodedata.normalize("NFKC", text).casefold()


def load_records():
    records = {}
    for directory in RECORD_FOLDERS:
        for path in sorted((WIKI / directory).rglob("*.md")):
            fields, text = frontmatter(path)
            heading = re.search(r"^# (.+)$", text, flags=re.M)
            record = Record(fields, path.relative_to(ROOT).as_posix(),
                            heading[1] if heading else fields["id"], text)
            if record.id in records:
                raise ValueError(f"duplicate record ID: {record.id}")
            records[record.id] = record
    for line in (WIKI / "index.md").read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        for record_id in re.findall(r"\[([A-Z][A-Z0-9-]+)\]\(", line):
            if record_id in records and not records[record_id].index_entry:
                records[record_id].index_entry = line
    return records


def lookup(
    records,
    question,
    project=None,
    limit=5,
    record_type=None,
    status=None,
    evidence_level=None,
    since=None,
    exclude_superseded=False,
):
    if since is not None:
        date.fromisoformat(since)
    ignored = {"어떤", "어떻게", "무엇", "있는가", "과거에", "당시", "현재", "무엇인가"}
    terms = set(re.findall(r"[^\W_]{2,}", normalize(question))) - ignored
    ids = set(re.findall(r"\b[A-Z][A-Z0-9]+-[A-Z0-9-]+\b", question.upper()))
    candidates = [
        r for r in records.values()
        if (project is None or r.fields["project"] == project)
        and (record_type is None or r.fields["type"] == record_type)
        and (status is None or r.fields["status"] == status)
        and (evidence_level is None or r.fields["evidence_level"] == evidence_level)
        and (since is None or r.fields["updated_at"] >= since)
        and (not exclude_superseded or r.fields["status"] != "superseded")
    ]
    texts = [(r, normalize(r.title), normalize(r.index_entry), normalize(r.text)) for r in candidates]
    frequency = Counter(term for _, title, index, body in texts for term in terms
                        if term in body or term in index or term in title)
    weight = {term: 1 + math.log((1 + len(texts)) / (1 + frequency[term])) for term in terms}
    ranked = []
    looking_for_replacement = bool(re.search(r"대체|supersed|replacement", normalize(question)))
    for record, title, index, body in texts:
        score = sum(weight[term] * (6 if term in title else 3 if term in index else 1)
                    for term in terms if term in title or term in index or term in body)
        if record.id in ids:
            score += 100
        if looking_for_replacement and ids.intersection(list_ids(record.fields["supersedes"])):
            score += 150
        if score or (not terms and not ids):
            ranked.append((score, record))
    return [r for _, r in sorted(ranked, key=lambda item: (-item[0], item[1].id))[:limit]]


def _attach_scan_graph_context(records, rows, max_hits=3, max_neighbors=3):
    superseded_by = {}
    depended_on_by = {}
    for rec in records.values():
        for tgt in list_ids(rec.fields["supersedes"]):
            superseded_by.setdefault(tgt, []).append(rec.id)
        for tgt in list_ids(rec.fields["depends_on"]):
            depended_on_by.setdefault(tgt, []).append(rec.id)
    for row in rows[:max_hits]:
        rid = row["id"]
        rec = records.get(rid)
        if not rec:
            continue
        candidates = []
        for nid in sorted(superseded_by.get(rid, [])):
            candidates.append(("superseded_by", "incoming", nid))
        for nid in sorted(list_ids(rec.fields["supersedes"])):
            candidates.append(("supersedes", "outgoing", nid))
        for nid in sorted(list_ids(rec.fields["depends_on"])):
            candidates.append(("depends_on", "outgoing", nid))
        for nid in sorted(depended_on_by.get(rid, [])):
            candidates.append(("depended_on_by", "incoming", nid))
        seen = set()
        linked = []
        for rel, direction, nid in candidates:
            if nid in seen or nid == rid or nid not in records:
                continue
            seen.add(nid)
            nrec = records[nid]
            linked.append(
                {
                    "id": nid,
                    "relation": rel,
                    "direction": direction,
                    "status": nrec.fields["status"],
                    "updated_at": nrec.fields["updated_at"],
                    "path": nrec.path,
                    "title": nrec.title,
                }
            )
            if len(linked) >= max_neighbors:
                break
        row["linked_context"] = linked
    return rows


def _search_with_engine(
    records,
    question,
    engine="auto",
    db_path=None,
    project=None,
    record_type=None,
    status=None,
    evidence_level=None,
    since=None,
    exclude_superseded=False,
    scope="records",
    limit=5,
    expand_graph=False,
    provider=None,
    diagnostics=None,
):
    use_fts = engine in ("fts5", "hybrid") or (engine == "auto" and wiki_index is not None)
    if use_fts:
        if wiki_index is None:
            raise RuntimeError("wiki_index module unavailable for fts5/hybrid engine")
        try:
            target_db = Path(db_path) if db_path else wiki_index.DEFAULT_DB
            hybrid_mode = "hybrid" if engine == "hybrid" else ("auto" if engine == "auto" else False)
            rows = wiki_index.search_index(
                question,
                db_path=target_db,
                project=project,
                record_type=record_type,
                status=status,
                evidence_level=evidence_level,
                since=since,
                exclude_superseded=exclude_superseded,
                scope=scope,
                limit=limit,
                auto_rebuild=True,
                expand_graph=expand_graph,
                hybrid=hybrid_mode,
                provider=provider,
                diagnostics=diagnostics,
            )
            return rows
        except (sqlite3.Error, OSError):
            if engine in ("fts5", "hybrid"):
                raise
    matched = lookup(
        records,
        question,
        project=project,
        limit=limit,
        record_type=record_type,
        status=status,
        evidence_level=evidence_level,
        since=since,
        exclude_superseded=exclude_superseded,
    )
    superseded_by_map = {}
    for rec in records.values():
        for target in list_ids(rec.fields["supersedes"]):
            superseded_by_map.setdefault(target, []).append(rec.id)
    rows = [
        {
            "id": r.id,
            "type": r.fields["type"],
            "project": r.fields["project"],
            "status": r.fields["status"],
            "evidence_level": r.fields["evidence_level"],
            "created_at": r.fields["created_at"],
            "updated_at": r.fields["updated_at"],
            "path": r.path,
            "title": r.title,
            "sources": source_urls(r),
            "depends_on": list_ids(r.fields["depends_on"]),
            "supersedes": list_ids(r.fields["supersedes"]),
            "superseded_by": sorted(superseded_by_map.get(r.id, [])),
            "related_to": list_ids(r.fields["related_to"]),
            "engine": "scan",
        }
        for r in matched
    ]
    if expand_graph:
        _attach_scan_graph_context(records, rows)
    return rows


def source_urls(record):
    """Read the repository's canonical multiline frontmatter source list."""
    header = record.text.split("---", 2)[1]
    match = re.search(r"^sources:[^\S\n]*\n((?:[ \t]+- .+\n)+)", header, re.M)
    if not match:
        return []
    values = [line.strip()[2:].strip("'\"") for line in match.group(1).splitlines()]
    return [value for value in values if value.startswith("https://")]


def relation_data(records, selected=None, relation=None, depth=1):
    if selected and selected not in records:
        raise ValueError(f"unknown record ID: {selected}")
    edges = [{"source": r.id, "relation": name, "target": target}
             for r in records.values() for name in RELATIONS
             if relation is None or name == relation
             for target in list_ids(r.fields[name])]
    nodes = set(records)
    if selected:
        nodes = {selected}
        selected_edges = []
        for _ in range(depth):
            nearby = [edge for edge in edges
                      if edge["source"] in nodes or edge["target"] in nodes]
            expanded = nodes | {node for edge in nearby
                                for node in (edge["source"], edge["target"])}
            selected_edges = nearby
            if expanded == nodes:
                break
            nodes = expanded
        edges = selected_edges
    return {
        "nodes": [{"id": node, "title": records[node].title, "path": records[node].path,
                   "status": records[node].fields["status"]}
                  for node in sorted(nodes) if node in records],
        "edges": sorted(edges, key=lambda edge: (edge["source"], edge["relation"], edge["target"])),
    }


def audit(records, as_of, max_age, db_path=None):
    titles = {}
    for record in records.values():
        canonical = re.sub(r"[^\w]+", "", normalize(record.title))
        titles.setdefault((record.fields["project"], canonical), []).append(record.id)
    edges = relation_data(records)["edges"]
    issues = []
    for edge in edges:
        if edge["relation"] != "supersedes":
            continue
        source = records[edge["source"]]
        target = records.get(edge["target"])
        if (not target or source.fields["type"] != "decision" or target.fields["type"] != "decision"
                or source.fields["status"] not in {"accepted", "superseded"}
                or target.fields["status"] != "superseded"):
            issues.append(edge)
    superseded_by = {}
    for edge in edges:
        if edge["relation"] == "supersedes":
            superseded_by.setdefault(edge["target"], []).append(edge["source"])
    result = {
        "records": len(records),
        "relation_counts": dict(sorted(Counter(edge["relation"] for edge in edges).items())),
        "duplicate_title_candidates": [ids for ids in sorted(titles.values()) if len(ids) > 1],
        "supersedes_review": issues,
        "multiple_superseding_decisions": {
            tgt: sorted(srcs) for tgt, srcs in sorted(superseded_by.items()) if len(srcs) > 1
        },
        "missing_index_entry": sorted(r.id for r in records.values() if not r.index_entry),
        "source_verified_without_listed_https": sorted(
            r.id for r in records.values()
            if r.fields["evidence_level"] == "source-verified" and not source_urls(r)
        ),
        "stale_project_records": [
            {"id": r.id, "updated_at": r.fields["updated_at"]}
            for r in records.values() if r.fields["type"] == "project" and
            (as_of - date.fromisoformat(r.fields["updated_at"])).days > max_age
        ],
    }
    if wiki_index is not None:
        target_db = Path(db_path) if db_path else wiki_index.DEFAULT_DB
        result["fts_index_status"] = wiki_index.index_status(db_path=target_db)["state"]
    return result


def _fit_sections(sections, available):
    """Fit (title, lines, share) sections into a char budget so one long section cannot starve the others."""
    sections = [s for s in sections if s[1]]
    if not sections:
        return [], False
    # Blank line + title + item lines, each with its newline.
    needs = [len(title) + 2 + sum(len(line) + 1 for line in lines) for title, lines, _ in sections]
    total_share = sum(share for _, _, share in sections)
    alloc = [min(need, int(available * share / total_share)) for need, (_, _, share) in zip(needs, sections)]
    spare = available - sum(alloc)
    for i, need in enumerate(needs):
        extra = min(spare, need - alloc[i])
        alloc[i] += max(0, extra)
        spare -= max(0, extra)
    out = []
    truncated = False
    for (title, lines, _), need, limit in zip(sections, needs, alloc):
        if need <= limit:
            out += ["", title, *lines]
            continue
        truncated = True
        used = len(title) + 2
        reserve = len(f"- … (+{len(lines)} more)") + 1
        kept = []
        for line in lines:
            if used + len(line) + 1 + reserve > limit:
                break
            kept.append(line)
            used += len(line) + 1
        if kept:
            out += ["", title, *kept, f"- … (+{len(lines) - len(kept)} more)"]
    return out, truncated


def build_context(records, project, question=None, budget=6000, max_age=14, as_of=None):
    """Build a token/char-budgeted AI briefing for a project (snapshot + active decisions + lessons)."""
    as_of = as_of or date.today()
    proj_records = [r for r in records.values() if r.fields["project"] == project]
    if not proj_records:
        raise ValueError(f"unknown project: {project}")

    snaps = [r for r in proj_records if r.fields["type"] == "project"]
    active_decisions = sorted(
        [r for r in proj_records if r.fields["type"] == "decision" and r.fields["status"] in {"accepted", "proposed"}],
        key=lambda r: (r.fields["status"] == "accepted", r.fields["updated_at"], r.id),
        reverse=True,
    )
    superseded_count = sum(1 for r in proj_records if r.fields["type"] == "decision" and r.fields["status"] == "superseded")
    knowledge = sorted(
        [r for r in proj_records if r.fields["type"] == "knowledge"],
        key=lambda r: (r.fields["updated_at"], r.id),
        reverse=True,
    )
    lessons = sorted(
        [r for r in proj_records if r.fields["type"] == "lesson"],
        key=lambda r: (r.fields["updated_at"], r.id),
        reverse=True,
    )

    # If a question is supplied, prioritize top FTS5/scan matches with 1-hop graph context.
    focused = []
    diagnostics = {}
    if question:
        hits = _search_with_engine(
            records,
            question,
            project=project,
            exclude_superseded=True,
            limit=6,
            expand_graph=True,
            diagnostics=diagnostics,
        )
        focused = [(records[h["id"]], h.get("linked_context", [])) for h in hits if h["id"] in records]

    warnings = []
    for s in snaps:
        age = (as_of - date.fromisoformat(s.fields["updated_at"])).days
        if age > max_age:
            warnings.append(f"Snapshot {s.id} is {age}d old (updated {s.fields['updated_at']}); verify source repo.")
    if diagnostics.get("fallback_reason"):
        warnings.append(f"Focused matches use keyword search only: {diagnostics['fallback_reason']}")

    lines = [
        f"# Context Pack: `{project}`",
        f"- Records: {len(proj_records)} (active decisions: {len(active_decisions)}, superseded: {superseded_count}, knowledge: {len(knowledge)}, lessons: {len(lessons)})",
    ]
    for w in warnings:
        lines.append(f"- WARNING: {w}")

    if snaps:
        s = snaps[0]
        body_excerpt = " ".join(
            l.strip() for l in s.text.split("---", 2)[2].splitlines()
            if l.strip() and not l.strip().startswith("#")
        )[:450]
        lines += ["", f"## Snapshot: {s.id} ({s.fields['status']}, {s.fields['updated_at']})", body_excerpt]

    if focused:
        lines += ["", f"## Focused matches for: {question}"]
        for r, linked in focused:
            lines.append(f"- [{r.id}] ({r.fields['status']}, {r.fields['updated_at']}) {r.title} -> `{r.path}`")
            if linked:
                refs = ", ".join(f"{n['relation']}:{n['id']}({n['status']})" for n in linked[:2])
                lines.append(f"  - linked: {refs}")

    decision_lines = []
    for r in active_decisions:
        sup = list_ids(r.fields["supersedes"])
        sup_tag = f" [supersedes {','.join(sup)}]" if sup else ""
        decision_lines.append(f"- [{r.id}] ({r.fields['status']}, {r.fields['updated_at']}){sup_tag} {r.title}")
    knowledge_lines = [
        f"- [{r.id}] ({r.fields['status']}, {r.fields['updated_at']}) {r.title}" for r in knowledge[:10]
    ]
    lesson_lines = [f"- [{r.id}] ({r.fields['updated_at']}) {r.title}" for r in lessons[:10]]

    out_lines = []
    used = 0
    truncated = False
    for line in lines:
        if used + len(line) + 1 > budget:
            truncated = True
            break
        out_lines.append(line)
        used += len(line) + 1
    if not truncated:
        section_lines, truncated = _fit_sections(
            [
                ("## Active decisions", decision_lines, 60),
                ("## Recent lessons", lesson_lines, 25),
                ("## Knowledge", knowledge_lines, 15),
            ],
            budget - used,
        )
        out_lines += section_lines
    if truncated:
        out_lines.append(f"... (truncated at budget={budget} chars)")
    return {
        "project": project,
        "budget": budget,
        "chars": sum(len(l) + 1 for l in out_lines),
        "truncated": truncated,
        "warnings": warnings,
        "markdown": "\n".join(out_lines),
    }


def _load_eval_cases(suite="core", wiki_dir=WIKI):
    cases = []
    if suite in ("core", "all"):
        for c in json.loads((wiki_dir / "search-cases.json").read_text(encoding="utf-8")):
            item = dict(c)
            item.setdefault("category", "core")
            cases.append(item)
    if suite in ("semantic", "all"):
        sem_path = wiki_dir / "search-cases-semantic.json"
        if sem_path.exists():
            for c in json.loads(sem_path.read_text(encoding="utf-8")):
                item = dict(c)
                item.setdefault("category", "semantic")
                cases.append(item)
    return cases


def evaluate_report(records, limit, engine="auto", db_path=None, suite="core", wiki_dir=WIKI):
    cases = _load_eval_cases(suite=suite, wiki_dir=wiki_dir)
    details = []
    passed = 0
    top1 = 0
    rr_sum = 0.0
    total_ms = 0.0
    by_category = {}
    keyword_only = 0
    fallback_reason = None
    provider = None
    if wiki_index is not None and engine in ("auto", "hybrid"):
        provider = wiki_index.saved_query_provider(db_path or wiki_index.DEFAULT_DB)

    for case in cases:
        diagnostics = {}
        t0 = time.perf_counter()
        results = _search_with_engine(
            records,
            case["question"],
            engine=engine,
            db_path=db_path,
            project=case.get("project"),
            limit=limit,
            provider=provider,
            diagnostics=diagnostics,
        )
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        total_ms += elapsed_ms
        ids = [r["id"] for r in results]
        expected = records[case["expected_id"]]
        evidence_text = case.get("evidence")
        evidence_matches = (
            (evidence_text is None or evidence_text in expected.text)
            and expected.fields["status"] == case["status"]
        )
        url = case.get("source_url")
        source_matches = url is None or url in source_urls(expected)
        superseded = case.get("supersedes")
        replacement_matches = superseded is None or (
            superseded in records
            and records[superseded].fields["status"] == "superseded"
            and superseded in list_ids(expected.fields["supersedes"])
            and (superseded not in ids or
                 (expected.id in ids and ids.index(expected.id) < ids.index(superseded)))
        )
        rank = ids.index(expected.id) + 1 if expected.id in ids else None
        ok = bool(rank is not None and evidence_matches and source_matches and replacement_matches)
        passed += int(ok)
        if rank == 1 and ok:
            top1 += 1
        if rank is not None and ok:
            rr_sum += 1.0 / rank
        cat = case.get("category", "core")
        bucket = by_category.setdefault(cat, {"passed": 0, "top1": 0, "total": 0})
        bucket["total"] += 1
        bucket["passed"] += int(ok)
        if rank == 1 and ok:
            bucket["top1"] += 1
        used_engine = results[0]["engine"] if results else engine
        if diagnostics.get("fallback_reason"):
            keyword_only += 1
            fallback_reason = diagnostics["fallback_reason"]
        details.append(
            {
                "intent": case["intent"],
                "category": cat,
                "expected_id": expected.id,
                "rank": rank,
                "passed": ok,
                "evidence": evidence_matches,
                "source": source_matches,
                "replacement": replacement_matches,
                "top_ids": ids[:limit],
                "engine": used_engine,
                "elapsed_ms": round(elapsed_ms, 2),
            }
        )

    if provider is not None:
        provider.save()
    total = max(1, len(cases))
    return {
        "suite": suite,
        "engine": engine,
        "keyword_only": keyword_only,
        "fallback_reason": fallback_reason,
        "limit": limit,
        "total": len(cases),
        "passed": passed,
        "recall_at_k": round(passed / total, 4),
        "recall_at_1": round(top1 / total, 4),
        "mrr": round(rr_sum / total, 4),
        "avg_ms": round(total_ms / total, 2),
        "by_category": by_category,
        "cases": details,
    }


def evaluate(records, limit, engine="auto", db_path=None, suite="core", as_json=False):
    report = evaluate_report(records, limit, engine=engine, db_path=db_path, suite=suite)
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["passed"] == report["total"] else 1
    for item in report["cases"]:
        pos = item["rank"] if item["rank"] is not None else "-"
        print(
            f"{'PASS' if item['passed'] else 'FAIL'} [{item['engine']}] {item['intent']}: "
            f"{item['expected_id']} rank={pos} evidence={item['evidence']} "
            f"source={item['source']} replacement={item['replacement']}"
        )
    print(
        f"{report['passed']}/{report['total']} cases passed at top {limit} "
        f"(suite={suite}, engine={engine}, R@1={report['recall_at_1']:.2%}, "
        f"R@{limit}={report['recall_at_k']:.2%}, MRR={report['mrr']:.4f}, avg={report['avg_ms']}ms)"
    )
    if engine == "hybrid" and report["keyword_only"]:
        print(
            f"WARNING: {report['keyword_only']} of {report['total']} cases used keyword search only, "
            f"so this is not a full hybrid result: {report['fallback_reason']}"
        )
    return 0 if report["passed"] == report["total"] else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    search = commands.add_parser("search")
    search.add_argument("question")
    search.add_argument("--project")
    search.add_argument("--type", dest="record_type")
    search.add_argument("--status")
    search.add_argument("--evidence-level")
    search.add_argument("--since")
    search.add_argument("--scope", choices=("records", "journal", "history", "all"), default="records")
    search.add_argument("--exclude-superseded", action="store_true")
    search.add_argument("--expand-graph", action="store_true")
    search.add_argument("--engine", choices=("auto", "fts5", "hybrid", "scan"), default="auto")
    search.add_argument("--db", type=Path)
    search.add_argument("--limit", type=int, default=5)
    search.add_argument("--json", action="store_true")
    relations = commands.add_parser("relations")
    relations.add_argument("record_id", nargs="?")
    relations.add_argument("--relation", choices=RELATIONS)
    relations.add_argument("--depth", type=int, choices=range(1, 6), default=1)
    report = commands.add_parser("audit")
    report.add_argument("--as-of", type=date.fromisoformat, default=date.today())
    report.add_argument("--max-age", type=int, default=14)
    report.add_argument("--db", type=Path)
    benchmark = commands.add_parser("evaluate")
    benchmark.add_argument("--limit", type=int, default=5)
    benchmark.add_argument("--engine", choices=("auto", "fts5", "hybrid", "scan"), default="auto")
    benchmark.add_argument("--suite", choices=("core", "semantic", "all"), default="core")
    benchmark.add_argument("--json", action="store_true")
    benchmark.add_argument("--db", type=Path)
    ctx = commands.add_parser("context")
    ctx.add_argument("project")
    ctx.add_argument("--question")
    ctx.add_argument("--budget", type=int, default=6000)
    ctx.add_argument("--max-age", type=int, default=14)
    ctx.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if getattr(args, "limit", 1) < 1 or getattr(args, "max_age", 0) < 0:
        parser.error("limit must be positive and max age cannot be negative")
    records = load_records()
    if args.command == "search":
        diagnostics = {}
        rows = _search_with_engine(
            records,
            args.question,
            engine=args.engine,
            db_path=args.db,
            project=args.project,
            record_type=args.record_type,
            status=args.status,
            evidence_level=args.evidence_level,
            since=args.since,
            exclude_superseded=args.exclude_superseded,
            scope=args.scope,
            limit=args.limit,
            expand_graph=args.expand_graph,
            diagnostics=diagnostics,
        )
        if diagnostics.get("fallback_reason"):
            print(f"[wiki_query] keyword search only (FTS5): {diagnostics['fallback_reason']}", file=sys.stderr)
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2))
        else:
            for row in rows:
                print(f"{row['id']}\t{row['status']}\t{row['evidence_level']}\t{row['path']}\t{row['title']}")
        return 0
    if args.command == "evaluate":
        return evaluate(
            records,
            args.limit,
            engine=args.engine,
            db_path=args.db,
            suite=args.suite,
            as_json=args.json,
        )
    if args.command == "context":
        try:
            pack = build_context(records, args.project, question=args.question, budget=args.budget, max_age=args.max_age)
        except ValueError as exc:
            parser.error(str(exc))
        if args.json:
            print(json.dumps(pack, ensure_ascii=False, indent=2))
        else:
            print(pack["markdown"])
        return 0
    try:
        output = (relation_data(records, args.record_id, args.relation, args.depth)
                  if args.command == "relations"
                  else audit(records, args.as_of, args.max_age, db_path=args.db))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    configure_utf8_output()
    raise SystemExit(main())
