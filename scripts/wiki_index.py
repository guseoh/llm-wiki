#!/usr/bin/env python3
"""Build, verify, and query a derived SQLite FTS5 search index for the LLM Wiki.

Canonical source of truth remains Markdown under Wiki/. The SQLite database is a
reproducible, gitignored cache rebuilt atomically whenever any record changes or
when corruption/schema drift is detected.
"""
import argparse
from dataclasses import dataclass
from datetime import date, datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import unicodedata

from wiki_validate import RECORD_FOLDERS, RELATIONS, ROOT, WIKI, frontmatter, list_ids

SCHEMA_VERSION = "3"
DEFAULT_DB = ROOT / ".wiki-index" / "wiki.sqlite"
IGNORED_TERMS = {"어떤", "어떻게", "무엇", "있는가", "과거에", "당시", "현재", "무엇인가"}
REPLACEMENT_RE = re.compile(r"대체|supersed|replacement")
ID_RE = re.compile(r"\b[A-Z][A-Z0-9]+-[A-Z0-9-]+\b")
TERM_RE = re.compile(r"[^\W_]{2,}")
# Common Korean particles / postpositions sorted longest-first for safe query-time stemming.
KOREAN_PARTICLES = (
    "으로부터", "에서부터", "에서는", "에서도", "으로는", "으로도",
    "까지", "부터", "처럼", "보다", "마저", "조차", "밖에", "에게", "에서", "으로", "하고",
    "이며", "이고", "라는", "이라는", "이란", "에는", "에도",
    "은", "는", "이", "가", "을", "를", "에", "의", "로", "와", "과", "도", "만",
)
HANGUL_RE = re.compile(r"^[가-힣]+$")


def _term_variants(term):
    """Return original term plus a safe Korean stem when stripping a trailing particle."""
    variants = [term]
    if HANGUL_RE.match(term):
        for suffix in KOREAN_PARTICLES:
            if term.endswith(suffix):
                stem = term[: -len(suffix)]
                if len(stem) >= 2 and HANGUL_RE.match(stem):
                    if stem not in variants:
                        variants.append(stem)
                    break
    return variants


@dataclass
class IndexedRecord:
    fields: dict
    path: str
    title: str
    text: str
    index_entry: str
    sha256: str
    size: int
    mtime_ns: int

    @property
    def id(self):
        return self.fields["id"]


def normalize(text):
    return unicodedata.normalize("NFKC", text).casefold()


def extract_source_urls(text):
    parts = text.split("---", 2)
    if len(parts) < 3:
        return []
    match = re.search(r"^sources:[^\S\n]*\n((?:[ \t]+- .+\n)+)", parts[1], re.M)
    if not match:
        return []
    values = [line.strip()[2:].strip("'\"") for line in match.group(1).splitlines()]
    return [value for value in values if value.startswith("https://")]


def load_index_entries(wiki_dir=WIKI):
    entries = {}
    index_path = Path(wiki_dir) / "index.md"
    if not index_path.is_file():
        return entries
    for line in index_path.read_text(encoding="utf-8-sig").splitlines():
        if not (line.startswith("|") or line.lstrip().startswith("- ")):
            continue
        for record_id in re.findall(r"\[([A-Z][A-Z0-9-]+)(?:\s*·[^\]]*)?\]\(", line):
            entries.setdefault(record_id, line)
    return entries


