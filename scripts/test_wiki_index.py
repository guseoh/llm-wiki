#!/usr/bin/env python3
"""Offline tests for derived SQLite FTS5 indexing, staleness, corruption recovery, and retrieval."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wiki_index


def write_record(wiki_dir: Path, folder: str, filename: str, frontmatter_dict: dict, title: str, body: str):
    path = wiki_dir / folder / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["---"]
    for k, v in frontmatter_dict.items():
        if k == "sources":
            lines.append("sources:")
            for url in v:
                lines.append(f"  - {url}")
        else:
            lines.append(f"{k}: {v}")
    lines += ["---", "", f"# {title}", "", body, ""]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


class WikiIndexTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.wiki = self.root / "Wiki"
        self.db = self.root / ".wiki-index" / "wiki.sqlite"
        (self.wiki / "index.md").parent.mkdir(parents=True, exist_ok=True)
        (self.wiki / "index.md").write_text(
            "| [WIKI-0001](decisions/WIKI-0001.md) | 옛 저장소 전략 |\n"
            "| [WIKI-0008](decisions/WIKI-0008.md) | 저장소 분리 결정 |\n",
            encoding="utf-8",
        )
        write_record(
            self.wiki,
            "decisions",
            "WIKI-0001.md",
            {
                "id": "WIKI-0001",
                "type": "decision",
                "project": "llm-wiki",
                "status": "superseded",
                "created_at": "2026-11-01",
                "updated_at": "2026-12-24",
                "evidence_level": "user-confirmed",
                "sources": ["https://github.com/guseoh/cs"],
                "depends_on": "[]",
                "supersedes": "[]",
                "related_to": "[]",
            },
            "단일 저장소 유지",
            "초기에는 단일 저장소를 유지하기로 했다.",
        )
        write_record(
            self.wiki,
            "decisions",
            "WIKI-0008.md",
            {
                "id": "WIKI-0008",
                "type": "decision",
                "project": "llm-wiki",
                "status": "accepted",
                "created_at": "2026-12-24",
                "updated_at": "2026-12-24",
                "evidence_level": "user-confirmed",
                "sources": ["https://github.com/guseoh/llm-wiki"],
                "depends_on": "[]",
                "supersedes": "[WIKI-0001]",
                "related_to": "[]",
            },
            "학습 저장소 분리 및 LLM Wiki V3",
            "기존 저장소를 guseoh/notes로 분리하고 SQLite 검색 색인을 도입한다.",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_build_status_and_stale_rebuild(self):
        self.assertEqual(wiki_index.index_status(self.db, self.root, self.wiki)["state"], "MISSING")
        info = wiki_index.build_index(self.db, self.root, self.wiki)
        self.assertEqual(info["record_count"], 2)
        self.assertEqual(info["edge_count"], 1)
        self.assertEqual(wiki_index.index_status(self.db, self.root, self.wiki)["state"], "FRESH")

        target = self.wiki / "decisions" / "WIKI-0008.md"
        target.write_text(target.read_text(encoding="utf-8") + "\n복구 테스트 문구 추가.\n", encoding="utf-8")
        st = wiki_index.index_status(self.db, self.root, self.wiki)
        self.assertEqual(st["state"], "STALE")
        self.assertTrue(any("modified files" in r for r in st["reasons"]))

        hits = wiki_index.search_index("복구", self.db, self.root, self.wiki)
        self.assertEqual([h["id"] for h in hits], ["WIKI-0008"])
        self.assertEqual(wiki_index.index_status(self.db, self.root, self.wiki)["state"], "FRESH")

    def test_corrupt_db_detected_and_rebuilt(self):
        self.db.parent.mkdir(parents=True, exist_ok=True)
        self.db.write_bytes(b"not a valid sqlite database")
        self.assertEqual(wiki_index.index_status(self.db, self.root, self.wiki)["state"], "CORRUPT")
        hits = wiki_index.search_index("WIKI-0008", self.db, self.root, self.wiki)
        self.assertEqual(hits[0]["id"], "WIKI-0008")
        self.assertEqual(wiki_index.index_status(self.db, self.root, self.wiki)["state"], "FRESH")

    def test_korean_particle_trigram_and_two_char_terms(self):
        hits_particle = wiki_index.search_index("저장소는 어디로", self.db, self.root, self.wiki)
        self.assertEqual(hits_particle[0]["id"], "WIKI-0008")
        hits_two = wiki_index.search_index("검색", self.db, self.root, self.wiki)
        self.assertEqual([h["id"] for h in hits_two], ["WIKI-0008"])

    def test_filters_and_supersession_chain(self):
        all_hits = wiki_index.search_index("저장소", self.db, self.root, self.wiki, exclude_superseded=True)
        self.assertEqual([h["id"] for h in all_hits], ["WIKI-0008"])
        old_hits = wiki_index.search_index("WIKI-0001", self.db, self.root, self.wiki)
        self.assertEqual(old_hits[0]["superseded_by"], ["WIKI-0008"])
        rep_hits = wiki_index.search_index("WIKI-0001 대체 결정", self.db, self.root, self.wiki)
        self.assertEqual(rep_hits[0]["id"], "WIKI-0008")
        since_hits = wiki_index.search_index("저장소", self.db, self.root, self.wiki, since="2026-12-25")
        self.assertEqual(since_hits, [])

    def test_fts_special_characters_do_not_crash(self):
        for q in ['WIKI-0008', '"broken(quote*:', 'OR NOT AND', 'a:b^c~d']:
            hits = wiki_index.search_index(q, self.db, self.root, self.wiki)
            self.assertIsInstance(hits, list)

    def test_deleted_record_triggers_stale_and_removal(self):
        wiki_index.build_index(self.db, self.root, self.wiki)
        (self.wiki / "decisions" / "WIKI-0001.md").unlink()
        st = wiki_index.index_status(self.db, self.root, self.wiki)
        self.assertEqual(st["state"], "STALE")
        hits = wiki_index.search_index("WIKI-0001", self.db, self.root, self.wiki)
        self.assertEqual([h["id"] for h in hits], ["WIKI-0008"])


if __name__ == "__main__":
    unittest.main()
