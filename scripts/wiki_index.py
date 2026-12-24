#!/usr/bin/env python3
"""Build, incrementally update, verify, and query a derived SQLite FTS5 index for the LLM Wiki.

Canonical source of truth remains Markdown under Wiki/. The SQLite database is a
reproducible, gitignored cache using:
  - Fast stat-based freshness checks (path, size, mtime_ns)
  - Incremental per-file upsert/delete on changes
  - Atomic full rebuild on missing/corrupt DB, schema drift, or index.md updates
  - Compact trigram FTS5 (title/index/headings) + full-body unicode61 FTS5 + IDF weighting
  - Separate narrative index for Wiki/journal/ and Wiki/history/ (--scope)
"""
import argparse
from dataclasses import dataclass
from datetime import date, datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import unicodedata

from wiki_validate import RECORD_FOLDERS, RELATIONS, ROOT, WIKI, frontmatter, list_ids

SCHEMA_VERSION = "4"
DEFAULT_DB = ROOT / ".wiki-index" / "wiki.sqlite"
NARRATIVE_FOLDERS = ("journal", "history")
IGNORED_TERMS = {"어떤", "어떻게", "무엇", "있는가", "과거에", "당시", "현재", "무엇인가"}
REPLACEMENT_RE = re.compile(r"대체|supersed|replacement")
ID_RE = re.compile(r"\b[A-Z][A-Z0-9]+-[A-Z0-9-]+\b")
TERM_RE = re.compile(r"[^\W_]{2,}")
HEADING_RE = re.compile(r"^#{1,4}\s+(.+)$", flags=re.M)
KOREAN_PARTICLES = (
    "으로부터", "에서부터", "에서는", "에서도", "으로는", "으로도",
    "까지", "부터", "처럼", "보다", "마저", "조차", "밖에", "에게", "에서", "으로", "하고",
    "이며", "이고", "라는", "이라는", "이란", "에는", "에도",
    "은", "는", "이", "가", "을", "를", "에", "의", "로", "와", "과", "도", "만",
)
HANGUL_RE = re.compile(r"^[가-힣]+$")
STATUS_RANK = {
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


@dataclass
class IndexedRecord:
    fields: dict
    path: str
    title: str
    headings: str
    text: str
    index_entry: str
    sha256: str
    size: int
    mtime_ns: int

    @property
    def id(self):
        return self.fields["id"]


@dataclass
class IndexedNarrative:
    doc_id: str
    scope: str  # "journal" | "history"
    project: str
    path: str
    title: str
    headings: str
    text: str
    updated_at: str
    sha256: str
    size: int
    mtime_ns: int


def normalize(text):
    return unicodedata.normalize("NFKC", text).casefold()


def _term_variants(term):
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


def extract_source_urls(text):
    parts = text.split("---", 2)
    if len(parts) < 3:
        return []
    match = re.search(r"^sources:[^\S\n]*\n((?:[ \t]+- .+\n)+)", parts[1], re.M)
    if not match:
        return []
    values = [line.strip()[2:].strip("'\"") for line in match.group(1).splitlines()]
    return [value for value in values if value.startswith("https://")]


def extract_headings(text):
    return " | ".join(m.group(1).strip() for m in HEADING_RE.finditer(text))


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


def _stat_corpus(root=ROOT, wiki_dir=WIKI):
    """Fast stat-only scan of all indexed Markdown files and Wiki/index.md."""
    root = Path(root)
    wiki_dir = Path(wiki_dir)
    files = {}
    index_path = wiki_dir / "index.md"
    if index_path.is_file():
        st = index_path.stat()
        files[index_path.relative_to(root).as_posix()] = ("index", st.st_size, st.st_mtime_ns)
    for directory in RECORD_FOLDERS:
        folder = wiki_dir / directory
        if not folder.exists():
            continue
        for path in sorted(folder.rglob("*.md")):
            st = path.stat()
            files[path.relative_to(root).as_posix()] = ("record", st.st_size, st.st_mtime_ns)
    for directory in NARRATIVE_FOLDERS:
        folder = wiki_dir / directory
        if not folder.exists():
            continue
        for path in sorted(folder.rglob("*.md")):
            st = path.stat()
            files[path.relative_to(root).as_posix()] = (directory, st.st_size, st.st_mtime_ns)
    return files


def _parse_record(path, root, entries):
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    st = path.stat()
    fields, text = frontmatter(path)
    heading = re.search(r"^# (.+)$", text, flags=re.M)
    record_id = fields["id"]
    rel_path = path.relative_to(root).as_posix()
    return IndexedRecord(
        fields=fields,
        path=rel_path,
        title=heading[1].strip() if heading else record_id,
        headings=extract_headings(text),
        text=text,
        index_entry=entries.get(record_id, ""),
        sha256=sha,
        size=st.st_size,
        mtime_ns=st.st_mtime_ns,
    )


def _parse_narrative(path, root, scope):
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    st = path.stat()
    text = raw.decode("utf-8-sig", errors="replace")
    rel_path = path.relative_to(root).as_posix()
    heading = re.search(r"^# (.+)$", text, flags=re.M)
    title = heading[1].strip() if heading else path.stem
    parts = Path(rel_path).parts
    # e.g. Wiki/journal/pawcycle/2026-11.md -> project="pawcycle"
    project = parts[2] if scope == "journal" and len(parts) >= 4 else "shared"
    date_match = re.search(r"(20\d{2}-\d{2}-\d{2})", rel_path) or re.search(r"(20\d{2}-\d{2})", rel_path)
    updated_at = date_match.group(1) if date_match else datetime.fromtimestamp(st.st_mtime, timezone.utc).strftime("%Y-%m-%d")
    if len(updated_at) == 7:
        updated_at += "-01"
    return IndexedNarrative(
        doc_id=f"{scope.upper()}:{rel_path}",
        scope=scope,
        project=project,
        path=rel_path,
        title=title,
        headings=extract_headings(text),
        text=text,
        updated_at=updated_at,
        sha256=sha,
        size=st.st_size,
        mtime_ns=st.st_mtime_ns,
    )


def _compute_corpus_sha(file_hashes):
    payload = json.dumps(
        {"schema_version": SCHEMA_VERSION, "files": sorted(file_hashes.items())},
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _create_schema(conn):
    conn.executescript(
        """
        CREATE TABLE meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        CREATE TABLE file_state (
            path TEXT PRIMARY KEY,
            scope TEXT NOT NULL,
            size INTEGER NOT NULL,
            mtime_ns INTEGER NOT NULL,
            sha256 TEXT NOT NULL,
            item_id TEXT NOT NULL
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
            headings TEXT NOT NULL,
            index_entry TEXT NOT NULL,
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
            id UNINDEXED,
            title,
            index_entry,
            project,
            body,
            tokenize='unicode61 remove_diacritics 2'
        );
        CREATE VIRTUAL TABLE records_trigram USING fts5(
            id UNINDEXED,
            title,
            index_entry,
            headings,
            tokenize='trigram'
        );
        CREATE TABLE narratives (
            id TEXT PRIMARY KEY,
            scope TEXT NOT NULL,
            project TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            path TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            headings TEXT NOT NULL,
            sha256 TEXT NOT NULL,
            size INTEGER NOT NULL,
            mtime_ns INTEGER NOT NULL
        );
        CREATE INDEX idx_narratives_scope ON narratives(scope);
        CREATE INDEX idx_narratives_project ON narratives(project);
        CREATE VIRTUAL TABLE narratives_fts USING fts5(
            id UNINDEXED,
            title,
            headings,
            body,
            tokenize='unicode61 remove_diacritics 2'
        );
        CREATE VIRTUAL TABLE narratives_trigram USING fts5(
            id UNINDEXED,
            title,
            headings,
            tokenize='trigram'
        );
        """
    )


def _upsert_record(conn, r):
    conn.execute("DELETE FROM records_fts WHERE id = ?", (r.id,))
    conn.execute("DELETE FROM records_trigram WHERE id = ?", (r.id,))
    conn.execute("DELETE FROM edges WHERE source = ?", (r.id,))
    conn.execute("DELETE FROM records WHERE id = ? OR path = ?", (r.id, r.path))
    conn.execute(
        "INSERT INTO records VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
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
            r.headings,
            r.index_entry,
            json.dumps(extract_source_urls(r.text), ensure_ascii=False),
            json.dumps(list_ids(r.fields["depends_on"]), ensure_ascii=False),
            json.dumps(list_ids(r.fields["supersedes"]), ensure_ascii=False),
            json.dumps(list_ids(r.fields["related_to"]), ensure_ascii=False),
            r.sha256,
            r.size,
            r.mtime_ns,
        ),
    )
    nt = normalize(r.title)
    ni = normalize(r.index_entry)
    nh = normalize(r.headings)
    nb = normalize(r.text)
    conn.execute("INSERT INTO records_fts VALUES (?,?,?,?,?)", (r.id, nt, ni, normalize(r.fields["project"]), nb))
    conn.execute("INSERT INTO records_trigram VALUES (?,?,?,?)", (r.id, nt, ni, nh))
    edges = [
        (r.id, relation, target)
        for relation in RELATIONS
        for target in list_ids(r.fields[relation])
    ]
    conn.executemany("INSERT OR IGNORE INTO edges VALUES (?,?,?)", edges)
    conn.execute(
        "INSERT OR REPLACE INTO file_state VALUES (?,?,?,?,?,?)",
        (r.path, "record", r.size, r.mtime_ns, r.sha256, r.id),
    )


def _delete_record_by_path(conn, rel_path, item_id):
    conn.execute("DELETE FROM records_fts WHERE id = ?", (item_id,))
    conn.execute("DELETE FROM records_trigram WHERE id = ?", (item_id,))
    conn.execute("DELETE FROM edges WHERE source = ?", (item_id,))
    conn.execute("DELETE FROM records WHERE id = ? OR path = ?", (item_id, rel_path))
    conn.execute("DELETE FROM file_state WHERE path = ?", (rel_path,))


def _upsert_narrative(conn, doc):
    conn.execute("DELETE FROM narratives_fts WHERE id = ?", (doc.doc_id,))
    conn.execute("DELETE FROM narratives_trigram WHERE id = ?", (doc.doc_id,))
    conn.execute("DELETE FROM narratives WHERE id = ? OR path = ?", (doc.doc_id, doc.path))
    conn.execute(
        "INSERT INTO narratives VALUES (?,?,?,?,?,?,?,?,?,?)",
        (doc.doc_id, doc.scope, doc.project, doc.updated_at, doc.path, doc.title, doc.headings, doc.sha256, doc.size, doc.mtime_ns),
    )
    nt = normalize(doc.title)
    nh = normalize(doc.headings)
    nb = normalize(doc.text)
    conn.execute("INSERT INTO narratives_fts VALUES (?,?,?,?)", (doc.doc_id, nt, nh, nb))
    conn.execute("INSERT INTO narratives_trigram VALUES (?,?,?)", (doc.doc_id, nt, nh))
    conn.execute(
        "INSERT OR REPLACE INTO file_state VALUES (?,?,?,?,?,?)",
        (doc.path, doc.scope, doc.size, doc.mtime_ns, doc.sha256, doc.doc_id),
    )


def _delete_narrative_by_path(conn, rel_path, item_id):
    conn.execute("DELETE FROM narratives_fts WHERE id = ?", (item_id,))
    conn.execute("DELETE FROM narratives_trigram WHERE id = ?", (item_id,))
    conn.execute("DELETE FROM narratives WHERE id = ? OR path = ?", (item_id, rel_path))
    conn.execute("DELETE FROM file_state WHERE path = ?", (rel_path,))


def _refresh_meta(conn):
    file_hashes = dict(conn.execute("SELECT path, sha256 FROM file_state").fetchall())
    corpus_sha256 = _compute_corpus_sha(file_hashes)
    rec_count = conn.execute("SELECT COUNT(*) FROM records").fetchone()[0]
    edge_count = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    nar_count = conn.execute("SELECT COUNT(*) FROM narratives").fetchone()[0]
    built_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    meta_rows = [
        ("schema_version", SCHEMA_VERSION),
        ("corpus_sha256", corpus_sha256),
        ("record_count", str(rec_count)),
        ("edge_count", str(edge_count)),
        ("narrative_count", str(nar_count)),
        ("built_at", built_at),
    ]
    conn.executemany("INSERT OR REPLACE INTO meta VALUES (?,?)", meta_rows)
    return {
        "schema_version": SCHEMA_VERSION,
        "corpus_sha256": corpus_sha256,
        "record_count": rec_count,
        "edge_count": edge_count,
        "narrative_count": nar_count,
        "built_at": built_at,
    }


def build_index(db_path=DEFAULT_DB, root=ROOT, wiki_dir=WIKI):
    db_path = Path(db_path)
    root = Path(root)
    wiki_dir = Path(wiki_dir)
    entries = load_index_entries(wiki_dir)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".wiki-index-", suffix=".sqlite.tmp", dir=str(db_path.parent))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        conn = sqlite3.connect(str(tmp_path))
        try:
            _create_schema(conn)
            index_path = wiki_dir / "index.md"
            if index_path.is_file():
                st = index_path.stat()
                sha = hashlib.sha256(index_path.read_bytes()).hexdigest()
                conn.execute(
                    "INSERT INTO file_state VALUES (?,?,?,?,?,?)",
                    (index_path.relative_to(root).as_posix(), "index", st.st_size, st.st_mtime_ns, sha, "INDEX"),
                )
            seen_ids = set()
            for directory in RECORD_FOLDERS:
                folder = wiki_dir / directory
                if not folder.exists():
                    continue
                for path in sorted(folder.rglob("*.md")):
                    rec = _parse_record(path, root, entries)
                    if rec.id in seen_ids:
                        raise ValueError(f"duplicate record ID: {rec.id}")
                    seen_ids.add(rec.id)
                    _upsert_record(conn, rec)
            for directory in NARRATIVE_FOLDERS:
                folder = wiki_dir / directory
                if not folder.exists():
                    continue
                for path in sorted(folder.rglob("*.md")):
                    _upsert_narrative(conn, _parse_narrative(path, root, directory))
            info = _refresh_meta(conn)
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
    info["db_path"] = str(db_path)
    info["mode"] = "full_rebuild"
    return info


