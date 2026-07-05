"""realms.py — The Realm-as-Prior-Octave-Substrate mapping (the source of truth).

Per 08.8_The_Realm_As_Prior_Octave_Substrate.md (the canonical articulation):

The three realms ARE the three prior octaves ARE the three substrate-layers. They are three
faces of one ontological structure, not three separate axes.

The three realms (R-axis values):
  - Free-Will  = the deepest embedded substrate-layer (established by the N-3 octave)
  - Love       = the middle embedded substrate-layer   (established by the N-2 octave)
  - Light      = the surface embedded substrate-layer  (established by the N-1 octave)

The Vedic terms (Causal/Subtle/Gross) are witness annotations, not canonical R-axis values.
The mapping is: Causal=Free-Will, Subtle=Love, Gross=Light.

The catalyst-class terms (Physical/Cognitive/Existential) are NOT the R-axis. They are
functional/scale-calibrated decoration of the specialization mechanism (per 04.2).

Verticality (V) = access-depth into this embedded substrate. Every holon of our octave HAS
all three embedded prior-octave layers. The density (D1-D7) determines how deeply the holon
can consciously access this substrate:
  - D1: accesses only the Free-Will realm (deepest layer)
  - D2: accesses Free-Will + Love realms
  - D3: accesses all three (Free-Will + Love + Light)
  - D4+: works within our octave on top of all three embedded layers

This module is the single source of truth for the realm↔prior-octave↔substrate-layer↔
Primal-Distortion mapping. All other code should import from here rather than hardcoding
these relationships.
"""

from __future__ import annotations

from typing import Optional


# ─── The Three Realms (canonical R-axis values) ──────────────────────────────

# Each realm is a prior octave embedded as a substrate-layer in every holon of our octave.
# The canonical names are the prior-octave names (Free-Will / Love / Light).
REALM_FREE_WILL = "Free-Will"
REALM_LOVE = "Love"
REALM_LIGHT = "Light"

REALMS = [REALM_FREE_WILL, REALM_LOVE, REALM_LIGHT]

# Blend values (for holons operating in multiple realms simultaneously)
REALM_BLEND_FW_LV = "Free-Will/Love"      # accessing deepest + middle layers
REALM_BLEND_LV_LG = "Love/Light"          # accessing middle + surface layers
REALM_BLEND_FW_LV_LG = "Free-Will/Love/Light"  # accessing all three (D3+ in deep practice)

REALM_BLENDS = [REALM_BLEND_FW_LV, REALM_BLEND_LV_LG, REALM_BLEND_FW_LV_LG]

ALL_REALM_VALUES = REALMS + REALM_BLENDS


# ─── The Vedic Witness Annotations ───────────────────────────────────────────
# Per 08.8 §2.2 and the Holonic Semantics Protocol: Vedic terms are witness annotations,
# not canonical R-axis values. They are accepted as input for backwards-compat with
# existing _meta.yaml files and witness docs, and canonicalized to the anchor-derived
# prior-octave names on read.

VEDIC_TO_CANONICAL = {
    # Canonical (already-correct) values pass through
    "Free-Will": "Free-Will",
    "Love": "Love",
    "Light": "Light",
    # Vedic annotation → canonical
    "Causal": "Free-Will",    # karana sharira — the formless ground of choice
    "Subtle": "Love",         # sukshma sharira — the archetypal forms
    "Gross": "Light",         # sthula sharira — the physical structure
    # Blend values (canonical)
    "Free-Will/Love": "Free-Will/Love",
    "Love/Light": "Love/Light",
    "Free-Will/Love/Light": "Free-Will/Love/Light",
    # Blend values (Vedic annotation)
    "Causal/Subtle": "Free-Will/Love",
    "Subtle/Gross": "Love/Light",
    "Causal/Subtle/Gross": "Free-Will/Love/Light",
    # Old-style blend abbreviations (Vedic)
    "G/S": "Love/Light",          # Gross/Subtle → Light/Love... wait, this needs care
    "S/C": "Free-Will/Love",      # Subtle/Causal → Love/Free-Will
    "G/S/C": "Free-Will/Love/Light",
}

# Reverse lookup: canonical → Vedic (for witness-annotation display)
CANONICAL_TO_VEDIC = {
    "Free-Will": "Causal",      # karana sharira
    "Love": "Subtle",           # sukshma sharira
    "Light": "Gross",           # sthula sharira
    "Free-Will/Love": "Causal/Subtle",
    "Love/Light": "Subtle/Gross",
    "Free-Will/Love/Light": "Causal/Subtle/Gross",
}