def scan_records(root=ROOT, wiki_dir=WIKI):
    root = Path(root)
    wiki_dir = Path(wiki_dir)
    entries = load_index_entries(wiki_dir)
    records = {}
    index_sha = ""
    index_path = wiki_dir / "index.md"
    if index_path.is_file():
        index_sha = hashlib.sha256(index_path.read_bytes()).hexdigest()
    for directory in RECORD_FOLDERS:
        folder = wiki_dir / directory
        if not folder.exists():
            continue
        for path in sorted(folder.rglob("*.md")):
            raw = path.read_bytes()
            sha = hashlib.sha256(raw).hexdigest()
            stat = path.stat()
            fields, text = frontmatter(path)
            heading = re.search(r"^# (.+)$", text, flags=re.M)
            record_id = fields["id"]
            if record_id in records:
                raise ValueError(f"duplicate record ID: {record_id}")
            rel_path = path.relative_to(root).as_posix()
            records[record_id] = IndexedRecord(
                fields=fields,
                path=rel_path,
                title=heading[1].strip() if heading else record_id,
                text=text,
                index_entry=entries.get(record_id, ""),
                sha256=sha,
                size=stat.st_size,
                mtime_ns=stat.st_mtime_ns,
            )
    manifest_payload = json.dumps(
        {
            "schema_version": SCHEMA_VERSION,
            "index_sha256": index_sha,
            "files": sorted((r.path, r.sha256) for r in records.values()),
        },
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    corpus_sha256 = hashlib.sha256(manifest_payload).hexdigest()
    return records, corpus_sha256, index_sha


def _create_schema(conn):
    conn.executescript(
        """
        CREATE TABLE meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        CREATE TABLE records (
            id TEXT PRIMARY KEY,
            type TEXT NOT NULL,
            project TEXT NOT NULL,
            status TEXT NOT NULL,
            evidence_level TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            path TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            index_entry TEXT NOT NULL,
            body TEXT NOT NULL,
            sources_json TEXT NOT NULL,
            depends_on_json TEXT NOT NULL,
            supersedes_json TEXT NOT NULL,
            related_to_json TEXT NOT NULL,
            sha256 TEXT NOT NULL,
            size INTEGER NOT NULL,
            mtime_ns INTEGER NOT NULL
        );
        CREATE INDEX idx_records_project ON records(project);
        CREATE INDEX idx_records_type ON records(type);
        CREATE INDEX idx_records_status ON records(status);
        CREATE INDEX idx_records_updated ON records(updated_at);
        CREATE TABLE edges (
            source TEXT NOT NULL,
            relation TEXT NOT NULL,
            target TEXT NOT NULL,
            PRIMARY KEY (source, relation, target)
        );
        CREATE INDEX idx_edges_target ON edges(target, relation);
        CREATE VIRTUAL TABLE records_fts USING fts5(
            id,
            title,
            index_entry,
            project,
            body,
            tokenize='unicode61 remove_diacritics 2'
        );
        CREATE VIRTUAL TABLE records_trigram USING fts5(
            id,
            title,
            index_entry,
            body,
            tokenize='trigram'
        );
        """
    )


def build_index(db_path=DEFAULT_DB, root=ROOT, wiki_dir=WIKI):
    db_path = Path(db_path)
    records, corpus_sha256, index_sha = scan_records(root=root, wiki_dir=wiki_dir)
    edges = [
        (r.id, relation, target)
        for r in records.values()
        for relation in RELATIONS
        for target in list_ids(r.fields[relation])
    ]
    db_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".wiki-index-", suffix=".sqlite.tmp", dir=str(db_path.parent))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        conn = sqlite3.connect(str(tmp_path))
        try:
            _create_schema(conn)
            for r in sorted(records.values(), key=lambda rec: rec.id):
                norm_title = normalize(r.title)
                norm_index = normalize(r.index_entry)
                norm_body = normalize(r.text)
                conn.execute(
                    """
                    INSERT INTO records VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                    """,
                    (
                        r.id,
                        r.fields["type"],
                        r.fields["project"],
                        r.fields["status"],
                        r.fields["evidence_level"],
                        r.fields["created_at"],
                        r.fields["updated_at"],
                        r.path,
                        r.title,
                        r.index_entry,
                        r.text,
                        json.dumps(extract_source_urls(r.text), ensure_ascii=False),
                        json.dumps(list_ids(r.fields["depends_on"]), ensure_ascii=False),
                        json.dumps(list_ids(r.fields["supersedes"]), ensure_ascii=False),
                        json.dumps(list_ids(r.fields["related_to"]), ensure_ascii=False),
                        r.sha256,
                        r.size,
                        r.mtime_ns,
                    ),
                )
                conn.execute(
                    "INSERT INTO records_fts VALUES (?,?,?,?,?)",
                    (r.id, norm_title, norm_index, normalize(r.fields["project"]), norm_body),
                )
                conn.execute(
                    "INSERT INTO records_trigram VALUES (?,?,?,?)",
                    (r.id, norm_title, norm_index, norm_body),
                )
            conn.executemany(
                "INSERT OR IGNORE INTO edges VALUES (?,?,?)",
                sorted(edges),
            )
            built_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            meta_rows = [
                ("schema_version", SCHEMA_VERSION),
                ("corpus_sha256", corpus_sha256),
                ("index_sha256", index_sha),
                ("record_count", str(len(records))),
                ("edge_count", str(len(set(edges)))),
                ("built_at", built_at),
            ]
            conn.executemany("INSERT INTO meta VALUES (?,?)", meta_rows)
            conn.commit()
            check = conn.execute("PRAGMA quick_check").fetchone()
            if not check or check[0] != "ok":
                raise sqlite3.DatabaseError(f"quick_check failed: {check}")
        finally:
            conn.close()
        os.replace(str(tmp_path), str(db_path))
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise
    return {
        "db_path": str(db_path),
        "schema_version": SCHEMA_VERSION,
        "corpus_sha256": corpus_sha256,
        "record_count": len(records),
        "edge_count": len(set(edges)),
        "built_at": built_at,
    }


