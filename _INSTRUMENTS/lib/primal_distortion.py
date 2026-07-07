"""primal_distortion.py — The Three Primal Distortions and their two modes.

Implements the Primal Distortion Genesis Theorem (Doc 08.8.7):
  - First Distortion: Free Will (established by Octave N-3)
  - Second Distortion: Love / the Logos-pivot (established by Octave N-2)
  - Third Distortion: Light (established by Octave N-1)
  - (Gross = physical manifestation, downstream of Light, Octave N)

The Three Distortions have TWO MODES (per 08.8.7 §5):
  1. Developmental mode (cross-octave): each Law was ESTABLISHED through a complete
     prior octave's D1->D7 holonic-progression
  2. Structural mode (within-octave): once established, each Law becomes a permanent
     dimensional layer (realm) of all subsequent octaves

The substrate-layer correspondence (per 08.8.7 §6.2, J-INV-7 resolved):
  - D1 (Red, elemental) carries Free Will (N-3's harvest)
  - D2 (Orange, growth) carries Love (N-2's harvest)
  - D3 (Yellow, self-conscious) carries Light (N-1's harvest)
  - D4+ are our octave's own developmental contributions

This module is the computational core for the `--law` output-mode of `holos holograph`
and the `--law` filter of `holos lineage` (per 08.8.13 Universal CLI Navigation Refactor).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


# The Three Primal Distortions (per Doc 01.1 §Part I, Cosmology witness)
DISTORTION_FREE_WILL = "free_will"
DISTORTION_LOVE = "love"
DISTORTION_LIGHT = "light"
DISTORTION_GROSS = "gross"  # downstream of Light — physical manifestation

ALL_DISTORTIONS = [DISTORTION_FREE_WILL, DISTORTION_LOVE, DISTORTION_LIGHT, DISTORTION_GROSS]


# The establishing octaves (per 08.8.7 §5.1, developmental mode)
ESTABLISHING_OCTAVES = {
    DISTORTION_FREE_WILL: {
        "octave": "N-3",
        "name": "Free-Will-establishing octave",
        "distortion_number": 1,
        "distortion_name": "Free Will",
        "what_it_established": "The principle of choice — the capacity to select among infinite potentials",
        "witness_description": "Infinity became aware, the primal awakening of consciousness (Cosmology stage 2)",
    },
    DISTORTION_LOVE: {
        "octave": "N-2",
        "name": "Love-establishing octave",
        "distortion_number": 2,
        "distortion_name": "Love (the Logos)",
        "what_it_established": "The Logos-focusing principle — the capacity to focus Free Will upon a specific potential",
        "witness_description": "Awareness focused infinity into infinite energy, the Creative Principle (Cosmology stage 3)",
    },
    DISTORTION_LIGHT: {
        "octave": "N-1",
        "name": "Light-establishing octave",
        "distortion_number": 3,
        "distortion_name": "Light",
        "what_it_established": "The structured-medium principle — the building block of matter, the Logos's blueprint radiated",
        "witness_description": "The first distortion of intelligent infinity, the building block of matter (Cosmology stage 4)",
    },
    DISTORTION_GROSS: {
        "octave": "N",
        "name": "Gross octave (ours)",
        "distortion_number": None,  # downstream, not a primal distortion
        "distortion_name": "Gross manifestation",
        "what_it_established": "Physical spacetime — all three Laws operative as structural dimensions",
        "witness_description": "Dimensions and Universes + Co-Creators (Cosmology stages 5-6)",
    },
}


# The substrate-layer ↔ prior-octave correspondence (per 08.8.7 §6.2)
# This is the STRICT 1:1 mapping (J-INV-7 resolved — no asymmetry)
SUBSTRATE_LAYER_LAW_MAP = {
    1: {  # D1 (Red, elemental)
        "density": 1,
        "ray": "Red",
        "name": "Elemental substrate",
        "law_carried": DISTORTION_FREE_WILL,
        "establishing_octave": "N-3",
        "what_it_carries": "The capacity for choice at the elemental level — Free Will as the ground of awareness",
        "quantum_phenomenon": "superposition",
    },
    2: {  # D2 (Orange, growth/biological)
        "density": 2,
        "ray": "Orange",
        "name": "Growth / Biological substrate",
        "law_carried": DISTORTION_LOVE,
        "establishing_octave": "N-2",
        "what_it_carries": "The capacity for directed growth — Love as the Logos-focusing principle",
        "quantum_phenomenon": "entanglement",
    },
    3: {  # D3 (Yellow, self-conscious)
        "density": 3,
        "ray": "Yellow",
        "name": "Self-conscious substrate",
        "law_carried": DISTORTION_LIGHT,
        "establishing_octave": "N-1",
        "what_it_carries": "The capacity for self-reflective choice within archetypal form — Light as the structured medium",
        "quantum_phenomenon": "wave_particle_duality",
    },
    # D4-D7 are our octave's own contributions (not carrying a prior-octave harvest)
    4: {
        "density": 4,
        "ray": "Green",
        "name": "Collective / SMC substrate",
        "law_carried": None,  # our octave's contribution
        "establishing_octave": "N (ours)",
        "what_it_carries": "Social Memory Complex formation — our octave's D4 developmental contribution",
        "quantum_phenomenon": None,
    },
    5: {
        "density": 5,
        "ray": "Blue",
        "name": "Archetypal / Wisdom substrate",
        "law_carried": None,
        "establishing_octave": "N (ours)",
        "what_it_carries": "Wisdom / archetypal navigation — our octave's D5 developmental contribution",
        "quantum_phenomenon": None,
    },
    6: {
        "density": 6,
        "ray": "Indigo",
        "name": "Unity substrate (Indigo-Ray)",
        "law_carried": None,
        "establishing_octave": "N (ours)",
        "what_it_carries": "Unity — the Indigo-Ray; direct access to the source-field (Intelligent-Infinity)",
        "quantum_phenomenon": None,
    },
    7: {
        "density": 7,
        "ray": "Violet",
        "name": "Completion / Gateway substrate",
        "law_carried": None,
        "establishing_octave": "N (ours)",
        "what_it_carries": "Completion — the harvest preparing for octave-closure (D7->D8 = D1 of N+1)",
        "quantum_phenomenon": None,
    },
}


# The within-octave realm ↔ distortion correspondence (structural mode, per 08.8.3 §1.1)
REALM_DISTORTION_MAP = {
    "Causal": {
        "distortion": DISTORTION_FREE_WILL,
        "distortion_number": 1,
        "structural_role": "Formless potentiality, gunas, proto-vibrations — Free Will as dimensional layer",
        "state_of_consciousness": "Deep dreamless sleep, samadhi",
    },
    "Subtle": {
        "distortion": DISTORTION_LIGHT,
        "distortion_number": 3,
        "structural_role": "Archetypal forms, imaginal cosmos, energy bodies — Light as dimensional layer",
        "state_of_consciousness": "Dreaming, contemplative practice",
    },
    "Gross": {
        "distortion": DISTORTION_GROSS,
        "distortion_number": None,  # downstream
        "structural_role": "Physical structure, spacetime — all three Laws operative as structural dimensions",
        "state_of_consciousness": "Waking (D3 default)",
    },
    # The Logos (Love) is the PIVOT between Causal and Subtle, NOT a separate realm
    # (per 08.8.3 §1.4, J-REALM-7)
}

LOGOS_PIVOT = {
    "distortion": DISTORTION_LOVE,
    "distortion_number": 2,
    "structural_role": "The pivot BETWEEN Causal and Subtle — NOT a separate realm. The entity-aspect of Love (the Logos holon).",
    "note": "The Law of Love was established by N-2; the Logos (as an entity) is the harvest of N-2, now operating as the creative pivot.",
}


# The quantum-phenomenon ↔ Law correspondence (per 08.8.8 §3.2)
QUANTUM_LAW_MAP = {
    "superposition": {
        "law": DISTORTION_FREE_WILL,
        "establishing_octave": "N-3",
        "meaning": "A quantum system exists in superposition because Free Will (the principle of choice) has not yet selected. Superposition IS unactualized Free Will at D1.",
    },
    "entanglement": {
        "law": DISTORTION_LOVE,
        "establishing_octave": "N-2",
        "meaning": "Entangled particles share a single state because Love (the Logos-focusing principle) establishes unity at the substrate level. Entanglement IS Love's non-local unity at D1.",
    },
    "wave_particle_duality": {
        "law": DISTORTION_LIGHT,
        "establishing_octave": "N-1",
        "meaning": "A quantum system is both wave (Light as medium) and particle (Light as matter) — the Love/Light polarity internal to Light itself, at D1.",
    },
    "wave_function_collapse": {
        "law": "choice",  # Choice (Ch) at Gross depth — the measurement IS the Choice
        "establishing_octave": "N (ours)",
        "meaning": "Collapse occurs when an observer makes a measurement because measurement IS Choice — the Significator-Choice (Ch) operating at Gross.D1. The measurement problem is The Choice.",
    },
}


@dataclass
class LawQueryResult:
    """The result of querying which Law a holon's coordinate expresses."""
    holon_id: str = ""
    density: int = 3
    ray: str = "Yellow"
    
    # The Law this density's substrate-layer carries
    law_carried: Optional[str] = None
    establishing_octave: str = ""
    what_it_carries: str = ""
    
    # The structural-mode expression (which realm this Law corresponds to)
    structural_realm: str = ""
    structural_role: str = ""
    
    # The quantum-phenomenon (if D1)
    quantum_phenomenon: Optional[str] = None
    quantum_meaning: str = ""
    
    # Whether this is a prior-octave harvest or our octave's contribution
    is_prior_octave_harvest: bool = False
    
    def to_dict(self) -> dict:
        return {
            "holon_id": self.holon_id,
            "density": self.density,
            "ray": self.ray,
            "law_carried": self.law_carried,
            "establishing_octave": self.establishing_octave,
            "what_it_carries": self.what_it_carries,
            "structural_realm": self.structural_realm,
            "structural_role": self.structural_role,
            "quantum_phenomenon": self.quantum_phenomenon,
            "quantum_meaning": self.quantum_meaning,
            "is_prior_octave_harvest": self.is_prior_octave_harvest,
        }


