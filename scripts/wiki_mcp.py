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

TOOLS = [
    {
        "name": "wiki_search",
        "description": "Search guseoh/llm-wiki using the incremental SQLite FTS5 + Korean-stemmed index.",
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
                "engine": {"type": "string", "enum": ["auto", "fts5", "hybrid"], "default": "auto", "description": "auto uses FTS5+Vector RRF when embeddings exist and falls back to FTS5"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 25, "default": 5},
            },
            "required": ["query"],
        },
    },
    {
        "name": "wiki_get",
        "description": "Retrieve a canonical Wiki record by ID, including full Markdown, sources, and superseded_by chain.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "record_id": {"type": "string", "description": "Exact record ID, e.g. WIKI-0008 or PWC-0013"},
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
                "depth": {"type": "integer", "minimum": 1, "maximum": 5, "default": 2},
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
        "description": "Run Wiki health check (orphan records, snapshot drift, stale inbox/proposals, potential contradiction pairs).",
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


def call_tool(name, arguments, db_path=wiki_index.DEFAULT_DB, root=wiki_index.ROOT, wiki_dir=wiki_index.WIKI):
    args = arguments or {}
    if name == "wiki_search":
        eng = args.get("engine", "auto")
        hybrid_mode = "hybrid" if eng == "hybrid" else ("auto" if eng == "auto" else False)
        return wiki_index.search_index(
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
        )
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
            "fields": rec.fields,
            "sources": wiki_query.source_urls(rec),
            "depends_on": list_ids(rec.fields["depends_on"]),
            "supersedes": list_ids(rec.fields["supersedes"]),
            "superseded_by": superseded_by,
            "related_to": list_ids(rec.fields["related_to"]),
            "age_days": age_days,
            "markdown": rec.text,
        }
    if name == "wiki_relations":
        records = wiki_query.load_records()
        return wiki_query.relation_data(
            records,
            selected=args.get("record_id"),
            relation=args.get("relation"),
            depth=int(args.get("depth", 2)),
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
        return wiki_capture.find_similar(
            args["query"],
            project=args.get("project"),
            limit=int(args.get("limit", 5)),
            db_path=db_path,
            root=root,
            wiki_dir=wiki_dir,
        )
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
            payload = call_tool(tool_name, arguments, db_path=db_path, root=root, wiki_dir=wiki_dir)
            text = json.dumps(payload, ensure_ascii=False, indent=2)
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {"content": [{"type": "text", "text": text}], "isError": False},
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
