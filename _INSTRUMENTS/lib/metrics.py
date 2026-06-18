"""Canonical metric formulas for HoloOS ontology (Docs 06/07).

Computes Agency/Communion coefficients, Goldilocks Coherence (G_z),
Polarization Power (P_z), and supporting metrics from _meta.yaml data.

G_z measures integrative efficiency of the lesser cycle.
P_z measures transcendental tension of the greater cycle.
Total health = G_z * P_z / 100.

Usage:
    from lib.metrics import compute_all_metrics
    results = compute_all_metrics(meta)
"""

from __future__ import annotations

import math
from typing import Any

EPSILON = 1e-9


# ── Primal metric functions ────────────────────────────────────────────────────

def compute_omega_A(M: float, eta_M: float, C: float) -> float:
    """Boundary resistance: Ω_A = M · η_M / (|C| + ε)."""
    return M * eta_M / (abs(C) + EPSILON)


def compute_sigma_C(P: float, eta_P: float, E: float) -> float:
    """Field conductance: σ_C = P · η_P / (|E| + ε)."""
    return P * eta_P / (abs(E) + EPSILON)


# ── Coefficients ──────────────────────────────────────────────────────────────

def compute_Az(M: float, eta_M: float, C: float) -> float:
    """Agency/Autonomy Coefficient: A_z = 100 · exp(-|ln(Ω_A)|)."""
    omega = compute_omega_A(M, eta_M, C)
    return 100.0 * math.exp(-abs(math.log(omega + EPSILON)))


def compute_Cz(P: float, eta_P: float, E: float) -> float:
    """Communion/Connection Coefficient: C_z = 100 · exp(-|ln(σ_C)|)."""
    sigma = compute_sigma_C(P, eta_P, E)
    return 100.0 * math.exp(-abs(math.log(sigma + EPSILON)))


# ── Structural potential ──────────────────────────────────────────────────────

def compute_nabla_psi(P: float, M: float) -> float:
    """Structural potential gradient: ∇Ψ = |P - M| / (P + M + ε)."""
    return abs(P - M) / (P + M + EPSILON)


# ── Balance metrics ───────────────────────────────────────────────────────────

def compute_Bh(Az: float, Cz: float) -> float:
    """Horizontal balance: B_H = min(A_z, C_z) / max(A_z, C_z)."""
    lo, hi = sorted([Az, Cz])
    return lo / (hi + EPSILON)


def compute_Bv(nabla_psi: float, eta_M: float, eta_P: float) -> float:
    """Vertical balance: B_V = min(∇Ψ, η_M·η_P) / max(∇Ψ, η_M·η_P)."""
    product = eta_M * eta_P
    lo, hi = sorted([nabla_psi, product])
    return lo / (hi + EPSILON)


# ── Composite metrics ────────────────────────────────────────────────────────

def compute_Gz(Az: float, Cz: float, Bh: float, Bv: float) -> float:
    """Goldilocks Coherence: G_z = 100 · (A_z/100 · C_z/100 · B_H · B_V)^(1/4)."""
    inner = (Az / 100.0) * (Cz / 100.0) * Bh * Bv
    if inner < 0:
        inner = 0.0
    return 100.0 * inner ** 0.25


def compute_Pz(nabla_psi: float, cos_theta: float) -> float:
    """Polarization Power: P_z = 100 · ∇Ψ · cos(θ_alignment)."""
    return 100.0 * nabla_psi * cos_theta


# ── Classification ────────────────────────────────────────────────────────────

def classify_Gz(Gz: float) -> str:
    """Classify Goldilocks Coherence."""
    if Gz > 70:
        return "optimal"
    if Gz > 30:
        return "sub_optimal"
    return "collapse"


def classify_Pz(Pz: float) -> str:
    """Classify Polarization Power."""
    if Pz > 70:
        return "optimal"
    if Pz > 30:
        return "polarizing"
    return "sinkhole"


# ── Meta dict extraction ──────────────────────────────────────────────────────

def _safe_float(val: Any, default: float = 0.0) -> float:
    """Convert meta value to float, defaulting on strings/errors."""
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, str):
        mapping = {
            "low": 0.25, "medium": 0.5, "high": 0.75, "very_high": 0.9,
            "none": 0.0, "minimal": 0.1, "moderate": 0.5, "strong": 0.8,
            "balanced": 0.5, "eros_dominant": 0.75, "agape_dominant": 0.75,
            "stagnant": 0.2, "fluid": 0.8, "undetermined": 0.5,
            "positive": 0.7, "negative": 0.3,
        }
        return mapping.get(val.lower(), default)
    return default


