"""Tests for the validation_gate module (lib/validation_gate.py) — 5-gate validation."""

import pytest

from lib.validation_gate import (
    GateResult, ValidationReport,
    gate1_grounding_check, gate2_failure_mode_check, gate3_joint_validation,
    gate4_cosmological_scope_check, gate5_provenance_completeness,
    validate_synthesis, can_elevate,
    ANCHOR_DOCS, FAILURE_MODES, VALID_ELEVATIONS,
)


# ─── Gate 1: Grounding check ──────────────────────────────────────────────

class TestGate1Grounding:
    def test_passes_with_canonical_anchor(self):
        prov = {"anchor": {"docs": ["06", "07"]}}
        r = gate1_grounding_check(prov)
        assert r.passed
        assert not r.blocked

    def test_blocks_without_anchor(self):
        prov = {"anchor": {"docs": ["10"]}}  # Doc 10 is canonical but NOT the anchor
        r = gate1_grounding_check(prov)
        assert not r.passed
        assert r.blocked

    def test_blocks_with_empty_docs(self):
        prov = {"anchor": {"docs": []}}
        r = gate1_grounding_check(prov)
        assert not r.passed
        assert r.blocked

    def test_blocks_with_missing_anchor(self):
        prov = {}
        r = gate1_grounding_check(prov)
        assert not r.passed
        assert r.blocked


# ─── Gate 2: Failure-mode check ───────────────────────────────────────────

class TestGate2FailureModes:
    def test_passes_with_clean_synthesis(self):
        prov = {"anchor": {"docs": ["06"]}, "derivation": {"derivation_pattern": "structural-mirroring"}}
        r = gate2_failure_mode_check(prov, "Clean synthesis with no issues.")
        assert r.passed

    def test_flags_borrowed_rigor(self):
        prov = {"anchor": {"docs": ["06"]}, "derivation": {"derivation_pattern": "none"}}
        r = gate2_failure_mode_check(prov, "The formula ∫ f(x)dx shows the relationship.")
        assert not r.passed
        assert "borrowed_rigor" in r.reason

    def test_flags_humanistic_reduction(self):
        prov = {"anchor": {"docs": ["06"]}, "derivation": {"derivation_pattern": "structural-mirroring"}}
        r = gate2_failure_mode_check(prov, "This trauma reflects the ego's fragility.")
        assert not r.passed
        assert "humanistic_reduction" in r.reason

    def test_red_team_prompt_generated(self):
        prov = {"anchor": {"docs": ["06"]}, "derivation": {"derivation_pattern": "structural-mirroring"}}
        r = gate2_failure_mode_check(prov, "Some synthesis text.")
        assert r.details.get("red_team_prompt") is not None


# ─── Gate 3: Joint validation ─────────────────────────────────────────────

class TestGate3JointValidation:
    def test_passes_no_joints(self):
        prov = {"derivation": {"open_joints_inherited": [], "open_joints_introduced": []}}
        r = gate3_joint_validation(prov)
        assert r.passed

    def test_blocks_introduced_joints(self):
        prov = {"derivation": {"open_joints_inherited": [], "open_joints_introduced": ["J-NEW"]}}
        r = gate3_joint_validation(prov)
        assert not r.passed
        assert r.blocked

    def test_blocks_canonical_on_hypothesis(self):
        prov = {
            "derivation": {"open_joints_inherited": ["J1"], "open_joints_introduced": []},
            "validation": {"status": "canonical"},
        }
        r = gate3_joint_validation(prov)
        assert not r.passed
        assert r.blocked

    def test_passes_hypothesis_on_hypothesis(self):
        prov = {
            "derivation": {"open_joints_inherited": ["J1"], "open_joints_introduced": []},
            "validation": {"status": "canonical-hypothesis"},
        }
        r = gate3_joint_validation(prov)
        assert r.passed


# ─── Gate 4: Cosmological scope ───────────────────────────────────────────