def index_status(db_path=DEFAULT_DB, root=ROOT, wiki_dir=WIKI):
    db_path = Path(db_path)
    if not db_path.is_file():
        return {"state": "MISSING", "db_path": str(db_path), "reasons": ["database file does not exist"]}
    try:
        conn = sqlite3.connect(str(db_path))
        try:
            check = conn.execute("PRAGMA quick_check").fetchone()
            if not check or check[0] != "ok":
                return {"state": "CORRUPT", "db_path": str(db_path), "reasons": [f"quick_check: {check}"]}
            meta = dict(conn.execute("SELECT key, value FROM meta").fetchall())
            db_files = dict(conn.execute("SELECT path, sha256 FROM records").fetchall())
        finally:
            conn.close()
    except sqlite3.DatabaseError as exc:
        return {"state": "CORRUPT", "db_path": str(db_path), "reasons": [str(exc)]}

    reasons = []
    if meta.get("schema_version") != SCHEMA_VERSION:
        reasons.append(f"schema_version mismatch: db={meta.get('schema_version')} expected={SCHEMA_VERSION}")

    records, corpus_sha256, _ = scan_records(root=root, wiki_dir=wiki_dir)
    if meta.get("corpus_sha256") != corpus_sha256:
        src_files = {r.path: r.sha256 for r in records.values()}
        added = sorted(set(src_files) - set(db_files))
        removed = sorted(set(db_files) - set(src_files))
        modified = sorted(p for p in (set(src_files) & set(db_files)) if src_files[p] != db_files[p])
        if added:
            reasons.append(f"added files: {len(added)}")
        if removed:
            reasons.append(f"removed files: {len(removed)}")
        if modified:
            reasons.append(f"modified files: {len(modified)}")
        if not (added or removed or modified):
            reasons.append("corpus fingerprint changed (Wiki/index.md or metadata)")

    return {
        "state": "FRESH" if not reasons else "STALE",
        "db_path": str(db_path),
        "schema_version": meta.get("schema_version"),
        "corpus_sha256": meta.get("corpus_sha256"),
        "current_corpus_sha256": corpus_sha256,
        "record_count": int(meta.get("record_count", 0)),
        "edge_count": int(meta.get("edge_count", 0)),
        "built_at": meta.get("built_at"),
        "reasons": reasons,
    }


def ensure_index(db_path=DEFAULT_DB, root=ROOT, wiki_dir=WIKI, force=False):
    db_path = Path(db_path)
    if force:
        return build_index(db_path=db_path, root=root, wiki_dir=wiki_dir)
    status = index_status(db_path=db_path, root=root, wiki_dir=wiki_dir)
    if status["state"] != "FRESH":
        return build_index(db_path=db_path, root=root, wiki_dir=wiki_dir)
    return status


def _fts_phrase(term):
    escaped = term.replace('"', '""')
    return f'"{escaped}"'


