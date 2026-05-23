"""Tests for ingestion-state-based soft validation in ``lib.validate``."""

import pytest

from lib.validate import validate_file_content


# ─── raw-catalyst state tests ──────────────────────────────────


class TestRawCatalystValidation:
    """Softest validation tier — only checks three required fields."""

    def test_raw_catalyst_minimal_valid(self):
        """A minimal raw-catalyst file with exactly the required fields passes."""
        content = """\
---
metabolic_ingestion_state: raw-catalyst
holon_id: H.S11.T01.india
target_quadrant: UL
target_aspect: Significator_Configuration
---
Some unstructured raw flour notes here.
"""
        ok, errors = validate_file_content(content)
        assert ok is True
        assert len(errors) == 0

    def test_raw_catalyst_missing_holon_id_fails(self):
        """Missing holon_id should be caught even at raw-catalyst tier."""
        content = """\
---
metabolic_ingestion_state: raw-catalyst
target_quadrant: UL
target_aspect: Significator_Configuration
---
"""
        ok, errors = validate_file_content(content)
        assert ok is False
        assert any("holon_id" in msg for msg in errors)

    def test_raw_catalyst_missing_target_quadrant_fails(self):
        """Missing target_quadrant should be caught."""
        content = """\
---
metabolic_ingestion_state: raw-catalyst
holon_id: H.S11.T01.india
target_aspect: Significator_Configuration
---
"""
        ok, errors = validate_file_content(content)
        assert ok is False
        assert any("target_quadrant" in msg for msg in errors)

    def test_raw_catalyst_missing_target_aspect_fails(self):
        """Missing target_aspect should be caught."""
        content = """\
---
metabolic_ingestion_state: raw-catalyst
holon_id: H.S11.T01.india
target_quadrant: UL
---
"""
        ok, errors = validate_file_content(content)
        assert ok is False
        assert any("target_aspect" in msg for msg in errors)

    def test_raw_catalyst_all_three_missing_fails(self):
        """All three required fields missing — should report all."""
        content = """\
---
metabolic_ingestion_state: raw-catalyst
---
"""
        ok, errors = validate_file_content(content)
        assert ok is False
        # Should mention all three missing fields
        assert any("holon_id" in msg for msg in errors)
        assert any("target_quadrant" in msg for msg in errors)
        assert any("target_aspect" in msg for msg in errors)

    def test_raw_catalyst_bypasses_drive_checks(self):
        """raw-catalyst files with missing drives should NOT trigger coupling errors."""
        content = """\
---
metabolic_ingestion_state: raw-catalyst
holon_id: H.S11.T01.india
target_quadrant: LR
target_aspect: Governance
drives_and_shadows:
  drives:
    momentum: bogus_value
---
"""
        ok, errors = validate_file_content(content)
        assert ok is True
        assert len(errors) == 0

    def test_raw_catalyst_empty_frontmatter_fails(self):
        """Empty frontmatter (no fields at all) should fail."""
        content = """\
---
---
Body text.
"""
        ok, errors = validate_file_content(content)
        assert ok is False

    def test_raw_catalyst_no_frontmatter_fails(self):
        """File with no frontmatter delimiter should fail."""
        content = "Just body text without frontmatter."
        ok, errors = validate_file_content(content)
        assert ok is False
        assert any("frontmatter" in msg.lower() for msg in errors)


# ─── non-raw-catalyst state tests ──────────────────────────────


class TestNonRawCatalystValidation:
    """``gestalt-formation`` and above use stricter checks."""

    def test_gestalt_formation_requires_holon_id(self):
        """gestalt-formation requires at least the three core fields."""
        content = """\
---
metabolic_ingestion_state: gestalt-formation
target_quadrant: LL
target_aspect: vMeme_Map
---
"""
        ok, errors = validate_file_content(content)
        assert ok is False
        assert any("holon_id" in msg for msg in errors)

    def test_structural_integration_catches_missing_fields(self):
        """structural-integration still requires core fields."""
        content = """\
---
metabolic_ingestion_state: structural-integration
holon_id: H.S11.T01.china
target_quadrant: UR
---
"""
        ok, errors = validate_file_content(content)
        assert ok is False
        assert any("target_aspect" in msg for msg in errors)

    def test_systemic_crystallization_default_validation(self):
        """Default state (no metabolic_ingestion_state) behaves as systemic-crystallization."""
        content = """\
---
holon_id: H.S11.T01.india
target_quadrant: UL
target_aspect: Significator_Configuration
---
"""
        ok, errors = validate_file_content(content)
        assert ok is True

    def test_systemic_crystallization_with_drive_shadow_coupling(self):
        """Coupling errors surface under systemic-crystallization."""
        content = """\
---
metabolic_ingestion_state: systemic-crystallization
holon_id: H.S11.T01.india
target_quadrant: UL
target_aspect: Embedded_Unconscious_Map
drives_and_shadows:
  drives:
    momentum: high
    inertia: low
  shadows:
    submergent_structural_fractures:
      - partition-trauma-1947
---
"""
        ok, errors = validate_file_content(content)
        # Drainage rule: fractures present -> momentum must be low/stagnant
        assert ok is False
        assert any("drainage" in msg.lower() for msg in errors)


# ─── edge cases ────────────────────────────────────────────────


class TestEdgeCases:
    """Malformed input, unknown states, etc."""

    def test_unknown_ingestion_state_fails(self):
        """An unrecognised metabolic_ingestion_state should be rejected."""
        content = """\
---
metabolic_ingestion_state: unicorn-dust
holon_id: H.S11.T01.india
target_quadrant: UL
target_aspect: Significator_Configuration
---
"""
        ok, errors = validate_file_content(content)
        assert ok is False
        assert any("unknown" in msg.lower() for msg in errors)

    def test_malformed_yaml_frontmatter_fails(self):
        """Badly formed YAML should be caught."""
        content = """\
---
holon_id: H.S11.T01.india
  bad_indent: true
---
"""
        ok, errors = validate_file_content(content)
        assert ok is False

    def test_non_dict_frontmatter_fails(self):
        """Frontmatter that is not a mapping should be rejected."""
        content = """\
---
- just
- a
- list
---
"""
        ok, errors = validate_file_content(content)
        assert ok is False
        assert any("mapping" in msg.lower() for msg in errors)

    def test_empty_string_fails(self):
        """An empty string has no frontmatter."""
        ok, errors = validate_file_content("")
        assert ok is False
        assert any("frontmatter" in msg.lower() for msg in errors)
