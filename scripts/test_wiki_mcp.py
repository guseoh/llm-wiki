#!/usr/bin/env python3
"""Offline tests for the zero-dependency local MCP stdio server (scripts/wiki_mcp.py)."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wiki_mcp


class WikiMcpTests(unittest.TestCase):
    def test_initialize_list_and_call_in_process(self):
        init = wiki_mcp.handle_message({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init["result"]["serverInfo"]["name"], "llm-wiki")

        listed = wiki_mcp.handle_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = {t["name"] for t in listed["result"]["tools"]}
        self.assertTrue({"wiki_search", "wiki_get", "wiki_relations", "wiki_context", "wiki_next_id", "wiki_similar"} <= names)

        got = wiki_mcp.handle_message(
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "wiki_get", "arguments": {"record_id": "WIKI-0008"}}}
        )
        self.assertFalse(got["result"]["isError"])
        data = json.loads(got["result"]["content"][0]["text"])
        self.assertEqual(data["id"], "WIKI-0008")
        self.assertIn("WIKI-0002", data["supersedes"])

        missing = wiki_mcp.handle_message(
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "wiki_get", "arguments": {"record_id": "NOPE-9999"}}}
        )
        self.assertTrue(missing["result"]["isError"])

    def test_stdio_newline_jsonrpc_roundtrip(self):
        script = str(Path(__file__).resolve().with_name("wiki_mcp.py"))
        reqs = "\n".join([
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "wiki_next_id", "arguments": {"prefix": "WIKI"}}}),
            json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "wiki_context", "arguments": {"project": "llm-wiki", "budget": 1500}}}),
        ]) + "\n"
        proc = subprocess.run([sys.executable, script], input=reqs, capture_output=True, text=True, encoding="utf-8", check=True)
        replies = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
        self.assertEqual(len(replies), 3)
        self.assertEqual(replies[0]["id"], 1)
        next_payload = json.loads(replies[1]["result"]["content"][0]["text"])
        self.assertRegex(next_payload["next_id"], r"^WIKI-\d{4}$")
        ctx_payload = json.loads(replies[2]["result"]["content"][0]["text"])
        self.assertEqual(ctx_payload["project"], "llm-wiki")
        self.assertIn("WIKI-0008", ctx_payload["markdown"])


if __name__ == "__main__":
    unittest.main()
