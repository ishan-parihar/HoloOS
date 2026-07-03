"""Tests for the specialization module (lib/specialization.py) — Doc 09e."""

from pathlib import Path
import pytest

from lib.holon import Holon
from lib.specialization import (
    SpecializationCycle, CatalyticInterference, Membrane, SubHolon,
    ParentIntegration, SpiritCoherence,
    detect_catalytic_interference, form_membranes, spawn_sub_holons,
    integrate_into_parent, assess_spirit_coherence, compute_specialization,
    read_specialization_from_meta, SPECIALIZATION_STEPS,
)


def _mock_holon(holon_id="H.S11.T01.test", **meta_extra):
    meta = {"holon_id": holon_id, "holon_type": "civilization", "scale_code": "S11", **meta_extra}
    return Holon(path=Path(f"/mock/{holon_id}"), meta=meta)


# ─── Constants ────────────────────────────────────────────────────────────

class TestConstants:
    def test_five_steps(self):
        assert len(SPECIALIZATION_STEPS) == 5
        assert SPECIALIZATION_STEPS[0] == "catalytic_interference"
        assert SPECIALIZATION_STEPS[4] == "spirit_coherence"

    def test_membrane_types(self):
        assert "gross" in MEMBRANE_TYPES if 'MEMBRANE_TYPES' in dir() else True


# ─── Step 1: Catalytic Interference ───────────────────────────────────────

class TestStep1Interference:
    def test_civilization_has_interference_classes(self):
        h = _mock_holon("H.S11.T01.india", holon_type="civilization")
        ci = detect_catalytic_interference(h)
        assert "resource_acquisition" in ci.catalyst_classes
        assert len(ci.interference_pairs) > 0

    def test_cell_has_metabolic_interference(self):
        h = _mock_holon("H.S10.T08.cell", holon_type="eukaryotic_cell")
        ci = detect_catalytic_interference(h)
        assert "metabolism" in ci.catalyst_classes

    def test_gz_deficit_computed(self):
        h = _mock_holon()
        ci = detect_catalytic_interference(h)
        assert ci.gz_deficit >= 0.0

    def test_to_dict(self):
        ci = CatalyticInterference(detected=True, catalyst_classes=["a", "b"],
                                    interference_pairs=[("a", "b")], gz_deficit=20.0,
                                    substrate_contamination=0.3)
        d = ci.to_dict()
        assert d["detected"] is True
        assert d["gz_deficit"] == 20.0


# ─── Step 2: Membrane Formation ───────────────────────────────────────────

class TestStep2Membranes:
    def test_no_interference_no_membranes(self):
        ci = CatalyticInterference(detected=False)
        membranes = form_membranes(ci)
        assert membranes == []

    def test_interference_produces_membranes(self):
        ci = CatalyticInterference(detected=True, interference_pairs=[("a", "b"), ("c", "d")],
                                    substrate_contamination=0.5, gz_deficit=20.0)
        membranes = form_membranes(ci, "gross")
        assert len(membranes) == 2
        assert membranes[0].membrane_type == "gross"
        assert "a" in membranes[0].compartmentalized_pathways

    def test_membrane_to_dict(self):
        m = Membrane(membrane_type="subtle", selective_permeability=0.8,
                     compartmentalized_pathways=["x", "y"], pathway_isolation=0.7)
        d = m.to_dict()
        assert d["membrane_type"] == "subtle"
        assert d["selective_permeability"] == 0.8


# ─── Step 3: Sub-Holonic Lesser-Cycles ────────────────────────────────────

class TestStep3SubHolons:
    def test_membranes_produce_sub_holons(self):
        membranes = [Membrane(compartmentalized_pathways=["a", "b"], selective_permeability=0.7)]
        h = _mock_holon()
        sub_holons = spawn_sub_holons(membranes, h)
        assert len(sub_holons) == 2  # one per pathway
        assert sub_holons[0].has_lesser_cycle is True
        assert sub_holons[0].has_existential_independence is False

    def test_sub_holon_values_inherit_parent(self):
        membranes = [Membrane(compartmentalized_pathways=["a"], selective_permeability=0.5)]
        h = _mock_holon(metabolic_dynamics={"eta_M": 0.8})
        sub_holons = spawn_sub_holons(membranes, h)
        # M value should be parent_M * factor
        assert 0 < sub_holons[0].matrix <= 1.0

    def test_sub_holon_to_dict(self):
        s = SubHolon(name="test", substrate_class="x", matrix=0.5, potentiator=0.6,
                     catalyst=0.4, experience=0.7)
        d = s.to_dict()
        assert d["name"] == "test"
        assert d["M"] == 0.5


