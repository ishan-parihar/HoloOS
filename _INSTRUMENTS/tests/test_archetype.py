"""Tests for the archetype module (lib/archetype.py).

Tests the 8-role archetypal anatomy M·P·C·E·S·T·G·Ch specified in
_THEORY/02_Ontology/03_Archetypal_Anatomy/08_Universal_Archetype_Anatomy.md
and operationalized in
_THEORY/02_Ontology/02_Engine/20_Attractor_Field_Model.md §5.
"""

from pathlib import Path
import pytest

from lib.holon import Holon
from lib.attractor import ArchetypalLoads, CouplingTensor, AttractorField
from lib.archetype import (
    ArchetypalConfiguration, ArchetypeRole, generate_configuration,
    generate_for_density, loop_a_status, loop_b_status, drive_balance,
    named_archetypes_for_role, named_archetypes_for_complex, complex_loads,
    significator_accumulation, transformation_threshold_check,
    cycle_coupling_summary, ROLES, LOOP_A_ROLES, LOOP_B_ROLES,
    ROLE_METADATA, NAMED_ARCHETYPES, DENSITY_COMPLEXES,
)


# ─── Fixtures ─────────────────────────────────────────────────────────────

def _mock_holon(holon_id="H.S11.T01.test", **meta_extra):
    meta = {"holon_id": holon_id, "holon_type": "civilization", **meta_extra}
    return Holon(path=Path(f"/mock/{holon_id}"), meta=meta)


DONOR_LOADS = ArchetypalLoads(M=0.8, P=0.6, C=0.5, E=0.7, S=0.75, T=0.3, G=0.65, Ch=0.6)


# ─── Constants ────────────────────────────────────────────────────────────

class TestConstants:
    def test_eight_roles(self):
        assert ROLES == ("M", "P", "C", "E", "S", "T", "G", "Ch")

    def test_loop_a_roles(self):
        assert set(LOOP_A_ROLES) == {"M", "C", "P", "E"}

    def test_loop_b_roles(self):
        assert set(LOOP_B_ROLES) == {"S", "T", "G", "Ch"}

    def test_role_metadata_complete(self):
        for role in ROLES:
            assert role in ROLE_METADATA
            assert "name" in ROLE_METADATA[role]
            assert "loop" in ROLE_METADATA[role]
            assert "kind" in ROLE_METADATA[role]
            assert ROLE_METADATA[role]["loop"] in ("A", "B")

    def test_22_named_archetypes(self):
        assert len(NAMED_ARCHETYPES) == 22
        for n, info in NAMED_ARCHETYPES.items():
            assert 1 <= n <= 22
            assert "name" in info
            assert "complex" in info
            assert "role" in info
            assert info["complex"] in ("Mind", "Body", "Spirit", "Choice")

    def test_density_complexes(self):
        assert DENSITY_COMPLEXES[1] == ("body",)
        assert DENSITY_COMPLEXES[2] == ("body", "mind")
        for d in range(3, 8):
            assert "spirit" in DENSITY_COMPLEXES[d]


# ─── ArchetypeRole ────────────────────────────────────────────────────────

class TestArchetypeRole:
    def test_construction(self):
        r = ArchetypeRole(code="M", name="Matrix", loop="A", kind="reservoir", load=0.7)
        assert r.code == "M"
        assert r.name == "Matrix"
        assert r.loop == "A"
        assert r.kind == "reservoir"
        assert r.load == 0.7

    def test_to_dict(self):
        r = ArchetypeRole(code="Ch", name="Choice", loop="B", kind="currency", load=0.3)
        d = r.to_dict()
        assert d == {"code": "Ch", "name": "Choice", "loop": "B",
                     "kind": "currency", "load": 0.3}


# ─── ArchetypalConfiguration ──────────────────────────────────────────────

class TestArchetypalConfiguration:
    def test_from_loads_creates_eight_roles(self):
        cfg = ArchetypalConfiguration.from_loads(DONOR_LOADS)
        assert len(cfg.roles) == 8
        codes = [r.code for r in cfg.roles]
        assert codes == list(ROLES)

    def test_loop_a_property(self):
        cfg = ArchetypalConfiguration.from_loads(DONOR_LOADS)
        loop_a_codes = [r.code for r in cfg.loop_a]
        assert set(loop_a_codes) == {"M", "P", "C", "E"}

    def test_loop_b_property(self):
        cfg = ArchetypalConfiguration.from_loads(DONOR_LOADS)
        loop_b_codes = [r.code for r in cfg.loop_b]
        assert set(loop_b_codes) == {"S", "T", "G", "Ch"}

    def test_throughput(self):
        cfg = ArchetypalConfiguration.from_loads(DONOR_LOADS)
        expected = (0.8 + 0.5 + 0.6 + 0.7) / 4.0
        assert cfg.loop_a_throughput == pytest.approx(expected)

    def test_pressure(self):
        cfg = ArchetypalConfiguration.from_loads(DONOR_LOADS)
        expected = (0.75 + 0.3 + 0.65 + 0.6) / 4.0
        assert cfg.loop_b_pressure == pytest.approx(expected)

    def test_dominant_role(self):
        cfg = ArchetypalConfiguration.from_loads(DONOR_LOADS)
        assert cfg.dominant_role.code == "M"  # 0.8 is the highest

    def test_weakest_role(self):
        cfg = ArchetypalConfiguration.from_loads(DONOR_LOADS)
        assert cfg.weakest_role.code == "T"  # 0.3 is the lowest

    def test_to_dict_has_loads_and_roles(self):
        cfg = ArchetypalConfiguration.from_loads(DONOR_LOADS)
        d = cfg.to_dict()
        assert "loads" in d
        assert "roles" in d
        assert len(d["roles"]) == 8
        assert d["dominant_role"] == "M"
        assert d["weakest_role"] == "T"


