"""frequency.py — Cosmologically generic vibrational-frequency coordinate system.

Implements the 4-axis holonic coordinate space (Doc 08.8 rev 2 — Redesigned):

  Holon = ⟨ V, C, R ⟩  + query parameter N

  V = Verticality     = ⟨ O, D, S ⟩ — consciousness-condensation altitude (compositional)
  C = Collectivity    = log₁₀(constituents) — Individual↔Collective gradient (continuous)
  R = Realm-Placement = Gross | Subtle | Causal — within-octave dimensional architecture
  N = Nesting         = Sub(N) ↓ / Sup(N) ↑ — query parameter (within-octave verticality depth)

CRITICAL (Doc 08.8 rev 2 §5.6): R and N are ORTHOGONAL axes, not synonymous.
- R answers: which dimensional layer of *this* octave the Experience operates in
- N answers: how deep in verticality (Sub=lower-density substrate, Sup=higher-density superstrate)
- A holon can explore its substrate (Sub) or superstrate (Sup) IN ANY REALM (Gross/Subtle/Causal)
- The old mapping "Sub↔Causal, Sup↔Subtle, Focal↔Gross" was a conflation (per Doc 06.1 §3.1)
  of within-octave dimensional architecture (realms) with within-octave verticality (nesting)

The realms (Causal/Subtle/Gross) are WITHIN-octave dimensional architecture (Docs 05.1-05.3):
  - Causal = formless qualities, gunas, proto-vibrations (deep dreamless sleep)
  - Subtle = archetypal forms, imaginal cosmos, energy bodies (dreaming)
  - Gross  = physical structure, spacetime manifestation (waking)
Each octave (N-4 through N+X) has its own C/S/G architecture — they are NOT cross-octave.

The substrate-layers of a holon recapitulate prior octaves (Doc 06.2 §5.4):
  - D1 layer carries Octave N-4's weight (Foundational)
  - D2 layer carries Octave N-2's weight (Specialization)
  - D3 layer carries Octave N-1's weight (Immediate Predecessor)
  - All layers permeated by Octave N-3's weight (Refinement)
But the layers ARE our octave's layers, in our octave's realms.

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

# Substrate names per density (Doc 08.3 §1.3 — OUR OCTAVE'S DECORATION;
# the substrate TYPE is invariant, the FORM is octave-specific)
# Per 08.8.24 §1.4 and 08.8.31 §1.3: these names are D3-centric decoration.
# The INVARIANT is the density number (D1-D7); the substrate NAME is our octave's form.
DENSITY_SUBSTRATES = {
    1: "elemental",      # D1: invariant type; our octave's form = atoms, elements
    2: "growth",         # D2: invariant type; our octave's form = cells, tissues
    3: "self-conscious", # D3: invariant type; our octave's form = neural, self-conscious biology
    4: "collective",     # D4: invariant type; our octave's form = Social Memory Complex
    5: "archetypal",     # D5: invariant type; our octave's form = light body, devachanic
    6: "unity",          # D6: invariant type; our octave's form = etheric body (form-maker)
    7: "completion",     # D7: invariant type; our octave's form = buddha body (totality)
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
    """The cosmologically generic holonic coordinate (Doc 08.8 rev 2 — Redesigned).

    Valid across ALL octaves (N-4 through N+X). Uses 3 coordinate axes + 1 query parameter:

    V = Verticality = ⟨O, D, S⟩ — consciousness-condensation altitude (compositional)
    C = Collectivity = log₁₀(constituents) — Individual↔Collective gradient (continuous)
    R = Realm-Placement = Gross|Subtle|Causal — within-octave dimensional architecture (gradient)
    N = Nesting = query parameter (Sub depth / Sup depth), not a coordinate

    The holon ID format: H.{O}.D{D}.S{S}.C{C}.R{realm}.{slug}

    CRITICAL (Doc 08.8 rev 2 §5.6): R and N are ORTHOGONAL.
    - `accessible_realms` and `default_realm` describe which realms the holon CAN access
      at its current verticality — they do NOT constrain the nesting direction.
    - A D3 holon can explore its substrate (Sub) in Gross (waking body-scan), in Subtle
      (lucid-dream body-work), OR in Causal (yoga nidra to the elemental ground).
    - The old mapping "Sub=Causal, Sup=Subtle, Focal=Gross" was a conflation and is removed.
    """
    # Verticality (V)
    octave: str = "N"          # O: N-4 ... N ... N+X
    density: int = 3           # D: D1-D7 (VIBGYOR) — default retained for backward compat; per 08.8.31 should be required
    sub_density: int = 1       # S: 1-7 (fractal position)

    # Collectivity (C) — continuous log₁₀ scale
    collectivity: float = 0.0  # C: log₁₀(constituents). 0=individual, 9=civilization, 13=human body

    # Realm-Placement (R)
    realm: str = "Gross"       # R: Gross | Subtle | Causal | G/S | S/C | G/S/C

    # Metadata
    slug: str = ""

    # Backward compat: composition (integer) — converted to collectivity
    composition: int = 0  # DEPRECATED — use collectivity instead

    @property
    def verticality(self) -> str:
        """The verticality label: e.g. 'N.D3.S3'"""
        return f"{self.octave}.D{self.density}.S{self.sub_density}"

    @property
    def ray(self) -> str:
        """The VIBGYOR ray for this density."""
        return DENSITY_TO_RAY.get(self.density, "Yellow")

    @property
    def substrate(self) -> str:
        """The substrate type for this density."""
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
    def constituent_count(self) -> int:
        """Approximate constituent count from collectivity (log₁₀)."""
        return int(10 ** self.collectivity) if self.collectivity > 0 else 1

    @property
    def is_individual(self) -> bool:
        """True if < 10 constituents."""
        return self.collectivity < 1.0

    @property
    def is_collective(self) -> bool:
        """True if >= 100 constituents."""
        return self.collectivity >= 2.0

    @property
    def accessible_realms(self) -> list[str]:
        """Which realms this holon can access at its verticality (Doc 08.8 rev 2 §4.4).

        Returns the realms the holon CAN place its Experience in, ordered by default-first.
        This is INDEPENDENT of nesting (Sub/Sup) — see Doc 08.8 rev 2 §5.6 for the R × N
        composition matrix. A holon can explore its substrate OR superstrate in ANY of
        these realms.

        - D1-D2: only Gross (no consciousness to support Subtle/Causal access)
        - D3: Gross (default) + Subtle + Causal (both via practice; Veil gates this)
        - D4: all three (Veil thinning)
        - D5: Subtle (default, native) + Gross (incarnation) + Causal (Veil dissolved)
        - D6-D7: all three (Veil absent; native Subtle/Causal)
        """
        if self.density <= 2: return ["Gross"]
        elif self.density == 3: return ["Gross", "Subtle", "Causal"]
        elif self.density == 4: return ["Gross", "Subtle", "Causal"]
        elif self.density == 5: return ["Subtle", "Gross", "Causal"]
        elif self.density == 6: return ["Subtle", "Causal", "Gross"]
        elif self.density == 7: return ["Causal", "Subtle", "Gross"]
        return ["Gross"]

    @property
    def default_realm(self) -> str:
        """The realm the holon defaults to at its verticality.

        ⚠️ Per 08.8.31 §1.3: this density→realm imposition is a D3-centric default
        that should be overridden by the user specifying the realm explicitly.
        Retained for backward compatibility only.
        """
        if self.density <= 3: return "Gross"
        elif self.density <= 5: return "Subtle"
        else: return "Causal"

    @property
    def coordinate_label(self) -> str:
        """Human-readable coordinate: e.g. 'N.D3.S3.C9.G'"""
        realm_code = self.realm[0] if self.realm else "G"
        return f"{self.octave}.D{self.density}.S{self.sub_density}.C{self.collectivity:.0f}.{realm_code}"

    @property
    def holon_id(self) -> str:
        """Full holon ID: H.N.D3.S3.C9.G.slug"""
        return f"H.{self.coordinate_label}.{self.slug}" if self.slug else f"H.{self.coordinate_label}"

    def to_dict(self) -> dict:
        return {
            "octave": self.octave,
            "density": self.density,
            "ray": self.ray,
            "sub_density": self.sub_density,
            "verticality": self.verticality,
            "collectivity": self.collectivity,
            "constituent_count": self.constituent_count,
            "is_individual": self.is_individual,
            "is_collective": self.is_collective,
            "realm": self.realm,
            "default_realm": self.default_realm,
            "accessible_realms": self.accessible_realms,
            "substrate": self.substrate,
            "veil_status": self.veil_status,
            "coordinate": self.coordinate_label,
            "holon_id": self.holon_id,
            "defaults": self.defaults,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "FrequencyCoordinate":
        # Handle both old (composition) and new (collectivity) formats
        collectivity = d.get("collectivity")
        if collectivity is None:
            # Backward compat: convert integer composition to collectivity
            comp = int(d.get("composition", 1))
            collectivity = float(comp - 1) if comp > 0 else 0.0
        return cls(
            octave=d.get("octave", "N"),
            density=int(d.get("density", 3)),
            sub_density=int(d.get("sub_density", 1)),
            collectivity=float(collectivity),
            realm=d.get("realm", d.get("default_realm", "Gross")),
            slug=d.get("slug", ""),
        )

    @classmethod
    def from_meta(cls, meta: dict) -> "FrequencyCoordinate":
        """Read frequency coordinate from a holon's _meta.yaml.

        Per 08.8.19 Gap 1 and schema v6.0: reads the `coordinate` block first (the new
        canonical format), then falls back to individual fields (density, sub_density,
        collectivity, realm, octave), then falls back to scale-code inference.

        Priority:
        1. meta['coordinate'] block (v6.0 canonical)
        2. meta['density'], meta['collectivity'], meta['realm'], meta['octave_id'] (individual fields)
        3. meta['stage_of_complexity'] / meta['scale_code'] (legacy scale-code inference)
        """
        # Priority 1: the coordinate block (v6.0 canonical, per 08.8.19 Gap 1)
        coord_block = meta.get("coordinate")
        if coord_block and isinstance(coord_block, dict):
            octave = coord_block.get("octave", "N")
            density = coord_block.get("density", 3)
            sub_density = coord_block.get("sub_density", 1)
            collectivity = coord_block.get("collectivity", 0.0)
            realm = coord_block.get("realm", "Gross")
            slug = meta.get("slug", meta.get("holon_id", "").split(".")[-1] if meta.get("holon_id") else "")
            return cls(octave=octave, density=int(density), sub_density=int(sub_density),
                       collectivity=float(collectivity), realm=realm, slug=slug)

        # Priority 2: individual fields
        octave = meta.get("octave_id", meta.get("octave", "N"))
        density = meta.get("density", meta.get("densification", None))
        sub_density = meta.get("sub_density", 1)

        # Collectivity: read from meta, or convert from old composition, or default
        collectivity = meta.get("collectivity", None)
        if collectivity is None:
            comp = meta.get("composition", 0)
            collectivity = float(comp - 1) if comp and comp > 0 else 0.0

        # Realm: read from meta or infer from density
        realm = meta.get("realm", meta.get("realm_placement", None))
        if realm is None:
            # Infer from density
            d = density if density else 3
            if d <= 3: realm = "Gross"
            elif d <= 5: realm = "Subtle"
            else: realm = "Causal"

        slug = meta.get("slug", meta.get("holon_id", "").split(".")[-1] if meta.get("holon_id") else "")

        # Backward compat: if density not in meta, infer from scale_code
        if density is None:
            scale = meta.get("stage_of_complexity", meta.get("scale_code", ""))
            density = _infer_density_from_scale(scale)

        return cls(octave=octave, density=int(density), sub_density=int(sub_density),
                   collectivity=float(collectivity), realm=realm, slug=slug)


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
    """Project to a different octave (predictive discovery). V, C, R stay the same."""
    return FrequencyCoordinate(
        octave=target_octave, density=coord.density, sub_density=coord.sub_density,
        collectivity=coord.collectivity, realm=coord.realm,
        slug="<undiscovered>" if target_octave != coord.octave else coord.slug,
    )


def project_to_density(coord: FrequencyCoordinate, target_density: int) -> FrequencyCoordinate:
    """Project to a different density (emergent prediction). O, C stay; D changes, S resets.
    
    Per 08.8.31 §1.3: Do NOT impose realm from density. The realm is a PROPERTY of the
    holon, not determined by the density. Let the caller specify the realm, or default
    to the coord's current realm.
    """
    if target_density < 1 or target_density > 7:
        raise ValueError(f"Invalid density {target_density}; must be 1-7")
    # Keep the current realm (don't impose from density)
    return FrequencyCoordinate(
        octave=coord.octave, density=target_density, sub_density=1,
        collectivity=coord.collectivity, realm=coord.realm, slug=coord.slug,
    )


def project_to_sub_density(coord: FrequencyCoordinate, target_sub: int) -> FrequencyCoordinate:
    """Project to a different sub-density."""
    if target_sub < 1 or target_sub > 7:
        raise ValueError(f"Invalid sub-density {target_sub}; must be 1-7")
    return FrequencyCoordinate(
        octave=coord.octave, density=coord.density, sub_density=target_sub,
        collectivity=coord.collectivity, realm=coord.realm, slug=coord.slug,
    )


def project_to_composition(coord: FrequencyCoordinate, target_comp: int) -> FrequencyCoordinate:
    """Project to a different composition (DEPRECATED — use project_to_collectivity)."""
    return project_to_collectivity(coord, float(target_comp - 1) if target_comp > 0 else 0.0)


def project_to_collectivity(coord: FrequencyCoordinate, target_c: float) -> FrequencyCoordinate:
    """Project to a different collectivity (growth/fragmentation scenario)."""
    if target_c < 0:
        raise ValueError(f"Invalid collectivity {target_c}; must be >= 0")
    return FrequencyCoordinate(
        octave=coord.octave, density=coord.density, sub_density=coord.sub_density,
        collectivity=target_c, realm=coord.realm, slug=coord.slug,
    )


def project_to_realm(coord: FrequencyCoordinate, target_realm: str) -> FrequencyCoordinate:
    """Project the holon's Experience to a different realm (Doc 08.8 rev 2 §4).

    Realms are WITHIN-octave dimensional architecture (Docs 05.1-05.3):
      - Gross = physical structure, waking consciousness
      - Subtle = archetypal forms, dreaming
      - Causal = formless qualities, deep dreamless sleep

    This projection shifts the holon's state-of-consciousness WITHOUT changing its
    verticality (V), collectivity (C), or nesting (N). The holon's substrate-layers
    (explored via Sub) and superstrate-layers (explored via Sup) are now accessed in
    the NEW realm — e.g. projecting Gross→Subtle then exploring Sub(1) yields the
    archetypal form of the holon's D2 substrate-layer, not its physical structure.

    Example: project a D3 human from Gross (waking) to Subtle (dreaming)
    """
    return FrequencyCoordinate(
        octave=coord.octave, density=coord.density, sub_density=coord.sub_density,
        collectivity=coord.collectivity, realm=target_realm, slug=coord.slug,
    )


def get_density_defaults(density: int) -> dict:
    """Get the metabolic defaults for a given density.

    These are cosmologically generic — the same for every octave because the substrate
    TYPE is density-dependent, not octave-dependent.
    """
    return DENSITY_DEFAULTS.get(density, DENSITY_DEFAULTS[3])


def composition_to_count(composition: int) -> int:
    """DEPRECATED — use collectivity_to_count."""
    return collectivity_to_count(float(composition - 1) if composition > 0 else 0.0)


def count_to_composition(count: int) -> int:
    """DEPRECATED — use count_to_collectivity."""
    return int(count_to_collectivity(count)) + 1


def collectivity_to_count(collectivity: float) -> int:
    """Convert collectivity (log₁₀) to approximate constituent count."""
    return int(10 ** collectivity) if collectivity > 0 else 1


def count_to_collectivity(count: int) -> float:
    """Convert constituent count to collectivity (log₁₀)."""
    if count <= 1: return 0.0
    import math
    return float(math.log10(count))