def query_law_for_density(density: int) -> LawQueryResult:
    """Query which Law a given density's substrate-layer carries.
    
    Per 08.8.7 §6.2 (the corrected substrate-layer correspondence, J-INV-7 resolved):
      - D1 carries Free Will (N-3's harvest)
      - D2 carries Love (N-2's harvest)
      - D3 carries Light (N-1's harvest)
      - D4+ are our octave's own contributions
    
    Args:
        density: The density (1-7) to query
        
    Returns:
        LawQueryResult with the Law information for this density
    """
    if density < 1 or density > 7:
        raise ValueError(f"Invalid density {density}; must be 1-7")
    
    layer_info = SUBSTRATE_LAYER_LAW_MAP[density]
    result = LawQueryResult(
        density=density,
        ray=layer_info["ray"],
        law_carried=layer_info["law_carried"],
        establishing_octave=layer_info["establishing_octave"],
        what_it_carries=layer_info["what_it_carries"],
        quantum_phenomenon=layer_info.get("quantum_phenomenon"),
        quantum_meaning="",
        is_prior_octave_harvest=(layer_info["law_carried"] is not None),
    )
    
    # Fill in quantum meaning if applicable
    if result.quantum_phenomenon and result.quantum_phenomenon in QUANTUM_LAW_MAP:
        result.quantum_meaning = QUANTUM_LAW_MAP[result.quantum_phenomenon]["meaning"]
    
    # Fill in structural realm
    if result.law_carried == DISTORTION_FREE_WILL:
        result.structural_realm = "Causal"
        result.structural_role = REALM_DISTORTION_MAP["Causal"]["structural_role"]
    elif result.law_carried == DISTORTION_LIGHT:
        result.structural_realm = "Subtle"
        result.structural_role = REALM_DISTORTION_MAP["Subtle"]["structural_role"]
    elif result.law_carried == DISTORTION_GROSS:
        result.structural_realm = "Gross"
        result.structural_role = REALM_DISTORTION_MAP["Gross"]["structural_role"]
    
    return result


