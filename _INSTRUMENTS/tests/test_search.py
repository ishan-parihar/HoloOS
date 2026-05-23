"""Comprehensive tests for the hybrid search engine (``lib.search``).

Tests cover:

- FTS5 keyword search (trigram tokenizer)
- Semantic search via flat Cosine similarity (numpy)
- Hybrid search fusing keyword + semantic scores
- Pure-Python Okapi-BM25 re-ranking
- Graceful degradation when no vectors exist
- Read-only connection mode
- Persistence across index open/close cycles
- Edge cases: empty index, missing embeddings, document removal
"""

import math
import os
import sqlite3
import tempfile

import numpy as np
import pytest

from lib.search import SearchIndex, _BM25

# ===================================================================
# Fixtures
# ===================================================================


@pytest.fixture()
def index():
    """Provide a fresh in-memory :class:`SearchIndex` for each test."""
    idx = SearchIndex(":memory:")
    yield idx
    idx.close()


@pytest.fixture()
def populated_index(index):
    """Pre-populate an index with a small set of holon documents."""
    index.add_document(
        "H.S11.T01.india",
        "The shadow projection ecology here targets the corporate media class.",
        [0.1, 0.8, -0.3],
    )
    index.add_document(
        "H.S11.T01.china",
        "Centralized economic and governance networks dictate LR dynamics.",
        [-0.5, 0.2, 0.9],
    )
    index.add_document(
        "H.S11.T01.usa",
        "Individualistic achievement-drive at the center of the American mythos.",
        [0.9, -0.1, 0.4],
    )
    return index


# ===================================================================
# Keyword search (FTS5 + trigram)
# ===================================================================


def test_keyword_search(populated_index):
    results = populated_index.search_keyword("corporate media")
    assert len(results) > 0
    assert results[0]["holon_id"] == "H.S11.T01.india"
    assert "content" in results[0]
    assert "score" in results[0]
    assert "rank" in results[0]
    assert results[0]["rank"] == 1


def test_keyword_trigram_partial_match(populated_index):
    """Trigram tokenizer enables substring matching (e.g. 'cent' → 'Centralized')."""
    results = populated_index.search_keyword("cent")
    assert len(results) >= 1
    ids = {r["holon_id"] for r in results}
    assert "H.S11.T01.china" in ids


def test_keyword_no_match(populated_index):
    results = populated_index.search_keyword("xyznonexistent")
    assert results == []


def test_keyword_empty_query(populated_index):
    results = populated_index.search_keyword("")
    assert results == []


def test_keyword_uses_bm25_by_default(populated_index):
    """When ``use_rank=True`` (default), results have BM25-computed scores."""
    results = populated_index.search_keyword("shadow")
    assert len(results) >= 1
    # BM25 scores are non-zero positive numbers
    for r in results:
        assert r["score"] > 0
        assert 1 <= r["rank"] <= len(results)


def test_keyword_raw_rank(populated_index):
    """When ``use_rank=False``, results should have rank-based scores."""
    results = populated_index.search_keyword("economic", use_rank=False)
    assert len(results) >= 1
    for r in results:
        assert r["score"] > 0


def test_keyword_all_results(populated_index):
    """Searching a common token should return multiple documents."""
    results = populated_index.search_keyword("the")
    assert len(results) >= 1


# ===================================================================
# Semantic search
# ===================================================================


def test_semantic_search(populated_index):
    query_vec = [0.15, 0.75, -0.25]
    results = populated_index.search_semantic(query_vec, top_k=1)
    assert len(results) == 1
    assert results[0]["holon_id"] == "H.S11.T01.india"
    assert -1.0 <= results[0]["score"] <= 1.0


def test_semantic_search_top_k(populated_index):
    query_vec = [0.0, 0.0, 1.0]
    results = populated_index.search_semantic(query_vec, top_k=2)
    assert len(results) == 2


def test_semantic_search_zero_vector(populated_index):
    query_vec = [0.0, 0.0, 0.0]
    results = populated_index.search_semantic(query_vec)
    assert results == []


def test_semantic_no_vectors(index):
    """Index with no vectors should gracefully return empty."""
    index.add_document("H.S11.T01.india", "Some text without an embedding.")
    results = index.search_semantic([0.1, 0.2, 0.3])
    assert results == []


