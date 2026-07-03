"""Tests for the exploration engine, ray_center, shadow, and involution modules."""

from pathlib import Path
import pytest

from lib.holon import Holon
from lib.exploration import HolographicExplorer, render_toon, ExplorationResult
from lib.ray_center import compute_ray_center, RayCenterState, RAY_TO_DENSITY, DENSITY_TO_RAY, TRANSMUTATION_PHASES
from lib.shadow import compute_shadow, ShadowConfig
from lib.involution import compute_involution, InvolutionGround, PRIOR_OCTAVES, SUBSTRATE_LAYERS


def _mock_holon(**meta_extra):
    meta = {"holon_id": "H.S11.T01.test", "holon_type": "civilization", "scale_code": "S11",
            "name": "Test", **meta_extra}
    return Holon(path=Path("/mock/h"), meta=meta)


# ─── Ray Center ───────────────────────────────────────────────────────────

class TestRayCenter:
    def test_density_from_scale(self):
        h = _mock_holon(scale_code="S04")
        rc = compute_ray_center(h)
        assert rc.density == 2  # S04 → D2
        assert rc.ray == "Orange"

    def test_d3_default(self):
        h = _mock_holon()
        rc = compute_ray_center(h)
        assert rc.density == 3
        assert rc.ray == "Yellow"

    def test_crystallization_from_gz(self):
        h = _mock_holon(metabolic_dynamics={"eta_M": 0.9, "eta_P": 0.9})
        rc = compute_ray_center(h)
        assert 0 <= rc.crystallization <= 1.0

    def test_transmutation_phase(self):
        h = _mock_holon()
        rc = compute_ray_center(h)
        assert rc.transmutation_phase in TRANSMUTATION_PHASES

    def test_veil_status_active_at_d3(self):
        h = _mock_holon()
        rc = compute_ray_center(h)
        assert rc.veil_status == "active"

    def test_to_dict_round_trip(self):
        rc = compute_ray_center(_mock_holon())
        d = rc.to_dict()
        rc2 = RayCenterState.from_dict(d)
        assert rc2.density == rc.density
        assert rc2.ray == rc.ray


# ─── Shadow ───────────────────────────────────────────────────────────────

class TestShadow:
    def test_default_balanced(self):
        h = _mock_holon()
        sc = compute_shadow(h)
        assert sc.dark_sign == 0
        assert sc.golden_sign == 0
        assert sc.valence_type == "sharer"

    def test_dark_addiction_donor(self):
        h = _mock_holon(drives_and_shadows={"dark": {"addiction": 0.7, "allergy": 0.1}})
        sc = compute_shadow(h)
        assert sc.dark_sign == 1
        assert sc.a_m_sign == 1

    def test_dark_allergy_acceptor(self):
        h = _mock_holon(drives_and_shadows={"dark": {"addiction": 0.1, "allergy": 0.7}})
        sc = compute_shadow(h)
        assert sc.dark_sign == -1
        assert sc.a_m_sign == -1

    def test_golden_addiction_donor(self):
        h = _mock_holon(drives_and_shadows={"golden": {"addiction": 0.6, "allergy": 0.1}})
        sc = compute_shadow(h)
        assert sc.golden_sign == 1
        assert sc.a_p_sign == 1

    def test_specialization_trigger(self):
        h = _mock_holon(drives_and_shadows={"dark": {"addiction": 0.8, "allergy": 0.1}})
        sc = compute_shadow(h)
        assert sc.specialization_trigger == "high"

    def test_to_dict_round_trip(self):
        sc = compute_shadow(_mock_holon())
        d = sc.to_dict()
        sc2 = ShadowConfig.from_dict(d)
        assert sc2.dark_sign == sc.dark_sign


# ─── Involution ───────────────────────────────────────────────────────────

