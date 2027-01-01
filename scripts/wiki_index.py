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
import time
import unicodedata

from wiki_validate import RECORD_FOLDERS, RELATIONS, ROOT, WIKI, frontmatter, list_ids, configure_utf8_output
try:
    import wiki_embed
except ImportError:
    wiki_embed = None

SCHEMA_VERSION = "6"
DEFAULT_DB = ROOT / ".wiki-index" / "wiki.sqlite"
NARRATIVE_FOLDERS = ("journal", "history")
REPLACE_TIMEOUT_SECONDS = 10.0
EXACT_ID_BOOST = 100.0
REPLACEMENT_BOOST = 150.0
HYBRID_POOL = 30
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


def _has_term(variant, text):
    """Whether normalized text contains the term; two-letter terms must be a word, not part of one.

    Short substrings match by accident: "ci" is in "decision", "답을" is in "응답을". Latin terms need
    both edges. Hangul terms need only the left one, since particles follow the noun ("배포를").
    """
    if len(variant) >= 3:
        return variant in text
    left = "가-힣" if HANGUL_RE.match(variant[0]) else "0-9a-z"
    right = "" if HANGUL_RE.match(variant[-1]) else "(?![0-9a-z])"
    return re.search(f"(?<![{left}]){re.escape(variant)}{right}", text) is not None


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


def _narrative_date(rel_path, text):
    """Date of the newest dated entry, or "" when unknown (never file mtime, which depends on the checkout)."""
    full = re.search(r"20\d{2}-\d{2}-\d{2}", Path(rel_path).name)
    if full:
        return full.group(0)
    month = re.search(r"20\d{2}-\d{2}", Path(rel_path).name)
    prefix = month.group(0) if month else r"20\d{2}-\d{2}"
    dates = re.findall(rf"^(?:#{{1,6}}|[-*])\s+({prefix}-\d{{2}})", text, flags=re.M)
    if dates:
        return max(dates)
    return f"{month.group(0)}-01" if month else ""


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
    updated_at = _narrative_date(rel_path, text)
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
        CREATE TABLE embedding_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        CREATE TABLE chunk_embeddings (
            chunk_id TEXT PRIMARY KEY,
            doc_id TEXT NOT NULL,
            scope TEXT NOT NULL,
            project TEXT NOT NULL,
            heading TEXT NOT NULL,
            chunk_sha256 TEXT NOT NULL,
            snippet TEXT NOT NULL,
            vector BLOB NOT NULL
        );
        CREATE INDEX idx_chunk_doc ON chunk_embeddings(doc_id);
        CREATE INDEX idx_chunk_scope_proj ON chunk_embeddings(scope, project);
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
    parts = r.text.split("---", 2)
    nb = normalize(parts[2] if len(parts) == 3 else r.text)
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
    conn.execute("DELETE FROM chunk_embeddings WHERE doc_id = ?", (item_id,))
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
    conn.execute("DELETE FROM chunk_embeddings WHERE doc_id = ?", (item_id,))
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