# ─── generate_configuration ───────────────────────────────────────────────

class TestGenerateConfiguration:
    def test_reads_existing_attractor_field(self):
        """If the holon has an attractor_field in meta, use its loads."""
        meta = {
            "holon_id": "H.S11.T01.test",
            "holon_type": "civilization",
            "attractor_field": {
                "A_M": {"magnitude": 0.9, "sign": 1},
                "A_P": {"magnitude": 0.7, "sign": 0},
                "A_G": {"magnitude": 0.6, "sign": 0, "polarity": "STO"},
                "Gamma": {"Ag": 0.6, "Cm": 0.4, "Er": 0.7, "Agp": 0.5},
                "pi": 0.5,
                "type_class": "weak-donor-sto",
                "choice_flag": None,
                "archetypal_loads": {"M": 0.9, "P": 0.7, "C": 0.4, "E": 0.5,
                                     "S": 0.6, "T": 0.2, "G": 0.6, "Ch": 0.5},
                "stability": {"self_consistent": True, "bondable": True, "persistent": True},
                "computed_at": "2026-07-03T12:00:00+05:30",
            }
        }
        h = Holon(path=Path("/mock/h"), meta=meta)
        cfg = generate_configuration(h)
        assert cfg.loads.M == 0.9
        assert cfg.loads.T == 0.2

    def test_computes_if_no_field(self):
        h = _mock_holon()
        cfg = generate_configuration(h)
        assert len(cfg.roles) == 8


# ─── generate_for_density ─────────────────────────────────────────────────

class TestGenerateForDensity:
    def test_density_1_body_only(self):
        cfg = generate_for_density(1)
        assert cfg.loads.M == 0.5  # default

    def test_density_3_three_complexes(self):
        cfg = generate_for_density(3)
        assert len(cfg.roles) == 8

    def test_invalid_density_raises(self):
        with pytest.raises(ValueError):
            generate_for_density(8)

    def test_overrides(self):
        cfg = generate_for_density(3, {"M": 0.9, "T": 0.5})
        assert cfg.loads.M == 0.9
        assert cfg.loads.T == 0.5
        assert cfg.loads.P == 0.5  # default


# ─── Loop status functions ────────────────────────────────────────────────

class TestLoopStatus:
    def test_loop_a_balanced(self):
        cfg = ArchetypalConfiguration.from_loads(
            ArchetypalLoads(M=0.5, C=0.5, P=0.5, E=0.5))
        status = loop_a_status(cfg)
        assert status["status"] == "balanced"
        assert abs(status["intake_output_balance"]) < 0.2

    def test_loop_a_acceptor_loaded(self):
        cfg = ArchetypalConfiguration.from_loads(
            ArchetypalLoads(M=0.5, C=0.9, P=0.5, E=0.3))
        status = loop_a_status(cfg)
        assert status["status"] == "acceptor-loaded"

    def test_loop_a_donor_loaded(self):
        cfg = ArchetypalConfiguration.from_loads(
            ArchetypalLoads(M=0.5, C=0.3, P=0.5, E=0.9))
        status = loop_a_status(cfg)
        assert status["status"] == "donor-loaded"

    def test_loop_b_dormant(self):
        cfg = ArchetypalConfiguration.from_loads(
            ArchetypalLoads(S=0.5, T=0.1, G=0.5, Ch=0.0))
        status = loop_b_status(cfg)
        assert status["transformation_status"] == "dormant"
        assert status["polarity_commitment"] == "uncommitted"

    def test_loop_b_firing(self):
        cfg = ArchetypalConfiguration.from_loads(
            ArchetypalLoads(S=0.8, T=0.9, G=0.7, Ch=0.6))
        status = loop_b_status(cfg)
        assert status["transformation_status"] == "firing"
        assert status["polarity_commitment"] == "committed"


# ─── Drive balance ────────────────────────────────────────────────────────

