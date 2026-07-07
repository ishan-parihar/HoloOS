"""Tests for the query_graph module (lib/query_graph.py)."""

from pathlib import Path
import pytest

from lib.holon import Holon
from lib.query_graph import QueryBuilder, Subgraph, Edge, compute_resonance_edges


# ─── Edge ─────────────────────────────────────────────────────────────────

class TestEdge:
    def test_construction(self):
        e = Edge(source="a", target="b", edge_type="bridge", weight=0.7)
        assert e.source == "a"
        assert e.target == "b"
        assert e.edge_type == "bridge"
        assert e.weight == 0.7

    def test_to_dict(self):
        e = Edge(source="a", target="b", edge_type="resonance", weight=0.5,
                 metadata={"R": 0.5})
        d = e.to_dict()
        assert d["source"] == "a"
        assert d["metadata"]["R"] == 0.5


# ─── Subgraph ─────────────────────────────────────────────────────────────

class TestSubgraph:
    def test_default_empty(self):
        sg = Subgraph()
        assert sg.nodes == []
        assert sg.edges == []
        assert sg.paths == {}

    def test_to_dict(self):
        sg = Subgraph(start="H.S11.T01.test", nodes=[], edges=[],
                      paths={"H.S11.T01.test": ["H.S11.T01.test"]},
                      hop_distances={"H.S11.T01.test": 0})
        d = sg.to_dict()
        assert d["start"] == "H.S11.T01.test"
        assert d["node_count"] == 0
        assert d["edge_count"] == 0


# ─── QueryBuilder ─────────────────────────────────────────────────────────

class TestQueryBuilder:
    def test_empty_start_returns_empty(self):
        sg = QueryBuilder().execute()
        assert len(sg.nodes) == 0
        assert sg.start == ""

    def test_nonexistent_start(self):
        sg = QueryBuilder().start_at("H.S99.T99.nonexistent").hop(2).execute()
        assert len(sg.nodes) == 0

    def test_fluent_chaining(self):
        qb = QueryBuilder().start_at("H.S11.T01.test").hop(3).edge_type("bridge")
        assert qb._start_ids == ["H.S11.T01.test"]
        assert qb._max_hops == 3
        assert "bridge" in qb._edge_types

    def test_scale_filter(self):
        qb = QueryBuilder().start_at("H.S11.T01.test").scale("S11").scale(["S40", "S80"])
        assert "S11" in qb._scales
        assert "S40" in qb._scales
        assert "S80" in qb._scales

    def test_canonical_only_flag(self):
        qb = QueryBuilder().start_at("H.S11.T01.test").canonical_only()
        assert qb._canonical_only is True

    def test_same_basin_flag(self):
        qb = QueryBuilder().start_at("H.S11.T01.test").same_basin()
        assert qb._same_basin is True

    def test_include_self_default_false(self):
        qb = QueryBuilder().start_at("H.S11.T01.test")
        assert qb._include_self is False

    def test_limit(self):
        qb = QueryBuilder().start_at("H.S11.T01.test").limit(10)
        assert qb._limit == 10


# ─── Resonance edges ──────────────────────────────────────────────────────

class TestResonanceEdges:
    def test_empty_repo(self):
        # No holons in test repo → empty result
        edges = compute_resonance_edges(threshold=0.5)
        assert isinstance(edges, list)

    def test_threshold_filter(self):
        # Higher threshold → fewer edges
        low = compute_resonance_edges(threshold=0.0, limit=100)
        high = compute_resonance_edges(threshold=0.9, limit=100)
        assert len(high) <= len(low)
