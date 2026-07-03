"""test_primal_distortion.py — Tests for the Primal Distortion module (08.8.7).

Tests the Three Distortions framework, the substrate-layer ↔ Law correspondence,
and the cross-octave lineage — the core of the `--law` output-mode and `holos lineage`.
"""

import pytest
import sys
from pathlib import Path

# Add the _INSTRUMENTS dir to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from lib.primal_distortion import (
    query_law_for_density,
    query_law_for_realm,
    get_three_distortions_framework,
    get_cross_octave_lineage,
    format_law_query_result,
    LawQueryResult,
    DISTORTION_FREE_WILL,
    DISTORTION_LOVE,
    DISTORTION_LIGHT,
    DISTORTION_GROSS,
    SUBSTRATE_LAYER_LAW_MAP,
    QUANTUM_LAW_MAP,
    ESTABLISHING_OCTAVES,
    REALM_DISTORTION_MAP,
    LOGOS_PIVOT,
)


class TestSubstrateLayerCorrespondence:
    """Test the substrate-layer ↔ Law correspondence (08.8.7 §6.2, J-INV-7 resolved)."""

    def test_d1_carries_free_will(self):
        """D1 (Red, elemental) carries Free Will (N-3's harvest)."""
        result = query_law_for_density(1)
        assert result.law_carried == DISTORTION_FREE_WILL
        assert result.establishing_octave == "N-3"
        assert result.is_prior_octave_harvest is True
        assert result.ray == "Red"

    def test_d2_carries_love(self):
        """D2 (Orange, biological) carries Love (N-2's harvest)."""
        result = query_law_for_density(2)
        assert result.law_carried == DISTORTION_LOVE
        assert result.establishing_octave == "N-2"
        assert result.is_prior_octave_harvest is True
        assert result.ray == "Orange"

    def test_d3_carries_light(self):
        """D3 (Yellow, self-conscious) carries Light (N-1's harvest)."""
        result = query_law_for_density(3)
        assert result.law_carried == DISTORTION_LIGHT
        assert result.establishing_octave == "N-1"
        assert result.is_prior_octave_harvest is True
        assert result.ray == "Yellow"

    def test_d4_is_our_octave_contribution(self):
        """D4+ are our octave's own contributions (not a prior-octave harvest)."""
        for d in [4, 5, 6, 7]:
            result = query_law_for_density(d)
            assert result.law_carried is None
            assert result.is_prior_octave_harvest is False
            assert "N (ours)" in result.establishing_octave

    def test_strict_1to1_mapping_no_asymmetry(self):
        """J-INV-7 resolved: the mapping is strict 1:1 with no asymmetry.
        
        D1↔N-3, D2↔N-2, D3↔N-1 — no skipping.
        """
        expected = {1: "N-3", 2: "N-2", 3: "N-1"}
        for d, octave in expected.items():
            result = query_law_for_density(d)
            assert result.establishing_octave == octave, f"D{d} should map to {octave}"

    def test_invalid_density_raises(self):
        """Invalid density values raise ValueError."""
        with pytest.raises(ValueError):
            query_law_for_density(0)
        with pytest.raises(ValueError):
            query_law_for_density(8)


class TestQuantumLawMap:
    """Test the quantum-phenomenon ↔ Law correspondence (08.8.8 §3.2)."""

    def test_superposition_is_free_will(self):
        """Superposition = Free Will (unactualized choice)."""
        assert QUANTUM_LAW_MAP["superposition"]["law"] == DISTORTION_FREE_WILL
        assert QUANTUM_LAW_MAP["superposition"]["establishing_octave"] == "N-3"

    def test_entanglement_is_love(self):
        """Entanglement = Love (non-local unity)."""
        assert QUANTUM_LAW_MAP["entanglement"]["law"] == DISTORTION_LOVE
        assert QUANTUM_LAW_MAP["entanglement"]["establishing_octave"] == "N-2"

    def test_wave_particle_duality_is_light(self):
        """Wave-particle duality = Light (the Love/Light polarity)."""
        assert QUANTUM_LAW_MAP["wave_particle_duality"]["law"] == DISTORTION_LIGHT
        assert QUANTUM_LAW_MAP["wave_particle_duality"]["establishing_octave"] == "N-1"

    def test_collapse_is_choice(self):
        """Wave-function collapse = Choice (Ch) at Gross depth."""
        assert QUANTUM_LAW_MAP["wave_function_collapse"]["law"] == "choice"


