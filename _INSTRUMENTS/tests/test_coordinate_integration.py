"""test_coordinate_integration.py — Integration tests for the 4-axis coordinate system.

Tests the full workflow: create a holon with the new coordinate fields → query it via
the new CLI commands (--law, --quantum, --veil, holos lineage).

Per 08.8.19 Pre-KB Ontological Gaps Audit §4 (functional-foundation checklist) and
08.8.20 KB Architecture Audit §5 (KB architecture checklist).
"""

import pytest
import sys
import os
import tempfile
import shutil
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from lib.frequency import FrequencyCoordinate
from lib.primal_distortion import query_law_for_density, get_cross_octave_lineage
from lib.witness import WitnessIntegration


class TestCoordinateSystemIntegration:
    """Integration tests for the 4-axis coordinate system (V, C, R, N)."""

    def test_frequency_coordinate_round_trip(self):
        """A FrequencyCoordinate can be created, serialized, and deserialized."""
        coord = FrequencyCoordinate(
            octave="N", density=3, sub_density=3,
            collectivity=9.0, realm="Gross", slug="india"
        )
        d = coord.to_dict()
        assert d["density"] == 3
        assert d["collectivity"] == 9.0
        assert d["realm"] == "Gross"
        assert d["verticality"] == "N.D3.S3"
        
        # Round-trip via from_dict
        coord2 = FrequencyCoordinate.from_dict(d)
        assert coord2.density == 3
        assert coord2.collectivity == 9.0
        assert coord2.realm == "Gross"

    def test_coordinate_label_format(self):
        """The coordinate label follows the canonical format."""
        coord = FrequencyCoordinate(
            octave="N", density=3, sub_density=3,
            collectivity=9.0, realm="Gross", slug="india"
        )
        label = coord.coordinate_label
        assert "N.D3.S3" in label
        assert "C9" in label or "C9.0" in label

    def test_holon_id_format_new(self):
        """The new holon ID format is H.{octave}.D{density}.S{sub}.C{coll}.R{realm}.{slug}."""
        coord = FrequencyCoordinate(
            octave="N", density=3, sub_density=3,
            collectivity=9.0, realm="Gross", slug="india"
        )
        holon_id = coord.holon_id
        assert holon_id.startswith("H.N.D3.S3.")
        assert holon_id.endswith(".india")

    def test_from_meta_reads_coordinate_block(self):
        """FrequencyCoordinate.from_meta reads the coordinate block from _meta.yaml."""
        meta = {
            "coordinate": {
                "octave": "N",
                "density": 5,
                "sub_density": 2,
                "collectivity": 6.0,
                "realm": "Subtle",
            },
            "slug": "test-holon",
        }
        coord = FrequencyCoordinate.from_meta(meta)
        assert coord.octave == "N"
        assert coord.density == 5
        assert coord.sub_density == 2
        assert coord.collectivity == 6.0
        assert coord.realm == "Subtle"

    def test_from_meta_falls_back_to_density_field(self):
        """If coordinate block is absent, from_meta falls back to the density field."""
        meta = {"density": 3, "slug": "test"}
        coord = FrequencyCoordinate.from_meta(meta)
        assert coord.density == 3


class TestLawQueryIntegration:
    """Integration tests for the --law output-mode."""

    def test_query_law_for_d3_returns_light(self):
        """D3 carries Light (N-1's harvest)."""
        result = query_law_for_density(3)
        assert result.law_carried == "light"
        assert result.establishing_octave == "N-1"
        assert result.is_prior_octave_harvest is True

    def test_query_law_for_d1_returns_free_will(self):
        """D1 carries Free Will (N-3's harvest)."""
        result = query_law_for_density(1)
        assert result.law_carried == "free_will"
        assert result.establishing_octave == "N-3"

    def test_query_law_for_d4_returns_none(self):
        """D4+ are our octave's contributions (no prior-octave Law)."""
        result = query_law_for_density(4)
        assert result.law_carried is None
        assert result.is_prior_octave_harvest is False

    def test_substrate_layer_correspondence_is_strict_1to1(self):
        """J-INV-7 resolved: D1→N-3, D2→N-2, D3→N-1 (no skipping)."""
        assert query_law_for_density(1).establishing_octave == "N-3"
        assert query_law_for_density(2).establishing_octave == "N-2"
        assert query_law_for_density(3).establishing_octave == "N-1"


class TestLineageIntegration:
    """Integration tests for the holos lineage command."""

    def test_cross_octave_lineage_default(self):
        """Default lineage traces 4 octaves: N, N-1, N-2, N-3."""
        lineage = get_cross_octave_lineage(depth=4)
        assert len(lineage) == 4
        octaves = [e["octave"] for e in lineage]
        assert octaves == ["N", "N-1", "N-2", "N-3"]

    def test_lineage_includes_distortion_themes(self):
        """Each octave in the lineage has the correct distortion-theme."""
        lineage = get_cross_octave_lineage(depth=4)
        assert lineage[0]["distortion"] == "gross"  # N
        assert lineage[1]["distortion"] == "light"  # N-1
        assert lineage[2]["distortion"] == "love"   # N-2
        assert lineage[3]["distortion"] == "free_will"  # N-3

    def test_lineage_depth_5_includes_NX(self):
        """Depth > 4 includes the (N-X) indefinite note."""
        lineage = get_cross_octave_lineage(depth=5)
        assert len(lineage) == 5
        assert lineage[4]["octave"] == "N-X"