def index_status(db_path=DEFAULT_DB, root=ROOT, wiki_dir=WIKI, verify_hashes=False):
    """Fast stat-only freshness check by default; set verify_hashes=True for deep SHA verification."""
    db_path = Path(db_path)
    root = Path(root)
    wiki_dir = Path(wiki_dir)
    if not db_path.is_file():
        return {"state": "MISSING", "db_path": str(db_path), "reasons": ["database file does not exist"]}
    try:
        conn = sqlite3.connect(str(db_path))
        try:
            if verify_hashes:
                check = conn.execute("PRAGMA quick_check").fetchone()
                if not check or check[0] != "ok":
                    return {"state": "CORRUPT", "db_path": str(db_path), "reasons": [f"quick_check: {check}"]}
            meta = dict(conn.execute("SELECT key, value FROM meta").fetchall())
            if meta.get("schema_version") != SCHEMA_VERSION:
                return {
                    "state": "STALE",
                    "db_path": str(db_path),
                    "schema_version": meta.get("schema_version"),
                    "reasons": [f"schema_version mismatch: db={meta.get('schema_version')} expected={SCHEMA_VERSION}"],
                }
            db_files = {
                row[0]: (row[1], row[2], row[3], row[4], row[5])
                for row in conn.execute("SELECT path, scope, size, mtime_ns, sha256, item_id FROM file_state").fetchall()
            }
        finally:
            conn.close()
    except sqlite3.DatabaseError as exc:
        return {"state": "CORRUPT", "db_path": str(db_path), "reasons": [str(exc)]}

    fs_files = _stat_corpus(root=root, wiki_dir=wiki_dir)
    added = sorted(set(fs_files) - set(db_files))
    removed = sorted(set(db_files) - set(fs_files))
    changed = []
    for p in sorted(set(fs_files) & set(db_files)):
        scope, size, mtime_ns = fs_files[p]
        db_scope, db_size, db_mtime, db_sha, _ = db_files[p]
        if scope != db_scope or size != db_size or mtime_ns != db_mtime:
            if verify_hashes:
                cur_sha = hashlib.sha256((root / p).read_bytes()).hexdigest()
                if cur_sha != db_sha:
                    changed.append(p)
            else:
                changed.append(p)
        elif verify_hashes:
            cur_sha = hashlib.sha256((root / p).read_bytes()).hexdigest()
            if cur_sha != db_sha:
                changed.append(p)

    reasons = []
    if added:
        reasons.append(f"added files: {len(added)}")
    if removed:
        reasons.append(f"removed files: {len(removed)}")
    if changed:
        reasons.append(f"modified files: {len(changed)}")

    return {
        "state": "FRESH" if not reasons else "STALE",
        "db_path": str(db_path),
        "schema_version": meta.get("schema_version"),
        "corpus_sha256": meta.get("corpus_sha256"),
        "record_count": int(meta.get("record_count", 0)),
        "edge_count": int(meta.get("edge_count", 0)),
        "narrative_count": int(meta.get("narrative_count", 0)),
        "built_at": meta.get("built_at"),
        "reasons": reasons,
        "changed_paths": {"added": added, "removed": removed, "modified": changed},
    }


