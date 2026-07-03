"""Tests for the agent_api module (lib/agent_api.py) — HoloOS façade."""

from pathlib import Path
import pytest

from lib.holon import Holon
from lib.agent_api import HoloOS, HolonRef, ContextPack


def _mock_holon(holon_id="H.S11.T01.test", **meta_extra):
    meta = {"holon_id": holon_id, "holon_type": "civilization", **meta_extra}
    return Holon(path=Path(f"/mock/{holon_id}"), meta=meta)


# ─── HolonRef ─────────────────────────────────────────────────────────────

class TestHolonRef:
    def test_from_holon(self):
        h = _mock_holon("H.S11.T01.india", name="India",
                         attractor_field={"type_class": "sharer-sto"})
        ref = HolonRef.from_holon(h)
        assert ref.holon_id == "H.S11.T01.india"
        assert ref.name == "India"
        assert ref.type_class == "sharer-sto"

    def test_to_dict(self):
        ref = HolonRef(holon_id="H.S11.T01.test", name="Test")
        d = ref.to_dict()
        assert d["holon_id"] == "H.S11.T01.test"
        assert d["name"] == "Test"


# ─── ContextPack ──────────────────────────────────────────────────────────

class TestContextPack:
    def test_default(self):
        pack = ContextPack()
        assert pack.intra == {}
        assert pack.inter == {}
        assert pack.extra == {}

    def test_to_prompt_block_has_status(self):
        pack = ContextPack(holon_id="H.S11.T01.test", synthesis_status="ai-draft",
                            grounding={"epistemology_status": "grounded"})
        block = pack.to_prompt_block()
        assert "[status: ai-draft]" in block
        assert "H.S11.T01.test" in block

    def test_to_prompt_block_includes_attractor(self):
        pack = ContextPack(holon_id="H.S11.T01.test", synthesis_status="canonical-hypothesis",
                            intra={"attractor_field": {
                                "synthesis_status": "canonical-hypothesis",
                                "A_M": {"magnitude": 0.7, "sign": 1},
                                "A_P": {"magnitude": 0.6, "sign": 0},
                                "A_G": {"magnitude": 0.5, "polarity": "STO"},
                                "pi": 0.5,
                                "type_class": "weak-donor-sto",
                            }})
        block = pack.to_prompt_block()
        assert "Intra-holonic" in block
        assert "A_M" in block
        assert "weak-donor-sto" in block


# ─── HoloOS façade ────────────────────────────────────────────────────────

class TestHoloOSFacade:
    def test_get_nonexistent(self):
        holo = HoloOS()
        assert holo.get("H.S99.T99.nonexistent") is None

    def test_find_empty(self):
        holo = HoloOS()
        results = holo.find(limit=5)
        assert isinstance(results, list)

    def test_aggregate_no_matches(self):
        holo = HoloOS()
        result = holo.aggregate(type_class="nonexistent")
        assert result["total"] == 0
        assert "by_domain" in result

    def test_basin_empty(self):
        holo = HoloOS()
        result = holo.basin("nonexistent")
        assert result == []

    def test_attractor_field_nonexistent(self):
        holo = HoloOS()
        assert holo.attractor_field("H.S99.T99.nonexistent") is None

    def test_resonance_nonexistent(self):
        holo = HoloOS()
        assert holo.resonance("H.S99.T99.a", "H.S99.T99.b") is None

    def test_health_nonexistent(self):
        holo = HoloOS()
        assert holo.health("H.S99.T99.nonexistent") is None

    def test_provenance_nonexistent(self):
        holo = HoloOS()
        assert holo.provenance("H.S99.T99.nonexistent") == []

    def test_fetch_context_not_found(self):
        holo = HoloOS()
        pack = holo.fetch_context("H.S99.T99.nonexistent")
        assert pack.synthesis_status == "not-found"


# ─── Submit/Validate/Elevate (Phase 4) ────────────────────────────────────

class TestSynthesisSubmission:
    def test_submit_minimal(self, tmp_path, monkeypatch):
        """Test that submit_synthesis writes files and returns validation."""
        # Monkeypatch find_repo_root in the paths module (which agent_api imports lazily)
        from lib import paths
        monkeypatch.setattr(paths, "find_repo_root", lambda: tmp_path)

        holo = HoloOS()
        provenance = {
            "anchor": {"docs": ["06", "07"], "derivation_pattern": "structural-mirroring"},
            "witnesses": [{"holon_id": "H.S11.T01.a", "evidence_paths": ["ev.md"],
                           "grounding_status": "canonical", "scale": "S11"}],
            "derivation": {"pattern": "type-homology",
                           "invariant_claimed": "test invariant",
                           "open_joints_inherited": [],
                           "open_joints_introduced": []},
            "agent": {"name": "test-agent"},
        }
        result = holo.submit_synthesis("test-synth-001", "Test synthesis content.", provenance)
        assert result["synthesis_id"] == "test-synth-001"
        assert "validation_report" in result
        # Files should exist
        assert (tmp_path / "_Synthesis" / "_Agent_Drafts" / "test-synth-001.md").exists()
        assert (tmp_path / "_Synthesis" / "_Agent_Drafts" / "test-synth-001_provenance.yaml").exists()

    def test_validate_nonexistent(self):
        holo = HoloOS()
        # Should return None if synthesis doesn't exist
        result = holo.validate("nonexistent-synth")
        # Will attempt to read; may return None or error dict
        assert result is None or "error" in result or "overall_status" in result

    def test_elevate_invalid_transition(self):
        holo = HoloOS()
        result = holo.elevate("test", "ai-draft", current_status="canonical")
        assert result["can_elevate"] is False

    def test_elevate_valid_transition(self):
        holo = HoloOS()
        result = holo.elevate("test", "canonical-hypothesis", current_status="ai-draft")
        assert result["can_elevate"] is True
        assert "Human authorization required" in result["note"]