# ─── The Realm → Prior-Octave → Substrate-Layer → Primal-Distortion Mapping ─
# This is the single source of truth. Each realm IS a prior octave IS a substrate-layer
# IS the structural expression of one Primal Distortion.

REALM_DATA = {
    "Free-Will": {
        "prior_octave": "N-3",
        "prior_octave_role": "Free-Will-establishing",
        "substrate_layer": 1,           # Layer 1 (deepest)
        "substrate_layer_depth": "deepest",
        "primal_distortion": "Free Will",
        "primal_distortion_number": 1,  # the First Distortion
        "vedic_annotation": "Causal",
        "vedic_sanskrit": "karana sharira",
        "phenomenology": "deep dreamless sleep, samadhi, the formless ground of pure potentiality",
        "vedic_qualities": "gunas (sattva/rajas/tamas), alaya, dharma",
        "min_access_density": 1,        # accessed from D1 onward (always — the deepest ground)
    },
    "Love": {
        "prior_octave": "N-2",
        "prior_octave_role": "Love-establishing",
        "substrate_layer": 2,           # Layer 2 (middle)
        "substrate_layer_depth": "middle",
        "primal_distortion": "Love",
        "primal_distortion_number": 2,  # the Second Distortion (the Logos)
        "vedic_annotation": "Subtle",
        "vedic_sanskrit": "sukshma sharira",
        "phenomenology": "dreaming, the imaginal cosmos, archetypal forms, astral",
        "vedic_qualities": "chakras, nadis, mundus imaginalis",
        "min_access_density": 2,        # accessed from D2 onward
    },
    "Light": {
        "prior_octave": "N-1",
        "prior_octave_role": "Light-establishing",
        "substrate_layer": 3,           # Layer 3 (surface)
        "substrate_layer_depth": "surface",
        "primal_distortion": "Light",
        "primal_distortion_number": 3,  # the Third Distortion
        "vedic_annotation": "Gross",
        "vedic_sanskrit": "sthula sharira",
        "phenomenology": "waking consciousness, physical spacetime, material embodiment",
        "vedic_qualities": "physical body, elemental structure",
        "min_access_density": 3,        # accessed from D3 onward
    },
}


# ─── The Substrate-Layer ↔ Density Mapping (corrected strict 1:1) ────────────
# Per 08.8 §2.3: J-INV-7 RESOLVED. The OLD asymmetric mapping (D1↔N-4, D2↔N-2 skipping N-3,
# D3↔N-1, N-3 permeating all) is SUPERSEDED.
# The corrected mapping is strict 1:1: D1↔N-3 (Free-Will), D2↔N-2 (Love), D3↔N-1 (Light).
# D4+ carries our octave's (N) own contributions.

SUBSTRATE_LAYER_TO_PRIOR_OCTAVE = {
    1: "N-3",   # Layer 1 (deepest) ↔ Free-Will octave
    2: "N-2",   # Layer 2 (middle)  ↔ Love octave
    3: "N-1",   # Layer 3 (surface) ↔ Light octave
}

PRIOR_OCTAVE_TO_SUBSTRATE_LAYER = {v: k for k, v in SUBSTRATE_LAYER_TO_PRIOR_OCTAVE.items()}

SUBSTRATE_LAYER_TO_REALM = {
    1: "Free-Will",
    2: "Love",
    3: "Light",
}

REALM_TO_SUBSTRATE_LAYER = {v: k for k, v in SUBSTRATE_LAYER_TO_REALM.items()}


# ─── The Prior-Octave Labels (corrected) ─────────────────────────────────────
# Per 08.8 §1.2. The OLD labels (N-4=Foundational, N-3=Refinement, N-2=Specialization,
# N-1=Immediate Predecessor) are SUPERSEDED.

PRIOR_OCTAVE_LABELS = {
    "N-3": {
        "label": "Free-Will-establishing",
        "role": "established the First Primal Distortion (Free Will / choice)",
        "substrate_layer": 1,
        "realm": "Free-Will",
    },
    "N-2": {
        "label": "Love-establishing",
        "role": "established the Second Primal Distortion (Love / Logos-focusing)",
        "substrate_layer": 2,
        "realm": "Love",
    },
    "N-1": {
        "label": "Light-establishing",
        "role": "established the Third Primal Distortion (Light / structured medium)",
        "substrate_layer": 3,
        "realm": "Light",
    },
    "N": {
        "label": "current (the first octave with all three Laws operative)",
        "role": "the result — all three Laws operative together, enabling physical spacetime",
        "substrate_layer": None,  # our octave's own contributions, D4+
        "realm": None,            # our octave operates across all three realms
    },
}

