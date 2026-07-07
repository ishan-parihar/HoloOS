"""ray_center.py — Vibrational frequency, crystallization, and 6-phase transmutation position.

Implements TWO DISTINCT concepts (per 08.8.22 — Vibrational-Frequency vs Energy-Ray-Centers):

1. **Density Coordinate (RayCenterState):** The holon's POSITION in the octave's
   developmental arc (D1-D7, VIBGYOR). This is the V-axis of the 4-axis coordinate
   system. A holon is AT one density at a time.

2. **Energy-Ray-Center Profile (EnergyRayCenterProfile):** The holon's INTERNAL STRUCTURE —
   seven energy centers (Red through Violet) that exist simultaneously in every holon,
   organized into three complexes: Body (Red/Orange/Yellow = Gross), Mind (Green/Blue =
   Subtle), Spirit (Indigo/Violet = Causal). Each center has an activation level (0-1).

The two are RELATED but NOT IDENTICAL:
- The density coordinate determines which center is PRIMARY (most active)
- A D3 holon's primary center is Yellow, but it CONTAINS all seven centers
- The profile is NOT determined solely by the density — contemplative practice, health,
  and developmental state modulate the profile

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

# ── Energy-Ray-Center → Complex mapping (per 08.8.22 §3) ──
# The three complexes map to the three within-octave realms
CENTER_TO_COMPLEX = {
    1: {"complex": "Body", "realm": "Gross", "name": "Red", "location": "Root/base",
        "body_type": "Chemical body (elemental)"},
    2: {"complex": "Body", "realm": "Gross", "name": "Orange", "location": "Lower abdomen",
        "body_type": "Physical body complex (pre-self-aware)"},
    3: {"complex": "Body", "realm": "Gross", "name": "Yellow", "location": "Solar plexus",
        "body_type": "Physical vehicle (self-aware body)"},
    4: {"complex": "Mind", "realm": "Subtle", "name": "Green", "location": "Heart center",
        "body_type": "Astral body (lighter, life-dense)"},
    5: {"complex": "Mind", "realm": "Subtle", "name": "Blue", "location": "Throat",
        "body_type": "Devachanic body (light body)"},
    6: {"complex": "Spirit", "realm": "Causal", "name": "Indigo", "location": "Pineal/third eye",
        "body_type": "Etheric body (form-maker, gateway)"},
    7: {"complex": "Spirit", "realm": "Causal", "name": "Violet", "location": "Crown",
        "body_type": "Buddha body (totality)"},
}

# The Mind complex's developmental stages (per 08.8.22 §4.2)
# These are the Mind's VIBGYOR developmental-arc stages (NOT the density coordinate)
MIND_DEVELOPMENTAL_STAGES = {
    1: {"mind_stage": "Infrared/Archaic", "spiral_dynamics": "Beige",
        "description": "Instinctive mind — pure survival response, no reflective cognition"},
    2: {"mind_stage": "Magenta/Magic", "spiral_dynamics": "Purple",
        "description": "Magical mind — animistic thinking, tribal identity, magical causation"},
    3: {"mind_stage": "Red/Magic-Mythic", "spiral_dynamics": "Red",
        "description": "Mythic mind — egocentric power, mythic narrative, heroic self"},
    4: {"mind_stage": "Amber/Mythic", "spiral_dynamics": "Blue",
        "description": "Mythic-rational mind — rule-based morality, conventional truth"},
    5: {"mind_stage": "Orange/Modern", "spiral_dynamics": "Orange",
        "description": "Rational mind — strategic achievement, scientific method, autonomy"},
    6: {"mind_stage": "Green/Postmodern", "spiral_dynamics": "Green",
        "description": "Postmodern mind — pluralistic, relativistic, systems-thinking"},
    7: {"mind_stage": "Yellow/Integral", "spiral_dynamics": "Yellow/Turquoise",
        "description": "Integral mind — holistic, second-tier, meta-awareness, systems-integration"},
}


@dataclass
class RayCenterState:
    """The density-coordinate state of a holon (Doc 08.2).

    NOTE (per 08.8.22): This is the DENSITY COORDINATE — the holon's POSITION in the
    octave's developmental arc. It is NOT the same as the Energy-Ray-Center Profile
    (which is the holon's internal structure — see EnergyRayCenterProfile below).
    """
    density: int = 3                # Current density (1-7)
    ray: str = "Yellow"             # Current ray (VIBGYOR) — the PRIMARY center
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


@dataclass
class EnergyRayCenterProfile:
    """The Energy-Ray-Center Profile of a holon (per 08.8.22).

    This is the holon's INTERNAL STRUCTURE — seven energy centers (Red through Violet)
    that exist simultaneously in every holon. Each center has an activation level (0-1).

    The profile is DISTINCT from the density coordinate (RayCenterState):
    - The density coordinate is the holon's POSITION (which center is PRIMARY)
    - The profile is the holon's INTERNAL STRUCTURE (all seven centers' activation)

    The three complexes map to the three realms:
    - Body (Red/Orange/Yellow) = Gross realm
    - Mind (Green/Blue) = Subtle realm
    - Spirit (Indigo/Violet) = Causal realm
    """
    # Activation levels (0-1) for each center
    red: float = 0.0           # Center 1: Body/Gross — elemental substrate
    orange: float = 0.0        # Center 2: Body/Gross — biological substrate
    yellow: float = 0.0        # Center 3: Body/Gross — self-conscious substrate
    green: float = 0.0         # Center 4: Mind/Subtle — relational/affective substrate
    blue: float = 0.0          # Center 5: Mind/Subtle — communicative/wisdom substrate
    indigo: float = 0.0        # Center 6: Spirit/Causal — gateway/unity substrate
    violet: float = 0.0        # Center 7: Spirit/Causal — completion/totality substrate

    # The primary center (which center is most active — corresponds to the density)
    primary_center: int = 3    # Default: Yellow (D3)
    primary_ray: str = "Yellow"

    computed_at: str = ""
    synthesis_status: str = "canonical-hypothesis"

    @property
    def body_complex(self) -> dict:
        """The Body complex (Gross realm): Red, Orange, Yellow centers."""
        return {"red": self.red, "orange": self.orange, "yellow": self.yellow,
                "realm": "Gross", "complex": "Body"}

    @property
    def mind_complex(self) -> dict:
        """The Mind complex (Subtle realm): Green, Blue centers."""
        return {"green": self.green, "blue": self.blue,
                "realm": "Subtle", "complex": "Mind"}

    @property
    def spirit_complex(self) -> dict:
        """The Spirit complex (Causal realm): Indigo, Violet centers."""
        return {"indigo": self.indigo, "violet": self.violet,
                "realm": "Causal", "complex": "Spirit"}

    @property
    def profile_vector(self) -> list[float]:
        """The 7-element activation vector: [R, O, Y, G, B, I, V]."""
        return [self.red, self.orange, self.yellow, self.green,
                self.blue, self.indigo, self.violet]

    def to_dict(self) -> dict:
        return {
            "profile_vector": self.profile_vector,
            "centers": {
                "red": {"activation": self.red, **CENTER_TO_COMPLEX[1]},
                "orange": {"activation": self.orange, **CENTER_TO_COMPLEX[2]},
                "yellow": {"activation": self.yellow, **CENTER_TO_COMPLEX[3]},
                "green": {"activation": self.green, **CENTER_TO_COMPLEX[4]},
                "blue": {"activation": self.blue, **CENTER_TO_COMPLEX[5]},
                "indigo": {"activation": self.indigo, **CENTER_TO_COMPLEX[6]},
                "violet": {"activation": self.violet, **CENTER_TO_COMPLEX[7]},
            },
            "primary_center": self.primary_center,
            "primary_ray": self.primary_ray,
            "body_complex": self.body_complex,
            "mind_complex": self.mind_complex,
            "spirit_complex": self.spirit_complex,
            "computed_at": self.computed_at,
            "synthesis_status": self.synthesis_status,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "EnergyRayCenterProfile":
        centers = d.get("centers", {})
        return cls(
            red=centers.get("red", {}).get("activation", d.get("red", 0.0)),
            orange=centers.get("orange", {}).get("activation", d.get("orange", 0.0)),
            yellow=centers.get("yellow", {}).get("activation", d.get("yellow", 0.0)),
            green=centers.get("green", {}).get("activation", d.get("green", 0.0)),
            blue=centers.get("blue", {}).get("activation", d.get("blue", 0.0)),
            indigo=centers.get("indigo", {}).get("activation", d.get("indigo", 0.0)),
            violet=centers.get("violet", {}).get("activation", d.get("violet", 0.0)),
            primary_center=d.get("primary_center", 3),
            primary_ray=d.get("primary_ray", "Yellow"),
            computed_at=d.get("computed_at", ""),
            synthesis_status=d.get("synthesis_status", "canonical-hypothesis"),
        )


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


def compute_energy_ray_center_profile(holon: Holon) -> EnergyRayCenterProfile:
    """Compute the Energy-Ray-Center Profile from the holon's density and health.

    Per 08.8.22: The profile is the holon's INTERNAL STRUCTURE — all seven energy
    centers' activation levels. The density determines which center is PRIMARY, but
    all seven centers exist in every holon.

    The activation levels are estimated from:
    - The density (centers up to and including the density's ray are activated)
    - The crystallization (from G_z — how well-activated the primary center is)
    - The sub-density (how far into the density the holon has progressed)
    """
    coord = FrequencyCoordinate.from_meta(holon.meta)
    density = coord.density
    primary_ray = DENSITY_TO_RAY.get(density, "Yellow")

    # Crystallization from G_z
    health = read_health_from_meta(holon) or compute_health(holon)
    crystallization = min(1.0, health.G_z / 100.0)

    # Estimate activation levels:
    # Centers at or below the density's ray are activated (crystallization-level)
    # The center AT the density is the primary (highest activation)
    # Centers above the density are potentiated but not yet activated (low activation)
    ray_names = ["Red", "Orange", "Yellow", "Green", "Blue", "Indigo", "Violet"]
    activations = {}
    for i, ray in enumerate(ray_names, 1):
        if i < density:
            # Below primary: fully activated (foundation)
            activations[ray.lower()] = 0.8 + 0.2 * crystallization  # 0.8-1.0
        elif i == density:
            # Primary center: activation = crystallization
            activations[ray.lower()] = crystallization
        elif i == density + 1:
            # One above primary: beginning to activate (if approaching transition)
            activations[ray.lower()] = max(0.0, (crystallization - 0.7) * 0.5)  # 0-0.15
        else:
            # Well above primary: potentiated but not activated
            activations[ray.lower()] = 0.0

    return EnergyRayCenterProfile(
        red=activations["red"],
        orange=activations["orange"],
        yellow=activations["yellow"],
        green=activations["green"],
        blue=activations["blue"],
        indigo=activations["indigo"],
        violet=activations["violet"],
        primary_center=density,
        primary_ray=primary_ray,
        computed_at=datetime.now(_IST).isoformat(timespec="seconds"),
        synthesis_status="canonical-hypothesis",
    )


def read_energy_ray_center_profile_from_meta(holon: Holon) -> Optional[EnergyRayCenterProfile]:
    """Read the Energy-Ray-Center Profile from _meta.yaml, or None if absent."""
    block = holon.meta.get("energy_ray_center_profile")
    if not block:
        return None
    return EnergyRayCenterProfile.from_dict(block)