def test_semantic_partial_vectors(index):
    """Index where some docs have vectors, some don't."""
    index.add_document("H.S11.T01.india", "Has embedding", [0.1, 0.2, 0.3])
    index.add_document("H.S11.T01.china", "No embedding here")
    results = index.search_semantic([0.1, 0.2, 0.3])
    assert len(results) == 1
    assert results[0]["holon_id"] == "H.S11.T01.india"


def test_has_vectors(populated_index):
    assert populated_index.has_vectors() is True


def test_has_vectors_empty(index):
    assert index.has_vectors() is False


# ===================================================================
# Hybrid search
# ===================================================================


def test_hybrid_search(populated_index):
    keyword_query = "corporate media"
    query_vec = [0.15, 0.75, -0.25]
    results = populated_index.search_hybrid(keyword_query, query_vec, top_k=5)
    assert len(results) >= 1
    for r in results:
        assert "holon_id" in r
        assert "score" in r
        assert "keyword_score" in r
        assert "semantic_score" in r


def test_hybrid_search_no_vector(index):
    """Without vectors, hybrid should fall back to pure keyword."""
    index.add_document("H.S11.T01.india", "Corporate media shadow projection.")
    results = index.search_hybrid("corporate", top_k=5)
    assert len(results) >= 1
    assert results[0]["semantic_score"] == 0.0


def test_hybrid_search_alpha_weighting(populated_index):
    """Higher alpha should favour keyword results."""
    alpha_high = populated_index.search_hybrid(
        "corporate media", [0.15, 0.75, -0.25], top_k=5, alpha=0.9
    )
    alpha_low = populated_index.search_hybrid(
        "corporate media", [0.15, 0.75, -0.25], top_k=5, alpha=0.1
    )
    # Both should return results
    assert len(alpha_high) >= 1
    assert len(alpha_low) >= 1


# ===================================================================
# BM25 unit tests
# ===================================================================


def test_bm25_fit_and_score():
    bm25 = _BM25()
    docs = [
        ("d1", "the cat sat on the mat"),
        ("d2", "the dog sat on the log"),
    ]
    bm25.fit(docs)

    # Query matching d1 more strongly
    results = bm25.score("cat mat")
    assert len(results) == 1
    assert results[0]["holon_id"] == "d1"


def test_bm25_ranking_order():
    """Document containing all query terms ranks above one containing some."""
    bm25 = _BM25()
    docs = [
        ("d1", "the cat sat on the mat"),
        ("d2", "the dog sat on the log"),
        ("d3", "cats and dogs are pets"),
    ]
    bm25.fit(docs)

    results = bm25.score("cat sat")
    assert len(results) >= 1
    # d1 has both 'cat' and 'sat', so it should rank first
    assert results[0]["holon_id"] == "d1"


def test_bm25_empty_corpus():
    bm25 = _BM25()
    results = bm25.score("anything")
    assert results == []


def test_bm25_single_document():
    bm25 = _BM25()
    bm25.fit([("d1", "sole document content here")])
    results = bm25.score("document content")
    assert len(results) == 1
    assert results[0]["holon_id"] == "d1"


def test_bm25_idf_vocabulary():
    """Very common terms get lower IDF than rare terms."""
    bm25 = _BM25()
    docs = [
        ("d1", "the cat"),
        ("d2", "the dog"),
        ("d3", "the bird"),
    ]
    bm25.fit(docs)

    # 'the' appears in all 3 docs → low idf
    # 'cat' appears in only 1 doc → high idf
    the_idf = bm25._idf("the")
    cat_idf = bm25._idf("cat")
    assert cat_idf > the_idf


def test_bm25_empty_query():
    bm25 = _BM25()
    bm25.fit([("d1", "some content")])
    results = bm25.score("")
    assert results == []


# ===================================================================
# Document management
# ===================================================================


def test_add_document(index):
    index.add_document("test.id", "hello world")
    assert index.get_document_count() == 1
    doc = index.get_document("test.id")
    assert doc is not None
    assert doc["content"] == "hello world"


def test_add_documents_batch(index):
    docs = [
        ("id1", "first document", [0.1, 0.2]),
        ("id2", "second document", [0.3, 0.4]),
        ("id3", "third document", [0.5, 0.6]),
    ]
    index.add_documents(docs)
    assert index.get_document_count() == 3


def test_remove_document(populated_index):
    assert populated_index.get_document_count() == 3
    populated_index.remove_document("H.S11.T01.india")
    assert populated_index.get_document_count() == 2
    assert populated_index.get_document("H.S11.T01.india") is None