def update_index(db_path=DEFAULT_DB, root=ROOT, wiki_dir=WIKI):
    """Incrementally update only changed files; fall back to atomic full rebuild when required."""
    db_path = Path(db_path)
    root = Path(root)
    wiki_dir = Path(wiki_dir)
    st = index_status(db_path=db_path, root=root, wiki_dir=wiki_dir)
    if st["state"] == "FRESH":
        st["mode"] = "noop"
        return st
    if st["state"] in ("MISSING", "CORRUPT") or st.get("schema_version") != SCHEMA_VERSION:
        return build_index(db_path=db_path, root=root, wiki_dir=wiki_dir)

    cp = st.get("changed_paths", {})
    added = cp.get("added", [])
    removed = cp.get("removed", [])
    modified = cp.get("modified", [])
    index_rel = (wiki_dir / "index.md").relative_to(root).as_posix()
    # If index.md changed, multiple records' index_entry may change -> clean atomic rebuild
    if index_rel in added or index_rel in removed or index_rel in modified:
        return build_index(db_path=db_path, root=root, wiki_dir=wiki_dir)

    entries = load_index_entries(wiki_dir)
    fs_files = _stat_corpus(root=root, wiki_dir=wiki_dir)
    try:
        conn = sqlite3.connect(str(db_path))
        try:
            db_files = {
                row[0]: (row[1], row[4], row[5])
                for row in conn.execute("SELECT path, scope, size, mtime_ns, sha256, item_id FROM file_state").fetchall()
            }
            updated_count = 0
            for rel_path in removed:
                scope, _, item_id = db_files[rel_path]
                if scope == "record":
                    _delete_record_by_path(conn, rel_path, item_id)
                else:
                    _delete_narrative_by_path(conn, rel_path, item_id)
                updated_count += 1
            for rel_path in added + modified:
                scope, size, mtime_ns = fs_files[rel_path]
                full = root / rel_path
                raw_sha = hashlib.sha256(full.read_bytes()).hexdigest()
                if rel_path in db_files and db_files[rel_path][1] == raw_sha:
                    # Only mtime touched; update stat metadata cheaply
                    conn.execute(
                        "UPDATE file_state SET size = ?, mtime_ns = ? WHERE path = ?",
                        (size, mtime_ns, rel_path),
                    )
                    continue
                if scope == "record":
                    _upsert_record(conn, _parse_record(full, root, entries))
                else:
                    _upsert_narrative(conn, _parse_narrative(full, root, scope))
                updated_count += 1
            info = _refresh_meta(conn)
            conn.commit()
        finally:
            conn.close()
    except sqlite3.DatabaseError:
        return build_index(db_path=db_path, root=root, wiki_dir=wiki_dir)

    info["db_path"] = str(db_path)
    info["mode"] = "incremental"
    info["updated_files"] = updated_count
    return info


