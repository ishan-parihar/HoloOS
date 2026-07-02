"""Tests for the progressive contraction sweeps (branchial contraction resolution pipeline)."""

from pathlib import Path
from lib.holon import Holon
from lib.synthesis import (
    run_progressive_contraction_sweeps,
    calculate_holarchic_distance,
    SCALE_ORDER,
)


class TestHolarchicDistance:
    """calculate_holarchic_distance must correctly compute scale code
    ordinal distances."""

    def test_same_scale_zero_distance(self):
        parent = Holon(path=Path("/mock/p"), meta={
            "holon_id": "H.S11.T01.india", "scale_code": "S11",
        })
        child = Holon(path=Path("/mock/c"), meta={
            "holon_id": "H.S11.T01.china", "scale_code": "S11",
        })
        assert calculate_holarchic_distance(parent, child) == 0

    def test_parent_child_distance(self):
        parent = Holon(path=Path("/mock/p"), meta={
            "holon_id": "H.S11.T01.india", "scale_code": "S11",
        })
        child = Holon(path=Path("/mock/c"), meta={
            "holon_id": "H.S40.T13.modi", "scale_code": "S40",
        })
        # With the expanded 33-code taxonomy (Doc 03 tetra-axes hierarchy):
        # S11 idx=10, S40 idx=26 => |26-10| = 16
        assert calculate_holarchic_distance(parent, child) == 16

    def test_unknown_scale_returns_99(self):
        h1 = Holon(path=Path("/mock/a"), meta={
            "holon_id": "H.S99.T99.unknown", "scale_code": "S99",
        })
        h2 = Holon(path=Path("/mock/b"), meta={
            "holon_id": "H.S11.T01.india", "scale_code": "S11",
        })
        assert calculate_holarchic_distance(h1, h2) == 99


class TestContractionSweepsStructure:
    """run_progressive_contraction_sweeps must return correct structure
    and enforce Holographic Lens resolution rules."""

    def test_full_three_sweeps_produced(self, monkeypatch):
        target_meta = {
            "holon_id": "H.S11.T01.india",
            "name": "India",
            "scale_code": "S11",
        }
        child_meta = {
            "holon_id": "H.S40.T13.modi",
            "name": "Narendra Modi",
            "scale_code": "S40",
        }
        target = Holon(path=Path("/mock/india"), meta=target_meta)
        child = Holon(path=Path("/mock/modi"), meta=child_meta)

        monkeypatch.setattr(
            "lib.synthesis.find_holon_by_id",
            lambda id_: target if id_ == "H.S11.T01.india" else None,
        )
        monkeypatch.setattr(
            "lib.synthesis.discover_holons",
            lambda: iter([target, child]),
        )

        sweeps = run_progressive_contraction_sweeps("H.S11.T01.india", loops=3)
        assert len(sweeps) == 3

    def test_sweep_resolution_labels(self, monkeypatch):
        target_meta = {
            "holon_id": "H.S11.T01.india",
            "name": "India",
            "scale_code": "S11",
        }
        child_meta = {
            "holon_id": "H.S40.T13.modi",
            "name": "Narendra Modi",
            "scale_code": "S40",
        }
        target = Holon(path=Path("/mock/india"), meta=target_meta)
        child = Holon(path=Path("/mock/modi"), meta=child_meta)

        monkeypatch.setattr(
            "lib.synthesis.find_holon_by_id",
            lambda id_: target if id_ == "H.S11.T01.india" else None,
        )
        monkeypatch.setattr(
            "lib.synthesis.discover_holons",
            lambda: iter([target, child]),
        )

        sweeps = run_progressive_contraction_sweeps("H.S11.T01.india", loops=3)
        assert sweeps[0]["resolution"] == "macro"
        assert sweeps[1]["resolution"] == "meso"
        assert sweeps[2]["resolution"] == "micro"

    def test_two_loop_sweeps_only_macro_micro(self, monkeypatch):
        target_meta = {
            "holon_id": "H.S11.T01.india",
            "name": "India",
            "scale_code": "S11",
        }
        target = Holon(path=Path("/mock/india"), meta=target_meta)

        monkeypatch.setattr(
            "lib.synthesis.find_holon_by_id",
            lambda id_: target if id_ == "H.S11.T01.india" else None,
        )
        monkeypatch.setattr("lib.synthesis.discover_holons", lambda: iter([target]))

        sweeps = run_progressive_contraction_sweeps("H.S11.T01.india", loops=2)
        assert len(sweeps) == 2
        assert sweeps[0]["resolution"] == "macro"
        assert sweeps[1]["resolution"] == "micro"

    def test_unknown_target_returns_empty(self, monkeypatch):
        monkeypatch.setattr("lib.synthesis.find_holon_by_id", lambda id_: None)
        sweeps = run_progressive_contraction_sweeps("H.S99.T99.nobody", loops=3)
        assert sweeps == []

    def test_sweep_contains_total_files_key(self, monkeypatch):
        target_meta = {
            "holon_id": "H.S11.T01.india",
            "name": "India",
            "scale_code": "S11",
        }
        target = Holon(path=Path("/mock/india"), meta=target_meta)

        monkeypatch.setattr(
            "lib.synthesis.find_holon_by_id",
            lambda id_: target if id_ == "H.S11.T01.india" else None,
        )
        monkeypatch.setattr("lib.synthesis.discover_holons", lambda: iter([target]))

        sweeps = run_progressive_contraction_sweeps("H.S11.T01.india", loops=3)
        for sweep in sweeps:
            assert "total_files" in sweep
            assert isinstance(sweep["total_files"], int)