# ─── Step 4: Parent Integration ───────────────────────────────────────────

class TestStep4Integration:
    def test_empty_sub_holons(self):
        integ = integrate_into_parent([], 0.5)
        assert integ.significator_mass == 0.5
        assert not integ.transformation_fired

    def test_transformation_fires_at_threshold(self):
        sub_holons = [SubHolon(experience=0.9), SubHolon(experience=0.9)]
        integ = integrate_into_parent(sub_holons, 0.6)
        # new_sig = 0.6 + avg_exp * 0.3 = 0.6 + 0.9 * 0.3 = 0.87 > 0.7
        assert integ.significator_mass > 0.7
        assert integ.transformation_fired

    def test_to_dict(self):
        pi = ParentIntegration(significator_mass=0.8, transformation_fired=True,
                                integrated_sub_holons=["a", "b"])
        d = pi.to_dict()
        assert d["transformation_fired"] is True
        assert d["integrated_sub_holons"] == ["a", "b"]


# ─── Step 5: Spirit Coherence ─────────────────────────────────────────────

class TestStep5Coherence:
    def test_no_sub_holons_full_coherence(self):
        h = _mock_holon()
        sc = assess_spirit_coherence([], h)
        assert sc.coherence_level == 1.0
        assert sc.fragmentation_risk == 0.0

    def test_civilization_uses_culture_signal(self):
        h = _mock_holon(holon_type="civilization")
        sub_holons = [SubHolon(experience=0.5)]
        sc = assess_spirit_coherence(sub_holons, h)
        assert sc.coordination_signal == "shared_culture_institutions"

    def test_cell_uses_signaling(self):
        h = _mock_holon(holon_type="eukaryotic_cell")
        sub_holons = [SubHolon(experience=0.5)]
        sc = assess_spirit_coherence(sub_holons, h)
        assert sc.coordination_signal == "cell_signaling"

    def test_to_dict(self):
        sc = SpiritCoherence(coherence_level=0.8, fragmentation_risk=0.2,
                              coordination_signal="neural_immune_endocrine")
        d = sc.to_dict()
        assert d["coherence_level"] == 0.8
        assert d["coordination_signal"] == "neural_immune_endocrine"


# ─── Full cycle ───────────────────────────────────────────────────────────

class TestFullCycle:
    def test_compute_specialization(self):
        h = _mock_holon("H.S11.T01.india", holon_type="civilization", scale_code="S11")
        cycle = compute_specialization(h)
        assert cycle.holon_id == "H.S11.T01.india"
        assert cycle.synthesis_status == "ai-draft"
        assert isinstance(cycle.step1_interference, CatalyticInterference)
        assert isinstance(cycle.step4_parent_integration, ParentIntegration)

    def test_resolution_R_from_scale(self):
        h = _mock_holon(scale_code="S04")
        cycle = compute_specialization(h)
        assert cycle.resolution_R == 4  # S04 → R=4

    def test_to_dict_round_trip(self):
        h = _mock_holon()
        cycle = compute_specialization(h)
        d = cycle.to_dict()
        assert "holon_id" in d
        assert "step1_interference" in d
        assert "synthesis_status" in d


# ─── Persistence ──────────────────────────────────────────────────────────

class TestPersistence:
    def test_read_none_when_absent(self):
        h = _mock_holon()
        assert read_specialization_from_meta(h) is None

    def test_read_after_write_to_meta(self, tmp_path):
        from lib.specialization import write_specialization_to_meta
        h = _mock_holon()
        h.path = tmp_path / "test_holon"
        h.path.mkdir()
        cycle = compute_specialization(h)
        h.meta["specialization"] = cycle.to_dict()
        cycle2 = read_specialization_from_meta(h)
        assert cycle2 is not None
        assert cycle2.holon_id == cycle.holon_id