def _preserve_existing_embeddings(old_db_path, new_conn):
    """Carry over valid chunk_embeddings from previous DB during atomic rebuild."""
    if not old_db_path.is_file():
        return
    try:
        old = sqlite3.connect(str(old_db_path))
        try:
            tables = {r[0] for r in old.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
            if "embedding_meta" not in tables or "chunk_embeddings" not in tables:
                return
            meta_rows = old.execute("SELECT key, value FROM embedding_meta").fetchall()
            chunk_rows = old.execute(
                "SELECT chunk_id, doc_id, scope, project, heading, chunk_sha256, snippet, vector FROM chunk_embeddings"
            ).fetchall()
            if meta_rows:
                new_conn.executemany("INSERT OR REPLACE INTO embedding_meta VALUES (?,?)", meta_rows)
            if chunk_rows:
                valid_docs = {r[0] for r in new_conn.execute("SELECT id FROM records").fetchall()} | {
                    r[0] for r in new_conn.execute("SELECT id FROM narratives").fetchall()
                }
                kept = [row for row in chunk_rows if row[1] in valid_docs]
                new_conn.executemany(
                    "INSERT OR REPLACE INTO chunk_embeddings VALUES (?,?,?,?,?,?,?,?)",
                    kept,
                )
        finally:
            old.close()
    except sqlite3.DatabaseError:
        pass


def _replace_index(tmp_path, db_path):
    """Swap in a rebuilt index. Windows refuses while another process reads the old file, so wait for it."""
    deadline = time.monotonic() + REPLACE_TIMEOUT_SECONDS
    delay = 0.02
    while True:
        try:
            os.replace(str(tmp_path), str(db_path))
            return
        except PermissionError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(delay)
            delay = min(delay * 2, 0.25)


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
            _preserve_existing_embeddings(db_path, conn)
            info = _refresh_meta(conn)
            conn.commit()
            check = conn.execute("PRAGMA quick_check").fetchone()
            if not check or check[0] != "ok":
                raise sqlite3.DatabaseError(f"quick_check failed: {check}")
        finally:
            conn.close()
        _replace_index(tmp_path, db_path)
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
            emb_meta = dict(conn.execute("SELECT key, value FROM embedding_meta").fetchall())
            emb_chunks = conn.execute("SELECT COUNT(*) FROM chunk_embeddings").fetchone()[0]
            emb_docs = conn.execute("SELECT COUNT(DISTINCT doc_id) FROM chunk_embeddings").fetchone()[0]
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
        "embeddings": {
            "provider": emb_meta.get("provider"),
            "model_id": emb_meta.get("model_id"),
            "dimensions": int(emb_meta["dimensions"]) if "dimensions" in emb_meta else None,
            "chunk_count": emb_chunks,
            "doc_count": emb_docs,
            "scope": emb_meta.get("scope"),
            "updated_at": emb_meta.get("updated_at"),
        },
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


def _fetch_snippets(conn, table, column, match_query, doc_ids):
    """Build snippets only for the returned documents; snippet() over every match dominates latency."""
    placeholders = ",".join("?" for _ in doc_ids)
    try:
        return {
            row["id"]: row["snip"]
            for row in conn.execute(
                f"SELECT id, snippet({table}, {column}, '', '', '…', 18) AS snip "
                f"FROM {table} WHERE {table} MATCH ? AND id IN ({placeholders})",
                [match_query, *doc_ids],
            )
        }
    except sqlite3.OperationalError:
        return {}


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
    snippet_limit=None,
):
    """Rank records by keyword. limit=None returns every match; snippet_limit caps the costly snippets."""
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
    norm_fields = {row["id"]: (normalize(row["title"]), normalize(row["index_entry"])) for row in meta_rows}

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
                    for rid, (nt, ni) in norm_fields.items():
                        if _has_term(variant, nt) or _has_term(variant, ni):
                            matched_for_term.add(rid)
                            variant_hits.setdefault(rid, 0.5)

            if not matched_for_term:
                continue
            idf = 1.0 + math.log((1.0 + total_docs) / (1.0 + len(matched_for_term)))
            for rid in matched_for_term:
                nt, ni = norm_fields[rid]
                in_title = any(_has_term(v, nt) for v in variants)
                in_index = any(_has_term(v, ni) for v in variants)
                field_mult = 6.0 if in_title else (3.0 if in_index else 1.0)
                term_scores[rid] = term_scores.get(rid, 0.0) + idf * field_mult
                fts_scores[rid] = fts_scores.get(rid, 0.0) + min(variant_hits.get(rid, 0.0), 8.0) * 0.15

    scored = []
    for rid, rec in row_map.items():
        supersedes = json.loads(rec["supersedes_json"])
        score = term_scores.get(rid, 0.0) + fts_scores.get(rid, 0.0)
        if rid in ids:
            score += EXACT_ID_BOOST
        if looking_for_replacement and ids.intersection(supersedes):
            score += REPLACEMENT_BOOST
        if score > 0 or (not terms and not ids):
            scored.append((score, rid, rec, supersedes))

    scored.sort(key=lambda item: (-item[0], STATUS_RANK.get(item[2]["status"], 2), item[1]))
    top_scored = scored[:limit]
    snippets = {}
    if terms and top_scored:
        first_q = " OR ".join(f"{_fts_phrase(v)}*" for t in terms[:4] for v in _term_variants(t))
        snippets = _fetch_snippets(conn, "records_fts", 4, first_q, [rid for _, rid, _, _ in top_scored[:snippet_limit]])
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
                        "SELECT id FROM narratives_fts WHERE narratives_fts MATCH ?",
                        (q_uni,),
                    ).fetchall()
                    for hit in hits:
                        rid = hit["id"]
                        if rid in allowed:
                            matched.add(rid)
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
    if terms and ranked:
        match_query = " OR ".join(f"{_fts_phrase(v)}*" for t in terms for v in _term_variants(t))
        snippets = _fetch_snippets(conn, "narratives_fts", 3, match_query, [rid for rid, _ in ranked])
    return [
        {
            "id": rid,
            "scope": row_map[rid]["scope"],
            "type": row_map[rid]["scope"],
            "project": row_map[rid]["project"],
            "status": "published",
            "evidence_level": "unverified",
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


def _desired_chunks(root, wiki_dir, scope):
    """Chunks the embedding store should hold for the current Markdown corpus."""
    entries = load_index_entries(wiki_dir)
    desired_chunks = []
    for directory in RECORD_FOLDERS:
        folder = wiki_dir / directory
        if not folder.exists():
            continue
        for path in sorted(folder.rglob("*.md")):
            rec = _parse_record(path, root, entries)
            desired_chunks.extend(
                wiki_embed.chunk_document(
                    rec.id,
                    "records",
                    rec.fields["project"],
                    rec.fields["type"],
                    rec.fields["status"],
                    rec.title,
                    rec.text,
                )
            )
    if scope == "all":
        for directory in NARRATIVE_FOLDERS:
            folder = wiki_dir / directory
            if not folder.exists():
                continue
            for path in sorted(folder.rglob("*.md")):
                doc = _parse_narrative(path, root, directory)
                desired_chunks.extend(
                    wiki_embed.chunk_document(
                        doc.doc_id,
                        doc.scope,
                        doc.project,
                        doc.scope,
                        "published",
                        doc.title,
                        doc.text,
                    )
                )
    return desired_chunks


def embedding_coverage(db_path=DEFAULT_DB, root=ROOT, wiki_dir=WIKI):
    """Report documents whose embeddings are missing or outdated. Offline: never calls a provider."""
    db_path = Path(db_path)
    if wiki_embed is None or not db_path.is_file():
        return {"state": "NOT_BUILT"}
    conn = sqlite3.connect(str(db_path))
    try:
        meta = dict(conn.execute("SELECT key, value FROM embedding_meta").fetchall())
        stored = dict(conn.execute("SELECT chunk_id, chunk_sha256 FROM chunk_embeddings").fetchall())
    except sqlite3.DatabaseError as exc:
        return {"state": "UNKNOWN", "reason": str(exc)}
    finally:
        conn.close()
    if not stored or not meta.get("provider"):
        return {"state": "NOT_BUILT"}

    expected = {}
    for chunk in _desired_chunks(Path(root), Path(wiki_dir), meta.get("scope") or "records"):
        expected.setdefault(chunk.doc_id, []).append(chunk)
    missing, outdated = [], []
    for doc_id, chunks in sorted(expected.items()):
        if not any(c.chunk_id in stored for c in chunks):
            missing.append(doc_id)
        elif any(stored.get(c.chunk_id) != c.chunk_sha256 for c in chunks):
            outdated.append(doc_id)
    return {
        "state": "INCOMPLETE" if missing or outdated else "COMPLETE",
        "expected_docs": len(expected),
        "missing_docs": missing,
        "outdated_docs": outdated,
    }


def sync_embeddings(
    db_path=DEFAULT_DB,
    root=ROOT,
    wiki_dir=WIKI,
    provider=None,
    provider_name=None,
    model=None,
    dimensions=None,
    scope="records",
    force=False,
):
    """Incrementally embed new/changed Markdown chunks into SQLite chunk_embeddings."""
    if wiki_embed is None:
        raise RuntimeError("wiki_embed module is unavailable")
    if scope not in ("records", "all"):
        raise ValueError(f"invalid embed scope: {scope}")
    db_path = Path(db_path)
    root = Path(root)
    wiki_dir = Path(wiki_dir)
    ensure_index(db_path=db_path, root=root, wiki_dir=wiki_dir)

    emb = provider or wiki_embed.create_provider(provider_name=provider_name, model=model, dimensions=dimensions)
    if emb is None:
        return {
            "status": "skipped",
            "reason": "embedding provider disabled or unavailable",
            "db_path": str(db_path),
        }

    desired_chunks = _desired_chunks(root, wiki_dir, scope)

    conn = sqlite3.connect(str(db_path))
    try:
        meta = dict(conn.execute("SELECT key, value FROM embedding_meta").fetchall())
        space_changed = (
            meta.get("provider") != emb.provider_name
            or meta.get("model_id") != emb.model_id
            or meta.get("dimensions") != str(emb.dimensions)
        )
        reset_performed = False
        if force or space_changed:
            conn.execute("DELETE FROM chunk_embeddings")
            reset_performed = True

        existing = dict(conn.execute("SELECT chunk_id, chunk_sha256 FROM chunk_embeddings").fetchall())
        desired_map = {c.chunk_id: c for c in desired_chunks}

        stale_ids = sorted(set(existing) - set(desired_map))
        if stale_ids:
            conn.executemany("DELETE FROM chunk_embeddings WHERE chunk_id = ?", [(cid,) for cid in stale_ids])

        to_embed = [
            c for c in desired_chunks
            if existing.get(c.chunk_id) != c.chunk_sha256
        ]

        updated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        meta_rows = [
            ("provider", emb.provider_name),
            ("model_id", emb.model_id),
            ("dimensions", str(emb.dimensions)),
            ("normalized", "1"),
            ("scope", scope),
            ("updated_at", updated_at),
        ]
        conn.executemany("INSERT OR REPLACE INTO embedding_meta VALUES (?,?)", meta_rows)
        conn.commit()

        checkpoint_items = max(1, int(getattr(emb, "batch_size", 20)))
        checkpoint_chars = max(2000, int(getattr(emb, "max_batch_chars", 10000)))
        embedded_done = 0
        idx = 0
        while idx < len(to_embed):
            batch = []
            batch_chars = 0
            while idx < len(to_embed) and len(batch) < checkpoint_items:
                item = to_embed[idx]
                if batch and batch_chars + len(item.text) > checkpoint_chars:
                    break
                batch.append(item)
                batch_chars += len(item.text)
                idx += 1
            vectors = emb.embed_documents([c.text for c in batch], titles=[c.heading for c in batch])
            if len(vectors) != len(batch):
                raise RuntimeError(f"embedding count mismatch: expected {len(batch)}, got {len(vectors)}")
            rows = [
                (
                    c.chunk_id,
                    c.doc_id,
                    c.scope,
                    c.project,
                    c.heading,
                    c.chunk_sha256,
                    c.snippet,
                    wiki_embed.pack_vector(vec),
                )
                for c, vec in zip(batch, vectors)
            ]
            conn.executemany(
                "INSERT OR REPLACE INTO chunk_embeddings VALUES (?,?,?,?,?,?,?,?)",
                rows,
            )
            conn.commit()
            embedded_done += len(batch)
            if len(to_embed) > checkpoint_items:
                print(f"[wiki_index] embedded {embedded_done}/{len(to_embed)} chunks...", file=sys.stderr, flush=True)

        updated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        conn.execute("INSERT OR REPLACE INTO embedding_meta VALUES (?,?)", ("updated_at", updated_at))
        conn.commit()
        total_chunks = conn.execute("SELECT COUNT(*) FROM chunk_embeddings").fetchone()[0]
        total_docs = conn.execute("SELECT COUNT(DISTINCT doc_id) FROM chunk_embeddings").fetchone()[0]
    finally:
        conn.close()

    return {
        "status": "ok",
        "db_path": str(db_path),
        "provider": emb.provider_name,
        "model_id": emb.model_id,
        "dimensions": emb.dimensions,
        "scope": scope,
        "reset_performed": reset_performed,
        "embedded_chunks": len(to_embed),
        "reused_chunks": len(desired_chunks) - len(to_embed),
        "removed_chunks": len(stale_ids),
        "total_chunks": total_chunks,
        "total_docs": total_docs,
        "updated_at": updated_at,
    }


def _vector_search_docs(conn, query_vec, allowed_doc_ids, scope="records"):
    """Exact cosine similarity over L2-normalized float32 BLOBs for allowed docs."""
    if not allowed_doc_ids or wiki_embed is None:
        return {}
    id_list = sorted(allowed_doc_ids)
    best = {}  # doc_id -> (sim, snippet)
    batch_size = 400
    for start in range(0, len(id_list), batch_size):
        chunk_ids = id_list[start : start + batch_size]
        ph = ",".join("?" for _ in chunk_ids)
        params = list(chunk_ids)
        scope_sql = ""
        if scope in ("records", "journal", "history"):
            scope_sql = " AND scope = ?"
            params.append(scope)
        rows = conn.execute(
            f"SELECT doc_id, snippet, vector FROM chunk_embeddings WHERE doc_id IN ({ph}){scope_sql}",
            params,
        ).fetchall()
        for row in rows:
            vec = wiki_embed.unpack_vector(row["vector"])
            if len(vec) != len(query_vec):
                continue
            sim = wiki_embed.dot_product(query_vec, vec)
            doc_id = row["doc_id"]
            prev = best.get(doc_id)
            if prev is None or sim > prev[0]:
                best[doc_id] = (sim, row["snippet"])
    return best


def _load_record_rows(conn, project=None, record_type=None, status=None, evidence_level=None, since=None, exclude_superseded=False):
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
    rows = conn.execute(
        f"SELECT id, type, project, status, evidence_level, created_at, updated_at, "
        f"path, title, index_entry, sources_json, depends_on_json, supersedes_json, related_to_json "
        f"FROM records r{where_sql}",
        params,
    ).fetchall()
    return {row["id"]: row for row in rows}


def _fuse_hybrid_records(
    conn,
    fts_rows,
    query_vec,
    ids,
    looking_for_replacement,
    project=None,
    record_type=None,
    status=None,
    evidence_level=None,
    since=None,
    exclude_superseded=False,
    limit=5,
    fts_weight=0.50,
    vec_weight=0.50,
):
    """Blend keyword and vector scores, each scaled to 0..1 within this query.

    Rank-only fusion (RRF) buried records that only one side found: a mediocre hit on both sides beat
    the best vector match with no shared keyword. Scaled scores keep how strong each match is.
    """
    row_map = _load_record_rows(
        conn,
        project=project,
        record_type=record_type,
        status=status,
        evidence_level=evidence_level,
        since=since,
        exclude_superseded=exclude_superseded,
    )
    if not row_map:
        return []
    vec_scores = _vector_search_docs(conn, query_vec, set(row_map), scope="records")
    if not vec_scores:
        return None  # No vectors available for this filter -> let caller fall back to fts5

    superseded_by_map = {}
    for src, tgt in conn.execute("SELECT source, target FROM edges WHERE relation = 'supersedes'"):
        superseded_by_map.setdefault(tgt, []).append(src)

    fts_rank_map = {row["id"]: idx + 1 for idx, row in enumerate(fts_rows)}
    fts_by_id = {row["id"]: row for row in fts_rows}

    vec_ranked = sorted(
        vec_scores.items(),
        key=lambda kv: (-kv[1][0], STATUS_RANK.get(row_map[kv[0]]["status"], 2), kv[0]),
    )[: max(limit * 6, HYBRID_POOL)]
    vec_rank_map = {doc_id: idx + 1 for idx, (doc_id, _) in enumerate(vec_ranked)}

    # Keyword scores carry large boosts for cited IDs and their replacements; those are added back below.
    plain = {}
    for row in fts_rows:
        boost = EXACT_ID_BOOST if row["id"] in ids else 0.0
        if looking_for_replacement and ids.intersection(row["supersedes"]):
            boost += REPLACEMENT_BOOST
        plain[row["id"]] = max(0.0, row["score"] - boost)
    top_keyword = max(plain.values(), default=0.0)
    keyword_part = {rid: value / top_keyword for rid, value in plain.items()} if top_keyword > 0 else {}

    # The floor is fixed by HYBRID_POOL, not by limit, so asking for more results never reorders the first ones.
    best_sim, floor_sim = vec_ranked[0][1][0], vec_ranked[: HYBRID_POOL][-1][1][0]

    def scaled_sim(sim):
        if best_sim == floor_sim:
            return 1.0 if sim >= best_sim else 0.0
        return max(0.0, (sim - floor_sim) / (best_sim - floor_sim))

    candidate_ids = set(fts_rank_map) | set(vec_rank_map)
    fused = []
    for rid in candidate_ids:
        rec = row_map.get(rid)
        if rec is None:
            continue
        supersedes = json.loads(rec["supersedes_json"])
        score = 0.0
        score += fts_weight * keyword_part.get(rid, 0.0)
        if rid in vec_scores:
            vec_part = scaled_sim(vec_scores[rid][0])
        else:
            # Not embedded yet, so its similarity is unknown rather than zero: judge it by keywords alone.
            vec_part = keyword_part.get(rid, 0.0)
        score += vec_weight * vec_part
        if rid in ids:
            score += 10.0
        if looking_for_replacement and ids.intersection(supersedes):
            score += 15.0
        fused.append((score, rid, rec, supersedes))

    fused.sort(key=lambda item: (-item[0], STATUS_RANK.get(item[2]["status"], 2), item[1]))
    results = []
    for score, rid, rec, supersedes in fused[:limit]:
        fts_hit = fts_by_id.get(rid)
        vec_hit = vec_scores.get(rid)
        if vec_hit and fts_rank_map.get(rid, math.inf) > max(limit * 6, HYBRID_POOL):
            snippet = vec_hit[1]  # No keyword snippet was built this far down.
        else:
            snippet = fts_hit["snippet"] if fts_hit else rec["title"]
        snippet = snippet[:180]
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
                "score": round(score, 6),
                "fts_rank": fts_rank_map.get(rid),
                "vec_rank": vec_rank_map.get(rid),
                "vec_sim": round(vec_hit[0], 4) if vec_hit else None,
                "sources": json.loads(rec["sources_json"]),
                "depends_on": json.loads(rec["depends_on_json"]),
                "supersedes": supersedes,
                "superseded_by": sorted(superseded_by_map.get(rid, [])),
                "related_to": json.loads(rec["related_to_json"]),
                "snippet": snippet,
                "engine": "hybrid",
            }
        )
    return results


