#!/usr/bin/env python3
"""Zero-dependency local MCP (Model Context Protocol) stdio server for guseoh/llm-wiki.

Read-only / advisory tools backed by the derived SQLite FTS5 index:
  - wiki_search     : full-text & Korean-stemmed search across records/journal/history
  - wiki_get        : fetch canonical record Markdown, metadata, sources, and superseded_by chain
  - wiki_relations  : traverse depends_on / supersedes / related_to graph
  - wiki_context    : token-budgeted project briefing with staleness warnings
  - wiki_next_id    : compute next unused sequential ID for a prefix
  - wiki_similar    : pre-write duplicate / supersession candidate lookup

Speaks JSON-RPC 2.0 over stdio (supports newline-delimited JSON and Content-Length framing).
"""
from datetime import date
import json
from pathlib import Path
import re
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import wiki_capture
import wiki_index
import wiki_lint
import wiki_query
from wiki_validate import list_ids

SERVER_NAME = "llm-wiki"
SERVER_VERSION = "3.0.0"
PROTOCOL_VERSION = "2024-11-05"
DEFAULT_GET_CHARS = 20000
COMPACT_HIT_FIELDS = (
    "id", "project", "status", "evidence_level", "updated_at", "title",
    "supersedes", "superseded_by", "snippet", "linked_context", "engine",
)

TOOLS = [
    {
        "name": "wiki_search",
        "description": "Search guseoh/llm-wiki using the incremental SQLite FTS5 + Korean-stemmed index. "
                       "If no hit answers the question, search once more with synonyms or the other language "
                       "(Korean/English) and without the project filter; if that also fails, say no record was found.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query (Korean/English, IDs allowed)"},
                "project": {"type": "string", "description": "Optional project slug filter"},
                "type": {"type": "string", "enum": ["project", "decision", "knowledge", "lesson"]},
                "status": {"type": "string"},
                "evidence_level": {"type": "string", "enum": ["source-verified", "user-confirmed", "unverified"]},
                "since": {"type": "string", "description": "YYYY-MM-DD minimum updated_at"},
                "scope": {"type": "string", "enum": ["records", "journal", "history", "all"], "default": "records"},
                "exclude_superseded": {"type": "boolean", "default": False},
                "expand_graph": {"type": "boolean", "default": False, "description": "Attach 1-hop supersedes/depends_on neighbors to top 3 hits"},
                "engine": {"type": "string", "enum": ["auto", "fts5", "hybrid"], "default": "auto", "description": "auto blends FTS5 and vector scores when embeddings exist and falls back to FTS5"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 25, "default": 5},
                "verbose": {"type": "boolean", "default": False, "description": "Return every field (sources, scores, all relations)"},
            },
            "required": ["query"],
        },
    },
    {
        "name": "wiki_get",
        "description": "Retrieve a canonical Wiki record by ID: metadata, sources, superseded_by, and Markdown body. Long bodies are paged; the outline lists headings to pass as section.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "record_id": {"type": "string", "description": "Exact record ID, e.g. WIKI-0008 or PWC-0013"},
                "section": {"type": "string", "description": "Return only the section whose heading contains this text"},
                "max_chars": {"type": "integer", "minimum": 500, "default": DEFAULT_GET_CHARS},
                "offset": {"type": "integer", "minimum": 0, "default": 0, "description": "Continue from next_offset of a truncated result"},
            },
            "required": ["record_id"],
        },
    },
    {
        "name": "wiki_relations",
        "description": "Inspect depends_on, supersedes, and related_to graph around a record ID.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "record_id": {"type": "string"},
                "relation": {"type": "string", "enum": ["depends_on", "supersedes", "related_to"]},
                "depth": {"type": "integer", "minimum": 1, "maximum": 5, "default": 1},
            },
        },
    },
    {
        "name": "wiki_context",
        "description": "Generate a compact, char-budgeted project briefing (snapshot, active decisions, lessons, staleness warnings).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project": {"type": "string", "description": "Project slug, e.g. pawcycle, csforge, llm-wiki, shared"},
                "question": {"type": "string", "description": "Optional question to prioritize relevant records"},
                "budget": {"type": "integer", "minimum": 500, "maximum": 20000, "default": 6000},
            },
            "required": ["project"],
        },
    },
    {
        "name": "wiki_next_id",
        "description": "Return the next unused sequential ID for a Wiki prefix (e.g. SHD, SHK, WIKI, PWC).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prefix": {"type": "string", "description": "Uppercase prefix, e.g. SHD"},
            },
            "required": ["prefix"],
        },
    },
    {
        "name": "wiki_similar",
        "description": "Find similar existing records before authoring a new record to avoid duplicates or missed supersedes links.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "project": {"type": "string"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 15, "default": 5},
            },
            "required": ["query"],
        },
    },
    {
        "name": "wiki_lint",
        "description": "Run Wiki health check (orphan records, snapshot drift, stale inbox/proposals, potential contradiction pairs, embedding gaps).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project": {"type": "string", "description": "Optional project slug filter"},
                "stale_days": {"type": "integer", "minimum": 1, "default": 30},
                "inbox_stale_days": {"type": "integer", "minimum": 1, "default": 14},
                "semantic": {"type": "boolean", "default": False, "description": "Also flag high-cosine unlinked accepted decision pairs using stored embeddings"},
            },
        },
    },
]