# N-4 is the open question (J-RLM-6). It is either pre-Law indefinite or removed.
# We include it here for completeness but mark it as speculative.
PRIOR_OCTAVE_LABELS["N-4"] = {
    "label": "pre-Law indefinite (speculative — J-RLM-6 OPEN)",
    "role": "the chain's origin, beyond which is the modelable boundary; may or may not be a distinct octave",
    "substrate_layer": None,
    "realm": None,
}


# ─── Realm Codes (for holon_id compact representation) ───────────────────────
# Use Fw / Lv / Lg (Free-Will / Love / Light) to avoid collision with C-for-Collectivity
# and with the Vedic Causal/Subtle/Gross abbreviations.
# These are the canonical realm codes per 08.8 §4.2.

REALM_CODES = {
    "Free-Will": "Fw",
    "Love": "Lv",
    "Light": "Lg",
    "Free-Will/Love": "FwLv",
    "Love/Light": "LvLg",
    "Free-Will/Love/Light": "FwLvLg",
}

CODE_TO_REALM = {v: k for k, v in REALM_CODES.items()}


# ─── Verticality = Access-Depth ──────────────────────────────────────────────
# Per 08.8 §3. The density (D1-D7) determines how deeply the holon can consciously
# access the embedded prior-octave substrate. Every holon HAS the full substrate;
# the density determines the ACCESS DEPTH.

DENSITY_ACCESS_DEPTH = {
    1: ["Free-Will"],                          # D1: accesses only the deepest layer
    2: ["Free-Will", "Love"],                  # D2: accesses deepest + middle
    3: ["Free-Will", "Love", "Light"],         # D3: accesses all three embedded layers
    4: ["Free-Will", "Love", "Light"],         # D4: all three + our octave's D4 contribution (SMC)
    5: ["Free-Will", "Love", "Light"],         # D5: all three + D4 + D5 (light body)
    6: ["Free-Will", "Love", "Light"],         # D6: all three + D4-D6 (etheric)
    7: ["Free-Will", "Love", "Light"],         # D7: all three + D4-D7 (buddha — harvest-ready)
}

# The default realm by density (the surface layer the holon typically operates in)
# Per 08.8 §4.3: this is a soft dependency (the Veil gates deeper access), not an identity.
DEFAULT_REALM_BY_DENSITY = {
    1: "Free-Will",   # D1: elemental awareness — operates in the deepest layer
    2: "Love",        # D2: growth/biological — operates in the middle layer
    3: "Light",       # D3: self-conscious — operates in the surface layer (waking default)
    4: "Light",       # D4: SMC — operates in the surface layer (Veil thinning)
    5: "Love",        # D5: light body — operates in the middle layer (Veil dissolved)
    6: "Free-Will",   # D6: etheric — operates in the deepest layer
    7: "Free-Will",   # D7: buddha — operates in the deepest layer (harvest-ready)
}


# ─── Functions ───────────────────────────────────────────────────────────────

def canonicalize_realm(realm: str) -> str:
    """Canonicalize a realm value to the anchor-derived prior-octave name.

    Accepts:
      - Canonical: Free-Will / Love / Light (and blends)
      - Vedic annotation: Causal / Subtle / Gross (and blends)
      - Old-style abbreviations: G/S, S/C, G/S/C

    Returns the canonical (anchor-derived) form. If the realm is unrecognized,
    returns it unchanged (so unknown values are passed through for diagnosis).

    Per 08.8 §2.2: the Vedic terms are witness annotations, not canonical values.
    """
    if not realm:
        return "Light"  # default: the surface layer (D3 human baseline)
    return VEDIC_TO_CANONICAL.get(realm, realm)


def realm_code(realm: str) -> str:
    """Get the compact realm code (Fw/Lv/Lg) for a realm value.

    Accepts both canonical (Free-Will/Love/Light) and Vedic (Causal/Subtle/Gross)
    forms — canonicalizes first.

    Per 08.8 §4.2: these codes avoid collision with C-for-Collectivity.
    """
    canonical = canonicalize_realm(realm)
    return REALM_CODES.get(canonical, "Lg")  # default to Light


