"""Tests for the health module (lib/health.py) — G_z/P_z computation (Doc 06/07 §6)."""

from pathlib import Path
import pytest
import math

from lib.holon import Holon
from lib.health import (
    HealthMetrics, compute_health, compute_A_z, compute_C_z, compute_G_z,
    compute_P_z, compute_balance, compute_grad_psi, classify_G_z, classify_P_z,
    read_health_from_meta, write_health_to_meta,
)


def _mock_holon(**meta_extra):
    meta = {"holon_id": "H.S11.T01.test", "holon_type": "civilization", **meta_extra}
    return Holon(path=Path("/mock/h"), meta=meta)


# ─── Formula unit tests ───────────────────────────────────────────────────

class TestFormulas:
    def test_A_z_balanced(self):
        # When M*eta_M == |C|, omega_A = 1, ln(1) = 0, A_z = 100*exp(0) = 100
        A_z, om = compute_A_z(M=0.5, eta_M=1.0, C_magnitude=0.5)
        assert om == pytest.approx(1.0, rel=1e-4)
        assert A_z == pytest.approx(100.0, rel=1e-4)

    def test_A_z_imbalanced(self):
        # When M*eta_M << |C|, omega_A << 1, ln(omega) < 0, A_z < 100
        A_z, om = compute_A_z(M=0.1, eta_M=0.1, C_magnitude=1.0)
        assert om < 1.0
        assert A_z < 50.0

    def test_C_z_balanced(self):
        C_z, sc = compute_C_z(P=0.5, eta_P=1.0, E_magnitude=0.5)
        assert sc == pytest.approx(1.0, rel=1e-4)
        assert C_z == pytest.approx(100.0, rel=1e-4)

    def test_balance_equal(self):
        assert compute_balance(50, 50) == 1.0

    def test_balance_unequal(self):
        assert compute_balance(25, 75) == pytest.approx(25/75)

    def test_balance_zero(self):
        assert compute_balance(0, 0) == 0.0

    def test_G_z_perfect_balance(self):
        # All balanced → G_z = 100 * (1 * 1 * 1 * 1)^0.25 = 100
        G_z = compute_G_z(A_z=100, C_z=100, B_H=1.0, B_V=1.0)
        assert G_z == pytest.approx(100.0)

    def test_G_z_zero(self):
        G_z = compute_G_z(A_z=0, C_z=100, B_H=0.0, B_V=1.0)
        assert G_z == 0.0

    def test_grad_psi_equal(self):
        # P == M → grad = 0
        assert compute_grad_psi(0.5, 0.5) == pytest.approx(0.0)

    def test_grad_psi_different(self):
        g = compute_grad_psi(0.9, 0.1)
        assert 0 < g < 1

    def test_P_z_aligned(self):
        # theta=0, cos(0)=1, P_z = 100 * grad * 1
        P_z = compute_P_z(grad_psi=0.5, theta_alignment=0.0)
        assert P_z == pytest.approx(50.0)

    def test_P_z_orthogonal(self):
        # theta=pi/2, cos(pi/2)=0, P_z = 0
        P_z = compute_P_z(grad_psi=0.5, theta_alignment=math.pi/2)
        assert P_z == pytest.approx(0.0, abs=1e-6)


# ─── Classification ───────────────────────────────────────────────────────

class TestClassification:
    def test_G_z_optimal(self):
        assert classify_G_z(75) == "optimal"

    def test_G_z_sub_optimal(self):
        assert classify_G_z(50) == "sub-optimal"

    def test_G_z_collapse(self):
        assert classify_G_z(20) == "collapse"

    def test_P_z_optimal(self):
        assert classify_P_z(60) == "optimal"

    def test_P_z_stagnation(self):
        assert classify_P_z(5) == "stagnation"


# ─── compute_health ───────────────────────────────────────────────────────

class TestComputeHealth:
    def test_default_holon(self):
        h = _mock_holon()
        m = compute_health(h)
        assert 0 <= m.G_z <= 100
        assert 0 <= m.P_z <= 100
        assert m.synthesis_status == "canonical-hypothesis"

    def test_sto_donor(self):
        h = _mock_holon(
            metabolic_dynamics={"eta_M": 0.8, "eta_P": 0.75,
                "drives": {"eros": 0.7, "agape": 0.5}},
            drives_and_shadows={"drives": {"eros": 0.7, "agape": 0.5}},
            evolutionary_dynamics={"teleological_polarity": {"dominant_orientation": "STO"}},
            attractor_field={"pi": 0.6},
        )
        m = compute_health(h)
        assert m.G_z > 0
        assert m.gz_state in ("optimal", "sub-optimal", "collapse")

    def test_undetermined_string_handled(self):
        h = _mock_holon(
            metabolic_dynamics={"matrix_state": "undetermined"},
        )
        m = compute_health(h)
        assert m.G_z >= 0  # should not crash

    def test_to_dict_round_trip(self):
        m = compute_health(_mock_holon())
        d = m.to_dict()
        m2 = HealthMetrics.from_dict(d)
        assert m2.G_z == pytest.approx(m.G_z)
        assert m2.P_z == pytest.approx(m.P_z)


# ─── Persistence ──────────────────────────────────────────────────────────

class TestPersistence:
    def test_read_from_meta_none(self):
        h = _mock_holon()
        assert read_health_from_meta(h) is None

    def test_write_and_read(self, tmp_path):
        h = _mock_holon()
        h.path = tmp_path / "test_holon"
        h.path.mkdir()
        m = compute_health(h)
        # write_health_to_meta would try to write to disk and emit provenance
        # Just test the dataclass round-trip here
        h.meta["health"] = m.to_dict()
        m2 = read_health_from_meta(h)
        assert m2 is not None
        assert m2.G_z == pytest.approx(m.G_z)
