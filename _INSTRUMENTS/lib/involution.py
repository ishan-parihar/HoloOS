"""involution.py — Trace the 4-octave chain and compute substrate composition.

Implements the involution tracing (Docs 06.1, 06.2, 08.6). The involution is the
cross-octave chain of 4 previous octaves whose accumulated Experience forms our octave's
source-field. Each 3rd-density holon carries a 3-layer substrate composition that
recapitulates the prior octaves' contributions.

The 4 prior octaves (Doc 06.2 §3.5):
  N-4 (Foundational): established the dual metabolism itself
  N-3 (Refinement): refined the archetypal system
  N-2 (Specialization): articulated the specialization mechanism
  N-1 (Immediate Predecessor): its Logos became our Intelligent Infinity
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Optional
from datetime import datetime, timezone, timedelta

from .holon import Holon

_IST = timezone(timedelta(hours=5, minutes=30))

# The 4 prior octaves (Doc 06.2 §3.5)
PRIOR_OCTAVES = [
    {"id": "N-4", "name": "Foundational", "novel_contribution": "The existence of the dual metabolism itself",
     "accessible_at": "D6 (Indigo)", "weight": "deepest — the seed"},
    {"id": "N-3", "name": "Refinement", "novel_contribution": "Archetypal refinement (precursors to our 22 archetypes)",
     "accessible_at": "D5 (Blue)", "weight": "second-deepest"},
    {"id": "N-2", "name": "Specialization", "novel_contribution": "The specialization mechanism (mind/body/spirit precursor)",
     "accessible_at": "D3-D4 (Yellow-Green)", "weight": "third-deepest"},
    {"id": "N-1", "name": "Immediate Predecessor", "novel_contribution": "The creative intention configuring our Three Distortions",
     "accessible_at": "D3 (Yellow)", "weight": "direct — our source-field's primary weight"},
]

# Substrate-layer ↔ prior-octave correspondence (Doc 06.2 §5.4.2)
SUBSTRATE_LAYERS = [
    {"layer": 1, "density": "D1", "ray": "Red", "name": "Elemental substrate",
     "octave_recapitulated": "N-4", "carries": "Elemental awareness — the most basic existential grounding"},
    {"layer": 2, "density": "D2", "ray": "Orange", "name": "Growth substrate",
     "octave_recapitulated": "N-2", "carries": "Growth/differentiation capacity — the membrane-formation mechanism"},
    {"layer": 3, "density": "D3", "ray": "Yellow", "name": "Self-conscious substrate",
     "octave_recapitulated": "N-1", "carries": "Self-conscious choice — the STO/STS polarization capacity"},
]
# Note: N-3 (Refinement) permeates all layers as archetypal refinement


@dataclass
class InvolutionGround:
    """The involutionary ground of a holon (Docs 06.1, 06.2)."""
    holon_id: str = ""
    holonic_density: int = 3            # Count of integrated substrate-layers
    prior_octaves: list[dict] = field(default_factory=lambda: [octave.copy() for octave in PRIOR_OCTAVES])
    substrate_layers: list[dict] = field(default_factory=lambda: [layer.copy() for layer in SUBSTRATE_LAYERS])
    veil_status: str = "active"         # active | thinning | dissolved | absent
    total_weight: str = "4 octaves of accumulated Experience"
    accessible_at_current_density: str = "D3 (Yellow) — N-1 signature accessible; others behind Veil"
    computed_at: str = ""
    synthesis_status: str = "canonical-hypothesis"

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "InvolutionGround":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


def compute_involution(holon: Holon) -> InvolutionGround:
    """Compute the involutionary ground for a holon.

    Determines the holon's holonic-density (count of integrated substrate-layers),
    the prior octaves that contributed to its substrate, and the Veil status.
    """
    meta = holon.meta

    # Determine holonic-density from scale_code
    scale = holon.scale_code or meta.get("stage_of_complexity", "")
    density = 3  # default to D3
    if scale and scale.startswith("S"):
        try:
            num = int(scale[1:3])
            # Scale codes → density (same mapping as ray_center.py)
            if num == 0: density = 7  # S00 = universe = D7
            elif num <= 2: density = 1  # S01-S02 = galactic = D1
            elif num <= 5: density = 2  # S03-S05 = planetary = D2
            else: density = 3  # S10+ = civilizational and below = D3
        except (ValueError, IndexError):
            pass

    # Substrate layers: only include up to the current density
    layers = [layer.copy() for layer in SUBSTRATE_LAYERS if layer["layer"] <= density]

    # Veil status
    veil = {1: "absent", 2: "absent", 3: "active",
            4: "thinning", 5: "dissolved", 6: "absent", 7: "absent"}
    veil_status = veil.get(density, "active")

    # Accessibility
    accessibility_map = {
        1: "D1 (Red) — only N-4 signature accessible; others not yet integrated",
        2: "D2 (Orange) — N-4, N-2 signatures accessible; others behind Veil",
        3: "D3 (Yellow) — N-1 signature accessible; others behind Veil",
        4: "D4 (Green) — Veil thinning; N-2, N-3 signatures becoming accessible",
        5: "D5 (Blue) — Veil dissolved; N-3 archetypal signatures accessible",
        6: "D6 (Indigo) — N-4 foundational depth accessible",
        7: "D7 (Violet) — all signatures accessible; octave completion",
    }
    accessible = accessibility_map.get(density, "D3 (Yellow) — N-1 signature accessible")

    return InvolutionGround(
        holon_id=holon.holon_id or holon.path.name,
        holonic_density=density,
        substrate_layers=layers,
        veil_status=veil_status,
        accessible_at_current_density=accessible,
        computed_at=datetime.now(_IST).isoformat(timespec="seconds"),
        synthesis_status="canonical-hypothesis",
    )


def read_involution_from_meta(holon: Holon) -> Optional[InvolutionGround]:
    """Read involution ground from _meta.yaml, or None if absent."""
    block = holon.meta.get("involution_ground")
    if not block:
        return None
    return InvolutionGround.from_dict(block)
