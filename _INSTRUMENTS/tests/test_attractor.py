"""Tests for the attractor-field module (lib/attractor.py).

Tests the unified attractor-field A(H) = ⟨A_M, A_P, A_G, Γ⟩ specified in
_THEORY/02_Ontology/02_Engine/20_Attractor_Field_Model.md.
"""

from pathlib import Path
import pytest

from lib.holon import Holon
from lib.attractor import (
    AttractorField, ReservoirAttractor, CouplingTensor, ArchetypalLoads,
    StabilityFilter, resonance, basin_topology, find_by_type, compute_all,
    PI_STRONG_DONOR, PI_SHARER, PI_NOBLE,
    CHOICE_GRADUATED, CHOICE_SINKHOLE, CHOICE_NONE,
)


# ─── Test fixtures ────────────────────────────────────────────────────────

def _mock_holon(holon_id="H.S11.T01.test", holon_type="civilization", **meta_extra):
    """Build a mock Holon with optional metabolic state."""
    meta = {"holon_id": holon_id, "holon_type": holon_type, **meta_extra}
    return Holon(path=Path(f"/mock/{holon_id}"), meta=meta)


STO_DONOR_META = {
    "metabolic_dynamics": {
        "Gz": 0.85, "coupling_breadth": 0.7,
        "drives": {"agency": 0.6, "communion": 0.4, "eros": 0.7, "agape": 0.5},
    },
    "drives_and_shadows": {
        "dark": {"addiction": 0.7, "allergy": 0.1},
        "golden": {"addiction": 0.6, "allergy": 0.2},
    },
    "evolutionary_dynamics": {
        "Pz": 0.6, "complexity_coefficient": 0.7,
        "significator_mass": 0.8, "transformation_pressure": 0.3,
    },
}

STS_ACCEPTOR_META = {
    "metabolic_dynamics": {
        "Gz": 0.45, "coupling_breadth": 0.4,
        "drives": {"agency": 0.8, "communion": 0.2, "eros": 0.3, "agape": 0.7},
    },
    "drives_and_shadows": {
        "dark": {"addiction": 0.1, "allergy": 0.8},
        "golden": {"addiction": 0.2, "allergy": 0.7},
    },
    "evolutionary_dynamics": {
        "Pz": -0.55, "complexity_coefficient": 0.4,
        "significator_mass": 0.5, "transformation_pressure": 0.4,
    },
}

NOBLE_META = {
    "metabolic_dynamics": {
        "Gz": 0.92, "coupling_breadth": 0.3,
        "drives": {"agency": 0.5, "communion": 0.5, "eros": 0.5, "agape": 0.5},
    },
    "drives_and_shadows": {
        "dark": {"addiction": 0.1, "allergy": 0.1},
        "golden": {"addiction": 0.1, "allergy": 0.1},
    },
    "evolutionary_dynamics": {
        "Pz": 0.02, "complexity_coefficient": 0.5,
        "significator_mass": 0.9, "transformation_pressure": 0.2,
    },
}


# ─── ReservoirAttractor ───────────────────────────────────────────────────

class TestReservoirAttractor:
    def test_default_values(self):
        ra = ReservoirAttractor()
        assert ra.magnitude == 0.0
        assert ra.sign == 0
        assert ra.polarity is None

    def test_to_dict_without_polarity(self):
        ra = ReservoirAttractor(magnitude=0.7, sign=+1)
        d = ra.to_dict()
        assert d == {"magnitude": 0.7, "sign": 1}
        assert "polarity" not in d

    def test_to_dict_with_polarity(self):
        ra = ReservoirAttractor(magnitude=0.7, sign=0, polarity="STO")
        d = ra.to_dict()
        assert d == {"magnitude": 0.7, "sign": 0, "polarity": "STO"}

    def test_round_trip(self):
        ra = ReservoirAttractor(magnitude=0.65, sign=-1, polarity="STS")
        assert ReservoirAttractor.from_dict(ra.to_dict()) == ra


# ─── CouplingTensor ───────────────────────────────────────────────────────