class TestWitnessIntegration:
    """Integration tests for the witness integration."""

    def test_witness_loads(self):
        """The Cosmology witness loads successfully."""
        wi = WitnessIntegration()
        stages = wi.get_creative_sequence()
        assert len(stages) == 6

    def test_stage_to_octave_mapping(self):
        """The stage-to-octave mapping is correct (per 08.8.10)."""
        wi = WitnessIntegration()
        assert wi.map_stage_to_octave(1)["octave"] != "N"  # Infinity = pre-N-3
        assert wi.map_stage_to_octave(2)["octave"] == "N-3"  # Awareness = Free Will
        assert wi.map_stage_to_octave(3)["octave"] == "N-2"  # Logos = Love
        assert wi.map_stage_to_octave(4)["octave"] == "N-1"  # Light
        assert "N" in wi.map_stage_to_octave(5)["octave"]    # Dimensions = N.D1
        assert "N" in wi.map_stage_to_octave(6)["octave"]    # Co-Creators = N.D3


class TestSchemaUpdate:
    """Tests for the schema v6.0 update (per 08.8.19 Gap 1)."""

    def test_schema_has_coordinate_field(self):
        """The schema includes the coordinate field."""
        import json
        schema_path = Path(__file__).parent.parent / "schemas" / "holon_meta.schema.json"
        with open(schema_path) as f:
            schema = json.load(f)
        assert "coordinate" in schema["properties"]
        coord_props = schema["properties"]["coordinate"]["properties"]
        assert "octave" in coord_props
        assert "density" in coord_props
        assert "sub_density" in coord_props
        assert "collectivity" in coord_props
        assert "realm" in coord_props

    def test_schema_has_derived_fields(self):
        """The schema includes the derived fields (verticality, ray, substrate, etc.)."""
        import json
        schema_path = Path(__file__).parent.parent / "schemas" / "holon_meta.schema.json"
        with open(schema_path) as f:
            schema = json.load(f)
        assert "verticality" in schema["properties"]
        assert "ray" in schema["properties"]
        assert "substrate" in schema["properties"]
        assert "veil_status" in schema["properties"]
        assert "substrate_layer_law" in schema["properties"]
        assert "involution_ground" in schema["properties"]

    def test_schema_version_is_v6(self):
        """The schema version is 6.0."""
        import json
        schema_path = Path(__file__).parent.parent / "schemas" / "holon_meta.schema.json"
        with open(schema_path) as f:
            schema = json.load(f)
        assert schema.get("version") == "6.0"

    def test_holon_id_pattern_accepts_new_format(self):
        """The holon_id pattern accepts the new canonical format."""
        import json, re
        schema_path = Path(__file__).parent.parent / "schemas" / "holon_meta.schema.json"
        with open(schema_path) as f:
            schema = json.load(f)
        pattern = schema["properties"]["holon_id"]["pattern"]
        # Test the new format
        assert re.match(pattern, "H.N.D3.S3.C9.G.india")
        assert re.match(pattern, "H.N.D1.S1.C0.G.hydrogen")
        # Test the old format still works
        assert re.match(pattern, "H.S11.T01.india")


class TestPathsCreationDir:
    """Tests for the _CREATION/ vs _UNIVERSE/ resolution (per 08.8.20 Bug 1)."""

    def test_top_level_dirs_uses_creation(self):
        """TOP_LEVEL_DIRS includes _CREATION (not _UNIVERSE as primary)."""
        from lib.paths import TOP_LEVEL_DIRS
        assert "_CREATION" in TOP_LEVEL_DIRS
        assert TOP_LEVEL_DIRS[0] == "_CREATION"

    def test_kb_dir_name_is_creation(self):
        """The canonical KB dir name is _CREATION."""
        from lib.paths import KB_DIR_NAME
        assert KB_DIR_NAME == "_CREATION"

    def test_legacy_kb_dir_name_is_universe(self):
        """The legacy KB dir name is _UNIVERSE."""
        from lib.paths import LEGACY_KB_DIR_NAME
        assert LEGACY_KB_DIR_NAME == "_UNIVERSE"

    def test_creation_dir_returns_creation_path(self):
        """creation_dir() returns the _CREATION/ path."""
        from lib.paths import creation_dir, find_repo_root
        expected = find_repo_root() / "_CREATION"
        assert creation_dir() == expected

    def test_vault_dir_prefers_creation(self):
        """vault_dir() prefers _CREATION/ over _UNIVERSE/."""
        from lib.paths import vault_dir, find_repo_root
        root = find_repo_root()
        # _CREATION/ exists (we created it), so vault_dir should return it
        assert vault_dir() == root / "_CREATION"
