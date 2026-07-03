"""Local hybrid search engine — SQLite FTS5 + flat Cosine similarity + pure-Python BM25.

Provides a :class:`SearchIndex` that:

- Indexes holon document text in an FTS5 virtual table using the **trigram**
  tokenizer for robust substring / partial-match queries.
- Supports **keyword search** via SQL ``MATCH`` with optional pure-Python
  Okapi-BM25 re-ranking.
- Supports **semantic search** via flat Cosine Similarity over an in-memory
  numpy array cache — no native binary vector extensions required.
- Supports **hybrid search** that fuses keyword and semantic scores.
- Gracefully degrades to keyword-only if no vectors are available.
- Exposes a read-only URI-based open mode for concurrent query access.
"""

from __future__ import annotations

import math
import re
import sqlite3
from pathlib import Path
from typing import Any

import numpy as np

# ---------------------------------------------------------------------------
# Default BM25 parameters
# ---------------------------------------------------------------------------
BM25_K1 = 1.5
BM25_B = 0.75

# ---------------------------------------------------------------------------
# Lightweight tokeniser (used for BM25 IDF calculation)
# ---------------------------------------------------------------------------
_TOKEN_SPLIT = re.compile(r"(?u)\w+")


def _tokenise(text: str) -> list[str]:
    """Split *text* into lowercased word tokens."""
    return _TOKEN_SPLIT.findall(text.lower())


# ===================================================================
# Pure-Python Okapi-BM25 ranker
# ===================================================================
class _BM25:
    """Okapi-BM25 ranking built on pure Python (no external deps).

    Formula (per query term *t* in document *D*)::

        IDF(t) = log((N - n(t) + 0.5) / (n(t) + 0.5) + 1)

        score(D,Q) = Σ_{t∈Q}  IDF(t) × (f(t,D) × (k₁+1))
                                   ────────────────────────────
                                   f(t,D) + k₁ × (1 - b + b × |D|/avgdl)

    where:

    - ``N`` = total documents in corpus
    - ``n(t)`` = number of documents containing term *t*
    - ``f(t,D)`` = raw term frequency of *t* in *D*
    - ``|D|`` = length of *D* in tokens
    - ``avgdl`` = mean document length across the corpus
    - ``k₁``, ``b`` = free parameters (default 1.5, 0.75)
    """

    def __init__(self, k1: float = BM25_K1, b: float = BM25_B) -> None:
        self.k1 = k1
        self.b = b
        self._corpus_size: int = 0
        self._avgdl: float = 0.0
        self._doc_freq: dict[str, int] = {}
        self._doc_lens: list[int] = []
        self._doc_texts: list[tuple[str, str]] = []
        self._fitted: bool = False

    # ------------------------------------------------------------------
    def fit(self, documents: list[tuple[str, str]]) -> None:
        """Fit the ranker on a corpus of ``(holon_id, content)`` pairs."""
        self._corpus_size = len(documents)
        total_terms = 0
        self._doc_lens.clear()
        self._doc_texts = list(documents)
        self._doc_freq.clear()

        for _, content in documents:
            tokens = _tokenise(content)
            doc_len = len(tokens)
            self._doc_lens.append(doc_len)
            total_terms += doc_len

            seen: set[str] = set()
            for tok in tokens:
                if tok not in seen:
                    self._doc_freq[tok] = self._doc_freq.get(tok, 0) + 1
                    seen.add(tok)

        self._avgdl = total_terms / self._corpus_size if self._corpus_size else 0.0
        self._fitted = True

    # ------------------------------------------------------------------
    def _idf(self, term: str) -> float:
        n = self._doc_freq.get(term, 0)
        return math.log((self._corpus_size - n + 0.5) / (n + 0.5) + 1.0)

    # ------------------------------------------------------------------
    def score(self, query: str) -> list[dict[str, Any]]:
        """Return ranked results for *query*.

        Each result dict contains ``holon_id``, ``content``, ``score``,
        and ``rank``.
        """
        if not self._fitted or not self._corpus_size:
            return []

        query_tokens = _tokenise(query)
        if not query_tokens:
            return []

        scored: list[tuple[float, int]] = []  # (score, doc_index)
        for i, (_, content) in enumerate(self._doc_texts):
            doc_tokens = _tokenise(content)
            doc_len = self._doc_lens[i]

            # Count how many times each query token appears in this doc
            term_freq: dict[str, int] = {}
            for tok in query_tokens:
                tf = doc_tokens.count(tok)
                if tf > 0:
                    term_freq[tok] = tf

            total = 0.0
            for tok, freq in term_freq.items():
                if tok not in self._doc_freq:
                    continue
                idf = self._idf(tok)
                numerator = freq * (self.k1 + 1)
                denominator = freq + self.k1 * (
                    1.0 - self.b + self.b * doc_len / self._avgdl
                )
                total += idf * numerator / denominator

            if total > 0:
                scored.append((total, i))

        scored.sort(key=lambda x: x[0], reverse=True)

        results: list[dict[str, Any]] = []
        for rank, (scr, idx) in enumerate(scored):
            holon_id, content = self._doc_texts[idx]
            results.append({
                "holon_id": holon_id,
                "content": content,
                "score": round(scr, 6),
                "rank": rank + 1,
            })
        return results