class TestInvolution:
    def test_d3_has_3_layers(self):
        h = _mock_holon()
        inv = compute_involution(h)
        assert inv.holonic_density == 3
        assert len(inv.substrate_layers) == 3

    def test_d1_has_1_layer(self):
        h = _mock_holon(scale_code="S02")
        inv = compute_involution(h)
        assert inv.holonic_density == 1
        assert len(inv.substrate_layers) == 1

    def test_prior_octaves_count(self):
        h = _mock_holon()
        inv = compute_involution(h)
        assert len(inv.prior_octaves) == 4

    def test_veil_active_at_d3(self):
        h = _mock_holon()
        inv = compute_involution(h)
        assert inv.veil_status == "active"

    def test_to_dict_round_trip(self):
        inv = compute_involution(_mock_holon())
        d = inv.to_dict()
        inv2 = InvolutionGround.from_dict(d)
        assert inv2.holonic_density == inv.holonic_density


# ─── Exploration Engine ───────────────────────────────────────────────────

class TestExploration:
    def test_not_found(self):
        explorer = HolographicExplorer()
        result = explorer.explore("H.S99.T99.nonexistent")
        assert "error" in result.metadata

    def test_focal_built_directly(self):
        """Test focal building bypassing find_holon_by_id."""
        h = _mock_holon(attractor_field={"pi": 0.3, "type_class": "weak-donor-sto",
                                          "A_M": {"magnitude": 0.7, "sign": 0},
                                          "A_P": {"magnitude": 0.6, "sign": 0},
                                          "A_G": {"magnitude": 0.65, "polarity": "STO"},
                                          "Gamma": {"Ag": 0.6, "Cm": 0.4, "Er": 0.7, "Agp": 0.5},
                                          "choice_flag": None,
                                          "archetypal_loads": {"M": 0.7, "P": 0.6, "C": 0.5, "E": 0.5, "S": 0.8, "T": 0.3, "G": 0.65, "Ch": 0.3},
                                          "stability": {"self_consistent": True, "bondable": True, "persistent": True}})
        explorer = HolographicExplorer()
        focal = explorer._build_focal(h, explorer.ALL_INCLUDES)
        assert focal["holon_id"] == "H.S11.T01.test"
        assert "attractor_field" in focal
        assert "health" in focal
        assert "shadow_config" in focal
        assert "ray_center" in focal
        assert "substrate_composition" in focal
        assert "involution_ground" in focal

    def test_toon_rendering(self):
        """Test that TOON rendering produces structured output."""
        h = _mock_holon(attractor_field={"pi": 0.3, "type_class": "weak-donor-sto",
                                          "A_M": {"magnitude": 0.7, "sign": 0},
                                          "A_P": {"magnitude": 0.6, "sign": 0},
                                          "A_G": {"magnitude": 0.65, "polarity": "STO"},
                                          "Gamma": {"Ag": 0.6, "Cm": 0.4, "Er": 0.7, "Agp": 0.5},
                                          "choice_flag": None,
                                          "archetypal_loads": {"M": 0.7, "P": 0.6, "C": 0.5, "E": 0.5, "S": 0.8, "T": 0.3, "G": 0.65, "Ch": 0.3},
                                          "stability": {"self_consistent": True, "bondable": True, "persistent": True}})
        explorer = HolographicExplorer()
        focal = explorer._build_focal(h, explorer.ALL_INCLUDES)
        result = ExplorationResult(focal=focal, metadata={"intra_depth": 0, "extra_depth": 0, "density": "full"})
        toon = render_toon(result)
        assert "HOLOGRAPHIC EXPLORATION" in toon
        assert "FOCAL HOLON" in toon
        assert "ATTRACTOR FIELD" in toon
        assert "HEALTH" in toon
        assert "SHADOW CONFIG" in toon
        assert "RAY CENTER" in toon
        assert "INVOLUTION GROUND" in toon
        assert "CHOICE" in toon

    def test_include_exclude(self):
        h = _mock_holon()
        explorer = HolographicExplorer()
        focal = explorer._build_focal(h, {"attractor", "health"})
        assert "attractor_field" in focal
        assert "health" in focal
        assert "shadow_config" not in focal
        assert "ray_center" not in focal