def _escape_like(term):
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def search_index(
    question,
    db_path=DEFAULT_DB,
    root=ROOT,
    wiki_dir=WIKI,
    project=None,
    record_type=None,
    status=None,
    evidence_level=None,
    since=None,
    exclude_superseded=False,
    limit=5,
    auto_rebuild=True,
):
    if limit < 1:
        raise ValueError("limit must be positive")
    if since is not None:
        date.fromisoformat(since)
    db_path = Path(db_path)
    if auto_rebuild:
        ensure_index(db_path=db_path, root=root, wiki_dir=wiki_dir)
    norm_q = normalize(question)
    terms = sorted(set(TERM_RE.findall(norm_q)) - IGNORED_TERMS)
    ids = set(ID_RE.findall(question.upper()))
    looking_for_replacement = bool(REPLACEMENT_RE.search(norm_q))

    filters = []
    params = []
    if project is not None:
        filters.append("r.project = ?")
        params.append(project)
    if record_type is not None:
        filters.append("r.type = ?")
        params.append(record_type)
    if status is not None:
        filters.append("r.status = ?")
        params.append(status)
    if evidence_level is not None:
        filters.append("r.evidence_level = ?")
        params.append(evidence_level)
    if since is not None:
        filters.append("r.updated_at >= ?")
        params.append(since)
    if exclude_superseded:
        filters.append("r.status != 'superseded'")
    where_sql = (" WHERE " + " AND ".join(filters)) if filters else ""

    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            f"SELECT id, type, project, status, evidence_level, created_at, updated_at, "
            f"path, title, index_entry, sources_json, depends_on_json, supersedes_json, "
            f"related_to_json, body FROM records r{where_sql}",
            params,
        ).fetchall()
        superseded_by_map = {}
        for src, tgt in conn.execute("SELECT source, target FROM edges WHERE relation = 'supersedes'"):
            superseded_by_map.setdefault(tgt, []).append(src)

        if not rows:
            return []
        allowed = {row["id"] for row in rows}
        row_map = {row["id"]: row for row in rows}

        # Collect candidate scores from both FTS5 unicode61 BM25 and trigram FTS5 (for Korean substrings).
        fts_scores = {}
        trigram_hits = {}
        term_scores = {}

        if terms:
            # Per-term FTS5 bm25 query (safe phrase quoting + Korean particle stemming).
            for term in terms:
                variants = _term_variants(term)
                matched_for_term = set()
                matched_variants = {}
                for variant in variants:
                    # 1) unicode61 FTS5 exact/prefix match
                    q_uni = f"{_fts_phrase(variant)}*"
                    try:
                        hits = conn.execute(
                            "SELECT id, bm25(records_fts, 10.0, 8.0, 4.0, 2.0, 1.0) AS rank "
                            "FROM records_fts WHERE records_fts MATCH ?",
                            (q_uni,),
                        ).fetchall()
                        for hit in hits:
                            rid = hit["id"]
                            if rid in allowed:
                                matched_for_term.add(rid)
                                matched_variants.setdefault(rid, variant)
                                fts_scores[rid] = fts_scores.get(rid, 0.0) + max(0.25, -float(hit["rank"]))
                    except sqlite3.OperationalError:
                        pass

                    # 2) trigram FTS5 substring match (length >= 3 handles Korean agglutinated tokens)
                    if len(variant) >= 3:
                        try:
                            hits = conn.execute(
                                "SELECT id FROM records_trigram WHERE records_trigram MATCH ?",
                                (_fts_phrase(variant),),
                            ).fetchall()
                            for hit in hits:
                                rid = hit["id"]
                                if rid in allowed:
                                    matched_for_term.add(rid)
                                    matched_variants.setdefault(rid, variant)
                                    trigram_hits[rid] = trigram_hits.get(rid, 0) + 1
                        except sqlite3.OperationalError:
                            pass
                    else:
                        # 2-character terms (e.g. 검색, 대체, 복구) may appear inside Korean agglutinated tokens
                        # where neither unicode61 prefix nor 3-gram matches.
                        pat = f"%{_escape_like(variant)}%"
                        hits = conn.execute(
                            "SELECT id FROM records WHERE "
                            "(lower(title) LIKE ? ESCAPE '\\' OR lower(index_entry) LIKE ? ESCAPE '\\' "
                            "OR lower(body) LIKE ? ESCAPE '\\')",
                            (pat, pat, pat),
                        ).fetchall()
                        for hit in hits:
                            rid = hit["id"]
                            if rid in allowed:
                                matched_for_term.add(rid)
                                matched_variants.setdefault(rid, variant)
                                trigram_hits[rid] = trigram_hits.get(rid, 0) + 1

                for rid in matched_for_term:
                    rec = row_map[rid]
                    nt = normalize(rec["title"])
                    ni = normalize(rec["index_entry"])
                    used = matched_variants.get(rid, term)
                    in_title = any(v in nt for v in variants) or (used in nt)
                    in_index = any(v in ni for v in variants) or (used in ni)
                    bonus = 6.0 if in_title else (3.0 if in_index else 1.0)
                    term_scores[rid] = term_scores.get(rid, 0.0) + bonus

        scored = []
        for rid, rec in row_map.items():
            supersedes = json.loads(rec["supersedes_json"])
            score = fts_scores.get(rid, 0.0) * 0.5 + trigram_hits.get(rid, 0.0) * 0.5 + term_scores.get(rid, 0.0)
            if rid in ids:
                score += 100.0
            if looking_for_replacement and ids.intersection(supersedes):
                score += 150.0
            if looking_for_replacement and rec["status"] == "accepted" and supersedes:
                score += 2.0
            if score > 0 or (not terms and not ids):
                scored.append((score, rid, rec, supersedes))
    finally:
        conn.close()

    status_rank = {
        "accepted": 0,
        "active": 0,
        "published": 0,
        "proposed": 1,
        "draft": 1,
        "paused": 2,
        "superseded": 3,
        "rejected": 3,
        "archived": 3,
    }
    scored.sort(key=lambda item: (-item[0], status_rank.get(item[2]["status"], 2), item[1]))
    results = []
    for score, rid, rec, supersedes in scored[:limit]:
        results.append(
            {
                "id": rid,
                "type": rec["type"],
                "project": rec["project"],
                "status": rec["status"],
                "evidence_level": rec["evidence_level"],
                "created_at": rec["created_at"],
                "updated_at": rec["updated_at"],
                "path": rec["path"],
                "title": rec["title"],
                "score": round(score, 4),
                "sources": json.loads(rec["sources_json"]),
                "depends_on": json.loads(rec["depends_on_json"]),
                "supersedes": supersedes,
                "superseded_by": sorted(superseded_by_map.get(rid, [])),
                "related_to": json.loads(rec["related_to_json"]),
                "snippet": _make_snippet(rec["body"], terms),
                "engine": "fts5",
            }
        )
    return results