SECRET_RE = re.compile(r"AIza[\w-]{10,}|(?i:(?:api[_-]?key|token)[=:]\s*)[^\s&'\"]+")


def _short_error(exc, limit=160):
    """One-line, key-free error text: fallback reasons reach agents and logs by default."""
    text = " ".join(f"{type(exc).__name__}: {exc}".split())
    text = SECRET_RE.sub("[redacted]", text)
    return text if len(text) <= limit else text[: limit - 3] + "..."


def saved_query_provider(db_path=DEFAULT_DB):
    """Query provider matching the stored embeddings that keeps its vectors beside the index, or None."""
    db_path = Path(db_path)
    if wiki_embed is None or not db_path.exists():
        return None
    conn = sqlite3.connect(str(db_path))
    try:
        meta = dict(conn.execute("SELECT key, value FROM embedding_meta").fetchall())
    except sqlite3.Error:
        return None
    finally:
        conn.close()
    if not meta.get("provider"):
        return None
    name, model = meta["provider"], meta.get("model_id")
    dimensions = int(meta.get("dimensions", wiki_embed.DEFAULT_DIMENSIONS))
    return wiki_embed.SavedQueryProvider(
        db_path.with_name("eval-query-vectors.json"), name, model, dimensions,
        lambda: wiki_embed.create_provider(provider_name=name, model=model, dimensions=dimensions),
    )


