"""health.py — Computation of the trusted anchor's health metrics: G_z and P_z.

Implements the universal metabolic health metrics specified in:
  - Doc 06 §6 (Microcosmic Metabolic Architecture — the G_z metric)
  - Doc 07 §6 (Macrocosmic Metabolic Architecture — the P_z metric)

These are the trusted anchor's quantitative read-out. Every agent synthesis that
grounds in "the holon's actual health state" should fetch these numbers, not just
read the formulas from the docs.

Formulas (canonical, from Doc 06 §6):
--------------------------------------
Horizontal drive metrics:
  Agency (A_z)   = 100 * exp(-|ln(Ω_A)|)   where Ω_A = (M * η_M) / (|C| + ε)
  Communion (C_z) = 100 * exp(-|ln(σ_C)|)  where σ_C = (P * η_P) / (|E| + ε)

Vertical drive metrics:
  G_z (Agape, integrative efficiency):
    G_z = 100 * (A_z/100 * C_z/100 * B_H * B_V)^(1/4)
    where B_H = min(A_z, C_z) / max(A_z, C_z)   (horizontal balance)
          B_V = min(E_r, A_g) / max(E_r, A_g)    (vertical balance; E_r=eros, A_g=agape)

  P_z (Eros, transcendental tension):
    ∇Ψ = |P - M| / (P + M + ε)                   (structural gradient)
    P_z = 100 * ∇Ψ * cos(θ_alignment)            (polarization power)

Unified:
  Total Metabolic Health = G_z * P_z

Status thresholds (Doc 06 §6.2):
  G_z > 70  : Optimal (Dynamic Goldilocks throughput)
  30 < G_z < 70 : Sub-optimal (active addictions/allergies)
  G_z < 30  : Collapse (severe boundary distortion)

  P_z → 100 : Optimal (high evolutionary tension)
  P_z → 0   : Stagnation (no tension — the sinkhole of indifference)

Storage:
  Computed values are stored in the holon's _meta.yaml under the `health` block.
  See holon_meta.schema.json for the JSON Schema definition.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Optional, Iterable

from .holon import Holon
from .frequency import FrequencyCoordinate, get_density_defaults


# ─── Constants ─────────────────────────────────────────────────────────────

EPSILON = 1e-6  # numerical stability for division


# ─── Dataclasses ───────────────────────────────────────────────────────────

@dataclass
class HealthMetrics:
    """The computed G_z and P_z health metrics for a holon (Doc 06/07 §6).

    All values are on the [0, 100] scale per the canonical formulas.
    """
    # Horizontal drive metrics
    A_z: float = 50.0    # Agency (autonomy coefficient) ∈ [0, 100]
    C_z: float = 50.0    # Communion (connection coefficient) ∈ [0, 100]

    # Balance factors
    B_H: float = 1.0     # Horizontal balance (A_z vs C_z) ∈ [0, 1]
    B_V: float = 1.0     # Vertical balance (Eros vs Agape) ∈ [0, 1]

    # Vertical drive metrics
    G_z: float = 50.0    # Agape / integrative efficiency ∈ [0, 100]
    P_z: float = 0.0     # Eros / transcendental tension ∈ [0, 100]

    # Components
    omega_A: float = 1.0   # Agency ratio (M*η_M)/(|C|+ε)
    sigma_C: float = 1.0   # Communion ratio (P*η_P)/(|E|+ε)
    grad_psi: float = 0.0  # Structural gradient |P-M|/(P+M+ε)
    theta_alignment: float = 0.0  # Alignment angle (radians) with core polarity

    # Interpretation
    gz_state: str = "sub-optimal"    # optimal / sub-optimal / collapse
    pz_state: str = "stagnation"     # optimal / moderate / stagnation
    total_health: float = 0.0        # G_z * P_z

    # Provenance
    computed_at: str = ""
    synthesis_status: str = "canonical-hypothesis"  # joints unvalidated per Doc 06 §6

    def to_dict(self) -> dict:
        return {
            "A_z": round(self.A_z, 4),
            "C_z": round(self.C_z, 4),
            "B_H": round(self.B_H, 4),
            "B_V": round(self.B_V, 4),
            "G_z": round(self.G_z, 4),
            "P_z": round(self.P_z, 4),
            "omega_A": round(self.omega_A, 6),
            "sigma_C": round(self.sigma_C, 6),
            "grad_psi": round(self.grad_psi, 6),
            "theta_alignment": round(self.theta_alignment, 4),
            "gz_state": self.gz_state,
            "pz_state": self.pz_state,
            "total_health": round(self.total_health, 4),
            "computed_at": self.computed_at,
            "synthesis_status": self.synthesis_status,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "HealthMetrics":
        return cls(
            A_z=float(d.get("A_z", 50.0)),
            C_z=float(d.get("C_z", 50.0)),
            B_H=float(d.get("B_H", 1.0)),
            B_V=float(d.get("B_V", 1.0)),
            G_z=float(d.get("G_z", 50.0)),
            P_z=float(d.get("P_z", 0.0)),
            omega_A=float(d.get("omega_A", 1.0)),
            sigma_C=float(d.get("sigma_C", 1.0)),
            grad_psi=float(d.get("grad_psi", 0.0)),
            theta_alignment=float(d.get("theta_alignment", 0.0)),
            gz_state=d.get("gz_state", "sub-optimal"),
            pz_state=d.get("pz_state", "stagnation"),
            total_health=float(d.get("total_health", 0.0)),
            computed_at=d.get("computed_at", ""),
            synthesis_status=d.get("synthesis_status", "canonical-hypothesis"),
        )


# ─── Computation ──────────────────────────────────────────────────────────

def compute_A_z(M: float, eta_M: float, C_magnitude: float) -> tuple[float, float]:
    """Compute Agency (A_z) and the underlying ratio Ω_A.

    A_z = 100 * exp(-|ln(Ω_A)|)  where Ω_A = (M * η_M) / (|C| + ε)

    Returns (A_z, omega_A).
    """
    omega_A = (M * eta_M) / (abs(C_magnitude) + EPSILON)
    if omega_A <= 0:
        return 0.0, omega_A
    A_z = 100.0 * math.exp(-abs(math.log(omega_A)))
    return max(0.0, min(100.0, A_z)), omega_A


def compute_C_z(P: float, eta_P: float, E_magnitude: float) -> tuple[float, float]:
    """Compute Communion (C_z) and the underlying ratio σ_C.

    C_z = 100 * exp(-|ln(σ_C)|)  where σ_C = (P * η_P) / (|E| + ε)

    Returns (C_z, sigma_C).
    """
    sigma_C = (P * eta_P) / (abs(E_magnitude) + EPSILON)
    if sigma_C <= 0:
        return 0.0, sigma_C
    C_z = 100.0 * math.exp(-abs(math.log(sigma_C)))
    return max(0.0, min(100.0, C_z)), sigma_C


def compute_balance(x: float, y: float) -> float:
    """Compute balance factor B = min(x,y) / max(x,y) ∈ [0, 1]."""
    if max(x, y) <= 0:
        return 0.0
    return min(x, y) / max(x, y)


def compute_G_z(A_z: float, C_z: float, B_H: float, B_V: float) -> float:
    """Compute G_z (Agape / integrative efficiency).

    G_z = 100 * (A_z/100 * C_z/100 * B_H * B_V)^(1/4)
    """
    product = (A_z / 100.0) * (C_z / 100.0) * B_H * B_V
    if product <= 0:
        return 0.0
    G_z = 100.0 * (product ** 0.25)
    return max(0.0, min(100.0, G_z))


def compute_grad_psi(P: float, M: float) -> float:
    """Compute the structural gradient ∇Ψ = |P - M| / (P + M + ε)."""
    return abs(P - M) / (P + M + EPSILON)


def compute_P_z(grad_psi: float, theta_alignment: float) -> float:
    """Compute P_z (Eros / transcendental tension).

    P_z = 100 * ∇Ψ * cos(θ_alignment)
    """
    cos_theta = math.cos(theta_alignment)
    P_z = 100.0 * grad_psi * cos_theta
    return max(0.0, min(100.0, P_z))


def classify_G_z(G_z: float) -> str:
    """Classify G_z into operational states (Doc 06 §6.2)."""
    if G_z > 70:
        return "optimal"
    elif G_z > 30:
        return "sub-optimal"
    else:
        return "collapse"


def classify_P_z(P_z: float) -> str:
    """Classify P_z into operational states (Doc 06 §6.2)."""
    if P_z > 50:
        return "optimal"
    elif P_z > 10:
        return "moderate"
    else:
        return "stagnation"


def compute_health(holon: Holon) -> HealthMetrics:
    """Compute the full health metrics (G_z, P_z) for a holon.

    Reads metabolic state from the holon's _meta.yaml. Falls back to neutral
    defaults (0.5) when fields are absent — the result is marked
    `canonical-hypothesis` because the formula joints are unvalidated (Doc 06 §6).

    This is the canonical entry point — `holos health <holon_id>` calls this.
    """
    from datetime import datetime, timezone, timedelta
    _IST = timezone(timedelta(hours=5, minutes=30))

    meta = holon.meta

    # Read the cosmologically generic coordinate to get density-calibrated defaults
    coord = FrequencyCoordinate.from_meta(meta)
    d_defaults = get_density_defaults(coord.density)

    # Read metabolic state (v4 flat blocks or v5 archetypal_mind)
    # Use meta_compat for transparent v4/v5 access
    from .meta_compat import (
        matrix_state, potentiator_access, catalyst_ingestion_rate,
        experience_processing, eros_agape_balance
    )

    def _to_float(val, default=0.5):
        """Safely convert to float, treating 'undetermined'/None/strings as default."""
        if val is None:
            return default
        if isinstance(val, (int, float)):
            return float(val)
        s = str(val).strip().lower()
        if s in ("undetermined", "none", "", "unknown", "null"):
            return default
        try:
            return float(s)
        except (ValueError, TypeError):
            return default

    # Lesser-cycle reservoirs and currencies
    M = _to_float(matrix_state(meta))            # Matrix (current-state organizer)
    P = _to_float(potentiator_access(meta))      # Potentiator (latent-state generator)
    C_mag = _to_float(catalyst_ingestion_rate(meta))   # |C| catalyst magnitude
    E_mag = _to_float(experience_processing(meta))     # |E| experience magnitude

    # Digestion efficiencies — use density-substrate-calibrated defaults (not hardcoded 0.7)
    metabolic = meta.get("metabolic_dynamics", {}) or {}
    eta_M = float(metabolic.get("matrix_digestion_efficiency",
                                 metabolic.get("eta_M", d_defaults["eta_M"])))
    eta_P = float(metabolic.get("potentiator_digestion_efficiency",
                                 metabolic.get("eta_P", d_defaults["eta_P"])))

    # Compute horizontal drive metrics
    A_z, omega_A = compute_A_z(M, eta_M, C_mag)
    C_z, sigma_C = compute_C_z(P, eta_P, E_mag)

    # Compute balance factors
    B_H = compute_balance(A_z, C_z)

    # Vertical drives: Eros and Agape — use density-calibrated defaults
    drives = meta.get("drives_and_shadows", {}).get("drives", {}) or \
             metabolic.get("drives", {}) or {}
    eros = float(drives.get("eros", d_defaults["eros"]))
    agape = float(drives.get("agape", d_defaults["agape"]))
    B_V = compute_balance(eros, agape)

    # Compute G_z
    G_z = compute_G_z(A_z, C_z, B_H, B_V)

    # Compute P_z
    grad_psi = compute_grad_psi(P, M)

    # theta_alignment: alignment with core polarity choice
    # Read from evolutionary_dynamics.teleological_polarity or attractor_field.pi
    evolutionary = meta.get("evolutionary_dynamics", {}) or {}
    teleo = evolutionary.get("teleological_polarity", {}) or {}
    dominant_orientation = teleo.get("dominant_orientation", "")

    # Get pi from attractor_field if present
    attractor = meta.get("attractor_field", {}) or {}
    pi = attractor.get("pi")

    # theta_alignment: 0 if aligned with polarity, π/2 if neutral, etc.
    # Simple model: if pi is non-null and dominant_orientation matches, alignment is strong (theta=0)
    # If neutral/depolared, theta = π/2 (cos = 0, P_z = 0)
    if pi is None or abs(pi) < 0.05:
        # Depolarized — sinkhole of indifference
        theta_alignment = math.pi / 2  # cos(π/2) = 0
    elif (pi > 0 and dominant_orientation == "STO") or (pi < 0 and dominant_orientation == "STS"):
        theta_alignment = 0.0  # fully aligned
    elif (pi > 0 and dominant_orientation == "STS") or (pi < 0 and dominant_orientation == "STO"):
        theta_alignment = math.pi  # anti-aligned (cos(π) = -1, but P_z clamped to 0)
    else:
        theta_alignment = math.pi / 4  # partially aligned (45°)

    P_z = compute_P_z(grad_psi, theta_alignment)

    # Classify
    gz_state = classify_G_z(G_z)
    pz_state = classify_P_z(P_z)
    total_health = G_z * P_z

    return HealthMetrics(
        A_z=A_z, C_z=C_z, B_H=B_H, B_V=B_V,
        G_z=G_z, P_z=P_z,
        omega_A=omega_A, sigma_C=sigma_C,
        grad_psi=grad_psi, theta_alignment=theta_alignment,
        gz_state=gz_state, pz_state=pz_state,
        total_health=total_health,
        computed_at=datetime.now(_IST).isoformat(timespec="seconds"),
        synthesis_status="canonical-hypothesis",  # Doc 06 §6 joints unvalidated
    )


# ─── Persistence ──────────────────────────────────────────────────────────

def write_health_to_meta(holon: Holon, metrics: Optional[HealthMetrics] = None,
                          *, agent: str = "holos-cli") -> HealthMetrics:
    """Compute (if needed) and write health metrics to the holon's _meta.yaml.

    Emits a provenance event (Phase 0: wire kb.append_event).
    """
    from .holon import write_meta_with_provenance
    if metrics is None:
        metrics = compute_health(holon)
    holon.meta["health"] = metrics.to_dict()
    write_meta_with_provenance(holon.path, holon.meta, agent=agent,
                                action="health-computed", target="health",
                                status=metrics.gz_state,
                                G_z=metrics.G_z, P_z=metrics.P_z)
    return metrics


def read_health_from_meta(holon: Holon) -> Optional[HealthMetrics]:
    """Read health metrics from a holon's _meta.yaml, or None if absent."""
    block = holon.meta.get("health")
    if not block:
        return None
    return HealthMetrics.from_dict(block)


# ─── Batch operations ─────────────────────────────────────────────────────

def compute_all_health(holons: Iterable[Holon]) -> dict[str, HealthMetrics]:
    """Compute health metrics for every holon. Returns {holon_id: metrics}."""
    out = {}
    for h in holons:
        try:
            m = compute_health(h)
            out[h.holon_id or h.path.name] = m
        except Exception:
            continue
    return out
