"""Tests for the frequency coordinate system (lib/frequency.py)."""

import pytest
from lib.frequency import (
    FrequencyCoordinate, DENSITY_TO_RAY, DENSITY_DEFAULTS, DENSITY_SUBSTRATES,
    DENSITY_VEIL_STATUS, project_to_octave, project_to_density,
    project_to_sub_density, project_to_composition, project_to_collectivity,
    project_to_realm,
    get_density_defaults, composition_to_count, count_to_composition,
    collectivity_to_count, count_to_collectivity,
    _infer_density_from_scale,
)


class TestFrequencyCoordinate:
    def test_default(self):
        c = FrequencyCoordinate()
        assert c.octave == "N"
        assert c.density == 3
        assert c.ray == "Yellow"

    def test_ray_mapping(self):
        assert FrequencyCoordinate(density=1).ray == "Red"
        assert FrequencyCoordinate(density=4).ray == "Green"
        assert FrequencyCoordinate(density=7).ray == "Violet"

    def test_substrate_mapping(self):
        assert FrequencyCoordinate(density=1).substrate == "elemental"
        assert FrequencyCoordinate(density=3).substrate == "self-conscious"
        assert FrequencyCoordinate(density=5).substrate == "archetypal"

    def test_veil_status(self):
        assert FrequencyCoordinate(density=3).veil_status == "active"
        assert FrequencyCoordinate(density=4).veil_status == "thinning"
        assert FrequencyCoordinate(density=5).veil_status == "dissolved"

    def test_defaults_per_density(self):
        d1 = get_density_defaults(1)
        assert d1["eta_M"] == 0.90
        d3 = get_density_defaults(3)
        assert d3["eta_M"] == 0.70
        d7 = get_density_defaults(7)
        assert d7["eta_M"] == 0.95

    def test_coordinate_label(self):
        c = FrequencyCoordinate(octave="N", density=3, sub_density=3, collectivity=9, realm="Gross")
        assert "N.D3.S3" in c.coordinate_label
        assert "C9" in c.coordinate_label

    def test_holon_id(self):
        c = FrequencyCoordinate(octave="N", density=3, sub_density=3, collectivity=9, realm="Gross", slug="india")
        assert "india" in c.holon_id

    def test_to_dict_round_trip(self):
        c = FrequencyCoordinate(octave="N-1", density=5, sub_density=2, collectivity=3, realm="Subtle", slug="test")
        d = c.to_dict()
        c2 = FrequencyCoordinate.from_dict(d)
        assert c2.octave == "N-1"
        assert c2.density == 5
        assert c2.sub_density == 2
        assert c2.collectivity == 3
        assert c2.realm == "Subtle"

    def test_from_meta_with_density(self):
        meta = {"density": 4, "sub_density": 2, "collectivity": 5, "octave_id": "N", "realm": "Gross"}
        c = FrequencyCoordinate.from_meta(meta)
        assert c.density == 4
        assert c.sub_density == 2
        assert c.collectivity == 5

    def test_from_meta_backward_compat(self):
        """If density not in meta, infer from scale_code."""
        meta = {"scale_code": "S11"}
        c = FrequencyCoordinate.from_meta(meta)
        assert c.density == 3  # S11 → D3

    def test_from_meta_backward_compat_s00(self):
        meta = {"scale_code": "S00"}
        c = FrequencyCoordinate.from_meta(meta)
        assert c.density == 7  # S00 → D7


class TestProjections:
    def test_project_to_octave(self):
        c = FrequencyCoordinate(octave="N", density=1, sub_density=1, collectivity=0, realm="Gross", slug="hydrogen")
        p = project_to_octave(c, "N-1")
        assert p.octave == "N-1"
        assert p.density == 1  # same density
        assert p.slug == "<undiscovered>"  # unknown entity

    def test_project_to_density(self):
        c = FrequencyCoordinate(octave="N", density=3, sub_density=3, collectivity=9, realm="Gross", slug="india")
        p = project_to_density(c, 4)
        assert p.density == 4
        assert p.sub_density == 1  # reset to start
        assert p.collectivity == 9  # kept
        assert p.slug == "india"
        assert p.realm == "Gross"  # realm is KEPT (not imposed from density, per 08.8.31)

    def test_project_to_density_invalid(self):
        c = FrequencyCoordinate(density=3)
        with pytest.raises(ValueError):
            project_to_density(c, 8)

    def test_project_to_sub_density(self):
        c = FrequencyCoordinate(density=3, sub_density=3)
        p = project_to_sub_density(c, 5)
        assert p.sub_density == 5

    def test_project_to_collectivity(self):
        c = FrequencyCoordinate(collectivity=9)
        p = project_to_collectivity(c, 3)
        assert p.collectivity == 3

    def test_project_to_realm(self):
        c = FrequencyCoordinate(density=3, realm="Gross")
        p = project_to_realm(c, "Subtle")
        assert p.realm == "Subtle"
        assert p.density == 3  # density unchanged


class TestCompositionConversion:
    def test_c1_is_1(self):
        assert composition_to_count(1) == 1

    def test_c4_is_1000(self):
        assert composition_to_count(4) == 1000

    def test_count_to_c1(self):
        assert count_to_composition(1) == 1

    def test_count_to_c4(self):
        assert count_to_composition(1000) == 4

    def test_round_trip(self):
        for c in [1, 2, 3, 4, 5]:
            count = composition_to_count(c)
            assert count_to_composition(count) == c


class TestCollectivityConversion:
    def test_c0_is_1(self):
        assert collectivity_to_count(0) == 1

    def test_c9_is_billion(self):
        assert collectivity_to_count(9) == 1000000000

    def test_count_to_c0(self):
        assert count_to_collectivity(1) == 0.0

    def test_count_to_c9(self):
        assert count_to_collectivity(1000000000) == 9.0

    def test_is_individual(self):
        c = FrequencyCoordinate(collectivity=0)
        assert c.is_individual is True
        assert c.is_collective is False

    def test_is_collective(self):
        c = FrequencyCoordinate(collectivity=9)
        assert c.is_collective is True
        assert c.is_individual is False


class TestRealmPlacement:
    def test_d3_default_gross(self):
        c = FrequencyCoordinate(density=3)
        assert c.default_realm == "Gross"

    def test_d5_default_subtle(self):
        c = FrequencyCoordinate(density=5)
        assert c.default_realm == "Subtle"

    def test_d7_default_causal(self):
        c = FrequencyCoordinate(density=7)
        assert c.default_realm == "Causal"

    def test_d3_accessible_realms(self):
        c = FrequencyCoordinate(density=3)
        assert "Gross" in c.accessible_realms
        assert "Subtle" in c.accessible_realms
        assert "Causal" in c.accessible_realms

    def test_d1_only_gross(self):
        c = FrequencyCoordinate(density=1)
        assert c.accessible_realms == ["Gross"]

    def test_from_meta_realm_inference(self):
        """If realm not in meta, infer from density."""
        meta = {"density": 5}
        c = FrequencyCoordinate.from_meta(meta)
        assert c.realm == "Subtle"


class TestInferDensity:
    def test_s00_is_d7(self):
        assert _infer_density_from_scale("S00") == 7

    def test_s01_is_d1(self):
        assert _infer_density_from_scale("S01") == 1

    def test_s03_is_d2(self):
        assert _infer_density_from_scale("S03") == 2

    def test_s11_is_d3(self):
        assert _infer_density_from_scale("S11") == 3

    def test_empty_is_d3(self):
        assert _infer_density_from_scale("") == 3