class TestCouplingTensor:
    def test_default_is_balanced(self):
        g = CouplingTensor()
        assert g.Ag == 0.5 and g.Cm == 0.5 and g.Er == 0.5 and g.Agp == 0.5
        assert g.balance_multiplier == 1.0

    def test_clamping(self):
        g = CouplingTensor(Ag=1.5, Cm=-0.3, Er=2.0, Agp=0.5)
        assert g.Ag == 1.0
        assert g.Cm == 0.0
        assert g.Er == 1.0
        assert g.Agp == 0.5

    def test_balance_multiplier_when_extreme(self):
        # balance = 1 - mean(|d - 0.5|). With all drives at extremes (0 or 1),
        # each |d-0.5| = 0.5, mean = 0.5, so balance = 0.5.
        g = CouplingTensor(Ag=1.0, Cm=0.0, Er=1.0, Agp=0.0)
        assert g.balance_multiplier == 0.5
        # Truly zero balance is impossible on this metric since max deviation is 0.5

    def test_horizontal_balance(self):
        assert CouplingTensor(Ag=0.7, Cm=0.3).horizontal_balance == pytest.approx(0.9)
        assert CouplingTensor(Ag=0.5, Cm=0.5).horizontal_balance == 0.5

    def test_ray_center_balanced_is_violet(self):
        assert CouplingTensor().ray_center == "D7"

    def test_ray_center_red(self):
        # Red = D1 = (Ag↑, Cm↓, Er↓, Agp↑)
        g = CouplingTensor(Ag=0.9, Cm=0.1, Er=0.1, Agp=0.9)
        assert g.ray_center == "D1"

    def test_round_trip(self):
        g = CouplingTensor(Ag=0.6, Cm=0.4, Er=0.7, Agp=0.3)
        assert CouplingTensor.from_dict(g.to_dict()) == g


# ─── ArchetypalLoads ──────────────────────────────────────────────────────

class TestArchetypalLoads:
    def test_default_zero(self):
        loads = ArchetypalLoads()
        for role in ("M", "P", "C", "E", "S", "T", "G", "Ch"):
            assert getattr(loads, role) == 0.0

    def test_clamping(self):
        loads = ArchetypalLoads(M=1.5, P=-0.5)
        assert loads.M == 1.0
        assert loads.P == 0.0

    def test_loop_a_throughput(self):
        loads = ArchetypalLoads(M=0.4, C=0.6, P=0.4, E=0.6)
        assert loads.loop_a_throughput == 0.5

    def test_loop_b_pressure(self):
        loads = ArchetypalLoads(S=0.8, T=0.2, G=0.6, Ch=0.4)
        assert loads.loop_b_pressure == 0.5

    def test_loop_a_property(self):
        loads = ArchetypalLoads(M=0.1, C=0.2, P=0.3, E=0.4)
        assert loads.loop_a == {"M": 0.1, "C": 0.2, "P": 0.3, "E": 0.4}

    def test_round_trip(self):
        loads = ArchetypalLoads(M=0.5, P=0.6, C=0.7, E=0.8, S=0.4, T=0.3, G=0.2, Ch=0.1)
        assert ArchetypalLoads.from_dict(loads.to_dict()) == loads


# ─── StabilityFilter ──────────────────────────────────────────────────────

class TestStabilityFilter:
    def test_default_unstable(self):
        sf = StabilityFilter()
        assert not sf.is_stable_type

    def test_all_three_required(self):
        assert not StabilityFilter(self_consistent=True, bondable=True, persistent=False).is_stable_type
        assert StabilityFilter(self_consistent=True, bondable=True, persistent=True).is_stable_type


# ─── AttractorField.compute ───────────────────────────────────────────────

class TestAttractorFieldCompute:
    def test_default_field_is_noble_sinkhole(self):
        """A holon with no metabolic data defaults to inert (noble-sinkhole)."""
        h = _mock_holon()
        f = AttractorField.compute(h)
        assert f.pi is None  # noble
        assert f.choice_flag in (CHOICE_SINKHOLE, CHOICE_GRADUATED)
        assert f.type_class.startswith("noble-")

    def test_sto_donor_field(self):
        h = _mock_holon(**STO_DONOR_META)
        f = AttractorField.compute(h)
        assert f.A_M.sign == +1  # donor (dark addiction > allergy)
        assert f.A_P.sign == +1  # donor (golden addiction > allergy)
        assert f.A_G.polarity == "STO"  # Pz > 0.1
        assert f.pi > 0  # positive disposition
        assert "sto" in f.type_class

    def test_sts_acceptor_field(self):
        h = _mock_holon(**STS_ACCEPTOR_META)
        f = AttractorField.compute(h)
        assert f.A_M.sign == -1  # acceptor
        assert f.A_P.sign == -1
        assert f.A_G.polarity == "STS"  # Pz < -0.1
        assert f.pi < 0
        assert "sts" in f.type_class

    def test_noble_graduated(self):
        """High Gz, balanced drives, low Pz → noble-graduated."""
        h = _mock_holon(**NOBLE_META)
        f = AttractorField.compute(h)
        assert f.pi is None
        assert f.choice_flag == CHOICE_GRADUATED  # Gz > 0.7
        assert f.type_class == "noble-graduated"

    def test_archetypal_loads_populated(self):
        h = _mock_holon(**STO_DONOR_META)
        f = AttractorField.compute(h)
        # M load should come from A_M magnitude
        assert 0.0 <= f.archetypal_loads.M <= 1.0
        assert 0.0 <= f.archetypal_loads.Ch <= 1.0

    def test_computed_at_set(self):
        f = AttractorField.compute(_mock_holon())
        assert f.computed_at  # non-empty
        assert "T" in f.computed_at or "+" in f.computed_at  # ISO format


