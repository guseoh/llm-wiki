#!/usr/bin/env python3
"""Pluggable embedding providers, Markdown structural chunking, and float32 BLOB vector math.

Zero external dependencies at import time so CI and offline environments stay 100% stdlib-only.
Supported providers:
  - off    : disabled (pure SQLite FTS5)
  - gemini : official google-genai SDK (default: gemini-embedding-001, 768d, L2-normalized)
  - local  : optional fastembed ONNX local provider (when installed)
"""
from array import array
import base64
from dataclasses import dataclass
import hashlib
import json
import math
import operator
import os
import re
import sys
import time
from pathlib import Path

DEFAULT_GEMINI_MODEL = "gemini-embedding-001"
DEFAULT_LOCAL_MODEL = "intfloat/multilingual-e5-small"
DEFAULT_DIMENSIONS = 768
HEADING_SPLIT_RE = re.compile(r"^(#{2,3})\s+(.+)$", flags=re.M)


@dataclass
class TextChunk:
    chunk_id: str
    doc_id: str
    scope: str
    project: str
    heading: str
    text: str
    snippet: str
    chunk_sha256: str


def l2_normalize(values):
    """Return a unit-L2-normalized list of floats."""
    norm = math.sqrt(sum(v * v for v in values))
    if norm <= 0.0:
        return [0.0] * len(values)
    inv = 1.0 / norm
    return [v * inv for v in values]


def pack_vector(values):
    """Pack float list into little-endian float32 BLOB."""
    arr = array("f", values)
    if sys.byteorder != "little":
        arr.byteswap()
    return arr.tobytes()


def unpack_vector(blob):
    """Unpack little-endian float32 BLOB into array('f')."""
    arr = array("f")
    arr.frombytes(blob)
    if sys.byteorder != "little":
        arr.byteswap()
    return arr


def dot_product(vec_a, vec_b):
    """Exact inner product (cosine similarity for unit-L2-normalized vectors)."""
    return float(sum(map(operator.mul, vec_a, vec_b)))


def _strip_frontmatter(text):
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            return parts[2].strip()
    return text.strip()


def _split_long_section(section_text, max_chars=1600, overlap=150):
    section_text = section_text.strip()
    if len(section_text) <= max_chars:
        return [section_text] if section_text else []
    paragraphs = [p.strip() for p in re.split(r"\n{2,}", section_text) if p.strip()]
    pieces = []
    buf = ""
    for para in paragraphs:
        if len(para) > max_chars:
            if buf:
                pieces.append(buf)
                buf = ""
            start = 0
            step = max(200, max_chars - overlap)
            while start < len(para):
                pieces.append(para[start : start + max_chars].strip())
                if start + max_chars >= len(para):
                    break
                start += step
            continue
        candidate = f"{buf}\n\n{para}" if buf else para
        if len(candidate) <= max_chars:
            buf = candidate
        else:
            if buf:
                pieces.append(buf)
                tail = buf[-overlap:].strip() if overlap > 0 else ""
                buf = f"{tail}\n\n{para}".strip() if tail and len(tail) + len(para) + 2 <= max_chars else para
            else:
                buf = para
    if buf:
        pieces.append(buf)
    return pieces