# ===================================================================
# SearchIndex — main user-facing class
# ===================================================================
class SearchIndex:
    """Hybrid search index backed by SQLite FTS5 + in-memory numpy vectors.

    Parameters
    ----------
    db_path : str
        Filesystem path to the SQLite database.  Use ``:memory:`` for
        transient in-memory indexes (useful in tests).
    """

    def __init__(self, db_path: str) -> None:
        self._db_path = db_path
        self._conn = sqlite3.connect(db_path)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._create_tables()
        self._vector_cache: dict[str, np.ndarray] = {}
        self._load_vector_cache()

    # ------------------------------------------------------------------
    # Document management
    # ------------------------------------------------------------------
    def add_document(
        self,
        holon_id: str,
        content: str,
        embedding: list[float] | np.ndarray | None = None,
    ) -> None:
        """Insert (or replace) a single document.

        If *embedding* is ``None`` the document will be available for
        keyword search but skipped during semantic search.
        """
        emb_bytes: bytes | None = None
        if embedding is not None:
            arr = np.asarray(embedding, dtype=np.float32)
            emb_bytes = arr.tobytes()
            self._vector_cache[holon_id] = arr
        else:
            self._vector_cache.pop(holon_id, None)

        self._conn.execute(
            "INSERT OR REPLACE INTO docs (holon_id, content, embedding) "
            "VALUES (?, ?, ?)",
            (holon_id, content, emb_bytes),
        )
        # FTS5 virtual tables do not support UPDATE so we delete + insert
        self._conn.execute(
            "DELETE FROM holon_fts WHERE holon_id = ?", (holon_id,)
        )
        self._conn.execute(
            "INSERT INTO holon_fts (holon_id, content) VALUES (?, ?)",
            (holon_id, content),
        )
        self._conn.commit()

    def add_documents(
        self,
        documents: list[
            tuple[str, str, list[float] | np.ndarray | None]
        ],
    ) -> None:
        """Insert multiple documents in a single transaction.

        Each item is ``(holon_id, content, embedding)``.
        """
        for holon_id, content, embedding in documents:
            emb_bytes: bytes | None = None
            if embedding is not None:
                arr = np.asarray(embedding, dtype=np.float32)
                emb_bytes = arr.tobytes()
                self._vector_cache[holon_id] = arr
            else:
                self._vector_cache.pop(holon_id, None)

            self._conn.execute(
                "INSERT OR REPLACE INTO docs (holon_id, content, embedding) "
                "VALUES (?, ?, ?)",
                (holon_id, content, emb_bytes),
            )
            self._conn.execute(
                "DELETE FROM holon_fts WHERE holon_id = ?", (holon_id,)
            )
            self._conn.execute(
                "INSERT INTO holon_fts (holon_id, content) VALUES (?, ?)",
                (holon_id, content),
            )
        self._conn.commit()

    def remove_document(self, holon_id: str) -> None:
        """Remove a document from both the doc store and FTS index."""
        self._conn.execute("DELETE FROM docs WHERE holon_id = ?", (holon_id,))
        self._conn.execute(
            "DELETE FROM holon_fts WHERE holon_id = ?", (holon_id,)
        )
        self._conn.commit()
        self._vector_cache.pop(holon_id, None)

    # ------------------------------------------------------------------
    # Query methods
    # ------------------------------------------------------------------
    def search_keyword(
        self, query: str, top_k: int = 10, use_rank: bool = True
    ) -> list[dict[str, Any]]:
        """Keyword search via FTS5 MATCH.

        Parameters
        ----------
        query : str
            FTS5 query expression.  The trigram tokeniser means partial /
            fuzzy matches work natively; e.g. ``"shadow"`` matches
            ``"shadow"``, ``"shadowing"``, etc.
        top_k : int
            Maximum number of results to return.
        use_rank : bool
            If ``True``, re-rank results with pure-Python BM25.  If
            ``False``, returns raw FTS5 ``rank`` values (faster).

        Returns
        -------
        list[dict]
            Each dict contains ``holon_id``, ``content``, ``score``,
            and ``rank``.
        """
        try:
            cursor = self._conn.execute(
                "SELECT holon_id, content FROM holon_fts "
                "WHERE holon_fts MATCH ? ORDER BY rank LIMIT ?",
                (query, top_k * 3),  # fetch extra for BM25 re-rank
            )
            raw = cursor.fetchall()
        except sqlite3.OperationalError:
            # Malformed query, empty FTS, etc.
            return []

        if not raw:
            return []

        if not use_rank:
            results: list[dict[str, Any]] = []
            for rank, (hid, content) in enumerate(raw[:top_k]):
                results.append({
                    "holon_id": hid,
                    "content": content,
                    "score": round(1.0 / (rank + 1), 6),
                    "rank": rank + 1,
                })
            return results

        # Re-rank using pure-Python BM25
        bm25 = _BM25()
        bm25.fit(raw)
        results = bm25.score(query)

        # BM25 may return empty when FTS5 trigram matched but no
        # word-level tokens aligned — e.g. partial-word query "cent"
        # matching "Centralized".  Fall back to raw FTS5 ranking.
        if not results and raw:
            results = []
            for rank, (hid, content) in enumerate(raw[:top_k]):
                results.append({
                    "holon_id": hid,
                    "content": content,
                    "score": round(1.0 / (rank + 1), 6),
                    "rank": rank + 1,
                })
            return results

        return results[:top_k]

    def search_semantic(
        self,
        query_vector: list[float] | np.ndarray,
        top_k: int = 5,
    ) -> list[dict[str, Any]]:
        """Semantic (vector) search via flat Cosine Similarity.

        Returns documents with the highest cosine similarity to
        *query_vector* from the in-memory vector cache.  If no vectors
        are indexed, returns an empty list.

        Each result dict contains ``holon_id`` and ``score`` (the cosine
        similarity value).
        """
        if not self._vector_cache:
            return []

        qv = np.asarray(query_vector, dtype=np.float32)
        q_norm = np.linalg.norm(qv)
        if q_norm == 0.0:
            return []

        scores: list[tuple[str, float]] = []
        for hid, vec in self._vector_cache.items():
            vec_norm = np.linalg.norm(vec)
            if vec_norm == 0.0:
                continue
            cos_sim = float(np.dot(qv, vec) / (q_norm * vec_norm))
            scores.append((hid, cos_sim))

        scores.sort(key=lambda x: x[1], reverse=True)
        return [
            {"holon_id": hid, "score": round(s, 6)} for hid, s in scores[:top_k]
        ]

    def search_hybrid(
        self,
        query: str,
        query_vector: list[float] | np.ndarray | None = None,
        top_k: int = 10,
        alpha: float = 0.5,
    ) -> list[dict[str, Any]]:
        """Combine keyword (BM25) and semantic (cosine) scores.

        Parameters
        ----------
        query : str
            FTS5 keyword query.
        query_vector : list[float] | np.ndarray | None
            Query vector for semantic search.  When ``None`` (or when no
            vectors are indexed) reverts to pure keyword search.
        top_k : int
            Maximum number of results.
        alpha : float
            Weight for the keyword score (``1 - alpha`` = weight for the
            semantic score).

        Returns
        -------
        list[dict]
            Each result contains ``holon_id``, ``score``, ``keyword_score``,
            and ``semantic_score``.
        """
        kw_results = self.search_keyword(query, top_k=top_k)
        kw_map = {r["holon_id"]: r for r in kw_results}

        if query_vector is not None and self._vector_cache:
            sem_results = self.search_semantic(query_vector, top_k=top_k)
            sem_map = {r["holon_id"]: r for r in sem_results}
        else:
            sem_map = {}

        # Normalise scores to [0, 1] per modality before fusing
        kw_scores = [r["score"] for r in kw_results] or [0.0]
        sem_scores = [r["score"] for r in sem_map.values()] or [0.0]
        kw_max = max(kw_scores)
        sem_max = max(sem_scores)

        all_ids = set(kw_map.keys()) | set(sem_map.keys())

        combined: list[dict[str, Any]] = []
        for hid in all_ids:
            knorm = (
                kw_map[hid]["score"] / kw_max
                if hid in kw_map and kw_max > 0
                else 0.0
            )
            snorm = (
                sem_map[hid]["score"] / sem_max
                if hid in sem_map and sem_max > 0
                else 0.0
            )

            # Skip entries that matched only semantically but scored 0
            if knorm == 0.0 and snorm == 0.0:
                continue

            total = alpha * knorm + (1.0 - alpha) * snorm
            combined.append({
                "holon_id": hid,
                "score": round(total, 6),
                "keyword_score": round(knorm, 6),
                "semantic_score": round(snorm, 6),
            })

        combined.sort(key=lambda x: x["score"], reverse=True)
        return combined[:top_k]

    # ------------------------------------------------------------------
    # Convenience helpers
    # ------------------------------------------------------------------
    def get_document_count(self) -> int:
        """Return the total number of indexed documents."""
        row = self._conn.execute("SELECT COUNT(*) FROM docs").fetchone()
        return row[0] if row else 0

    def has_vectors(self) -> bool:
        """Return ``True`` if at least one document has a stored embedding."""
        return len(self._vector_cache) > 0

    def get_document(self, holon_id: str) -> dict[str, Any] | None:
        """Retrieve a single document by its holon ID."""
        row = self._conn.execute(
            "SELECT holon_id, content FROM docs WHERE holon_id = ?",
            (holon_id,),
        ).fetchone()
        if row:
            return {"holon_id": row[0], "content": row[1]}
        return None

    # ------------------------------------------------------------------
    # Read-only factory
    # ------------------------------------------------------------------
    @classmethod
    def open_readonly(cls, db_path: str) -> SearchIndex:
        """Open an existing index in **read-only** mode (URI flag).

        The returned instance raises ``sqlite3.OperationalError`` on any
        write attempt.  This avoids database locking / corruption during
        concurrent reads.
        """
        uri = Path(db_path).resolve().as_uri()
        idx = cls.__new__(cls)
        idx._db_path = db_path
        idx._conn = sqlite3.connect(f"{uri}?mode=ro", uri=True)
        idx._vector_cache = {}
        idx._load_vector_cache()
        return idx

    # ------------------------------------------------------------------
    # Context-manager support
    # ------------------------------------------------------------------
    def close(self) -> None:
        """Close the underlying SQLite connection."""
        self._conn.close()

    def __enter__(self) -> SearchIndex:
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _create_tables(self) -> None:
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS docs ("
            "  holon_id TEXT PRIMARY KEY,"
            "  content TEXT NOT NULL,"
            "  embedding BLOB"
            ")"
        )
        # FTS5 virtual table using the built-in trigram tokenizer
        # (available since SQLite 3.43.0) for robust substring matching.
        self._conn.execute(
            "CREATE VIRTUAL TABLE IF NOT EXISTS holon_fts "
            "USING fts5(holon_id UNINDEXED, content, tokenize='trigram')"
        )
        self._conn.commit()

    def _load_vector_cache(self) -> None:
        """Pre-load all persisted embeddings into the in-memory cache."""
        rows = self._conn.execute(
            "SELECT holon_id, embedding FROM docs WHERE embedding IS NOT NULL"
        ).fetchall()
        for hid, emb_bytes in rows:
            if emb_bytes:
                self._vector_cache[hid] = np.frombuffer(
                    emb_bytes, dtype=np.float32
                )
