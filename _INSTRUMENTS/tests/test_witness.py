"""test_witness.py — Tests for the Witness Integration module (08.8.13 §4.3).

Tests the Cosmology witness integration — the stage-to-octave mapping, the primal
distortions, and the cross-reference with the ontology.
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from lib.witness import WitnessIntegration


@pytest.fixture
def witness():
    """Fixture providing a WitnessIntegration instance."""
    return WitnessIntegration()


class TestCreativeSequence:
    """Test the 6-stage creative sequence."""

    def test_has_6_stages(self, witness):
        stages = witness.get_creative_sequence()
        assert len(stages) == 6

    def test_stage_1_is_infinity(self, witness):
        stages = witness.get_creative_sequence()
        assert stages[0]["stage"] == "Infinity"

    def test_stage_2_is_awareness(self, witness):
        stages = witness.get_creative_sequence()
        assert stages[1]["stage"] == "Awareness"

    def test_stage_3_is_logos_love(self, witness):
        stages = witness.get_creative_sequence()
        assert "Logos" in stages[2]["stage"]
        assert "Love" in stages[2]["stage"]

    def test_stage_4_is_light(self, witness):
        stages = witness.get_creative_sequence()
        assert stages[3]["stage"] == "Light"

    def test_stage_5_is_dimensions(self, witness):
        stages = witness.get_creative_sequence()
        assert "Dimensions" in stages[4]["stage"]

    def test_stage_6_is_co_creators(self, witness):
        stages = witness.get_creative_sequence()
        assert "Co-Creators" in stages[5]["stage"]


class TestPrimalDistortions:
    """Test the Three Primal Distortions."""

    def test_has_three_distortions(self, witness):
        distortions = witness.get_primal_distortions()
        assert "first_distortion" in distortions
        assert "second_distortion" in distortions
        assert "third_distortion" in distortions

    def test_first_is_free_will(self, witness):
        d = witness.get_primal_distortion("first")
        assert d["name"] == "Free Will"

    def test_second_is_love(self, witness):
        d = witness.get_primal_distortion("second")
        assert "Love" in d["name"]

    def test_third_is_light(self, witness):
        d = witness.get_primal_distortion("third")
        assert d["name"] == "Light"


class TestStageToOctaveMapping:
    """Test the stage-to-octave mapping (per 08.8.10 §2.5)."""

    def test_stage_1_is_pre_N3(self, witness):
        """Stage 1 (Infinity) maps to pre-N-3 (unmodelable Absolute)."""
        m = witness.map_stage_to_octave(1)
        assert "pre-N-3" in m["octave"]

    def test_stage_2_is_N3(self, witness):
        """Stage 2 (Awareness/Free Will) maps to Octave N-3."""
        m = witness.map_stage_to_octave(2)
        assert m["octave"] == "N-3"

    def test_stage_3_is_N2(self, witness):
        """Stage 3 (Logos/Love) maps to Octave N-2."""
        m = witness.map_stage_to_octave(3)
        assert m["octave"] == "N-2"

    def test_stage_4_is_N1(self, witness):
        """Stage 4 (Light) maps to Octave N-1."""
        m = witness.map_stage_to_octave(4)
        assert m["octave"] == "N-1"

    def test_stage_5_is_N_D1(self, witness):
        """Stage 5 (Dimensions and Universes) maps to Octave N, D1 (the Big Bang)."""
        m = witness.map_stage_to_octave(5)
        assert m["octave"] == "N (ours, Gross)"
        assert "D1" in m["density"]
        assert "first moment" in m["what_happens"] or "condenses" in m["what_happens"]

    def test_stage_6_is_N_D3(self, witness):
        """Stage 6 (Co-Creators) maps to Octave N, D3 (the density of choice)."""
        m = witness.map_stage_to_octave(6)
        assert m["octave"] == "N (ours, Gross)"
        assert "D3" in m["density"]


class TestDensityProgression:
    """Test the 8-density progression."""

    def test_has_8_densities(self, witness):
        progression = witness.get_density_progression()
        assert len(progression) == 8

    def test_first_density_is_elemental(self, witness):
        progression = witness.get_density_progression()
        assert "elemental" in progression["first_density"].lower()

    def test_eighth_density_is_next_octave(self, witness):
        progression = witness.get_density_progression()
        assert "next octave" in progression["eighth_density"].lower()


class TestCrossReference:
    """Test the cross-reference between witness and ontology."""

    def test_cross_reference_stage_4(self, witness):
        """Cross-referencing stage 4 (Light) returns both witness and ontology data."""
        xref = witness.cross_reference_stage_with_ontology(4)
        assert "witness_description" in xref
        assert "ontology_mapping" in xref
        assert xref["ontology_mapping"]["octave"] == "N-1"

    def test_cross_reference_stage_5_big_bang(self, witness):
        """Cross-referencing stage 5 returns the Big Bang mapping."""
        xref = witness.cross_reference_stage_with_ontology(5)
        assert "D1" in xref["ontology_mapping"]["density"]
        assert "first moment" in xref["ontology_mapping"]["what_happens"] or "condenses" in xref["ontology_mapping"]["what_happens"]


class TestSummary:
    """Test the witness summary."""

    def test_summary_has_required_fields(self, witness):
        s = witness.summary()
        assert "concept" in s
        assert "creative_sequence_stages" in s
        assert "primal_distortions" in s
        assert "density_count" in s
        assert "witness_path" in s

    def test_format_summary_produces_text(self, witness):
        formatted = witness.format_summary()
        assert isinstance(formatted, str)
        assert "Cosmology Witness Summary" in formatted
        assert "Stage" in formatted
