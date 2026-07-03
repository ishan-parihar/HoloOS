"""frequency.py — Cosmologically generic vibrational-frequency coordinate system.

Implements the 6-axis holonic coordinate space (Doc 08.7, Multi_Axis_Holonic_Coordinate_System.md):

  Holon = ⟨ O, D, S, I/E, Sub/Sup, C ⟩

  O       = Octave          (N-4 ... N ... N+X) — which cycle
  D       = Densification   (D1-D7, VIBGYOR) — vertical consciousness-densification
  S       = Sub-Density     (1-7) — fractal refinement of D
  I/E     = Interior/Exterior — perspective (not a coordinate; a query parameter)
  Sub/Sup = Substrate/Superstrate — nesting position (not a coordinate; a depth parameter)
  C       = Composition     (C1-C∞) — horizontal collectivity (logarithmic)

The coordinate (O, D, S, C) is cosmologically generic — valid across ALL octaves.
The I/E and Sub/Sup are observation parameters, not coordinates.

Also provides DENSITY_DEFAULTS — per-density-substrate metabolic baselines that replace
the D3-human-centric hardcoded defaults (0.5 for drives, 0.7 for digestion efficiency).
These defaults are the SAME for every octave because at each density, consciousness
condenses into the same substrate TYPE (elemental at D1, biological at D2, etc.) —
only the substrate FORM differs (atoms vs. ??? in other octaves).
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Optional
from datetime import datetime, timezone, timedelta

_IST = timezone(timedelta(hours=5, minutes=30))

# VIBGYOR: Density → Ray mapping (Doc 08.2 §1.2, invariant across all octaves)
DENSITY_TO_RAY = {1: "Red", 2: "Orange", 3: "Yellow", 4: "Green",
                   5: "Blue", 6: "Indigo", 7: "Violet"}
RAY_TO_DENSITY = {v: k for k, v in DENSITY_TO_RAY.items()}

# Substrate names per density (Doc 08.3 §1.3 — our octave's decoration;
# the substrate TYPE is invariant, the FORM is octave-specific)
DENSITY_SUBSTRATES = {
    1: "elemental",      # D1: atoms, elements (our octave's form)
    2: "biological",     # D2: cells, tissues
    3: "neural",         # D3: nervous system, self-conscious biology
    4: "collective",     # D4: Social Memory Complex
    5: "light_body",     # D5: devachanic body
    6: "etheric",        # D6: etheric body (form-maker)
    7: "buddha",         # D7: buddha body (totality)
}

# Per-density metabolic defaults (Doc: Cosmologically_Generic_Scale_and_Typology.md §5.2)
# These replace the D3-human-centric hardcoded defaults.
# Same for ALL octaves because the substrate TYPE is density-dependent, not octave-dependent.
# HYPOTHETICAL values — need derivation from the ontology (not borrowed from physics).
DENSITY_DEFAULTS = {
    1: {"eta_M": 0.90, "eta_P": 0.85, "eros": 0.3, "agape": 0.7,
        "agency": 0.8, "communion": 0.2, "substrate": "elemental"},
    2: {"eta_M": 0.80, "eta_P": 0.75, "eros": 0.4, "agape": 0.6,
        "agency": 0.6, "communion": 0.4, "substrate": "biological"},
    3: {"eta_M": 0.70, "eta_P": 0.70, "eros": 0.5, "agape": 0.5,
        "agency": 0.5, "communion": 0.5, "substrate": "neural"},
    4: {"eta_M": 0.75, "eta_P": 0.75, "eros": 0.5, "agape": 0.7,
        "agency": 0.4, "communion": 0.6, "substrate": "collective"},
    5: {"eta_M": 0.85, "eta_P": 0.85, "eros": 0.6, "agape": 0.6,
        "agency": 0.5, "communion": 0.5, "substrate": "light_body"},
    6: {"eta_M": 0.90, "eta_P": 0.90, "eros": 0.5, "agape": 0.7,
        "agency": 0.4, "communion": 0.6, "substrate": "etheric"},
    7: {"eta_M": 0.95, "eta_P": 0.95, "eros": 0.5, "agape": 0.8,
        "agency": 0.5, "communion": 0.7, "substrate": "buddha"},
}

# Veil status per density (Doc 08.2 §9, Doc 06.1 §4)
DENSITY_VEIL_STATUS = {
    1: "absent", 2: "absent", 3: "active",
    4: "thinning", 5: "dissolved", 6: "absent", 7: "absent",
}


@dataclass
class FrequencyCoordinate:
    """The cosmologically generic vibrational-frequency coordinate of a holon.

    Valid across ALL octaves (N-4 through N+X). The coordinate specifies WHERE in the
    consciousness-densification spectrum the holon is — not WHAT it looks like (which is
    octave-specific decoration).

    The 4 coordinate axes: O (octave), D (densification), S (sub-density), C (composition).
    The 2 observation parameters: I/E (interior/exterior perspective), Sub/Sup (nesting depth).
    """
    octave: str = "N"          # N-4, N-3, N-2, N-1, N, N+1, ...
    density: int = 3           # D1-D7 (VIBGYOR)
    sub_density: int = 1       # 1-7 (fractal position within density)
    composition: int = 1       # C1-C∞ (logarithmic: C1=1, C2=~10, C3=~100, ...)
    slug: str = ""             # Octave-specific name (decoration)

    @property
    def ray(self) -> str:
        """The VIBGYOR ray for this density."""
        return DENSITY_TO_RAY.get(self.density, "Yellow")

    @property
    def substrate(self) -> str:
        """The substrate type for this density (elemental, biological, neural, etc.)."""
        return DENSITY_SUBSTRATES.get(self.density, "unknown")

    @property
    def veil_status(self) -> str:
        """The Veil status at this density."""
        return DENSITY_VEIL_STATUS.get(self.density, "active")

    @property
    def defaults(self) -> dict:
        """The metabolic defaults for this density (cosmologically generic)."""
        return DENSITY_DEFAULTS.get(self.density, DENSITY_DEFAULTS[3])

    @property
    def coordinate_label(self) -> str:
        """Human-readable coordinate string: e.g. 'N.D3.S3.C4'."""
        return f"{self.octave}.D{self.density}.S{self.sub_density}.C{self.composition}"

    @property
    def holon_id(self) -> str:
        """Full holon ID: H.N.D3.S3.C4.slug"""
        return f"H.{self.octave}.D{self.density}.S{self.sub_density}.C{self.composition}.{self.slug}" if self.slug else f"H.{self.coordinate_label}"

    def to_dict(self) -> dict:
        return {
            "octave": self.octave,
            "density": self.density,
            "ray": self.ray,
            "sub_density": self.sub_density,
            "composition": self.composition,
            "substrate": self.substrate,
            "veil_status": self.veil_status,
            "coordinate": self.coordinate_label,
            "holon_id": self.holon_id,
            "defaults": self.defaults,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "FrequencyCoordinate":
        return cls(
            octave=d.get("octave", "N"),
            density=int(d.get("density", 3)),
            sub_density=int(d.get("sub_density", 1)),
            composition=int(d.get("composition", 1)),
            slug=d.get("slug", ""),
        )

    @classmethod
    def from_meta(cls, meta: dict) -> "FrequencyCoordinate":
        """Read frequency coordinate from a holon's _meta.yaml.

        Reads the independent 'density', 'sub_density', 'composition', 'octave_id' fields.
        Falls back to scale-code-based inference for backward compatibility.
        """
        octave = meta.get("octave_id", "N")
        density = meta.get("density", meta.get("densification", None))
        sub_density = meta.get("sub_density", 1)
        composition = meta.get("composition", 1)
        slug = meta.get("slug", meta.get("holon_id", "").split(".")[-1] if meta.get("holon_id") else "")

        # Backward compat: if density not in meta, infer from scale_code
        if density is None:
            scale = meta.get("stage_of_complexity", meta.get("scale_code", ""))
            density = _infer_density_from_scale(scale)

        return cls(octave=octave, density=int(density), sub_density=int(sub_density),
                   composition=int(composition), slug=slug)


def _infer_density_from_scale(scale_code: str) -> int:
    """Infer density from S-code for backward compatibility.

    This is a FALLBACK — the preferred method is to read density directly from _meta.yaml.
    The scale-to-density mapping is:
      S00 = D7 (universe), S01-S02 = D1 (galactic), S03-S05 = D2 (planetary),
      S10+ = D3 (civilizational and below — most HoloOS holons are at D3).
    """
    if not scale_code or not scale_code.startswith("S"):
        return 3
    try:
        num = int(scale_code[1:3])
        if num == 0: return 7
        elif num <= 2: return 1
        elif num <= 5: return 2
        else: return 3
    except (ValueError, IndexError):
        return 3


def project_to_octave(coord: FrequencyCoordinate, target_octave: str) -> FrequencyCoordinate:
    """Project a holon's coordinate to a different octave (predictive discovery).

    The D, S, C stay the same; only the octave changes. The substrate TYPE stays the same
    (density-dependent); the substrate FORM changes (octave-specific, unknown for other octaves).

    Example: project H.N.D1.S1.C1.hydrogen to N-1 → predicts a D1 entity in the previous octave.
    """
    return FrequencyCoordinate(
        octave=target_octave,
        density=coord.density,
        sub_density=coord.sub_density,
        composition=coord.composition,
        slug="<undiscovered>" if target_octave != coord.octave else coord.slug,
    )


def project_to_density(coord: FrequencyCoordinate, target_density: int) -> FrequencyCoordinate:
    """Project a holon's coordinate to a different density (emergent prediction).

    The octave and composition stay the same; the density changes, sub-density resets to 1.
    The substrate shifts to the new density's substrate type.

    Example: project H.N.D3.S3.C4.india to D4 → predicts India's D4 (SMC) form.
    """
    if target_density < 1 or target_density > 7:
        raise ValueError(f"Invalid density {target_density}; must be 1-7")
    return FrequencyCoordinate(
        octave=coord.octave,
        density=target_density,
        sub_density=1,  # reset to start of new density
        composition=coord.composition,  # composition may grow (SMC formation) but we keep it
        slug=coord.slug,
    )


def project_to_sub_density(coord: FrequencyCoordinate, target_sub: int) -> FrequencyCoordinate:
    """Project to a different sub-density within the same density."""
    if target_sub < 1 or target_sub > 7:
        raise ValueError(f"Invalid sub-density {target_sub}; must be 1-7")
    return FrequencyCoordinate(
        octave=coord.octave,
        density=coord.density,
        sub_density=target_sub,
        composition=coord.composition,
        slug=coord.slug,
    )


def project_to_composition(coord: FrequencyCoordinate, target_comp: int) -> FrequencyCoordinate:
    """Project to a different composition (growth/fragmentation scenario)."""
    if target_comp < 1:
        raise ValueError(f"Invalid composition {target_comp}; must be >= 1")
    return FrequencyCoordinate(
        octave=coord.octave,
        density=coord.density,
        sub_density=coord.sub_density,
        composition=target_comp,
        slug=coord.slug,
    )


def get_density_defaults(density: int) -> dict:
    """Get the metabolic defaults for a given density.

    These are cosmologically generic — the same for every octave because the substrate
    TYPE is density-dependent, not octave-dependent.
    """
    return DENSITY_DEFAULTS.get(density, DENSITY_DEFAULTS[3])


def composition_to_count(composition: int) -> int:
    """Convert composition level to approximate constituent count (logarithmic).

    C1 = 1, C2 = ~10, C3 = ~100, C4 = ~1000, C5 = ~10000, etc.
    """
    return 10 ** (composition - 1) if composition >= 1 else 1


def count_to_composition(count: int) -> int:
    """Convert constituent count to composition level (logarithmic)."""
    if count <= 1: return 1
    import math
    return min(20, int(math.log10(count)) + 1)  # cap at C20 (~10^19)
