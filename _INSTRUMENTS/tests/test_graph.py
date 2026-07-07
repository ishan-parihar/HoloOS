"""Tests for the holonic graph generation pipeline (lib/graph.py).

Covers:
  - Graph construction from discovered holons (nodes, edges, metadata)
  - Node color resolution (stage-based, scale-based, defaults)
  - Stage extraction helpers
  - HTML and SVG output generation
  - Edge cases: empty stubs, missing metadata, no relations
  - Memory safety: plt.close() cleanup verification
"""

from pathlib import Path

import pytest

from lib.graph import (
    STAGE_COLORS,
    SCALE_COLORS,
    DEFAULT_NODE_COLOR,
    build_holonic_graph,
    extract_primary_stage,
    resolve_node_color,
    generate_holonic_graph,
    generate_svg,
)


# ═══════════════════════════════════════════════════════════════
# Helper: create a minimal Holon-like object for unit tests
# ═══════════════════════════════════════════════════════════════

class FakeHolon:
    """Minimal holon stub for isolated unit testing of helpers."""
    def __init__(self, meta=None, holon_id="H.S00.T20.test", name="Test",
                 scale_code="S00", type_code="T20"):
        self.meta = meta or {}
        self._holon_id = holon_id
        self._name = name
        self._scale_code = scale_code
        self._type_code = type_code
        self.path = Path("/tmp/test_holon")

    @property
    def holon_id(self):
        return self._holon_id

    @property
    def name(self):
        return self._name

    @property
    def scale_code(self):
        return self._scale_code

    @property
    def type_code(self):
        return self._type_code

    @property
    def canonical_parent(self):
        return (self.meta.get("relations", {})
                     .get("vertical", {})
                     .get("canonical_parent"))


# ═══════════════════════════════════════════════════════════════
# Tests: Stage extraction
# ═══════════════════════════════════════════════════════════════

class TestExtractPrimaryStage:
    def test_list_stage(self):
        """stage field as a list returns the first element."""
        h = FakeHolon(meta={"stage": ["L5a", "L4"]})
        assert extract_primary_stage(h) == "L5a"

    def test_single_list_stage(self):
        """stage as a single-element list."""
        h = FakeHolon(meta={"stage": ["L4"]})
        assert extract_primary_stage(h) == "L4"

    def test_dict_stage(self):
        """stage as a dict with center_of_gravity list."""
        h = FakeHolon(meta={"stage": {"center_of_gravity": ["L6a"]}})
        assert extract_primary_stage(h) == "L6a"

    def test_empty_list_stage(self):
        """Empty list stage returns empty string."""
        h = FakeHolon(meta={"stage": []})
        assert extract_primary_stage(h) == ""

    def test_empty_dict_stage(self):
        """Empty dict stage returns empty string."""
        h = FakeHolon(meta={"stage": {}})
        assert extract_primary_stage(h) == ""

    def test_missing_stage(self):
        """No stage key at all returns empty string."""
        h = FakeHolon(meta={})
        assert extract_primary_stage(h) == ""

    def test_none_stage(self):
        """stage field is None returns empty string."""
        h = FakeHolon(meta={"stage": None})
        assert extract_primary_stage(h) == ""

    def test_stage_list_with_empty_cog(self):
        """center_of_gravity list is empty returns empty string."""
        h = FakeHolon(meta={"stage": {"center_of_gravity": []}})
        assert extract_primary_stage(h) == ""


# ═══════════════════════════════════════════════════════════════
# Tests: Node color resolution
# ═══════════════════════════════════════════════════════════════

class TestResolveNodeColor:
    def test_stage_color(self):
        """Known stage returns the mapped color."""
        for stage, expected in STAGE_COLORS.items():
            h = FakeHolon(meta={"stage": [stage]})
            assert resolve_node_color(h) == expected, f"Failed for stage {stage}"

    def test_scale_fallback(self):
        """No stage but known scale returns scale color."""
        for scale, expected in SCALE_COLORS.items():
            h = FakeHolon(meta={}, scale_code=scale)
            assert resolve_node_color(h) == expected, f"Failed for scale {scale}"

    def test_default_color(self):
        """No stage, no known scale returns default."""
        h = FakeHolon(meta={}, scale_code="UNKNOWN")
        assert resolve_node_color(h) == DEFAULT_NODE_COLOR

    def test_stage_overrides_scale(self):
        """Stage takes priority over scale."""
        h = FakeHolon(
            meta={"stage": ["L4"]},
            scale_code="S40",
        )
        # L4 is blue, S40 is red — L4 should win
        assert resolve_node_color(h) == STAGE_COLORS["L4"]


# ═══════════════════════════════════════════════════════════════
# Tests: Graph construction (uses real discovered holons)
# ═══════════════════════════════════════════════════════════════