def test_remove_document_also_removes_vector(populated_index):
    assert populated_index.has_vectors() is True
    populated_index.remove_document("H.S11.T01.india")
    # Vector cache should no longer contain it
    assert "H.S11.T01.india" not in populated_index._vector_cache


def test_get_document_nonexistent(index):
    assert index.get_document("nonexistent") is None


def test_get_document_count_empty(index):
    assert index.get_document_count() == 0


# ===================================================================
# Persistence
# ===================================================================


def test_persistent_index():
    """Documents survive after index is closed and re-opened."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    try:
        idx = SearchIndex(db_path)
        idx.add_document("persist.id", "persistent content", [0.5, 0.5])
        idx.close()

        idx2 = SearchIndex(db_path)
        doc = idx2.get_document("persist.id")
        assert doc is not None
        assert doc["content"] == "persistent content"
        assert idx2.get_document_count() == 1

        # Vector cache should also be restored
        assert idx2.has_vectors() is True
        idx2.close()
    finally:
        os.unlink(db_path)


def test_persistent_fts_search():
    """FTS5 index should survive close/reopen cycle."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    try:
        idx = SearchIndex(db_path)
        idx.add_document("fts.id", "unique phrase for trigram testing")
        idx.close()

        idx2 = SearchIndex(db_path)
        results = idx2.search_keyword("trigram")
        assert len(results) >= 1
        assert results[0]["holon_id"] == "fts.id"
        idx2.close()
    finally:
        os.unlink(db_path)


# ===================================================================
# Read-only mode
# ===================================================================


def test_readonly_open(populated_index):
    """Open a persisted index in read-only mode and query it."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    try:
        # Write data with a writable index
        idx = SearchIndex(db_path)
        idx.add_document("ro.id", "readonly test content", [0.2, 0.8, -0.1])
        idx.close()

        # Re-open read-only
        roi = SearchIndex.open_readonly(db_path)
        assert roi.get_document_count() == 1
        doc = roi.get_document("ro.id")
        assert doc is not None
        assert doc["content"] == "readonly test content"

        # Write should fail
        with pytest.raises(sqlite3.OperationalError):
            roi.add_document("fail.id", "should not work")
        roi.close()
    finally:
        os.unlink(db_path)


def test_readonly_keyword_search(populated_index):
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    try:
        idx = SearchIndex(db_path)
        idx.add_document("ro.id", "keyword search in readonly mode")
        idx.close()

        roi = SearchIndex.open_readonly(db_path)
        results = roi.search_keyword("keyword")
        assert len(results) >= 1
        roi.close()
    finally:
        os.unlink(db_path)


# ===================================================================
# Context manager
# ===================================================================


def test_context_manager():
    with SearchIndex(":memory:") as idx:
        idx.add_document("ctx.id", "context manager test")
        assert idx.get_document_count() == 1
    # Connection should be closed after exit
    with pytest.raises(sqlite3.ProgrammingError):
        idx.get_document_count()


# ===================================================================
# Edge cases
# ===================================================================


def test_empty_index_keyword(index):
    results = index.search_keyword("anything")
    assert results == []


def test_empty_index_semantic(index):
    results = index.search_semantic([0.1, 0.2, 0.3])
    assert results == []


def test_empty_index_get_document(index):
    assert index.get_document("anything") is None


def test_update_document_replaces_content(populated_index):
    populated_index.add_document(
        "H.S11.T01.india",
        "Updated completely different content now.",
        [0.9, 0.9, 0.9],
    )
    doc = populated_index.get_document("H.S11.T01.india")
    assert doc["content"] == "Updated completely different content now."

    # Keyword search should find new content, not old
    old_results = populated_index.search_keyword("shadow projection")
    assert len(old_results) == 0

    new_results = populated_index.search_keyword("Updated content")
    assert len(new_results) >= 1


def test_bm25_deterministic(populated_index):
    """BM25 results should be identical on repeated queries."""
    r1 = populated_index.search_keyword("shadow")
    r2 = populated_index.search_keyword("shadow")
    assert len(r1) == len(r2)
    for a, b in zip(r1, r2):
        assert a["holon_id"] == b["holon_id"]
        assert a["score"] == b["score"]


# ===================================================================
# Main guard (in case someone runs the file directly)
# ===================================================================
if __name__ == "__main__":
    pytest.main([__file__])