def ensure_index(db_path=DEFAULT_DB, root=ROOT, wiki_dir=WIKI, force=False):
    if force:
        return build_index(db_path=db_path, root=root, wiki_dir=wiki_dir)
    return update_index(db_path=db_path, root=root, wiki_dir=wiki_dir)


def _fts_phrase(term):
    return '"' + term.replace('"', '""') + '"'


def _escape_like(term):
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _search_records_sql(
    conn,
    terms,
    ids,
    looking_for_replacement,
    project=None,
    record_type=None,
    status=None,
    evidence_level=None,
    since=None,
    exclude_superseded=False,
    limit=5,
):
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

    meta_rows = conn.execute(
        f"SELECT id, type, project, status, evidence_level, created_at, updated_at, "
        f"path, title, index_entry, sources_json, depends_on_json, supersedes_json, related_to_json "
        f"FROM records r{where_sql}",
        params,
    ).fetchall()
    if not meta_rows:
        return []
    row_map = {row["id"]: row for row in meta_rows}
    allowed = set(row_map)
    total_docs = max(1, len(allowed))

    superseded_by_map = {}
    for src, tgt in conn.execute("SELECT source, target FROM edges WHERE relation = 'supersedes'"):
        superseded_by_map.setdefault(tgt, []).append(src)

    fts_scores = {}
    term_scores = {}

    if terms:
        for term in terms:
            variants = _term_variants(term)
            matched_for_term = set()
            variant_hits = {}
            for variant in variants:
                q_uni = f"{_fts_phrase(variant)}*"
                try:
                    hits = conn.execute(
                        "SELECT id, bm25(records_fts, 1.0, 6.0, 3.0, 1.5, 1.0) AS rank "
                        "FROM records_fts WHERE records_fts MATCH ?",
                        (q_uni,),
                    ).fetchall()
                    for hit in hits:
                        rid = hit["id"]
                        if rid in allowed:
                            matched_for_term.add(rid)
                            variant_hits[rid] = max(variant_hits.get(rid, 0.0), max(0.2, -float(hit["rank"])))
                except sqlite3.OperationalError:
                    pass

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
                                variant_hits.setdefault(rid, 0.5)
                    except sqlite3.OperationalError:
                        pass
                else:
                    pat = f"%{_escape_like(variant)}%"
                    hits = conn.execute(
                        "SELECT id FROM records WHERE lower(title) LIKE ? ESCAPE '\\' OR lower(index_entry) LIKE ? ESCAPE '\\'",
                        (pat, pat),
                    ).fetchall()
                    for hit in hits:
                        rid = hit["id"]
                        if rid in allowed:
                            matched_for_term.add(rid)
                            variant_hits.setdefault(rid, 0.5)

            if not matched_for_term:
                continue
            idf = 1.0 + math.log((1.0 + total_docs) / (1.0 + len(matched_for_term)))
            for rid in matched_for_term:
                rec = row_map[rid]
                nt = normalize(rec["title"])
                ni = normalize(rec["index_entry"])
                in_title = any(v in nt for v in variants)
                in_index = any(v in ni for v in variants)
                field_mult = 6.0 if in_title else (3.0 if in_index else 1.0)
                term_scores[rid] = term_scores.get(rid, 0.0) + idf * field_mult
                fts_scores[rid] = fts_scores.get(rid, 0.0) + min(variant_hits.get(rid, 0.0), 8.0) * 0.15

    scored = []
    for rid, rec in row_map.items():
        supersedes = json.loads(rec["supersedes_json"])
        score = term_scores.get(rid, 0.0) + fts_scores.get(rid, 0.0)
        if rid in ids:
            score += 100.0
        if looking_for_replacement and ids.intersection(supersedes):
            score += 150.0
        if score > 0 or (not terms and not ids):
            scored.append((score, rid, rec, supersedes))

    scored.sort(key=lambda item: (-item[0], STATUS_RANK.get(item[2]["status"], 2), item[1]))
    top_scored = scored[:limit]
    snippets = {}
    if terms and top_scored:
        first_q = " OR ".join(f"{_fts_phrase(v)}*" for t in terms[:4] for v in _term_variants(t))
        top_ids = {rid for _, rid, _, _ in top_scored}
        try:
            for row in conn.execute(
                "SELECT id, snippet(records_fts, 4, '', '', '…', 18) AS snip "
                "FROM records_fts WHERE records_fts MATCH ?",
                (first_q,),
            ).fetchall():
                if row["id"] in top_ids:
                    snippets[row["id"]] = row["snip"]
        except sqlite3.OperationalError:
            pass
    results = []
    for score, rid, rec, supersedes in top_scored:
        results.append(
            {
                "id": rid,
                "scope": "records",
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
                "snippet": (snippets.get(rid) or rec["title"])[:180],
                "engine": "fts5",
            }
        )
    return results


