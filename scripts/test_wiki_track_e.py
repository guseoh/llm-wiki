#!/usr/bin/env python3
"""Unit tests for Track E: chunking, float32 BLOB vector math, incremental sync_embeddings, hybrid score fusion, fallback, and semantic lint."""
from datetime import date
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import wiki_embed
import wiki_index
import wiki_lint


def _write_record(wiki_dir, folder, rid, rec_type, project, status, updated_at, title, body="Details.", supersedes="", related_to=""):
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
        f"depends_on: []\n"
        f"supersedes: [{supersedes}]\n"
        f"related_to: [{related_to}]\n"
        f"---\n"
        f"# {title}\n\n{body}\n",
        encoding="utf-8",
    )


class MockConceptProvider(wiki_embed.EmbeddingProvider):
    """Deterministic 4-dim semantic mock mapping cross-lingual concepts to shared axes."""

    provider_name = "mock"

    def __init__(self, model_id="mock-embed-v1", dimensions=4, fail_query=False):
        self.model_id = model_id
        self.dimensions = dimensions
        self.fail_query = fail_query
        self.doc_calls = 0

    def _encode(self, text):
        t = text.lower()
        # Axis 0: TLS / certificate / nginx / web server
        a0 = 1.0 if any(k in t for k in ("tls", "인증서", "nginx", "웹서버", "renewal")) else 0.05
        # Axis 1: Redis / cache / memory caching
        a1 = 1.0 if any(k in t for k in ("redis", "캐시", "caching", "메모리")) else 0.05
        # Axis 2: Payment / checkout / order
        a2 = 1.0 if any(k in t for k in ("결제", "checkout", "payment", "주문")) else 0.05
        # Axis 3: Test / assertion / hardcoded
        a3 = 1.0 if any(k in t for k in ("테스트", "hardcoded", "assertion", "고정값")) else 0.05
        vec = [a0, a1, a2, a3]
        if self.dimensions > 4:
            vec.extend([0.0] * (self.dimensions - 4))
        return wiki_embed.l2_normalize(vec[: self.dimensions])

    def embed_documents(self, texts, titles=None):
        self.doc_calls += len(texts)
        return [self._encode(t) for t in texts]

    def embed_query(self, query):
        if self.fail_query:
            raise RuntimeError("simulated offline timeout")
        return self._encode(query)


class Axis(MockConceptProvider):
    """Similarity to the query is set by a number in the text, so every rank is explicit."""

    def _encode(self, text):
        sim = float(text.split("sim=")[1].split()[0]) if "sim=" in text else 0.1
        return wiki_embed.l2_normalize([sim, (1 - sim * sim) ** 0.5, 0.0, 0.0])

    def embed_query(self, query):
        return [1.0, 0.0, 0.0, 0.0]


