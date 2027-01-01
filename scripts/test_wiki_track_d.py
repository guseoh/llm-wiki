#!/usr/bin/env python3
"""Unit tests for Track D: wiki_lint, 1-hop graph expansion, expanded eval suite, and MCP wiki_lint."""
from datetime import date
import json
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import wiki_index
import wiki_lint
import wiki_mcp
import wiki_query


def _write_record(wiki_dir, folder, rid, rec_type, project, status, updated_at, title, body="Details.", depends_on="", supersedes="", related_to=""):
    path = wiki_dir / folder / f"{rid}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"---\n"
        f"id: {rid}\n"
        f"type: {rec_type}\n"
        f"project: {project}\n"
        f"status: {status}\n"
        f"evidence_level: user-confirmed\n"
        f"created_at: {updated_at}\n"
        f"updated_at: {updated_at}\n"
        f"sources: []\n"
        f"depends_on: [{depends_on}]\n"
        f"supersedes: [{supersedes}]\n"
        f"related_to: [{related_to}]\n"
        f"---\n"
        f"# {title}\n\n{body}\n",
        encoding="utf-8",
    )


class TrackDTests(unittest.TestCase):
    def test_wiki_lint_detects_orphans_drift_contradictions_and_stale_items(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wiki = root / "Wiki"
            (wiki / "index.md").parent.mkdir(parents=True, exist_ok=True)
            (wiki / "index.md").write_text("# Index\n", encoding="utf-8")

            # Snapshot updated 2026-11-01
            _write_record(wiki, "projects", "PRJ-DEMO", "project", "demo", "active", "2026-11-01", "Demo snapshot")
            # Newer accepted decision not referenced by snapshot -> drift + orphan
            _write_record(wiki, "decisions", "DM-0001", "decision", "demo", "accepted", "2026-12-01", "Redis 캐시 무효화 정책 도입")
            # Second accepted decision with high lexical overlap and no edge -> potential contradiction
            _write_record(wiki, "decisions", "DM-0002", "decision", "demo", "accepted", "2026-12-10", "Redis 캐시 무효화 정책 변경")
            # Stale proposal (>30d before 2026-12-24) linked to DM-0001 (so not orphan)
            _write_record(wiki, "decisions", "DM-0003", "decision", "demo", "proposed", "2026-10-01", "초기 초안 제안", related_to="DM-0001")
            # Stale inbox file
            inbox = wiki / "inbox" / "2026-11-05-pr-10.md"
            inbox.parent.mkdir(parents=True, exist_ok=True)
            inbox.write_text("# Inbox PR 10\n", encoding="utf-8")

            report = wiki_lint.lint_wiki(wiki_dir=wiki, root=root, as_of=date(2026, 12, 24))
            summary = report["summary"]
            self.assertEqual(summary["snapshot_drift"], 1)
            self.assertEqual(summary["stale_inbox"], 1)
            self.assertEqual(summary["stale_proposals"], 1)
            self.assertEqual(summary["potential_contradictions"], 1)
            orphan_ids = {o["id"] for o in report["orphan_records"]}
            self.assertIn("DM-0002", orphan_ids)
            self.assertNotIn("DM-0001", orphan_ids)  # referenced by DM-0003
            md = wiki_lint.format_markdown(report)
            self.assertIn("# Wiki Lint Report", md)
            self.assertIn("Snapshot Drift", md)

    def test_expand_graph_attaches_one_hop_neighbors(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wiki = root / "Wiki"
            db = root / ".wiki-index" / "wiki.sqlite"
            (wiki / "index.md").parent.mkdir(parents=True, exist_ok=True)
            (wiki / "index.md").write_text("# Index\n", encoding="utf-8")
            _write_record(wiki, "decisions", "DM-0001", "decision", "demo", "superseded", "2026-11-01", "구버전 결제 재시도 전략")
            _write_record(wiki, "decisions", "DM-0002", "decision", "demo", "accepted", "2026-12-01", "신버전 결제 재시도 전략", supersedes="DM-0001")
            _write_record(wiki, "decisions", "DM-0003", "decision", "demo", "accepted", "2026-12-05", "결제 멱등성 키 보관 정책", depends_on="DM-0002")

            wiki_index.ensure_index(db_path=db, root=root, wiki_dir=wiki, force=True)
            hits = wiki_index.search_index(
                "신버전 결제 재시도",
                db_path=db,
                root=root,
                wiki_dir=wiki,
                expand_graph=True,
                limit=3,
            )
            self.assertTrue(hits)
            self.assertEqual(hits[0]["id"], "DM-0002")
            linked = hits[0].get("linked_context", [])
            linked_ids = {item["id"] for item in linked}
            self.assertIn("DM-0001", linked_ids)
            self.assertIn("DM-0003", linked_ids)

    def test_mcp_exposes_wiki_lint_and_expand_graph(self):
        resp = wiki_mcp.handle_message({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        tool_names = {t["name"] for t in resp["result"]["tools"]}
        self.assertIn("wiki_lint", tool_names)

        lint_resp = wiki_mcp.handle_message(
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "wiki_lint", "arguments": {"project": "llm-wiki"}}}
        )
        self.assertFalse(lint_resp["result"]["isError"])
        payload = json.loads(lint_resp["result"]["content"][0]["text"])
        self.assertEqual(payload["project_filter"], "llm-wiki")
        self.assertIn("summary", payload)

    def test_semantic_eval_suite_loads_and_reports_metrics(self):
        records = wiki_query.load_records()
        report = wiki_query.evaluate_report(records, limit=5, engine="fts5", suite="semantic")
        self.assertEqual(report["total"], 28)
        self.assertIn("recall_at_1", report)
        self.assertIn("recall_at_k", report)
        self.assertIn("mrr", report)
        self.assertIn("cross-lingual", report["by_category"])
        self.assertIn("recent-record", report["by_category"])


if __name__ == "__main__":
    unittest.main()