def _search_narratives_sql(conn, terms, scope, project=None, since=None, limit=5):
    filters = []
    params = []
    if scope in NARRATIVE_FOLDERS:
        filters.append("n.scope = ?")
        params.append(scope)
    if project is not None:
        filters.append("n.project = ?")
        params.append(project)
    if since is not None:
        filters.append("n.updated_at >= ?")
        params.append(since)
    where_sql = (" WHERE " + " AND ".join(filters)) if filters else ""
    rows = conn.execute(
        f"SELECT id, scope, project, updated_at, path, title, headings FROM narratives n{where_sql}",
        params,
    ).fetchall()
    if not rows:
        return []
    row_map = {r["id"]: r for r in rows}
    allowed = set(row_map)
    total_docs = max(1, len(allowed))
    scores = {}
    snippets = {}

    if terms:
        for term in terms:
            variants = _term_variants(term)
            matched = set()
            for variant in variants:
                q_uni = f"{_fts_phrase(variant)}*"
                try:
                    hits = conn.execute(
                        "SELECT id, snippet(narratives_fts, 3, '', '', '…', 18) AS snip "
                        "FROM narratives_fts WHERE narratives_fts MATCH ?",
                        (q_uni,),
                    ).fetchall()
                    for hit in hits:
                        rid = hit["id"]
                        if rid in allowed:
                            matched.add(rid)
                            snippets.setdefault(rid, hit["snip"])
                except sqlite3.OperationalError:
                    pass
                if len(variant) >= 3:
                    try:
                        hits = conn.execute(
                            "SELECT id FROM narratives_trigram WHERE narratives_trigram MATCH ?",
                            (_fts_phrase(variant),),
                        ).fetchall()
                        for hit in hits:
                            if hit["id"] in allowed:
                                matched.add(hit["id"])
                    except sqlite3.OperationalError:
                        pass
            if not matched:
                continue
            idf = 1.0 + math.log((1.0 + total_docs) / (1.0 + len(matched)))
            for rid in matched:
                rec = row_map[rid]
                nt = normalize(rec["title"])
                mult = 4.0 if any(v in nt for v in variants) else 1.0
                scores[rid] = scores.get(rid, 0.0) + idf * mult
    else:
        for rid in allowed:
            scores[rid] = 1.0

    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]
    return [
        {
            "id": rid,
            "scope": row_map[rid]["scope"],
            "type": row_map[rid]["scope"],
            "project": row_map[rid]["project"],
            "status": "published",
            "evidence_level": "source-verified",
            "created_at": row_map[rid]["updated_at"],
            "updated_at": row_map[rid]["updated_at"],
            "path": row_map[rid]["path"],
            "title": row_map[rid]["title"],
            "score": round(score, 4),
            "sources": [],
            "depends_on": [],
            "supersedes": [],
            "superseded_by": [],
            "related_to": [],
            "snippet": (snippets.get(rid) or row_map[rid]["title"])[:180],
            "engine": "fts5",
        }
        for rid, score in ranked
    ]