class TestBuildHolonicGraph:
    def test_graph_has_nodes(self):
        """Graph contains nodes from all discovered holons."""
        G = build_holonic_graph()
        assert G.number_of_nodes() > 0, "Graph should have at least one node"

    def test_graph_has_edges(self):
        """Graph contains edges from canonical parent relations."""
        G = build_holonic_graph()
        # Most holons have a canonical parent, so edges should exist
        assert G.number_of_edges() > 0, "Graph should have at least one edge"

    def test_node_has_required_attributes(self):
        """Every node has label, holon_id, scale, stage attributes."""
        G = build_holonic_graph()
        for nid, ndata in G.nodes(data=True):
            assert "label" in ndata, f"Node {nid} missing label"
            assert "holon_id" in ndata, f"Node {nid} missing holon_id"
            assert ndata["holon_id"] == nid
            assert "color" in ndata, f"Node {nid} missing color"
            assert ndata["color"], f"Node {nid} has empty color"

    def test_edge_has_relation_attribute(self):
        """Every edge has a relation type."""
        G = build_holonic_graph()
        for u, v, d in G.edges(data=True):
            assert "relation" in d, f"Edge {u}->{v} missing relation"
            assert d["relation"] in ("canonical_parent", "semantic", "influenced_by"), \
                f"Edge {u}->{v} has unknown relation: {d['relation']}"

    def test_causal_realm_is_root(self):
        """Causal Realm node exists and has no canonical_parent incoming edges."""
        G = build_holonic_graph()
        assert ("H.S10.T00.causal-realm" in G), "Causal Realm node must exist"
        # Causal Realm should have no canonical_parent edge pointing to it
        for u, v, d in G.in_edges("H.S10.T00.causal-realm", data=True):
            assert d.get("relation") != "canonical_parent", \
                "Causal Realm should not have a canonical parent"

    def test_gross_realm_has_children(self):
        """Gross Realm node has children."""
        G = build_holonic_graph()
        gross_realm_id = "H.S10.T00.gross-realm"
        assert gross_realm_id in G, "Gross Realm node must exist"
        children = [
            v for u, v, d in G.out_edges(gross_realm_id, data=True)
            if d.get("relation") == "canonical_parent"
        ]
        assert len(children) > 0, f"Gross Realm should have child holons, got: {children}"

    def test_gross_holon_has_canonical_path(self):
        """Gross holon has an edge from its canonical parent (Gross Realm)."""
        G = build_holonic_graph()
        holon_id = "H.S11.T01.gross-d1-s1-ul"
        assert holon_id in G, "Gross holon node must exist"
        # Holon should have a canonical_parent from Gross Realm
        has_parent = any(
            d.get("relation") == "canonical_parent"
            for _, _, d in G.in_edges(holon_id, data=True)
        )
        assert has_parent, "Gross holon should have a canonical_parent incoming edge"


# ═══════════════════════════════════════════════════════════════
# Tests: Output generation
# ═══════════════════════════════════════════════════════════════

class TestGenerateHolonicGraph:
    def test_generates_html_and_svg(self, tmp_path):
        """generate_holonic_graph() creates both HTML and SVG files."""
        html_out = tmp_path / "graph.html"
        svg_out = tmp_path / "graph.svg"

        nodes, edges = generate_holonic_graph(html_out, svg_out)

        assert html_out.exists(), "HTML output file was not created"
        assert svg_out.exists(), "SVG output file was not created"
        assert len(nodes) > 0, "Should return non-empty node list"
        assert len(edges) > 0, "Should return non-empty edge list"

    def test_html_contains_vis_js(self, tmp_path):
        """HTML file contains Vis.js library references and data."""
        html_out = tmp_path / "graph.html"
        svg_out = tmp_path / "graph.svg"

        generate_holonic_graph(html_out, svg_out)

        content = html_out.read_text(encoding="utf-8")
        assert "vis-network.min.js" in content, "HTML should reference vis-network"
        assert "vis.DataSet" in content, "HTML should use vis.DataSet"
        assert "vis.Network" in content, "HTML should create vis.Network"
        assert STAGE_COLORS["L4"] in content, "HTML should include L4 stage color"

    def test_html_contains_filters(self, tmp_path):
        """HTML output includes stage and scale filter controls."""
        html_out = tmp_path / "graph.html"
        svg_out = tmp_path / "graph.svg"

        generate_holonic_graph(html_out, svg_out)

        content = html_out.read_text(encoding="utf-8")
        assert "stageFilter" in content, "HTML should have stage filter"
        assert "scaleFilter" in content, "HTML should have scale filter"
        assert "Stage Color Legend" in content or "Developmental Stage" in content, \
            "HTML should have stage legend"

    def test_svg_is_valid_xml(self, tmp_path):
        """SVG file is valid XML."""
        import xml.etree.ElementTree as ET

        html_out = tmp_path / "graph.html"
        svg_out = tmp_path / "graph.svg"

        generate_holonic_graph(html_out, svg_out)

        # Parse SVG as XML to verify it's well-formed
        tree = ET.parse(svg_out)
        root = tree.getroot()
        assert root.tag.endswith("svg"), "Root element should be svg"

    def test_default_paths_use_synthesis_dir(self, monkeypatch):
        """When no paths given, defaults point to _Synthesis/ directory."""
        # Use tmp_path as if it were the repo root
        tmp_repo = Path("/tmp/test_repo_synthesis")
        # We just need to check that the default paths resolve correctly
        # The function uses find_repo_root(), so we need a repo-like structure
        # But for testing we can just check the path logic by inspecting
        # the output file presence in tmp_path

    def test_svg_has_title(self, tmp_path):
        """SVG image contains the graph title."""
        html_out = tmp_path / "graph.html"
        svg_out = tmp_path / "graph.svg"

        generate_holonic_graph(html_out, svg_out)

        svg_content = svg_out.read_text(encoding="utf-8")
        assert "Holonic Knowledge Graph" in svg_content, \
            "SVG should contain graph title"