class TestDriveBalance:
    def test_balanced_diagnosis(self):
        cfg = ArchetypalConfiguration.from_loads(DONOR_LOADS)
        gamma = CouplingTensor()  # all 0.5
        bal = drive_balance(cfg, gamma)
        assert bal["balance_multiplier"] == 1.0
        assert "balanced" in bal["diagnosis"]

    def test_agency_dominant_diagnosis(self):
        cfg = ArchetypalConfiguration.from_loads(DONOR_LOADS)
        gamma = CouplingTensor(Ag=0.9, Cm=0.1, Er=0.5, Agp=0.5)
        bal = drive_balance(cfg, gamma)
        assert "agency-dominant" in bal["diagnosis"]

    def test_eros_dominant_diagnosis(self):
        cfg = ArchetypalConfiguration.from_loads(DONOR_LOADS)
        gamma = CouplingTensor(Ag=0.5, Cm=0.5, Er=0.9, Agp=0.1)
        bal = drive_balance(cfg, gamma)
        assert "eros-dominant" in bal["diagnosis"]


# ─── Named archetypes ─────────────────────────────────────────────────────

class TestNamedArchetypes:
    def test_role_M_has_three_named(self):
        """The Matrix role is elaborated by Mind/Body/Spirit complexes."""
        archs = named_archetypes_for_role("M")
        assert len(archs) == 3
        complexes = [a["complex"] for a in archs]
        assert "Mind" in complexes
        assert "Body" in complexes
        assert "Spirit" in complexes

    def test_role_Ch_has_one_named(self):
        """The Choice role is only The Fool (22)."""
        archs = named_archetypes_for_role("Ch")
        assert len(archs) == 1
        assert archs[0]["number"] == 22
        assert archs[0]["name"] == "The Fool"

    def test_complex_mind_has_seven(self):
        archs = named_archetypes_for_complex("Mind")
        assert len(archs) == 7
        numbers = [a["number"] for a in archs]
        assert numbers == [1, 2, 3, 4, 5, 6, 7]

    def test_complex_choice_has_one(self):
        archs = named_archetypes_for_complex("Choice")
        assert len(archs) == 1
        assert archs[0]["number"] == 22


# ─── Complex loads ────────────────────────────────────────────────────────

class TestComplexLoads:
    def test_density_1_has_body_and_shared(self):
        cfg = ArchetypalConfiguration.from_loads(DONOR_LOADS)
        out = complex_loads(cfg, 1)
        assert "body" in out
        assert "_shared" in out
        assert "mind" not in out
        assert "spirit" not in out

    def test_density_3_has_all_complexes(self):
        cfg = ArchetypalConfiguration.from_loads(DONOR_LOADS)
        out = complex_loads(cfg, 3)
        assert "body" in out
        assert "mind" in out
        assert "spirit" in out
        assert "_shared" in out

    def test_shared_has_four_greater_cycle_roles(self):
        cfg = ArchetypalConfiguration.from_loads(DONOR_LOADS)
        out = complex_loads(cfg, 3)
        shared = out["_shared"]
        for role in ("S", "T", "G", "Ch"):
            assert role in shared


# ─── Cycle coupling ───────────────────────────────────────────────────────

class TestCycleCoupling:
    def test_significator_accumulation(self):
        # S_t = S_{t-1} + w_t * γ^t * e_t
        # S_0=0.5, e_t=0.4, w=1.0, γ=0.9 → 0.5 + 1.0 * 0.9 * 0.4 = 0.86
        s_next = significator_accumulation(0.5, 0.4, weight=1.0, gamma=0.9)
        assert s_next == pytest.approx(0.86)

    def test_transformation_threshold_not_crossed(self):
        # S=0.5, P=0.5, G=0.5 → product 0.125 < 0.7
        assert not transformation_threshold_check(0.5, 0.5, 0.5, theta=0.7)

    def test_transformation_threshold_crossed(self):
        # S=0.9, P=0.9, G=0.9 → product 0.729 > 0.7
        assert transformation_threshold_check(0.9, 0.9, 0.9, theta=0.7)

    def test_cycle_coupling_summary_accumulating(self):
        cfg = ArchetypalConfiguration.from_loads(
            ArchetypalLoads(M=0.5, C=0.3, P=0.5, E=0.2, S=0.4, T=0.1, G=0.5, Ch=0.0))
        summary = cycle_coupling_summary(cfg)
        assert summary["coupling_state"] == "accumulating"
        assert not summary["will_transform"]

    def test_cycle_coupling_summary_imminent(self):
        cfg = ArchetypalConfiguration.from_loads(
            ArchetypalLoads(M=0.9, C=0.5, P=0.9, E=0.8, S=0.9, T=0.3, G=0.9, Ch=0.5))
        summary = cycle_coupling_summary(cfg)
        # S_next = 0.9 + 0.8 = 1.7; product 1.7*0.9*0.9 = 1.377 > 0.7
        assert summary["will_transform"]
        assert summary["coupling_state"] == "imminent-transformation"