def _attach_graph_context(conn, results, max_hits=3, max_neighbors=3):
    """Attach 1-hop supersedes / superseded_by / depends_on neighbors to top record hits."""
    record_hits = [r for r in results if r.get("scope") == "records"][:max_hits]
    if not record_hits:
        return results
    hit_ids = [r["id"] for r in record_hits]
    placeholders = ",".join("?" for _ in hit_ids)
    edge_rows = conn.execute(
        f"SELECT source, relation, target FROM edges "
        f"WHERE relation IN ('supersedes', 'depends_on') "
        f"AND (source IN ({placeholders}) OR target IN ({placeholders}))",
        hit_ids + hit_ids,
    ).fetchall()
    neighbor_ids = set()
    by_hit = {hid: [] for hid in hit_ids}
    priority = {
        ("supersedes", "incoming"): 0,  # superseded_by
        ("supersedes", "outgoing"): 1,
        ("depends_on", "outgoing"): 2,
        ("depends_on", "incoming"): 3,
    }
    for row in edge_rows:
        src, rel, tgt = row["source"], row["relation"], row["target"]
        if src in by_hit and tgt != src:
            by_hit[src].append((priority.get((rel, "outgoing"), 9), rel, "outgoing", tgt))
            neighbor_ids.add(tgt)
        if tgt in by_hit and src != tgt:
            label = "superseded_by" if rel == "supersedes" else "depended_on_by"
            by_hit[tgt].append((priority.get((rel, "incoming"), 9), label, "incoming", src))
            neighbor_ids.add(src)
    meta_map = {}
    if neighbor_ids:
        n_list = sorted(neighbor_ids)
        n_ph = ",".join("?" for _ in n_list)
        for row in conn.execute(
            f"SELECT id, type, status, updated_at, path, title FROM records WHERE id IN ({n_ph})",
            n_list,
        ).fetchall():
            meta_map[row["id"]] = dict(row)
    for hit in record_hits:
        seen = set()
        linked = []
        for _, rel_label, direction, nid in sorted(by_hit[hit["id"]], key=lambda x: (x[0], x[3])):
            if nid in seen or nid not in meta_map:
                continue
            seen.add(nid)
            info = meta_map[nid]
            linked.append(
                {
                    "id": nid,
                    "relation": rel_label,
                    "direction": direction,
                    "status": info["status"],
                    "updated_at": info["updated_at"],
                    "path": info["path"],
                    "title": info["title"],
                }
            )
            if len(linked) >= max_neighbors:
                break
        hit["linked_context"] = linked
    return results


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
    scope="records",
    limit=5,
    auto_rebuild=True,
    expand_graph=False,
):
    if limit < 1:
        raise ValueError("limit must be positive")
    if scope not in ("records", "journal", "history", "all"):
        raise ValueError(f"invalid scope: {scope}")
    if since is not None:
        date.fromisoformat(since)
    db_path = Path(db_path)
    if auto_rebuild:
        ensure_index(db_path=db_path, root=root, wiki_dir=wiki_dir)

    norm_q = normalize(question)
    terms = sorted(set(TERM_RE.findall(norm_q)) - IGNORED_TERMS)
    ids = set(ID_RE.findall(question.upper()))
    looking_for_replacement = bool(REPLACEMENT_RE.search(norm_q))

    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        results = []
        if scope in ("records", "all"):
            results.extend(
                _search_records_sql(
                    conn,
                    terms,
                    ids,
                    looking_for_replacement,
                    project=project,
                    record_type=record_type,
                    status=status,
                    evidence_level=evidence_level,
                    since=since,
                    exclude_superseded=exclude_superseded,
                    limit=limit,
                )
            )
        if scope in ("journal", "history", "all") and record_type is None and status is None and evidence_level is None:
            results.extend(
                _search_narratives_sql(
                    conn,
                    terms,
                    scope=scope,
                    project=project,
                    since=since,
                    limit=limit,
                )
            )
        if scope == "all":
            results.sort(key=lambda r: (-r["score"], 0 if r["scope"] == "records" else 1, r["id"]))
            results = results[:limit]
        if expand_graph:
            _attach_graph_context(conn, results)
    finally:
        conn.close()
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    b = sub.add_parser("build", help="Build or incrementally update the derived SQLite FTS5 index")
    b.add_argument("--db", type=Path, default=DEFAULT_DB)
    b.add_argument("--force", action="store_true")

    st = sub.add_parser("status", help="Inspect index freshness and integrity")
    st.add_argument("--db", type=Path, default=DEFAULT_DB)
    st.add_argument("--verify-hashes", action="store_true")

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
    sr.add_argument("--scope", choices=("records", "journal", "history", "all"), default="records")
    sr.add_argument("--exclude-superseded", action="store_true")
    sr.add_argument("--expand-graph", action="store_true")
    sr.add_argument("--limit", type=int, default=5)
    sr.add_argument("--json", action="store_true")

    args = parser.parse_args()
    if args.command == "build":
        info = ensure_index(db_path=args.db, force=args.force)
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0
    if args.command == "status":
        print(json.dumps(index_status(db_path=args.db, verify_hashes=args.verify_hashes), ensure_ascii=False, indent=2))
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
        scope=args.scope,
        limit=args.limit,
        expand_graph=args.expand_graph,
    )
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for row in results:
            print(f"{row['id']}\t{row['status']}\t{row['evidence_level']}\t{row['path']}\t{row['title']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