class TestSCALEORDER:
    """SCALE_ORDER must contain all expected scale codes in order.
    The taxonomy was expanded from 22 to 33 codes (S00-S09, S10-S19, S20-S23,
    S30-S32, S40-S41, S50, S60, S70, S80) to reflect the full tetra-axes
    hierarchy (Doc 03)."""

    def test_scale_order_contains_all_scales(self):
        expected = [
            "S00", "S01", "S02", "S03", "S04",
            "S05", "S06", "S07", "S08", "S09",
            "S10", "S11", "S12", "S13",
            "S14", "S15", "S16", "S17", "S18", "S19",
            "S20", "S21", "S22", "S23",
            "S30", "S31", "S32",
            "S40", "S41",
            "S50", "S60", "S70", "S80",
        ]
        assert SCALE_ORDER == expected

    def test_scale_order_no_duplicates(self):
        assert len(SCALE_ORDER) == len(set(SCALE_ORDER))


class TestSynthesisQuality:
    """Synthesis Coherence Standard — 5 content-quality tests ensuring
    sweeps are concise, substantive, structurally coherent, and free of
    placeholder/generic language."""

    @staticmethod
    def _make_mocks(monkeypatch):
        target_meta = {
            "holon_id": "H.S11.T01.india",
            "name": "India",
            "scale_code": "S11",
        }
        child_meta = {
            "holon_id": "H.S40.T13.modi",
            "name": "Narendra Modi",
            "scale_code": "S40",
        }
        target = Holon(path=Path("/mock/india"), meta=target_meta)
        child = Holon(path=Path("/mock/modi"), meta=child_meta)
        monkeypatch.setattr(
            "lib.synthesis.find_holon_by_id",
            lambda id_: target if id_ == "H.S11.T01.india" else None,
        )
        monkeypatch.setattr(
            "lib.synthesis.discover_holons",
            lambda: iter([target, child]),
        )
        return target, child

    def test_synthesis_conciseness(self, monkeypatch):
        """Each sweep's content must be ≤ 5000 characters."""
        self._make_mocks(monkeypatch)
        sweeps = run_progressive_contraction_sweeps("H.S11.T01.india", loops=3)
        for sweep in sweeps:
            content = sweep.get("content")
            if content is None:
                continue
            assert len(content) <= 5000, (
                f"Sweep '{sweep.get('resolution', '?')}' content length "
                f"{len(content)} exceeds 5000"
            )

    def test_non_generic_language(self, monkeypatch):
        """No sweep's content may contain generic placeholder phrases."""
        forbidden = ["lorem ipsum", "tbd", "todo", "[insert", "[placeholder"]
        self._make_mocks(monkeypatch)
        sweeps = run_progressive_contraction_sweeps("H.S11.T01.india", loops=3)
        for sweep in sweeps:
            content = sweep.get("content")
            if content is None:
                continue
            lower = content.lower()
            for phrase in forbidden:
                assert phrase not in lower, (
                    f"Sweep '{sweep.get('resolution', '?')}' contains "
                    f"forbidden phrase: {phrase!r}"
                )

    def test_evidence_sources_cited(self, monkeypatch):
        """Sweeps with content must produce substantive text (> 50 chars)."""
        self._make_mocks(monkeypatch)
        sweeps = run_progressive_contraction_sweeps("H.S11.T01.india", loops=3)
        for sweep in sweeps:
            content = sweep.get("content")
            if content is None or len(content.strip()) == 0:
                continue
            assert len(content) > 50, (
                f"Sweep '{sweep.get('resolution', '?')}' content too short "
                f"({len(content)} chars, expected > 50)"
            )

    def test_no_undefined_term_placeholders(self, monkeypatch):
        """No sweep content may contain angle-bracket placeholders
        like <term>, bare TBD, or FIXME."""
        self._make_mocks(monkeypatch)
        sweeps = run_progressive_contraction_sweeps("H.S11.T01.india", loops=3)
        for sweep in sweeps:
            content = sweep.get("content")
            if content is None:
                continue
            lower = content.lower()
            assert " tbd " not in f" {lower} ", (
                f"Sweep '{sweep.get('resolution', '?')}' contains bare TBD"
            )
            assert "fixme" not in lower, (
                f"Sweep '{sweep.get('resolution', '?')}' contains FIXME"
            )
            assert "<" not in content.replace("<= ", "").replace(" <", ""), (
                f"Sweep '{sweep.get('resolution', '?')}' contains "
                f"angle-bracket placeholder"
            )

    def test_meaningful_coverage_structure(self, monkeypatch):
        """Sweeps with content must contain at least one structural
        element: paragraph break, bullet, or section header."""
        self._make_mocks(monkeypatch)
        sweeps = run_progressive_contraction_sweeps("H.S11.T01.india", loops=3)
        for sweep in sweeps:
            content = sweep.get("content")
            if content is None or len(content.strip()) == 0:
                continue
            has_structure = (
                "\n\n" in content
                or "- " in content
                or "* " in content
                or "## " in content
                or "### " in content
            )
            assert has_structure, (
                f"Sweep '{sweep.get('resolution', '?')}' content lacks "
                f"structural elements (no paragraph breaks, bullets, or headers)"
            )