def _compact_hit(hit, extra=()):
    """Keep what is needed to pick a record; wiki_get returns the rest."""
    out = {k: hit[k] for k in (*COMPACT_HIT_FIELDS, *extra) if hit.get(k) not in (None, "", [])}
    if hit.get("scope", "records") != "records":  # narratives have no wiki_get ID, so the path is required
        out["scope"] = hit["scope"]
        out["path"] = hit["path"]
    return out


def _headings(body):
    """Return (offset, level, title) for Markdown headings outside fenced code blocks."""
    found = []
    fence = None
    pos = 0
    for line in body.splitlines(keepends=True):
        mark = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if mark:
            token = mark.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
        elif fence is None:
            m = re.match(r"(#{1,6})\s+(.+)", line)
            if m:
                found.append((pos, len(m.group(1)), m.group(2).strip()))
        pos += len(line)
    return found


def _page_body(body, section=None, max_chars=DEFAULT_GET_CHARS, offset=0):
    if max_chars < 1 or offset < 0:
        raise ValueError("max_chars must be positive and offset cannot be negative")
    headings = _headings(body)
    outline = [f"{'#' * level} {title}" for _, level, title in headings]
    if section:
        wanted = section.lstrip("# ").casefold()
        matches = [i for i, h in enumerate(headings) if h[2].casefold() == wanted] or [
            i for i, h in enumerate(headings) if wanted in h[2].casefold()
        ]
        if not matches:
            raise ValueError(f"section not found: {section}; available: {' | '.join(outline)}")
        start, level, _ = headings[matches[0]]
        end = next((p for p, lv, _ in headings[matches[0] + 1:] if lv <= level), len(body))
        body = body[start:end].rstrip()
    out = {"markdown": body[offset:offset + max_chars]}
    if offset or offset + max_chars < len(body):
        out["total_chars"] = len(body)
        out["outline"] = outline
        if offset + max_chars < len(body):
            out["next_offset"] = offset + max_chars
    return out


