"""Tests for the frequency coordinate system (lib/frequency.py)."""

import pytest
from lib.frequency import (
    FrequencyCoordinate, DENSITY_TO_RAY, DENSITY_DEFAULTS, DENSITY_SUBSTRATES,
    DENSITY_VEIL_STATUS, project_to_octave, project_to_density,
    project_to_sub_density, project_to_composition,
    get_density_defaults, composition_to_count, count_to_composition,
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
        assert FrequencyCoordinate(density=3).substrate == "neural"
        assert FrequencyCoordinate(density=5).substrate == "light_body"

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
        c = FrequencyCoordinate(octave="N", density=3, sub_density=3, composition=4)
        assert c.coordinate_label == "N.D3.S3.C4"

    def test_holon_id(self):
        c = FrequencyCoordinate(octave="N", density=3, sub_density=3, composition=4, slug="india")
        assert c.holon_id == "H.N.D3.S3.C4.india"

    def test_to_dict_round_trip(self):
        c = FrequencyCoordinate(octave="N-1", density=5, sub_density=2, composition=3, slug="test")
        d = c.to_dict()
        c2 = FrequencyCoordinate.from_dict(d)
        assert c2.octave == "N-1"
        assert c2.density == 5
        assert c2.sub_density == 2
        assert c2.composition == 3

    def test_from_meta_with_density(self):
        meta = {"density": 4, "sub_density": 2, "composition": 5, "octave_id": "N"}
        c = FrequencyCoordinate.from_meta(meta)
        assert c.density == 4
        assert c.sub_density == 2
        assert c.composition == 5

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
        c = FrequencyCoordinate(octave="N", density=1, sub_density=1, composition=1, slug="hydrogen")
        p = project_to_octave(c, "N-1")
        assert p.octave == "N-1"
        assert p.density == 1  # same density
        assert p.slug == "<undiscovered>"  # unknown entity

    def test_project_to_density(self):
        c = FrequencyCoordinate(octave="N", density=3, sub_density=3, composition=4, slug="india")
        p = project_to_density(c, 4)
        assert p.density == 4
        assert p.sub_density == 1  # reset to start
        assert p.composition == 4  # kept
        assert p.slug == "india"

    def test_project_to_density_invalid(self):
        c = FrequencyCoordinate(density=3)
        with pytest.raises(ValueError):
            project_to_density(c, 8)

    def test_project_to_sub_density(self):
        c = FrequencyCoordinate(density=3, sub_density=3)
        p = project_to_sub_density(c, 5)
        assert p.sub_density == 5

    def test_project_to_composition(self):
        c = FrequencyCoordinate(composition=4)
        p = project_to_composition(c, 7)
        assert p.composition == 7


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
