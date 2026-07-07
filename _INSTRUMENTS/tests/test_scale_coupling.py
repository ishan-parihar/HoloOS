"""Tests for scale-coupling context resolution (vertical inheritance/aggregation) and Layer 16 unified-understanding."""

from pathlib import Path
from lib.holon import Holon
from lib.synthesis import (
    resolve_output_paths,
    collect_scale_coupled_context,
)
from lib.paths import find_repo_root


class TestLayer16OutputPaths:
    """resolve_output_paths must correctly resolve unified-understanding layer targets."""

    def _holon_under_repo(self, suffix):

        real_repo = find_repo_root()
        mock_dir = real_repo / "_INSTRUMENTS" / "tests" / suffix
        mock_dir.mkdir(parents=True, exist_ok=True)
        return mock_dir

    def test_unified_understanding_output_resolves_single_path(self):
        child_meta = {
            "holon_id": "H.S40.T13.modi",
            "slug": "modi",
            "name": "Narendra Modi",
            "relations": {"vertical": {"canonical_parent": "H.S11.T01.india"}},
        }
        path = self._holon_under_repo("mock_modi")
        holon = Holon(path=path, meta=child_meta)
        outputs = resolve_output_paths(holon, "unified-understanding")
        assert len(outputs) == 1
        assert "_INTEGRATIVE_UNIFIED_UNDERSTANDING.md" in outputs[0]["path"]

    def test_unified_understanding_includes_description(self):
        child_meta = {
            "holon_id": "H.S40.T13.modi",
            "relations": {"vertical": {"canonical_parent": "H.S11.T01.india"}},
        }
        path = self._holon_under_repo("mock_modi_desc")
        holon = Holon(path=path, meta=child_meta)
        outputs = resolve_output_paths(holon, "unified-understanding")
        assert len(outputs) == 1
        desc = outputs[0]["description"]
        assert "scale-coupling" in desc.lower() or "unified" in desc.lower()


class TestScaleCoupledContext:
    """collect_scale_coupled_context must resolve parent LL/LR and child UL/UR context."""

    def test_parent_context_resolved_when_parent_found(self, monkeypatch):
        parent_path = Path("/mock/india")
        child_path = Path("/mock/modi")

        parent_meta = {
            "holon_id": "H.S11.T01.india",
            "name": "India",
            "scale_code": "S11",
            "relations": {"vertical": {"canonical_parent": None}},
        }
        child_meta = {
            "holon_id": "H.S40.T13.modi",
            "name": "Narendra Modi",
            "scale_code": "S40",
            "relations": {"vertical": {"canonical_parent": "H.S11.T01.india"}},
        }

        parent_holon = Holon(path=parent_path, meta=parent_meta)
        child_holon = Holon(path=child_path, meta=child_meta)

        def mock_find(id_):
            if id_ == "H.S11.T01.india":
                return parent_holon
            return None

        def mock_discover():
            yield parent_holon
            yield child_holon

        monkeypatch.setattr("lib.synthesis.find_holon_by_id", mock_find)
        monkeypatch.setattr("lib.synthesis.discover_holons", mock_discover)

        ctx = collect_scale_coupled_context(child_holon)
        assert ctx["holon_id"] == "H.S40.T13.modi"
        # parent_context mentions super-holon name or default message
        assert "No parent context" not in ctx["parent_context"]

    def test_no_parent_fallback_message(self):
        root_meta = {
            "holon_id": "H.S03.T12.earth",
            "name": "Earth",
            "scale_code": "S03",
            "relations": {"vertical": {"canonical_parent": None}},
        }
        root_holon = Holon(path=Path("/mock/earth"), meta=root_meta)
        ctx = collect_scale_coupled_context(root_holon)
        assert "No parent context" in ctx["parent_context"]

    def test_children_resolved_as_constituents(self, monkeypatch):
        parent_path = Path("/mock/india")
        child_path = Path("/mock/modi")

        parent_meta = {
            "holon_id": "H.S11.T01.india",
            "name": "India",
            "scale_code": "S11",
            "relations": {"vertical": {"canonical_parent": None}},
        }
        child_meta = {
            "holon_id": "H.S40.T13.modi",
            "name": "Narendra Modi",
            "scale_code": "S40",
            "relations": {"vertical": {"canonical_parent": "H.S11.T01.india"}},
        }

        parent_holon = Holon(path=parent_path, meta=parent_meta)
        child_holon = Holon(path=child_path, meta=child_meta)

        def mock_find(id_):
            if id_ == "H.S11.T01.india":
                return parent_holon
            return None

        def mock_discover():
            yield parent_holon
            yield child_holon

        monkeypatch.setattr("lib.synthesis.find_holon_by_id", mock_find)
        monkeypatch.setattr("lib.synthesis.discover_holons", mock_discover)

        ctx = collect_scale_coupled_context(parent_holon)
        assert "No child constituent" not in ctx["constituent_context"]
        assert "Narendra Modi" in ctx["constituent_context"]