def chunk_document(
    doc_id,
    scope,
    project,
    rec_type,
    status,
    title,
    text,
    short_threshold=1800,
    max_chars=1400,
    overlap=120,
    max_chunks=2,
):
    """Split a Markdown document into compact, merged structural chunks with metadata headers."""
    body = _strip_frontmatter(text)
    all_headings = [m.group(2).strip() for m in HEADING_SPLIT_RE.finditer(body)]
    outline = " | ".join(all_headings)[:400]
    header_prefix = f"[ID: {doc_id} | Project: {project} | Type: {rec_type} | Status: {status}]\nTitle: {title}"
    if outline:
        header_prefix += f"\nOutline: {outline}"

    raw_sections = []
    if len(body) <= short_threshold:
        raw_sections.append((title, body))
    else:
        matches = list(HEADING_SPLIT_RE.finditer(body))
        if not matches:
            for piece in _split_long_section(body, max_chars=max_chars, overlap=overlap):
                raw_sections.append((title, piece))
        else:
            # First split into logical sections, then pack/merge adjacent small sections up to max_chars
            blocks = []
            preamble = body[: matches[0].start()].strip()
            if preamble:
                blocks.append((title, preamble))
            for idx, m in enumerate(matches):
                heading = m.group(2).strip()
                start = m.end()
                end = matches[idx + 1].start() if idx + 1 < len(matches) else len(body)
                sec_body = body[start:end].strip()
                if sec_body:
                    blocks.append((heading, f"## {heading}\n{sec_body}"))

            cur_heading = None
            cur_buf = ""
            for heading, block in blocks:
                if len(block) > max_chars:
                    if cur_buf:
                        raw_sections.append((cur_heading or title, cur_buf))
                        cur_heading, cur_buf = None, ""
                    for piece in _split_long_section(block, max_chars=max_chars, overlap=overlap):
                        raw_sections.append((heading, piece))
                    continue
                candidate = f"{cur_buf}\n\n{block}" if cur_buf else block
                if len(candidate) <= max_chars:
                    cur_heading = cur_heading or heading
                    cur_buf = candidate
                else:
                    if cur_buf:
                        raw_sections.append((cur_heading or title, cur_buf))
                    cur_heading = heading
                    cur_buf = block
            if cur_buf:
                raw_sections.append((cur_heading or title, cur_buf))

    if not raw_sections:
        raw_sections.append((title, title))

    if max_chunks and len(raw_sections) > max_chunks:
        # Keep first (overview), evenly spaced interior sections, and last (conclusions)
        if max_chunks == 1:
            raw_sections = [raw_sections[0]]
        else:
            indices = sorted({round(i * (len(raw_sections) - 1) / (max_chunks - 1)) for i in range(max_chunks)})
            raw_sections = [raw_sections[i] for i in indices]

    chunks = []
    for seq, (heading, sec_text) in enumerate(raw_sections):
        full_text = f"{header_prefix}\nSection: {heading}\n\n{sec_text}".strip()
        snippet = re.sub(r"\s+", " ", sec_text).strip()[:240] or title[:240]
        sha = hashlib.sha256(full_text.encode("utf-8")).hexdigest()
        chunks.append(
            TextChunk(
                chunk_id=f"{doc_id}#{seq}",
                doc_id=doc_id,
                scope=scope,
                project=project,
                heading=heading,
                text=full_text,
                snippet=snippet,
                chunk_sha256=sha,
            )
        )
    return chunks


class EmbeddingProvider:
    provider_name = "base"
    model_id = ""
    dimensions = DEFAULT_DIMENSIONS

    def embed_documents(self, texts, titles=None):
        raise NotImplementedError

    def embed_query(self, query):
        raise NotImplementedError