def query_law_for_realm(realm: str) -> dict:
    """Query which Law a given realm expresses (structural mode).
    
    Per 08.8.3 §1.1:
      - Causal = Free Will (First Distortion)
      - Subtle = Light (Third Distortion)
      - Gross = physical manifestation (downstream of Light)
      - Logos (Love) = the pivot between Causal and Subtle, NOT a separate realm
    
    Args:
        realm: The realm name (Causal, Subtle, Gross)
        
    Returns:
        Dict with the Law information for this realm
    """
    if realm in REALM_DISTORTION_MAP:
        return REALM_DISTORTION_MAP[realm]
    elif realm.lower() in ["logos", "love"]:
        return LOGOS_PIVOT
    else:
        # Handle blend realms (e.g., "G/S", "S/C")
        return {
            "distortion": "blend",
            "note": f"Realm '{realm}' is a blend; the Laws of the component realms co-express.",
        }


def get_three_distortions_framework() -> dict:
    """Get the full Three Distortions framework (both modes).
    
    Per 08.8.7 §5, the Three Distortions have two modes:
      1. Developmental (cross-octave): each Law established by a prior octave
      2. Structural (within-octave): each Law is a dimensional layer (realm)
    
    Returns:
        Dict with the full framework
    """
    return {
        "distortions": {
            "first": {
                "name": "Free Will",
                "developmental_mode": ESTABLISHING_OCTAVES[DISTORTION_FREE_WILL],
                "structural_mode": REALM_DISTORTION_MAP["Causal"],
            },
            "second": {
                "name": "Love (the Logos)",
                "developmental_mode": ESTABLISHING_OCTAVES[DISTORTION_LOVE],
                "structural_mode": LOGOS_PIVOT,
            },
            "third": {
                "name": "Light",
                "developmental_mode": ESTABLISHING_OCTAVES[DISTORTION_LIGHT],
                "structural_mode": REALM_DISTORTION_MAP["Subtle"],
            },
            "downstream": {
                "name": "Gross manifestation",
                "developmental_mode": ESTABLISHING_OCTAVES[DISTORTION_GROSS],
                "structural_mode": REALM_DISTORTION_MAP["Gross"],
            },
        },
        "substrate_layer_correspondence": SUBSTRATE_LAYER_LAW_MAP,
        "quantum_law_map": QUANTUM_LAW_MAP,
        "note": "Per 08.8.7: the Two Modes (developmental + structural) must not be conflated. The 2-octave compression error (08.8.7 §2) was conflating them.",
    }