class TestGate4CosmologicalScope:
    def test_passes_no_invariant(self):
        prov = {"derivation": {"invariant_claimed": ""}, "witnesses": []}
        r = gate4_cosmological_scope_check(prov)
        assert r.passed

    def test_blocks_single_scale(self):
        prov = {
            "derivation": {"invariant_claimed": "scale-free pattern"},
            "witnesses": [{"scale": "S11"}, {"scale": "S11"}],
        }
        r = gate4_cosmological_scope_check(prov)
        assert not r.passed
        assert r.blocked

    def test_passes_multi_scale(self):
        prov = {
            "derivation": {"invariant_claimed": "scale-free pattern"},
            "witnesses": [{"scale": "S11"}, {"scale": "S40"}],
        }
        r = gate4_cosmological_scope_check(prov)
        assert r.passed


# ─── Gate 5: Provenance completeness ──────────────────────────────────────

class TestGate5Provenance:
    def _complete_provenance(self):
        return {
            "anchor": {"docs": ["06"], "derivation_pattern": "structural-mirroring"},
            "witnesses": [{"holon_id": "H.S11.T01.a", "evidence_paths": ["e.md"],
                           "grounding_status": "canonical"}],
            "derivation": {"pattern": "type-homology"},
            "agent": {"name": "test"},
        }

    def test_passes_complete(self):
        r = gate5_provenance_completeness(self._complete_provenance())
        assert r.passed

    def test_blocks_missing_anchor(self):
        prov = self._complete_provenance()
        prov["anchor"] = {}
        r = gate5_provenance_completeness(prov)
        assert not r.passed
        assert r.blocked

    def test_blocks_missing_witnesses(self):
        prov = self._complete_provenance()
        prov["witnesses"] = []
        r = gate5_provenance_completeness(prov)
        assert not r.passed

    def test_blocks_missing_agent(self):
        prov = self._complete_provenance()
        prov["agent"] = {}
        r = gate5_provenance_completeness(prov)
        assert not r.passed


# ─── Full validation ──────────────────────────────────────────────────────

class TestFullValidation:
    def _valid_provenance(self):
        return {
            "anchor": {"docs": ["06", "07"], "derivation_pattern": "structural-mirroring"},
            "witnesses": [
                {"holon_id": "H.S11.T01.a", "scale": "S11", "evidence_paths": ["e1.md"],
                 "grounding_status": "canonical", "contribution": "basin"},
                {"holon_id": "H.S40.T13.b", "scale": "S40", "evidence_paths": ["e2.md"],
                 "grounding_status": "canonical", "contribution": "basin"},
            ],
            "derivation": {"pattern": "type-homology", "invariant_claimed": "scale-free basin",
                           "open_joints_inherited": [], "open_joints_introduced": []},
            "agent": {"name": "test-agent"},
        }

    def test_all_pass(self):
        report = validate_synthesis("test-001", self._valid_provenance(), "Clean synthesis.")
        assert report.overall_status == "passed"
        assert report.can_elevate_to == "ai-draft"
        assert len(report.gates) == 5

    def test_blocks_on_grounding_failure(self):
        prov = self._valid_provenance()
        prov["anchor"]["docs"] = ["10"]  # not an anchor doc
        report = validate_synthesis("test-002", prov, "text")
        assert report.overall_status == "blocked"

    def test_blocks_on_scope_failure(self):
        prov = self._valid_provenance()
        for w in prov["witnesses"]:
            w["scale"] = "S11"  # single scale
        report = validate_synthesis("test-003", prov, "text")
        assert report.overall_status == "blocked"


# ─── Elevation ────────────────────────────────────────────────────────────

class TestElevation:
    def test_valid_transition(self):
        ok, _ = can_elevate("ai-draft", "canonical-hypothesis")
        assert ok

    def test_invalid_transition(self):
        ok, _ = can_elevate("canonical", "ai-draft")
        assert not ok

    def test_canonical_requires_passed_validation(self):
        from lib.validation_gate import ValidationReport, GateResult
        report = ValidationReport(overall_status="blocked", gates=[
            GateResult(gate="g1", passed=False, blocked=True)])
        ok, reason = can_elevate("canonical-hypothesis", "canonical", report)
        assert not ok
        assert "blocked" in reason.lower()