class GeminiEmbeddingProvider(EmbeddingProvider):
    """Gemini Embeddings via the official google-genai SDK."""

    provider_name = "gemini"

    def __init__(self, model=DEFAULT_GEMINI_MODEL, dimensions=DEFAULT_DIMENSIONS, api_key=None, batch_size=20, max_batch_chars=10000, max_retries=8):
        self.model_id = model or DEFAULT_GEMINI_MODEL
        self.dimensions = int(dimensions or DEFAULT_DIMENSIONS)
        self.batch_size = max(1, int(batch_size))
        self.max_batch_chars = max(2000, int(max_batch_chars))
        self.max_retries = max(1, int(max_retries))
        self._api_key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not self._api_key:
            raise RuntimeError("GEMINI_API_KEY or GOOGLE_API_KEY is not set")
        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise RuntimeError("google-genai package is not installed (run: pip install google-genai)") from exc
        self._types = types
        self._client = genai.Client(api_key=self._api_key)

    @staticmethod
    def _parse_retry_delay(msg):
        m = re.search(r"retry in\s+([0-9]+(?:\.[0-9]+)?)s", msg, flags=re.I)
        if m:
            return float(m.group(1))
        m = re.search(r"retryDelay['\"]?\s*:\s*['\"]?([0-9]+(?:\.[0-9]+)?)s", msg, flags=re.I)
        if m:
            return float(m.group(1))
        return None

    def _call_with_retry(self, fn, allow_long_retry=True):
        delay = 2.0
        retries = self.max_retries if allow_long_retry else 2
        for attempt in range(retries):
            try:
                return fn()
            except Exception as exc:
                msg = str(exc)
                low = msg.lower()
                transient = any(tok in low for tok in ("429", "resource_exhausted", "quota", "500", "503", "unavailable", "timeout", "temporarily"))
                if not transient or attempt + 1 >= retries:
                    raise
                server_delay = self._parse_retry_delay(msg)
                if not allow_long_retry:
                    if server_delay is not None and server_delay > 3.0:
                        raise
                    time.sleep(1.0)
                    continue
                wait_sec = min((server_delay + 2.0) if server_delay is not None else delay, 75.0)
                print(f"[wiki_embed] rate-limited/transient error, sleeping {wait_sec:.1f}s (attempt {attempt + 1}/{retries})...", file=sys.stderr, flush=True)
                time.sleep(wait_sec)
                delay = min(delay * 2.0, 65.0)

    def _is_v2(self):
        return self.model_id.startswith("gemini-embedding-2")

    def embed_documents(self, texts, titles=None):
        if not texts:
            return []
        vectors = []
        if self._is_v2():
            # gemini-embedding-2 aggregates list inputs into one vector; embed per chunk.
            for idx, text in enumerate(texts):
                title = (titles[idx] if titles and idx < len(titles) else "Wiki")
                formatted = f"title: {title} | text: {text}"
                resp = self._call_with_retry(
                    lambda c=formatted: self._client.models.embed_content(
                        model=self.model_id,
                        contents=c,
                        config=self._types.EmbedContentConfig(output_dimensionality=self.dimensions),
                    )
                )
                vectors.append(l2_normalize(list(resp.embeddings[0].values)))
            return vectors

        # gemini-embedding-001 supports batch lists returning one vector per string.
        # Dynamically cap both item count and total chars per batch to stay safely below 30k TPM Free Tier.
        idx = 0
        while idx < len(texts):
            batch = []
            batch_chars = 0
            while idx < len(texts) and len(batch) < self.batch_size:
                item = texts[idx]
                if batch and batch_chars + len(item) > self.max_batch_chars:
                    break
                batch.append(item)
                batch_chars += len(item)
                idx += 1
            resp = self._call_with_retry(
                lambda b=batch: self._client.models.embed_content(
                    model=self.model_id,
                    contents=b,
                    config=self._types.EmbedContentConfig(
                        task_type="RETRIEVAL_DOCUMENT",
                        output_dimensionality=self.dimensions,
                    ),
                )
            )
            for emb in resp.embeddings:
                vectors.append(l2_normalize(list(emb.values)))
        return vectors

    def embed_query(self, query):
        if self._is_v2():
            formatted = f"task: search result | query: {query}"
            resp = self._call_with_retry(
                lambda: self._client.models.embed_content(
                    model=self.model_id,
                    contents=formatted,
                    config=self._types.EmbedContentConfig(output_dimensionality=self.dimensions),
                ),
                allow_long_retry=False,
            )
        else:
            resp = self._call_with_retry(
                lambda: self._client.models.embed_content(
                    model=self.model_id,
                    contents=query,
                    config=self._types.EmbedContentConfig(
                        task_type="RETRIEVAL_QUERY",
                        output_dimensionality=self.dimensions,
                    ),
                ),
                allow_long_retry=False,
            )
        return l2_normalize(list(resp.embeddings[0].values))