def _cos_theta_from_orientation(val: Any) -> float:
    """Map dominant_orientation string to cos(θ) ∈ [0, 1]."""
    if isinstance(val, (int, float)):
        return max(0.0, min(1.0, float(val)))
    mapping = {
        "balanced": 0.707, "eros_forward": 0.85, "agape_forward": 0.85,
        "stagnant": 0.2, "dynamic": 0.9, "unified": 1.0,
        "fragmented": 0.1, "polarized": 0.3, "integrated": 0.95,
        "positive": 0.8, "negative": 0.2, "undetermined": 0.5,
    }
    if isinstance(val, str):
        return mapping.get(val.lower(), 0.5)
    return 0.5


def _eta_from_balance(val: Any) -> float:
    """Map eros_agape_balance to η ∈ (0, 1]."""
    if isinstance(val, (int, float)):
        return max(0.05, min(1.0, float(val)))
    mapping = {
        "balanced": 0.7, "eros_dominant": 0.85, "agape_dominant": 0.85,
        "extreme_eros": 0.95, "extreme_agape": 0.95,
        "undetermined": 0.5, "none": 0.3,
    }
    if isinstance(val, str):
        return mapping.get(val.lower(), 0.5)
    return 0.5


# ── Full computation ──────────────────────────────────────────────────────────

def compute_all_metrics(meta: dict) -> dict[str, Any]:
    """Compute all metrics from a meta dict (_meta.yaml v5 structure).

    Returns dict with: Az, Cz, Gz, Pz, Bh, Bv, nabla_psi, omega_A, sigma_C,
    eta_M, eta_P, cos_theta, Gz_state, Pz_state, total_health, reservoirs.
    """
    am = meta.get("archetypal_mind") or {}
    lc = am.get("lesser_cycle") or {}
    gc = am.get("greater_cycle") or {}
    drives_block = am.get("drives") or {}
    evol = meta.get("evolutionary_dynamics") or {}
    tp = evol.get("teleological_polarity") or {}

    # Reservoir fills
    M = _safe_float(lc.get("matrix", {}).get("fill_level", 0.5))
    P = _safe_float(lc.get("potentiator", {}).get("fill_level", 0.5))
    C = _safe_float(lc.get("catalyst", {}).get("ingestion_rate", 0.5))
    E = _safe_float(lc.get("experience", {}).get("processing_quality", 0.5))

    # Drives → η coefficients
    eab = drives_block.get("eros_agape_balance", 0.5)
    eta_M = _eta_from_balance(eab)
    eta_P = _eta_from_balance(eab)

    # Polarity
    cos_theta = _cos_theta_from_orientation(tp.get("dominant_orientation", 0.5))

    # Primal metrics
    omega_A = compute_omega_A(M, eta_M, C)
    sigma_C = compute_sigma_C(P, eta_P, E)

    # Coefficients
    Az = compute_Az(M, eta_M, C)
    Cz = compute_Cz(P, eta_P, E)

    # Structural gradient
    nabla_psi = compute_nabla_psi(P, M)

    # Balance
    Bh = compute_Bh(Az, Cz)
    Bv = compute_Bv(nabla_psi, eta_M, eta_P)

    # Composites
    Gz = compute_Gz(Az, Cz, Bh, Bv)
    Pz = compute_Pz(nabla_psi, cos_theta)

    # Classification
    Gz_state = classify_Gz(Gz)
    Pz_state = classify_Pz(Pz)

    # Total health
    total_health = Gz * Pz / 100.0

    return {
        "Az": Az,
        "Cz": Cz,
        "Gz": Gz,
        "Pz": Pz,
        "Bh": Bh,
        "Bv": Bv,
        "nabla_psi": nabla_psi,
        "omega_A": omega_A,
        "sigma_C": sigma_C,
        "eta_M": eta_M,
        "eta_P": eta_P,
        "cos_theta": cos_theta,
        "Gz_state": Gz_state,
        "Pz_state": Pz_state,
        "total_health": total_health,
        "reservoirs": {
            "M": M,
            "P": P,
            "C": C,
            "E": E,
        },
    }