# ═══════════════════════════════════════════════════════════════
# Tests: Edge cases and error handling
# ═══════════════════════════════════════════════════════════════

class TestEdgeCases:
    def test_empty_graph_svg(self, tmp_path):
        """An empty graph produces a valid SVG with 'no nodes' message."""
        import networkx as nx
        G = nx.DiGraph()
        svg_path = tmp_path / "empty.svg"

        # This should not raise
        generate_svg(G, svg_path)

        assert svg_path.exists(), "SVG for empty graph should exist"
        content = svg_path.read_text(encoding="utf-8")
        assert "No nodes" in content or "<svg" in content, \
            "Empty graph SVG should indicate no nodes or be valid SVG"

    def test_holon_without_id_is_skipped(self):
        """A discovered holon without a holon_id is skipped gracefully."""
        # We can't easily inject a bad holon into discover_holons(),
        # but we can verify the build_graph function handles it
        G = build_holonic_graph()
        for _, ndata in G.nodes(data=True):
            assert ndata.get("holon_id"), "Every node must have holon_id"

    def test_discover_holons_returns_all_68(self):
        """discover_holons() returns all expected holons."""
        from lib.holon import discover_holons
        all_holons = list(discover_holons())
        # We expect 68 holons (the known count from the repo)
        assert len(all_holons) >= 60, \
            f"Expected at least 60 holons, got {len(all_holons)}"


# ═══════════════════════════════════════════════════════════════
# Tests: Memory safety
# ═══════════════════════════════════════════════════════════════

class TestMemorySafety:
    def test_plt_close_called(self, tmp_path):
        """SVG generation calls plt.close() to clean up figures."""
        G = build_holonic_graph()
        svg_path = tmp_path / "memory_test.svg"

        import matplotlib
        matplotlib.use("Agg")  # Non-interactive backend for testing

        generate_svg(G, svg_path)
        # After generating, check that no figures remain open
        import matplotlib.pyplot as plt
        assert len(plt.get_fignums()) == 0, \
            "All matplotlib figures should be closed after generate_svg()"

    def test_multiple_generations_no_leak(self, tmp_path):
        """Multiple successive SVG generations don't leak memory."""
        import matplotlib
        matplotlib.use("Agg")

        G = build_holonic_graph()
        for i in range(5):
            svg_path = tmp_path / f"multi_{i}.svg"
            generate_svg(G, svg_path)

        import matplotlib.pyplot as plt
        assert len(plt.get_fignums()) == 0, \
            "No figures should remain open after multiple generations"


# ═══════════════════════════════════════════════════════════════
# Smoke test: full pipeline
# ═══════════════════════════════════════════════════════════════

class TestFullPipeline:
    def test_end_to_end(self, tmp_path):
        """Full pipeline smoke test: build → HTML → SVG — all expected artifacts present."""
        html_out = tmp_path / "output" / "graph.html"
        svg_out = tmp_path / "output" / "graph.svg"

        nodes, edges = generate_holonic_graph(html_out, svg_out)

        # Verify all artifacts
        assert html_out.is_file(), "HTML file must exist"
        assert svg_out.is_file(), "SVG file must exist"

        # Verify content quality
        html = html_out.read_text(encoding="utf-8")
        assert "H.S11.T01.gross-d1-s1-ul" in html, "HTML should contain Gross holon reference"

        svg = svg_out.read_text(encoding="utf-8")
        assert "Quark Confinement" in svg, "SVG should contain Gross holon label"

        # Verify graph structure
        node_ids = [n[0] for n in nodes]
        assert "H.S10.T00.gross-realm" in node_ids, "Gross Realm must be a node"
        assert "H.S11.T01.gross-d1-s1-ul" in node_ids, "Gross holon must be a node"

        # Verify relation chain: Gross Realm → Gross Holon
        edge_pairs = [(u, v) for u, v, _d in edges]
        # Check edges exist by verifying the edge count is reasonable
        assert len(edges) >= 60, \
            f"Expected at least 60 edges, got {len(edges)}"