class LocalFastEmbedProvider(EmbeddingProvider):
    """Optional offline ONNX embeddings via fastembed."""

    provider_name = "local"

    def __init__(self, model=DEFAULT_LOCAL_MODEL, dimensions=None):
        self.model_id = model or DEFAULT_LOCAL_MODEL
        try:
            from fastembed import TextEmbedding
        except ImportError as exc:
            raise RuntimeError("fastembed package is not installed (run: pip install fastembed)") from exc
        self._embedder = TextEmbedding(model_name=self.model_id)
        probe = list(self._embedder.embed(["probe"]))[0]
        self.dimensions = int(dimensions or len(probe))

    def embed_documents(self, texts, titles=None):
        if not texts:
            return []
        prefixed = [f"passage: {t}" for t in texts] if "e5" in self.model_id.lower() else list(texts)
        return [l2_normalize(list(map(float, vec))[: self.dimensions]) for vec in self._embedder.embed(prefixed)]

    def embed_query(self, query):
        q = f"query: {query}" if "e5" in self.model_id.lower() else query
        vec = list(self._embedder.embed([q]))[0]
        return l2_normalize(list(map(float, vec))[: self.dimensions])


class SavedQueryProvider(EmbeddingProvider):
    """Reuse saved query vectors, calling the real provider only for questions not seen before.

    For repeated evaluation runs, whose fixed questions would otherwise use up the daily API quota.
    """

    def __init__(self, path, provider_name, model_id, dimensions, factory):
        self.path = Path(path)
        self.provider_name, self.model_id, self.dimensions = provider_name, model_id, dimensions
        self._factory = factory
        self._dirty = False
        try:
            saved = json.loads(self.path.read_text(encoding="utf-8"))
            self._vectors = saved if isinstance(saved, dict) else {}
        except (OSError, ValueError):
            self._vectors = {}

    def embed_query(self, query):
        key = f"{self.provider_name}|{self.model_id}|{self.dimensions}|{query}"
        if key in self._vectors:
            return unpack_vector(base64.b64decode(self._vectors[key]))
        provider = self._factory()
        if provider is None:
            raise RuntimeError("embedding provider disabled or unavailable")
        vector = provider.embed_query(query)
        self._vectors[key] = base64.b64encode(pack_vector(vector)).decode("ascii")
        self._dirty = True
        return vector

    def save(self):
        if not self._dirty:
            return
        tmp = self.path.with_name(f"{self.path.name}.{os.getpid()}.tmp")
        tmp.write_text(json.dumps(self._vectors, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, self.path)
        self._dirty = False


_PROVIDER_CACHE = {}


def create_provider(provider_name=None, model=None, dimensions=None, use_cache=True):
    """Resolve an embedding provider from args or environment (returns None when off/unavailable)."""
    choice = (provider_name or os.environ.get("WIKI_EMBED_PROVIDER") or "auto").strip().lower()
    env_model = os.environ.get("WIKI_EMBED_MODEL") or None
    env_dim = os.environ.get("WIKI_EMBED_DIM")
    target_model = model or env_model
    target_dim = int(dimensions) if dimensions else (int(env_dim) if env_dim else DEFAULT_DIMENSIONS)

    if choice in ("off", "none", "disabled", "false", "0"):
        return None
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
    key_sig = hashlib.sha256(api_key.encode("utf-8")).hexdigest()[:8] if api_key else ""
    cache_key = (choice, target_model, target_dim, key_sig)
    if use_cache and cache_key in _PROVIDER_CACHE:
        return _PROVIDER_CACHE[cache_key]

    instance = None
    if choice == "gemini":
        instance = GeminiEmbeddingProvider(model=target_model or DEFAULT_GEMINI_MODEL, dimensions=target_dim)
    elif choice == "local":
        instance = LocalFastEmbedProvider(model=target_model or DEFAULT_LOCAL_MODEL, dimensions=dimensions)
    elif choice == "auto":
        if api_key:
            try:
                instance = GeminiEmbeddingProvider(model=target_model or DEFAULT_GEMINI_MODEL, dimensions=target_dim)
            except RuntimeError:
                return None
        else:
            return None
    else:
        raise ValueError(f"unsupported embedding provider: {choice}")

    if use_cache and instance is not None:
        _PROVIDER_CACHE[cache_key] = instance
    return instance