# ── Reservoir dynamics ────────────────────────────────────────────────────────

def update_reservoir_fill(meta: dict, event_type: str, magnitude: float = 0.1) -> dict:
    """Update M/P fill levels based on lesser-cycle events.

    Event types:
        ingest_catalyst  — C increases, M decreases slightly
        process_experience — E increases, P decreases slightly
        transform        — M and P shift toward balance
        choice           — P increases, M decreases (polarization)

    Returns the updated meta dict (mutated in place).
    """
    am = meta.setdefault("archetypal_mind", {})
    lc = am.setdefault("lesser_cycle", {})
    matrix = lc.setdefault("matrix", {})
    pot = lc.setdefault("potentiator", {})
    catalyst = lc.setdefault("catalyst", {})
    exper = lc.setdefault("experience", {})

    M = _safe_float(matrix.get("fill_level", 0.5))
    P = _safe_float(pot.get("fill_level", 0.5))
    C = _safe_float(catalyst.get("ingestion_rate", 0.5))
    E = _safe_float(exper.get("processing_quality", 0.5))

    m = max(0.0, min(1.0, magnitude))

    if event_type == "ingest_catalyst":
        C = min(1.0, C + m)
        M = max(0.0, M - m * 0.3)
    elif event_type == "process_experience":
        E = min(1.0, E + m)
        P = max(0.0, P - m * 0.3)
    elif event_type == "transform":
        diff = P - M
        shift = diff * m
        M = max(0.0, min(1.0, M + shift))
        P = max(0.0, min(1.0, P - shift))
    elif event_type == "choice":
        P = min(1.0, P + m)
        M = max(0.0, M - m * 0.5)

    matrix["fill_level"] = round(M, 4)
    pot["fill_level"] = round(P, 4)
    catalyst["ingestion_rate"] = round(C, 4)
    exper["processing_quality"] = round(E, 4)

    return meta


# ── Self-tests ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Basic metric correctness
    assert abs(compute_omega_A(0.5, 0.7, 0.3) - 0.5 * 0.7 / 0.3) < 1e-6
    assert abs(compute_sigma_C(0.6, 0.8, 0.4) - 0.6 * 0.8 / 0.4) < 1e-6

    # Balanced holon: M=P=0.5 → Ω=σ → A_z=C_z → B_H=1.0
    az = compute_Az(0.5, 0.7, 0.3)
    cz = compute_Cz(0.5, 0.7, 0.3)
    assert abs(az - cz) < 1e-6, f"Az {az} != Cz {cz}"
    assert abs(compute_Bh(az, cz) - 1.0) < 1e-6

    # nabla_psi = 0 when P == M
    assert abs(compute_nabla_psi(0.5, 0.5)) < EPSILON

    # Gz range [0, 100]
    gz = compute_Gz(az, cz, 1.0, 1.0)
    assert 0.0 <= gz <= 100.0, f"Gz {gz} out of range"

    # Classification
    assert classify_Gz(80.0) == "optimal"
    assert classify_Gz(50.0) == "sub_optimal"
    assert classify_Gz(10.0) == "collapse"
    assert classify_Pz(80.0) == "optimal"
    assert classify_Pz(50.0) == "polarizing"
    assert classify_Pz(10.0) == "sinkhole"

    # Full computation with minimal meta
    test_meta = {
        "archetypal_mind": {
            "lesser_cycle": {
                "matrix": {"fill_level": 0.5},
                "potentiator": {"fill_level": 0.5},
                "catalyst": {"ingestion_rate": 0.5},
                "experience": {"processing_quality": 0.5},
            },
            "drives": {"eros_agape_balance": "balanced"},
        },
        "evolutionary_dynamics": {
            "teleological_polarity": {"dominant_orientation": "balanced"},
        },
    }
    result = compute_all_metrics(test_meta)
    assert "Az" in result and "total_health" in result
    assert result["Gz_state"] in ("optimal", "sub_optimal", "collapse")
    assert result["Pz_state"] in ("optimal", "polarizing", "sinkhole")

    # Reservoir update
    update_reservoir_fill(test_meta, "ingest_catalyst", 0.2)
    new_C = test_meta["archetypal_mind"]["lesser_cycle"]["catalyst"]["ingestion_rate"]
    assert new_C > 0.5, f"C should increase: {new_C}"

    print("All metrics tests passed.")