class TrackETests(unittest.TestCase):
    def test_chunking_and_vector_roundtrip(self):
        long_body = "## Section A\n" + ("Alpha paragraph. " * 120) + "\n\n## Section B\n" + ("Beta paragraph. " * 120)
        chunks = wiki_embed.chunk_document("DM-0001", "records", "demo", "decision", "accepted", "Long Title", long_body)
        self.assertGreaterEqual(len(chunks), 2)
        self.assertTrue(all("[ID: DM-0001 | Project: demo" in c.text for c in chunks))

        raw = wiki_embed.l2_normalize([3.0, 4.0, 0.0, 0.0])
        blob = wiki_embed.pack_vector(raw)
        unpacked = wiki_embed.unpack_vector(blob)
        self.assertAlmostEqual(wiki_embed.dot_product(raw, unpacked), 1.0, places=5)

    def test_incremental_sync_model_reset_and_rebuild_preservation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wiki = root / "Wiki"
            db = root / ".wiki-index" / "wiki.sqlite"
            (wiki / "index.md").parent.mkdir(parents=True, exist_ok=True)
            (wiki / "index.md").write_text("# Index\n", encoding="utf-8")
            _write_record(wiki, "decisions", "DM-0001", "decision", "demo", "accepted", "2026-12-01", "인증서 renewal과 Nginx reload 복구")
            _write_record(wiki, "decisions", "DM-0002", "decision", "demo", "accepted", "2026-12-02", "Redis 캐시 전략")

            p1 = MockConceptProvider(model_id="mock-v1", dimensions=4)
            r1 = wiki_index.sync_embeddings(db_path=db, root=root, wiki_dir=wiki, provider=p1)
            self.assertEqual(r1["status"], "ok")
            self.assertEqual(r1["embedded_chunks"], 2)
            self.assertEqual(r1["reused_chunks"], 0)

            # Second sync without changes must reuse 100% (0 API calls)
            p2 = MockConceptProvider(model_id="mock-v1", dimensions=4)
            r2 = wiki_index.sync_embeddings(db_path=db, root=root, wiki_dir=wiki, provider=p2)
            self.assertEqual(r2["embedded_chunks"], 0)
            self.assertEqual(r2["reused_chunks"], 2)
            self.assertEqual(p2.doc_calls, 0)

            # Full atomic FTS rebuild preserves existing chunk embeddings
            wiki_index.build_index(db_path=db, root=root, wiki_dir=wiki)
            st = wiki_index.index_status(db_path=db, root=root, wiki_dir=wiki)
            self.assertEqual(st["embeddings"]["chunk_count"], 2)

            # Model change triggers automatic reset (prevents mixed embedding spaces)
            p3 = MockConceptProvider(model_id="mock-v2", dimensions=6)
            r3 = wiki_index.sync_embeddings(db_path=db, root=root, wiki_dir=wiki, provider=p3)
            self.assertTrue(r3["reset_performed"])
            self.assertEqual(r3["embedded_chunks"], 2)
            self.assertEqual(r3["dimensions"], 6)

    def test_hybrid_search_recovers_semantic_miss_and_falls_back_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wiki = root / "Wiki"
            db = root / ".wiki-index" / "wiki.sqlite"
            (wiki / "index.md").parent.mkdir(parents=True, exist_ok=True)
            (wiki / "index.md").write_text("# Index\n", encoding="utf-8")
            _write_record(wiki, "decisions", "DM-0001", "decision", "demo", "accepted", "2026-12-01", "인증서 renewal과 Nginx reload 복구", "만료 시 영속 상태로 대기한다.")
            _write_record(wiki, "decisions", "DM-0002", "decision", "demo", "accepted", "2026-12-02", "Redis 캐시 전략", "반복 조회 비용을 줄인다.")
            _write_record(wiki, "decisions", "DM-0003", "decision", "demo", "accepted", "2026-12-03", "결제 멈춤 복구", "주문을 수동 확인한다.")

            provider = MockConceptProvider()
            wiki_index.sync_embeddings(db_path=db, root=root, wiki_dir=wiki, provider=provider)

            # Pure FTS5 misses "TLS 웹서버" (no lexical overlap with "인증서 Nginx")
            fts_hits = wiki_index.search_index("TLS 웹서버", db_path=db, root=root, wiki_dir=wiki, hybrid=False)
            self.assertEqual(fts_hits, [])

            # Hybrid search recovers DM-0001 at rank 1!
            hyb_hits = wiki_index.search_index("TLS 웹서버", db_path=db, root=root, wiki_dir=wiki, hybrid=True, provider=provider)
            self.assertTrue(hyb_hits)
            self.assertEqual(hyb_hits[0]["id"], "DM-0001")
            self.assertEqual(hyb_hits[0]["engine"], "hybrid")

            # Failing provider falls back cleanly to FTS5 with fallback_reason
            failing = MockConceptProvider(fail_query=True)
            fb_hits = wiki_index.search_index("Redis 캐시", db_path=db, root=root, wiki_dir=wiki, hybrid="hybrid", provider=failing)
            self.assertTrue(fb_hits)
            self.assertEqual(fb_hits[0]["id"], "DM-0002")
            self.assertEqual(fb_hits[0]["engine"], "fts5")
            self.assertIn("fallback_reason", fb_hits[0])

    def _wiki(self, tmp):
        root = Path(tmp)
        wiki = root / "Wiki"
        wiki.mkdir(parents=True)
        (wiki / "index.md").write_text("# Index\n", encoding="utf-8")
        _write_record(wiki, "decisions", "DM-0001", "decision", "demo", "accepted", "2026-12-01", "Redis 캐시 전략")
        _write_record(wiki, "decisions", "DM-0002", "decision", "other", "accepted", "2026-12-02", "결제 복구")
        return root, wiki, root / ".wiki-index" / "wiki.sqlite"

    def test_best_vector_match_is_not_buried_by_mediocre_double_hits(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, wiki, db = self._wiki(tmp)
            kw = dict(db_path=db, root=root, wiki_dir=wiki)
            _write_record(wiki, "lessons", "DM-0100", "lesson", "demo", "draft", "2027-01-01", "전혀 겹치지 않는 제목", "sim=0.95")
            for n in range(3, 33):
                _write_record(wiki, "decisions", f"DM-{n:04d}", "decision", "demo", "accepted", "2026-12-01", f"기록 {n}", f"폭주 sim={0.70 - n / 1000:.3f} 점검")
            _write_record(wiki, "lessons", "DM-0200", "lesson", "demo", "draft", "2027-01-01", "폭주 원인 분산", "sim=0.60")
            wiki_index.sync_embeddings(provider=Axis(), **kw)

            self.assertNotIn("DM-0100", [h["id"] for h in wiki_index.search_index("폭주 원인 분산", hybrid=False, limit=40, **kw)])
            hits = wiki_index.search_index("폭주 원인 분산", hybrid=True, provider=Axis(), **kw)
            self.assertEqual({h["id"] for h in hits[:2]}, {"DM-0100", "DM-0200"})
            # A cited ID still wins outright, and one matching record is not divided by a zero range.
            self.assertEqual(wiki_index.search_index("DM-0020 폭주", hybrid=True, provider=Axis(), **kw)[0]["id"], "DM-0020")
            only = wiki_index.search_index("결제", project="other", hybrid=True, provider=Axis(), **kw)
            self.assertEqual([(h["id"], h["engine"]) for h in only], [("DM-0002", "hybrid")])

    def test_weak_keyword_score_counts_and_limit_does_not_reorder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, wiki, db = self._wiki(tmp)
            kw = dict(db_path=db, root=root, wiki_dir=wiki)
            # 40 records beat the target on keywords alone, so it sits past the first 30 keyword hits.
            for n in range(3, 43):
                _write_record(wiki, "decisions", f"DM-{n:04d}", "decision", "demo", "accepted", "2026-12-01", f"배포 기록 {n}", f"sim={0.40 - n / 1000:.3f} 점검")
            _write_record(wiki, "decisions", "DM-0100", "decision", "demo", "draft", "2026-12-01", "전환 조건", "배포 sim=0.90")
            _write_record(wiki, "decisions", "DM-0101", "decision", "demo", "accepted", "2026-12-01", "다른 주제", "sim=0.91")
            wiki_index.sync_embeddings(provider=Axis(), **kw)

            keyword = [h["id"] for h in wiki_index.search_index("배포", hybrid=False, limit=60, **kw)]
            self.assertGreater(keyword.index("DM-0100"), 30)
            runs = {n: wiki_index.search_index("배포", hybrid=True, provider=Axis(), limit=n, **kw) for n in (5, 10, 20)}
            # Its keyword match must lift it over DM-0101, which is as close in meaning but shares no word.
            self.assertEqual(runs[5][0]["id"], "DM-0100")
            self.assertEqual([h["id"] for h in runs[10][:5]], [h["id"] for h in runs[5]])
            self.assertEqual([h["id"] for h in runs[20][:10]], [h["id"] for h in runs[10]])
            self.assertTrue(all(h["snippet"] for h in runs[20]))

    def test_saved_query_vectors_are_reused_and_failures_are_not_saved(self):
        class Counting(Axis):
            calls = 0

            def embed_query(self, query):
                Counting.calls += 1
                if query == "한도 초과":
                    raise RuntimeError("429")
                return super().embed_query(query)

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "vectors.json"

            def saved(model="m1"):
                return wiki_embed.SavedQueryProvider(path, "mock", model, 4, Counting)

            first = saved()
            vector = first.embed_query("질문")
            with self.assertRaises(RuntimeError):
                first.embed_query("한도 초과")
            first.save()
            self.assertEqual(Counting.calls, 2)
            again = saved()
            self.assertEqual(list(again.embed_query("질문")), list(vector))
            self.assertEqual(Counting.calls, 2)
            with self.assertRaises(RuntimeError):
                again.embed_query("한도 초과")
            saved("m2").embed_query("질문")  # another model must not reuse the vector
            self.assertEqual(Counting.calls, 4)
            path.write_text("broken", encoding="utf-8")
            self.assertEqual(len(saved().embed_query("질문")), 4)

            self.assertIsNone(wiki_index.saved_query_provider(Path(tmp) / "missing.sqlite"))
            self.assertFalse((Path(tmp) / "missing.sqlite").exists())

    def test_record_without_embedding_keeps_its_keyword_rank(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, wiki, db = self._wiki(tmp)
            kw = dict(db_path=db, root=root, wiki_dir=wiki)
            for n in range(3, 9):
                _write_record(wiki, "decisions", f"DM-{n:04d}", "decision", "demo", "accepted", "2026-12-01", f"Redis 운영 {n}", "메모리 점검.")
            wiki_index.sync_embeddings(provider=MockConceptProvider(), **kw)
            _write_record(wiki, "lessons", "DM-0100", "lesson", "demo", "draft", "2027-01-01", "Redis 만료 폭주 원인", "만료 폭주를 분산했다.")

            question = "Redis 만료 폭주"
            self.assertEqual(wiki_index.search_index(question, hybrid=False, **kw)[0]["id"], "DM-0100")
            hit = wiki_index.search_index(question, hybrid=True, provider=MockConceptProvider(), **kw)[0]
            self.assertEqual((hit["id"], hit["engine"], hit["vec_rank"]), ("DM-0100", "hybrid", None))

    def test_auto_mode_reports_fallback_reason_even_without_hits(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, wiki, db = self._wiki(tmp)
            kw = dict(db_path=db, root=root, wiki_dir=wiki)

            diag = {}
            hits = wiki_index.search_index("Redis 캐시", hybrid="auto", diagnostics=diag, **kw)
            self.assertEqual(hits[0]["fallback_reason"], "no embeddings built yet")
            self.assertEqual(diag["fallback_reason"], "no embeddings built yet")

            wiki_index.sync_embeddings(provider=MockConceptProvider(), **kw)
            diag = {}
            self.assertEqual(
                wiki_index.search_index("zzzqqq", hybrid="auto", provider=MockConceptProvider(fail_query=True), diagnostics=diag, **kw), []
            )
            self.assertIn("simulated offline timeout", diag["fallback_reason"])

            # A filter that only matches unembedded records also degrades to keyword search.
            _write_record(wiki, "decisions", "DM-0003", "decision", "fresh", "accepted", "2026-12-03", "Redis 만료")
            diag = {}
            hits = wiki_index.search_index("Redis", project="fresh", hybrid="auto", provider=MockConceptProvider(), diagnostics=diag, **kw)
            self.assertEqual([h["engine"] for h in hits], ["fts5"])
            self.assertIn("no embeddings for the records", diag["fallback_reason"])

            # Healthy hybrid and explicit keyword search stay silent.
            for mode in ("auto", False):
                diag = {}
                hits = wiki_index.search_index("Redis 캐시", hybrid=mode, provider=MockConceptProvider(), diagnostics=diag, **kw)
                self.assertEqual(diag, {})
                self.assertNotIn("fallback_reason", hits[0])

    def test_fallback_reason_is_short_and_hides_keys(self):
        fake_key = "AIza" + "x" * 35
        text = wiki_index._short_error(RuntimeError(f"429 quota\nurl?key={fake_key} api_key=abcd1234 " + "detail " * 100))
        self.assertNotIn(fake_key, text)
        self.assertNotIn("abcd1234", text)
        self.assertNotIn("\n", text)
        self.assertLessEqual(len(text), 160)
        self.assertTrue(text.startswith("RuntimeError: 429 quota"))

    def test_embedding_coverage_reports_missing_and_outdated_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, wiki, db = self._wiki(tmp)
            kw = dict(db_path=db, root=root, wiki_dir=wiki)
            self.assertEqual(wiki_index.embedding_coverage(**kw)["state"], "NOT_BUILT")
            wiki_index.ensure_index(**kw)
            self.assertEqual(wiki_index.embedding_coverage(**kw)["state"], "NOT_BUILT")

            wiki_index.sync_embeddings(provider=MockConceptProvider(), **kw)
            self.assertEqual(wiki_index.embedding_coverage(**kw)["state"], "COMPLETE")

            _write_record(wiki, "decisions", "DM-0001", "decision", "demo", "accepted", "2026-12-01", "Redis 캐시 전략", "Changed.")
            _write_record(wiki, "decisions", "DM-0003", "decision", "demo", "accepted", "2026-12-03", "새 기록")
            cov = wiki_index.embedding_coverage(**kw)
            self.assertEqual((cov["state"], cov["missing_docs"], cov["outdated_docs"]), ("INCOMPLETE", ["DM-0003"], ["DM-0001"]))

            report = wiki_lint.lint_wiki(as_of=date(2026, 12, 24), **kw)
            self.assertEqual(report["summary"]["embedding_gaps"], 2)
            self.assertIn("1 missing, 1 outdated", wiki_lint.format_markdown(report))
            other = wiki_lint.lint_wiki(as_of=date(2026, 12, 24), project="other", **kw)
            self.assertEqual(other["summary"]["embedding_gaps"], 0)

            wiki_index.sync_embeddings(provider=MockConceptProvider(), **kw)
            self.assertEqual(wiki_index.embedding_coverage(**kw)["state"], "COMPLETE")

    def test_semantic_lint_flags_high_cosine_unlinked_pair(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wiki = root / "Wiki"
            db = root / ".wiki-index" / "wiki.sqlite"
            (wiki / "index.md").parent.mkdir(parents=True, exist_ok=True)
            (wiki / "index.md").write_text("# Index\n", encoding="utf-8")
            # Different wording (zero lexical Jaccard) but identical semantic concept (Redis/caching)
            _write_record(wiki, "decisions", "DM-0001", "decision", "demo", "accepted", "2026-12-01", "Redis 메모리 계층 도입")
            _write_record(wiki, "decisions", "DM-0002", "decision", "demo", "accepted", "2026-12-02", "caching layer adoption")

            provider = MockConceptProvider()
            wiki_index.sync_embeddings(db_path=db, root=root, wiki_dir=wiki, provider=provider)
            report = wiki_lint.lint_wiki(wiki_dir=wiki, root=root, as_of=date(2026, 12, 24), semantic=True, db_path=db)
            self.assertEqual(report["summary"]["potential_contradictions"], 0)
            self.assertEqual(report["summary"]["semantic_contradictions"], 1)
            pair = report["semantic_contradictions"][0]
            self.assertEqual({pair["a_id"], pair["b_id"]}, {"DM-0001", "DM-0002"})


if __name__ == "__main__":
    unittest.main()