def _make_snippet(body, terms, width=160):
    lines = [line.strip() for line in body.splitlines() if line.strip() and not line.strip().startswith(("---", "#"))]
    if not lines:
        return ""
    for line in lines:
        low = normalize(line)
        if any(term in low for term in terms):
            return line[:width]
    return lines[0][:width]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    b = sub.add_parser("build", help="Build or rebuild the derived SQLite FTS5 index")
    b.add_argument("--db", type=Path, default=DEFAULT_DB)
    b.add_argument("--force", action="store_true")

    st = sub.add_parser("status", help="Inspect index freshness and integrity")
    st.add_argument("--db", type=Path, default=DEFAULT_DB)

    ck = sub.add_parser("check", help="Exit non-zero if index is missing, stale, or corrupt")
    ck.add_argument("--db", type=Path, default=DEFAULT_DB)

    sr = sub.add_parser("search", help="Query the derived SQLite FTS5 index")
    sr.add_argument("question")
    sr.add_argument("--db", type=Path, default=DEFAULT_DB)
    sr.add_argument("--project")
    sr.add_argument("--type", dest="record_type")
    sr.add_argument("--status")
    sr.add_argument("--evidence-level")
    sr.add_argument("--since")
    sr.add_argument("--exclude-superseded", action="store_true")
    sr.add_argument("--limit", type=int, default=5)
    sr.add_argument("--json", action="store_true")

    args = parser.parse_args()
    if args.command == "build":
        info = ensure_index(db_path=args.db, force=args.force) if not args.force else build_index(db_path=args.db)
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0
    if args.command == "status":
        print(json.dumps(index_status(db_path=args.db), ensure_ascii=False, indent=2))
        return 0
    if args.command == "check":
        info = index_status(db_path=args.db)
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0 if info["state"] == "FRESH" else 1
    results = search_index(
        args.question,
        db_path=args.db,
        project=args.project,
        record_type=args.record_type,
        status=args.status,
        evidence_level=args.evidence_level,
        since=args.since,
        exclude_superseded=args.exclude_superseded,
        limit=args.limit,
    )
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for row in results:
            print(f"{row['id']}\t{row['status']}\t{row['evidence_level']}\t{row['path']}\t{row['title']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