def get_realm_data(realm: str) -> Optional[dict]:
    """Get the full data record for a realm.

    Returns a dict with: prior_octave, prior_octave_role, substrate_layer,
    substrate_layer_depth, primal_distortion, primal_distortion_number,
    vedic_annotation, vedic_sanskrit, phenomenology, vedic_qualities,
    min_access_density.
    """
    canonical = canonicalize_realm(realm)
    return REALM_DATA.get(canonical)


def get_vedic_annotation(realm: str) -> str:
    """Get the Vedic witness annotation for a canonical realm.

    Returns the Vedic term (Causal/Subtle/Gross) for display as witness annotation.
    """
    canonical = canonicalize_realm(realm)
    return CANONICAL_TO_VEDIC.get(canonical, canonical)


def get_realm_for_density(density: int) -> str:
    """Get the default realm for a given density (the surface layer the holon
    typically operates in).

    Per 08.8 §4.3: this is a soft dependency (the Veil gates deeper access),
    not an identity. The holon can operate in any accessible realm.
    """
    return DEFAULT_REALM_BY_DENSITY.get(density, "Light")


def get_accessible_realms(density: int) -> list[str]:
    """Get the list of realms the holon can consciously access at a given density.

    Per 08.8 §3.1: the density determines the access-depth into the embedded
    prior-octave substrate. Returns the canonical (anchor-derived) realm names.
    """
    return DENSITY_ACCESS_DEPTH.get(density, ["Free-Will", "Love", "Light"])


def get_substrate_layer_for_density(density: int) -> int:
    """Get the deepest substrate-layer the holon can consciously access at a
    given density.

    Per 08.8 §3.1: D1→Layer 1, D2→Layer 2, D3→Layer 3, D4+→Layer 3 (plus our
    octave's own contributions on top).
    """
    if density <= 0:
        return 0
    return min(density, 3)


def get_prior_octave_for_substrate_layer(layer: int) -> Optional[str]:
    """Get the prior octave that a substrate-layer carries.

    Per 08.8 §2.3 (corrected strict 1:1 mapping):
      Layer 1 ↔ N-3 (Free-Will)
      Layer 2 ↔ N-2 (Love)
      Layer 3 ↔ N-1 (Light)
    """
    return SUBSTRATE_LAYER_TO_PRIOR_OCTAVE.get(layer)


def is_vedic_annotation(realm: str) -> bool:
    """Check whether a realm value is a Vedic annotation (rather than canonical).

    Returns True for Causal/Subtle/Gross and Vedic blend values.
    Returns False for Free-Will/Love/Light and canonical blend values.
    """
    return realm in ("Causal", "Subtle", "Gross",
                     "Causal/Subtle", "Subtle/Gross", "Causal/Subtle/Gross",
                     "G/S", "S/C", "G/S/C")


def format_realm_with_vedic(realm: str) -> str:
    """Format a realm with its Vedic annotation for display.

    Example: 'Free-Will (Vedic: Causal / karana sharira)'
    """
    canonical = canonicalize_realm(realm)
    vedic = CANONICAL_TO_VEDIC.get(canonical, "")
    data = REALM_DATA.get(canonical, {})
    sanskrit = data.get("vedic_sanskrit", "")
    if vedic and sanskrit:
        return f"{canonical} (Vedic: {vedic} / {sanskrit})"
    elif vedic:
        return f"{canonical} (Vedic: {vedic})"
    return canonical


# ─── The Three Primal Distortions (for reference) ────────────────────────────
# Per 08.8 §1.2. Each Primal Distortion was established by one prior octave.

PRIMAL_DISTORTIONS = {
    1: {
        "name": "Free Will",
        "prior_octave": "N-3",
        "realm": "Free-Will",
        "function": "the principle of choice — the capacity for intelligent infinity to differentiate, to choose, to direct itself",
    },
    2: {
        "name": "Love",
        "prior_octave": "N-2",
        "realm": "Love",
        "function": "the Logos-focusing principle — the capacity to direct choice toward a focus, to cohere, to attract",
        "alias": "the Logos",
    },
    3: {
        "name": "Light",
        "prior_octave": "N-1",
        "realm": "Light",
        "function": "the structured-medium principle — the capacity for the focused Logos to radiate, to manifest as structured energy/matter",
    },
}