def _merge_scopes(records, narratives, ids, looking_for_replacement):
    """Order records and journal/history hits together by how close each is to the best of its own kind.

    Raw scores are on different scales, so sorting by them let one kind push out the other.
    Records win ties, and records the question cites (or asks to replace) always stay on top.
    """

    def cited(row):
        return row["id"] in ids or (looking_for_replacement and bool(ids.intersection(row["supersedes"])))

    def scaled(rows):
        best = max((row["score"] for row in rows if not cited(row)), default=0.0)
        return [(1.0 if cited(row) else row["score"] / best if best > 0 else 0.0, row) for row in rows]

    ranked = scaled(records) + scaled(narratives)
    # The sort is stable, so equal scores keep the order each search returned.
    ranked.sort(key=lambda item: (-item[0], 0 if item[1]["scope"] == "records" else 1))
    return [row for _, row in ranked]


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
    hybrid=False,
    provider=None,
    provider_name=None,
    diagnostics=None,
):
    """Search the index. Pass a dict as diagnostics to learn why hybrid fell back, even with zero hits."""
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
        want_hybrid = hybrid in (True, "auto", "hybrid") and scope in ("records", "all") and bool(question.strip())

        rec_results = []
        fallback_reason = None
        if scope in ("records", "all"):
            fts_rows = _search_records_sql(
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
                # Blending needs every keyword score: a record cut off here would count as "no match".
                limit=None if want_hybrid else limit,
                snippet_limit=max(limit * 6, HYBRID_POOL),
            )
            used_hybrid = False
            if want_hybrid and wiki_embed is not None:
                emb_meta = dict(conn.execute("SELECT key, value FROM embedding_meta").fetchall())
                emb_count = conn.execute("SELECT COUNT(*) FROM chunk_embeddings WHERE scope = 'records'").fetchone()[0]
                if emb_count > 0 and emb_meta.get("provider"):
                    try:
                        emb = provider or wiki_embed.create_provider(
                            provider_name=provider_name or emb_meta.get("provider"),
                            model=emb_meta.get("model_id"),
                            dimensions=int(emb_meta.get("dimensions", wiki_embed.DEFAULT_DIMENSIONS)),
                        )
                        if emb is None:
                            fallback_reason = "embedding provider disabled or unavailable"
                        else:
                            q_vec = emb.embed_query(question)
                            fused = _fuse_hybrid_records(
                                conn,
                                fts_rows,
                                q_vec,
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
                            if fused is not None:
                                rec_results = fused
                                used_hybrid = True
                            else:
                                fallback_reason = "no embeddings for the records matching these filters"
                    except Exception as exc:
                        fallback_reason = _short_error(exc)
                else:
                    fallback_reason = "no embeddings built yet"
            if not used_hybrid:
                rec_results = fts_rows[:limit]
                if fallback_reason:
                    for row in rec_results:
                        row["fallback_reason"] = fallback_reason
                    if diagnostics is not None:
                        diagnostics["fallback_reason"] = fallback_reason

        results = list(rec_results)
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
            results = _merge_scopes(rec_results, results[len(rec_results):], ids, looking_for_replacement)[:limit]
        if expand_graph:
            _attach_graph_context(conn, results)
    finally:
        conn.close()
    return results


def _attach_coverage(info, db_path):
    """Add embedding gaps to a status report. Embeddings are optional, so gaps warn but never fail check."""
    if "embeddings" not in info:
        return
    coverage = embedding_coverage(db_path=db_path)
    info["embeddings"]["coverage"] = coverage
    if coverage["state"] == "INCOMPLETE":
        print(
            f"[wiki_index] WARNING: embeddings missing for {len(coverage['missing_docs'])} and outdated for "
            f"{len(coverage['outdated_docs'])} of {coverage['expected_docs']} documents; "
            f"run: python scripts/wiki_index.py embed --provider {info['embeddings']['provider']} "
            f"--scope {info['embeddings']['scope']}",
            file=sys.stderr,
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    b = sub.add_parser("build", help="Build or incrementally update the derived SQLite FTS5 index")
    b.add_argument("--db", type=Path, default=DEFAULT_DB)
    b.add_argument("--force", action="store_true")
    b.add_argument("--embed", action="store_true", help="Also sync vector embeddings after FTS5 build")
    b.add_argument("--provider", choices=("auto", "gemini", "local", "off"), default=None)
    b.add_argument("--model", default=None)
    b.add_argument("--dimensions", type=int, default=None)
    b.add_argument("--embed-scope", choices=("records", "all"), default="records")

    em = sub.add_parser("embed", help="Incrementally build/sync vector embeddings in SQLite")
    em.add_argument("--db", type=Path, default=DEFAULT_DB)
    em.add_argument("--provider", choices=("auto", "gemini", "local", "off"), default=None)
    em.add_argument("--model", default=None)
    em.add_argument("--dimensions", type=int, default=None)
    em.add_argument("--scope", choices=("records", "all"), default="records")
    em.add_argument("--force", action="store_true")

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
    sr.add_argument("--hybrid", action="store_true", help="Blend FTS5 and vector scores when embeddings exist")
    sr.add_argument("--limit", type=int, default=5)
    sr.add_argument("--json", action="store_true")

    args = parser.parse_args()
    if args.command == "build":
        info = ensure_index(db_path=args.db, force=args.force)
        if args.embed:
            info["embeddings"] = sync_embeddings(
                db_path=args.db,
                provider_name=args.provider,
                model=args.model,
                dimensions=args.dimensions,
                scope=args.embed_scope,
                force=args.force,
            )
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0
    if args.command == "embed":
        info = sync_embeddings(
            db_path=args.db,
            provider_name=args.provider,
            model=args.model,
            dimensions=args.dimensions,
            scope=args.scope,
            force=args.force,
        )
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0 if info.get("status") == "ok" else 1
    if args.command == "status":
        info = index_status(db_path=args.db, verify_hashes=args.verify_hashes)
        _attach_coverage(info, args.db)
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0
    if args.command == "check":
        info = index_status(db_path=args.db)
        _attach_coverage(info, args.db)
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
        hybrid=args.hybrid,
    )
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for row in results:
            print(f"{row['id']}\t{row['status']}\t{row['evidence_level']}\t{row['path']}\t{row['title']}")
    return 0


if __name__ == "__main__":
    configure_utf8_output()
    raise SystemExit(main())