def call_tool(name, arguments, db_path=wiki_index.DEFAULT_DB, root=wiki_index.ROOT, wiki_dir=wiki_index.WIKI, notices=None):
    """Run a tool. Out-of-band messages for the agent are appended to notices when a list is given."""
    args = arguments or {}
    if name == "wiki_search":
        eng = args.get("engine", "auto")
        hybrid_mode = "hybrid" if eng == "hybrid" else ("auto" if eng == "auto" else False)
        diagnostics = {}
        hits = wiki_index.search_index(
            args["query"],
            db_path=db_path,
            root=root,
            wiki_dir=wiki_dir,
            project=args.get("project"),
            record_type=args.get("type"),
            status=args.get("status"),
            evidence_level=args.get("evidence_level"),
            since=args.get("since"),
            exclude_superseded=bool(args.get("exclude_superseded", False)),
            scope=args.get("scope", "records"),
            limit=int(args.get("limit", 5)),
            expand_graph=bool(args.get("expand_graph", False)),
            hybrid=hybrid_mode,
            diagnostics=diagnostics,
        )
        if notices is not None and diagnostics.get("fallback_reason"):
            notices.append(f"Notice: keyword search only (FTS5); semantic search unavailable: {diagnostics['fallback_reason']}")
        return hits if args.get("verbose") else [_compact_hit(h) for h in hits]
    if name == "wiki_get":
        rid = str(args["record_id"]).strip().upper()
        records = wiki_query.load_records()
        if rid not in records:
            raise ValueError(f"unknown record ID: {rid}")
        rec = records[rid]
        superseded_by = sorted(
            r.id for r in records.values() if rid in list_ids(r.fields["supersedes"])
        )
        age_days = (date.today() - date.fromisoformat(rec.fields["updated_at"])).days
        return {
            "id": rec.id,
            "path": rec.path,
            "title": rec.title,
            "fields": {
                k: v for k, v in rec.fields.items()
                if k not in ("id", "sources", "depends_on", "supersedes", "related_to")
            },
            "sources": wiki_query.source_urls(rec),
            "depends_on": list_ids(rec.fields["depends_on"]),
            "supersedes": list_ids(rec.fields["supersedes"]),
            "superseded_by": superseded_by,
            "related_to": list_ids(rec.fields["related_to"]),
            "age_days": age_days,
            **_page_body(
                rec.text.split("---", 2)[2].strip(),
                section=args.get("section"),
                max_chars=int(args.get("max_chars", DEFAULT_GET_CHARS)),
                offset=int(args.get("offset", 0)),
            ),
        }
    if name == "wiki_relations":
        records = wiki_query.load_records()
        return wiki_query.relation_data(
            records,
            selected=args.get("record_id"),
            relation=args.get("relation"),
            depth=int(args.get("depth", 1)),
        )
    if name == "wiki_context":
        records = wiki_query.load_records()
        return wiki_query.build_context(
            records,
            args["project"],
            question=args.get("question"),
            budget=int(args.get("budget", 6000)),
        )
    if name == "wiki_next_id":
        return {"prefix": args["prefix"].upper(), "next_id": wiki_capture.next_id(args["prefix"], wiki_dir=wiki_dir)}
    if name == "wiki_similar":
        hits = wiki_capture.find_similar(
            args["query"],
            project=args.get("project"),
            limit=int(args.get("limit", 5)),
            db_path=db_path,
            root=root,
            wiki_dir=wiki_dir,
        )
        return [_compact_hit(h, extra=("score",)) for h in hits]
    if name == "wiki_lint":
        return wiki_lint.lint_wiki(
            wiki_dir=wiki_dir,
            root=root,
            project=args.get("project"),
            stale_days=int(args.get("stale_days", 30)),
            inbox_stale_days=int(args.get("inbox_stale_days", 14)),
            semantic=bool(args.get("semantic", False)),
            db_path=db_path,
        )
    raise ValueError(f"unknown tool: {name}")


def handle_message(msg, db_path=wiki_index.DEFAULT_DB, root=wiki_index.ROOT, wiki_dir=wiki_index.WIKI):
    method = msg.get("method")
    msg_id = msg.get("id")
    if method == "notifications/initialized" or msg_id is None:
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = msg.get("params") or {}
        tool_name = params.get("name", "")
        arguments = params.get("arguments") or {}
        try:
            notices = []
            payload = call_tool(tool_name, arguments, db_path=db_path, root=root, wiki_dir=wiki_dir, notices=notices)
            text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {"content": [{"type": "text", "text": t} for t in (text, *notices)], "isError": False},
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {"content": [{"type": "text", "text": f"Error: {exc}"}], "isError": True},
            }
    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def _read_message(stream):
    """Read either a Content-Length framed message or a single newline-delimited JSON line."""
    while True:
        line = stream.readline()
        if not line:
            return None, False
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.lower().startswith(b"content-length:"):
            length = int(stripped.split(b":", 1)[1].strip())
            while True:
                hdr = stream.readline()
                if not hdr or hdr.strip() == b"":
                    break
            body = stream.read(length)
            return json.loads(body.decode("utf-8")), True
        return json.loads(stripped.decode("utf-8")), False


def _write_message(stream, payload, framed):
    encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if framed:
        stream.write(f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii") + encoded)
    else:
        stream.write(encoded + b"\n")
    stream.flush()


def serve_stdio():
    stdin = sys.stdin.buffer
    stdout = sys.stdout.buffer
    while True:
        msg, framed = _read_message(stdin)
        if msg is None:
            break
        reply = handle_message(msg)
        if reply is not None:
            _write_message(stdout, reply, framed)


if __name__ == "__main__":
    serve_stdio()
