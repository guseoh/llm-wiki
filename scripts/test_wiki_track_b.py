#!/usr/bin/env python3
"""Offline tests for Track B: generated routing indexes, context briefing, and capture CLI."""
from datetime import date
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wiki_build_index
import wiki_capture
import wiki_query
from test_wiki_index import write_record


class TrackBTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.wiki = self.root / "Wiki"
        self.db = self.root / ".wiki-index" / "wiki.sqlite"
        (self.wiki / "index.md").parent.mkdir(parents=True, exist_ok=True)
        (self.wiki / "index.md").write_text("| [SHD-0001](decisions/SHD-0001.md) | 첫 결정 |\n", encoding="utf-8")
        write_record(
            self.wiki, "projects", "shared.md",
            {
                "id": "PRJ-SHARED", "type": "project", "project": "shared", "status": "active",
                "created_at": "2026-10-01", "updated_at": "2026-10-01", "evidence_level": "user-confirmed",
                "sources": ["https://github.com/guseoh/llm-wiki"],
                "depends_on": "[]", "supersedes": "[]", "related_to": "[SHD-0001]",
            },
            "Shared Snapshot", "공통 프로젝트 스냅샷 본문.",
        )
        write_record(
            self.wiki, "decisions", "SHD-0001.md",
            {
                "id": "SHD-0001", "type": "decision", "project": "shared", "status": "accepted",
                "created_at": "2026-11-01", "updated_at": "2026-12-01", "evidence_level": "user-confirmed",
                "sources": ["https://github.com/guseoh/llm-wiki"],
                "depends_on": "[]", "supersedes": "[]", "related_to": "[]",
            },
            "개발 도구 통일", "개발 작업 도구를 Orca로 통일한다.",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_build_indexes_and_check_drift(self):
        ok, drifts = wiki_build_index.sync_indexes(root=self.root, wiki_dir=self.wiki, check=True)
        self.assertFalse(ok)
        ok, written = wiki_build_index.sync_indexes(root=self.root, wiki_dir=self.wiki, check=False)
        self.assertTrue(ok)
        self.assertIn("README.md", written)
        self.assertIn("shared.md", written)
        self.assertIn("catalog.json", written)
        ok, drifts = wiki_build_index.sync_indexes(root=self.root, wiki_dir=self.wiki, check=True)
        self.assertTrue(ok, drifts)

    def test_capture_next_id_and_scaffold(self):
        self.assertEqual(wiki_capture.next_id("SHD", wiki_dir=self.wiki), "SHD-0002")
        preview = wiki_capture.scaffold_record(
            record_type="decision", project="shared", prefix="SHD",
            title="개발 도구 확장", dry_run=True,
            root=self.root, wiki_dir=self.wiki, db_path=self.db,
        )
        self.assertEqual(preview["id"], "SHD-0002")
        self.assertTrue(preview["dry_run"])
        self.assertTrue(any(s["id"] == "SHD-0001" for s in preview["similar_existing"]))
        self.assertFalse((self.wiki / "decisions" / "SHD-0002.md").exists())

        created = wiki_capture.scaffold_record(
            record_type="decision", project="shared", prefix="SHD",
            title="개발 도구 확장", dry_run=False,
            root=self.root, wiki_dir=self.wiki, db_path=self.db,
        )
        self.assertEqual(created["id"], "SHD-0002")
        self.assertTrue((self.wiki / "decisions" / "SHD-0002.md").is_file())
        self.assertEqual(wiki_capture.next_id("SHD", wiki_dir=self.wiki), "SHD-0003")

    def test_context_briefing_budget_and_staleness(self):
        records = {}
        for folder in ("projects", "decisions"):
            for p in (self.wiki / folder).glob("*.md"):
                fields, text = wiki_query.frontmatter(p)
                records[fields["id"]] = wiki_query.Record(fields, p.relative_to(self.root).as_posix(), fields["id"], text)
        pack = wiki_query.build_context(records, "shared", budget=400, max_age=14, as_of=date(2026, 12, 24))
        self.assertLessEqual(pack["chars"], 460)
        self.assertTrue(any("PRJ-SHARED" in w for w in pack["warnings"]))
        self.assertIn("SHD-0001", pack["markdown"])


if __name__ == "__main__":
    unittest.main()