class TestRealmDistortionMap:
    """Test the realm ↔ distortion correspondence (structural mode, 08.8.3 §1.1)."""

    def test_causal_is_free_will(self):
        """Causal Realm = Free Will (First Distortion)."""
        assert REALM_DISTORTION_MAP["Causal"]["distortion"] == DISTORTION_FREE_WILL
        assert REALM_DISTORTION_MAP["Causal"]["distortion_number"] == 1

    def test_subtle_is_light(self):
        """Subtle Realm = Light (Third Distortion)."""
        assert REALM_DISTORTION_MAP["Subtle"]["distortion"] == DISTORTION_LIGHT
        assert REALM_DISTORTION_MAP["Subtle"]["distortion_number"] == 3

    def test_gross_is_downstream(self):
        """Gross Realm = downstream of Light (physical manifestation)."""
        assert REALM_DISTORTION_MAP["Gross"]["distortion"] == DISTORTION_GROSS

    def test_logos_is_love_pivot(self):
        """The Logos (Love) is the pivot between Causal and Subtle, NOT a separate realm."""
        assert LOGOS_PIVOT["distortion"] == DISTORTION_LOVE
        assert LOGOS_PIVOT["distortion_number"] == 2
        assert "pivot" in LOGOS_PIVOT["structural_role"].lower()


class TestCrossOctaveLineage:
    """Test the cross-octave lineage (08.8.7 §5.1, 08.8.13 §2.4)."""

    def test_default_4_octave_lineage(self):
        """Default lineage traces 4 octaves: N, N-1, N-2, N-3."""
        lineage = get_cross_octave_lineage(depth=4)
        assert len(lineage) == 4
        assert lineage[0]["octave"] == "N"
        assert lineage[1]["octave"] == "N-1"
        assert lineage[2]["octave"] == "N-2"
        assert lineage[3]["octave"] == "N-3"

    def test_5_depth_includes_NX(self):
        """Depth > 4 includes the (N-X) indefinite note."""
        lineage = get_cross_octave_lineage(depth=5)
        assert len(lineage) == 5
        assert lineage[4]["octave"] == "N-X"
        assert "indefinite" in lineage[4]["name"].lower()

    def test_lineage_distortion_themes(self):
        """Each octave has the correct distortion-theme."""
        lineage = get_cross_octave_lineage(depth=4)
        assert lineage[0]["distortion"] == DISTORTION_GROSS  # N
        assert lineage[1]["distortion"] == DISTORTION_LIGHT  # N-1
        assert lineage[2]["distortion"] == DISTORTION_LOVE   # N-2
        assert lineage[3]["distortion"] == DISTORTION_FREE_WILL  # N-3

    def test_behind_veil_flag(self):
        """Only our octave (N) is not behind the Veil."""
        lineage = get_cross_octave_lineage(depth=4)
        assert lineage[0]["behind_veil"] is False  # N
        for entry in lineage[1:]:
            assert entry["behind_veil"] is True


class TestThreeDistortionsFramework:
    """Test the full Three Distortions framework (both modes)."""

    def test_framework_has_both_modes(self):
        """The framework includes both developmental and structural modes."""
        framework = get_three_distortions_framework()
        assert "distortions" in framework
        assert "first" in framework["distortions"]
        assert "second" in framework["distortions"]
        assert "third" in framework["distortions"]
        assert "downstream" in framework["distortions"]

    def test_first_distortion_is_free_will(self):
        framework = get_three_distortions_framework()
        assert framework["distortions"]["first"]["name"] == "Free Will"
        assert framework["distortions"]["first"]["developmental_mode"]["octave"] == "N-3"

    def test_second_distortion_is_love(self):
        framework = get_three_distortions_framework()
        assert framework["distortions"]["second"]["name"] == "Love (the Logos)"
        assert framework["distortions"]["second"]["developmental_mode"]["octave"] == "N-2"

    def test_third_distortion_is_light(self):
        framework = get_three_distortions_framework()
        assert framework["distortions"]["third"]["name"] == "Light"
        assert framework["distortions"]["third"]["developmental_mode"]["octave"] == "N-1"


class TestFormatOutput:
    """Test the format_law_query_result function."""

    def test_format_d3_light(self):
        """Formatting D3 (Light) produces readable output."""
        result = query_law_for_density(3)
        formatted = format_law_query_result(result)
        assert "Light" in formatted
        assert "N-1" in formatted
        assert "YES" in formatted  # prior-octave harvest

    def test_format_d4_our_octave(self):
        """Formatting D4 (our octave) produces readable output."""
        result = query_law_for_density(4)
        formatted = format_law_query_result(result)
        assert "our octave" in formatted.lower()
