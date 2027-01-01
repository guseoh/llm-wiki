#!/usr/bin/env python3
"""Offline tests for incremental SQLite FTS5 indexing, narrative scope, corruption recovery, and secret guard."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wiki_index
import wiki_validate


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
        j = self.wiki / "journal" / "pawcycle" / "2026-12.md"
        j.parent.mkdir(parents=True, exist_ok=True)
        j.write_text("# PawCycle 2026-12 Journal\n\n결제 복구 리허설 영수증.\n", encoding="utf-8")
        h = self.wiki / "history" / "2026-12.md"
        h.parent.mkdir(parents=True, exist_ok=True)
        h.write_text("# 2026-12 History\n\n전환 이력 요약.\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_build_status_and_incremental_update(self):
        self.assertEqual(wiki_index.index_status(self.db, self.root, self.wiki)["state"], "MISSING")
        info = wiki_index.build_index(self.db, self.root, self.wiki)
        self.assertEqual(info["record_count"], 2)
        self.assertEqual(info["edge_count"], 1)
        self.assertEqual(info["narrative_count"], 2)
        self.assertEqual(wiki_index.index_status(self.db, self.root, self.wiki)["state"], "FRESH")

        target = self.wiki / "decisions" / "WIKI-0008.md"
        target.write_text(target.read_text(encoding="utf-8") + "\n복구 테스트 문구 추가.\n", encoding="utf-8")
        st = wiki_index.index_status(self.db, self.root, self.wiki)
        self.assertEqual(st["state"], "STALE")
        self.assertTrue(any("modified files" in r for r in st["reasons"]))

        upd = wiki_index.update_index(self.db, self.root, self.wiki)
        self.assertEqual(upd["mode"], "incremental")
        self.assertEqual(upd["updated_files"], 1)

        hits = wiki_index.search_index("복구", self.db, self.root, self.wiki)
        self.assertEqual([h["id"] for h in hits], ["WIKI-0008"])
        self.assertEqual(wiki_index.index_status(self.db, self.root, self.wiki)["state"], "FRESH")

    def test_narrative_scope_search(self):
        wiki_index.build_index(self.db, self.root, self.wiki)
        j_hits = wiki_index.search_index("결제 복구 리허설", self.db, self.root, self.wiki, scope="journal")
        self.assertEqual(len(j_hits), 1)
        self.assertEqual(j_hits[0]["scope"], "journal")
        self.assertEqual(j_hits[0]["project"], "pawcycle")
        h_hits = wiki_index.search_index("전환 이력", self.db, self.root, self.wiki, scope="history")
        self.assertEqual(len(h_hits), 1)
        self.assertEqual(h_hits[0]["scope"], "history")
        all_hits = wiki_index.search_index("결제 복구", self.db, self.root, self.wiki, scope="all")
        self.assertTrue(any(h["scope"] == "journal" for h in all_hits))

    def test_two_letter_terms_match_words_not_fragments(self):
        for term, text, expected in (
            ("답을", "요청과 실제 응답을 구분한다", False),
            ("답을", "정답 대신 답을 적는다", True),
            ("ci", "decisions/a.md oci spring", False),
            ("ci", "ci를 통과한 배포", True),
            ("ci", "ci/cd 구성", True),
            ("배포", "자동 배포를 켠다", True),
            ("배포", "재배포 절차", False),
            ("단계", "4단계 학습", True),
            ("재시도", "자동재시도는", True),  # three letters or more still match anywhere
        ):
            self.assertEqual(wiki_index._has_term(term, text), expected, (term, text))

    def test_scope_all_keeps_records_and_narratives_whatever_their_score_scale(self):
        def row(rid, scope, score, supersedes=()):
            return {"id": rid, "scope": scope, "score": score, "supersedes": list(supersedes)}

        def order(records, narratives, ids=(), replacement=False):
            return [r["id"] for r in wiki_index._merge_scopes(records, narratives, set(ids), replacement)]

        narratives = [row("J1", "journal", 9.9), row("H1", "history", 9.0), row("H2", "history", 2.0)]
        for scale in (1.0, 50.0):  # hybrid scores stay below 1, keyword scores run far above it
            records = [row("A-0001", "records", 0.9 * scale), row("A-0002", "records", 0.45 * scale)]
            self.assertEqual(order(records, narratives), ["A-0001", "J1", "H1", "A-0002", "H2"])

        # A cited ID and the record replacing it stay first; their boost must not shrink other records.
        boosted = [row("A-0009", "records", 15.2, ["A-0001"]), row("A-0001", "records", 10.4), row("A-0002", "records", 0.5)]
        self.assertEqual(order(boosted, narratives, ["A-0001"], True)[:4], ["A-0009", "A-0001", "A-0002", "J1"])
        self.assertEqual(order([], narratives), ["J1", "H1", "H2"])
        self.assertEqual(order([row("A-0001", "records", 0.0)], []), ["A-0001"])

        hits = wiki_index.search_index("저장소 결제", self.db, self.root, self.wiki, scope="all")
        self.assertEqual(hits[0]["scope"], "records")
        self.assertIn("journal", [h["scope"] for h in hits])

    def test_monthly_narrative_uses_newest_entry_date_and_is_unverified(self):
        journal = self.wiki / "journal" / "pawcycle" / "2026-12.md"
        journal.write_text(
            "# PawCycle\n\n- 2026-12-03T01:00:00Z — 배치 하나\n\n## 2026-12-07 — 배치 둘\n\n예정일 2026-12-30\n",
            encoding="utf-8",
        )
        (self.wiki / "journal" / "README.md").write_text("# 배치 안내\n", encoding="utf-8")
        hits = wiki_index.search_index("배치", self.db, self.root, self.wiki, scope="journal", since="2026-12-05")
        self.assertEqual([h["path"] for h in hits], ["Wiki/journal/pawcycle/2026-12.md"])
        self.assertEqual(hits[0]["updated_at"], "2026-12-07")
        self.assertEqual(hits[0]["evidence_level"], "unverified")
        self.assertIn("배치", hits[0]["snippet"])

    def test_record_snippet_excludes_frontmatter(self):
        hit = wiki_index.search_index("색인을 도입한다", self.db, self.root, self.wiki)[0]
        self.assertIn("색인을 도입한다", hit["snippet"])
        self.assertNotIn("supersedes:", hit["snippet"])

    def test_corrupt_db_detected_and_rebuilt(self):
        self.db.parent.mkdir(parents=True, exist_ok=True)
        self.db.write_bytes(b"not a valid sqlite database")
        self.assertEqual(wiki_index.index_status(self.db, self.root, self.wiki)["state"], "CORRUPT")
        hits = wiki_index.search_index("WIKI-0008", self.db, self.root, self.wiki)
        self.assertEqual(hits[0]["id"], "WIKI-0008")
        self.assertEqual(wiki_index.index_status(self.db, self.root, self.wiki)["state"], "FRESH")

    def test_rebuild_waits_while_another_process_reads_the_index(self):
        wiki_index.build_index(self.db, self.root, self.wiki)
        real_replace = wiki_index.os.replace
        attempts = []

        def busy_twice(src, dst):
            attempts.append(src)
            if len(attempts) < 3:
                raise PermissionError("in use")
            real_replace(src, dst)

        with mock.patch.object(wiki_index.os, "replace", busy_twice):
            self.assertEqual(wiki_index.build_index(self.db, self.root, self.wiki)["mode"], "full_rebuild")
        self.assertEqual(len(attempts), 3)

        # Still busy at the deadline: report it, keep the old index and leave no temporary file.
        with mock.patch.object(wiki_index, "REPLACE_TIMEOUT_SECONDS", 0), \
                mock.patch.object(wiki_index.os, "replace", side_effect=PermissionError("in use")):
            with self.assertRaises(PermissionError):
                wiki_index.build_index(self.db, self.root, self.wiki)
        self.assertEqual([p.name for p in self.db.parent.iterdir()], [self.db.name])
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

    def test_public_safety_guard_detects_secrets_and_personal_paths(self):
        safe = self.root / "safe.md"
        safe.write_text("Use {{LLM_WIKI_PATH}} or C:\\Users\\<user>\\wiki.\n", encoding="utf-8")
        self.assertEqual(wiki_validate.check_public_safety([safe], root=self.root), [])

        leaked = self.root / "leaked.md"
        leaked.write_text("token = ghp_" + "a" * 36 + "\npath = C:\\Users\\alice\\secret\n", encoding="utf-8")
        findings = wiki_validate.check_public_safety([leaked], root=self.root)
        self.assertEqual(len(findings), 2)


if __name__ == "__main__":
    unittest.main()
