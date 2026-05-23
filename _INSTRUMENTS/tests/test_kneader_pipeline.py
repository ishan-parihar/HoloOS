"""Tests for the Dough-Kneader progressive branchial contraction sweeps."""

from pathlib import Path
from lib.holon import Holon
from lib.synthesis import (
    run_dough_kneader_sweeps,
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
        # S11 idx=6, S40 idx=16 => |6-16| = 10
        assert calculate_holarchic_distance(parent, child) == 10

    def test_unknown_scale_returns_99(self):
        h1 = Holon(path=Path("/mock/a"), meta={
            "holon_id": "H.S99.T99.unknown", "scale_code": "S99",
        })
        h2 = Holon(path=Path("/mock/b"), meta={
            "holon_id": "H.S11.T01.india", "scale_code": "S11",
        })
        assert calculate_holarchic_distance(h1, h2) == 99


class TestDoughKneaderSweepsStructure:
    """run_dough_kneader_sweeps must return correct structure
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

        sweeps = run_dough_kneader_sweeps("H.S11.T01.india", loops=3)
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

        sweeps = run_dough_kneader_sweeps("H.S11.T01.india", loops=3)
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

        sweeps = run_dough_kneader_sweeps("H.S11.T01.india", loops=2)
        assert len(sweeps) == 2
        assert sweeps[0]["resolution"] == "macro"
        assert sweeps[1]["resolution"] == "micro"

    def test_unknown_target_returns_empty(self, monkeypatch):
        monkeypatch.setattr("lib.synthesis.find_holon_by_id", lambda id_: None)
        sweeps = run_dough_kneader_sweeps("H.S99.T99.nobody", loops=3)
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

        sweeps = run_dough_kneader_sweeps("H.S11.T01.india", loops=3)
        for sweep in sweeps:
            assert "total_files" in sweep
            assert isinstance(sweep["total_files"], int)


class TestSCALEORDER:
    """SCALE_ORDER must contain all expected scale codes in order."""

    def test_scale_order_contains_all_scales(self):
        expected = [
            "S00", "S01", "S02", "S03", "S04",
            "S10", "S11", "S12", "S13",
            "S20", "S21", "S22", "S23",
            "S30", "S31", "S32",
            "S40", "S41",
            "S50", "S60", "S70", "S80",
        ]
        assert SCALE_ORDER == expected

    def test_scale_order_no_duplicates(self):
        assert len(SCALE_ORDER) == len(set(SCALE_ORDER))