# ─── Serialization ────────────────────────────────────────────────────────

class TestSerialization:
    def test_round_trip_to_dict(self):
        h = _mock_holon(**STO_DONOR_META)
        f = AttractorField.compute(h)
        d = f.to_dict()
        f2 = AttractorField.from_dict(d)
        assert f2.A_M == f.A_M
        assert f2.A_P == f.A_P
        assert f2.A_G == f.A_G
        assert f2.Gamma == f.Gamma
        assert f2.pi == f.pi
        assert f2.type_class == f.type_class
        assert f2.archetypal_loads == f.archetypal_loads
        assert f2.stability == f.stability

    def test_to_dict_has_all_required_keys(self):
        f = AttractorField.compute(_mock_holon())
        d = f.to_dict()
        required = ["computed_at", "A_M", "A_P", "A_G", "Gamma", "pi",
                    "type_class", "choice_flag", "archetypal_loads", "stability"]
        for k in required:
            assert k in d, f"Missing key: {k}"


# ─── Resonance ────────────────────────────────────────────────────────────

class TestResonance:
    def test_transients_dont_resonate(self):
        """Default fields (no metabolic data) are transients → resonance 0."""
        f1 = AttractorField.compute(_mock_holon("H.S11.T01.a"))
        f2 = AttractorField.compute(_mock_holon("H.S11.T01.b", **STO_DONOR_META))
        # f1 is noble-sinkhole but stability might be False; f2 is stable
        # Resonance requires BOTH to be stable types
        r = resonance(f1, f2)
        assert r == 0.0

    def test_sto_donor_and_sts_acceptor_resonate(self):
        """Donor + acceptor pair should have positive resonance."""
        f_sto = AttractorField.compute(_mock_holon("H.S11.T01.sto", **STO_DONOR_META))
        f_sts = AttractorField.compute(_mock_holon("H.S11.T01.sts", **STS_ACCEPTOR_META))
        r = resonance(f_sto, f_sts)
        # donor-acceptor complementarity, but STO-STS Great-Way intersection is weak (0.2)
        # so resonance is positive but small
        assert 0.0 < r <= 1.0

    def test_resonance_in_unit_interval(self):
        f1 = AttractorField.compute(_mock_holon(**STO_DONOR_META))
        f2 = AttractorField.compute(_mock_holon("H.S11.T01.b", **STO_DONOR_META))
        r = resonance(f1, f2)
        assert 0.0 <= r <= 1.0


# ─── Basin topology ───────────────────────────────────────────────────────

class TestBasinTopology:
    def test_sto_basin(self):
        f = AttractorField.compute(_mock_holon(**STO_DONOR_META))
        assert basin_topology(f) == "sto-delocalized"

    def test_sts_basin(self):
        f = AttractorField.compute(_mock_holon(**STS_ACCEPTOR_META))
        assert basin_topology(f) == "sts-localized"

    def test_noble_basin(self):
        f = AttractorField.compute(_mock_holon(**NOBLE_META))
        assert basin_topology(f) == "noble-collapsed"


# ─── Batch operations ─────────────────────────────────────────────────────

class TestBatchOperations:
    def test_compute_all_handles_empty(self):
        assert compute_all([]) == {}

    def test_compute_all_skips_errors(self):
        holons = [_mock_holon(**STO_DONOR_META), _mock_holon("invalid")]
        out = compute_all(holons)
        assert len(out) >= 1

    def test_find_by_type(self):
        h_sto = _mock_holon("H.S11.T01.sto", **STO_DONOR_META)
        h_sts = _mock_holon("H.S11.T01.sts", **STS_ACCEPTOR_META)
        matches = find_by_type([h_sto, h_sts], h_sto.meta.get("attractor_field", {}).get("type_class", ""))
        # Without writing to meta, find_by_type recomputes — so we test with the actual type_class
        f = AttractorField.compute(h_sto)
        matches = find_by_type([h_sto, h_sts], f.type_class)
        assert "H.S11.T01.sto" in matches
        assert "H.S11.T01.sts" not in matches