def get_cross_octave_lineage(octave: str = "N", depth: int = 4) -> list[dict]:
    """Get the cross-octave lineage for a given octave.
    
    Per 08.8.7 §5.1 and 08.8.13 §2.4, the lineage traces:
      N (ours, Gross) -> N-1 (Light) -> N-2 (Love) -> N-3 (Free Will) -> (N-X indefinite)
    
    Args:
        octave: The starting octave (default "N")
        depth: How many octaves to trace back (default 4)
        
    Returns:
        List of dicts, each describing one octave in the lineage
    """
    lineage = []
    # The chain (from our octave backward)
    chain = [
        ("N", DISTORTION_GROSS, "Gross octave (ours)"),
        ("N-1", DISTORTION_LIGHT, "Light-establishing octave"),
        ("N-2", DISTORTION_LOVE, "Love-establishing octave"),
        ("N-3", DISTORTION_FREE_WILL, "Free-Will-establishing octave"),
    ]
    
    for i, (oct, distortion, name) in enumerate(chain[:depth]):
        info = ESTABLISHING_OCTAVES.get(distortion, {})
        lineage.append({
            "octave": oct,
            "distortion": distortion,
            "name": name,
            "what_it_established": info.get("what_it_established", ""),
            "witness_description": info.get("witness_description", ""),
            "behind_veil": (oct != "N"),  # our octave is not behind the Veil
            "depth_from_current": i,
        })
    
    # If depth > 4, add the (N-X) indefinite note
    if depth > 4:
        lineage.append({
            "octave": "N-X",
            "distortion": None,
            "name": "Pre-Law octaves (indefinite/uncertain)",
            "what_it_established": "Unknown — behind the Veil; possibly infinite regression to the modelable boundary",
            "witness_description": "",
            "behind_veil": True,
            "depth_from_current": depth,
            "note": "Per 08.8.6 §2 and 08.8.7 §6.4: the (N-X) octaves are pre-Law, indefinite, unknowable from D3.",
        })
    
    return lineage


def format_law_query_result(result: LawQueryResult) -> str:
    """Format a LawQueryResult as a human-readable string (for CLI output)."""
    lines = []
    lines.append(f"Primal Distortion Query for density D{result.density} ({result.ray}-ray):")
    lines.append("")
    
    # Human-readable quantum phenomenon names
    quantum_display = {
        "superposition": "Superposition (unactualized choice)",
        "entanglement": "Entanglement (non-local unity, the Logos's focus)",
        "wave_particle_duality": "Wave-particle duality (the Love/Light polarity)",
        "wave_function_collapse": "Wave-function collapse (Choice at Gross depth)",
    }
    
    if result.law_carried:
        law_name = ESTABLISHING_OCTAVES.get(result.law_carried, {}).get("distortion_name", result.law_carried)
        lines.append(f"  Law carried: {law_name}")
        lines.append(f"  Establishing octave: {result.establishing_octave}")
        lines.append(f"  What it carries: {result.what_it_carries}")
        lines.append(f"  Prior-octave harvest: {'YES' if result.is_prior_octave_harvest else 'NO'}")
        
        if result.structural_realm:
            lines.append("")
            lines.append(f"  Structural mode (within-octave):")
            lines.append(f"    Realm: {result.structural_realm}")
            lines.append(f"    Role: {result.structural_role}")
        
        if result.quantum_phenomenon:
            display_name = quantum_display.get(result.quantum_phenomenon, result.quantum_phenomenon)
            lines.append("")
            lines.append(f"  Quantum-Realm manifestation (at D1):")
            lines.append(f"    Phenomenon: {display_name}")
            lines.append(f"    Meaning: {result.quantum_meaning}")
    else:
        lines.append(f"  Law carried: (none — our octave's own contribution)")
        lines.append(f"  Establishing octave: {result.establishing_octave}")
        lines.append(f"  What it carries: {result.what_it_carries}")
    
    return "\n".join(lines)
