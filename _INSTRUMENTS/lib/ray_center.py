"""ray_center.py — Vibrational frequency, crystallization, and 6-phase transmutation position.

Implements the vibrational-frequency ontology (Doc 08.2). Each holon operates at a specific
ray-center (D1-D7, VIBGYOR) with a crystallization level and a position in the 6-phase
between-stage transmutation cycle.

The 6-phase transmutation cycle (Doc 08.2 §2):
  1. Crystallization (at D_n — ray center stabilizes)
  2. Saturation (all Catalyst at frequency n processed)
  3. Catalytic Interference (Catalyst demands higher frequency)
  4. Membrane Formation (the Veil separates old/new pathways)
  5. Transformation (greater-cycle T fires — quantum leap)
  6. New Crystallization (at D_{n+1})
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Optional
from datetime import datetime, timezone, timedelta

from .holon import Holon
from .health import compute_health, read_health_from_meta
from .frequency import FrequencyCoordinate, DENSITY_TO_RAY, DENSITY_VEIL_STATUS, DENSITY_DEFAULTS

_IST = timezone(timedelta(hours=5, minutes=30))

# VIBGYOR ray → density mapping (Doc 08.2 §1.2, Doc 01.4 §2.4)
RAY_TO_DENSITY = {
    "Red": 1, "Orange": 2, "Yellow": 3, "Green": 4,
    "Blue": 5, "Indigo": 6, "Violet": 7,
}
DENSITY_TO_RAY = {v: k for k, v in RAY_TO_DENSITY.items()}

# The 6 transmutation phases
TRANSMUTATION_PHASES = [
    "crystallization",       # Phase 1: ray center stabilizing
    "saturation",            # Phase 2: all Catalyst at this frequency processed
    "catalytic_interference", # Phase 3: Catalyst demands higher frequency
    "membrane_formation",    # Phase 4: Veil separates old/new pathways
    "transformation",        # Phase 5: quantum leap (harvest)
    "new_crystallization",   # Phase 6: stabilizing at new density
]


@dataclass
class RayCenterState:
    """The vibrational-frequency state of a holon (Doc 08.2)."""
    density: int = 3                # Current density (1-7)
    ray: str = "Yellow"             # Current ray (VIBGYOR)
    crystallization: float = 0.0    # 0-1, how crystallized (from G_z)
    transmutation_phase: str = "crystallization"  # Which of the 6 phases
    sub_density: str = ""           # Sub-density position (e.g. "D3.3")
    veil_status: str = "active"     # active | thinning | dissolved | absent
    computed_at: str = ""
    synthesis_status: str = "canonical-hypothesis"

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "RayCenterState":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


def compute_ray_center(holon: Holon) -> RayCenterState:
    """Compute the ray-center state from the holon's health metrics and metabolic state.

    The density is inferred from the holon's scale_code or stage_of_complexity.
    The crystallization is derived from G_z (higher G_z = more crystallized).
    The transmutation phase is inferred from G_z, P_z, and specialization state.
    """
    meta = holon.meta

    # Read density from the cosmologically generic coordinate (frequency.py)
    # This reads the independent 'density' field from _meta.yaml, falling back to
    # scale-code inference for backward compatibility.
    coord = FrequencyCoordinate.from_meta(meta)
    density = coord.density

    ray = DENSITY_TO_RAY.get(density, "Yellow")

    # Crystallization from G_z (normalized to 0-1)
    health = read_health_from_meta(holon) or compute_health(holon)
    crystallization = min(1.0, health.G_z / 100.0)

    # Transmutation phase inference
    # Phase 1 (crystallization): G_z < 70, not yet stable
    # Phase 2 (saturation): G_z >= 70, P_z building
    # Phase 3 (interference): specialization detected (catalytic interference)
    # Phase 4 (membrane): membranes exist in specialization
    # Phase 5 (transformation): transformation_fired in specialization
    # Phase 6 (new_crystallization): post-transformation (rare at D3)
    spec = meta.get("specialization", {})
    if spec:
        interference = spec.get("step1_interference", {})
        membranes = spec.get("step2_membranes", [])
        integration = spec.get("step4_parent_integration", {})
        if integration.get("transformation_fired"):
            phase = "new_crystallization"
        elif membranes:
            phase = "membrane_formation"
        elif interference.get("detected"):
            phase = "catalytic_interference"
        elif health.G_z >= 70 and health.P_z > 20:
            phase = "saturation"
        else:
            phase = "crystallization"
    else:
        if health.G_z >= 70 and health.P_z > 30:
            phase = "saturation"
        elif health.G_z >= 70:
            phase = "crystallization"
        else:
            phase = "crystallization"

    # Veil status by density
    veil_status = {1: "absent", 2: "absent", 3: "active",
                   4: "thinning", 5: "dissolved", 6: "absent", 7: "absent"}
    veil = veil_status.get(density, "active")

    # Sub-density (approximate position within the density)
    sub_density = f"D{density}.{int(crystallization * 7) + 1}"

    return RayCenterState(
        density=density, ray=ray, crystallization=crystallization,
        transmutation_phase=phase, sub_density=sub_density,
        veil_status=veil,
        computed_at=datetime.now(_IST).isoformat(timespec="seconds"),
        synthesis_status="canonical-hypothesis",
    )


def read_ray_center_from_meta(holon: Holon) -> Optional[RayCenterState]:
    """Read ray-center state from _meta.yaml, or None if absent."""
    block = holon.meta.get("ray_center")
    if not block:
        return None
    return RayCenterState.from_dict(block)
