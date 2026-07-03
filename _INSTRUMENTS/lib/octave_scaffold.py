"""Scaffold octave sub-levels within primordial realms.

Each octave has 19 levels mapped to the VIBGYOR ray pattern
(Red=2, Orange=3, Yellow=5, Green=3, Blue=3, Indigo=2, Violet=1)
with QIM shell structure (s->s/p->d->f) and Intelligent Infinity distribution.

NOW USES the generic harness (harness.py) internally. Level name data
is defined here for known octaves. New octaves can be scaffolded via
harness.scaffold_octave_levels() with custom level_names.
"""

from pathlib import Path
from typing import Optional

from .harness import scaffold_octave_levels


# ─── Causal Realm Octave (19 levels) ─────────────────────────────
CAUSAL_OCTAVE_LEVELS = [
    (1,  "Nascent Awareness-Quality"),
    (2,  "Qualified Awareness-Event"),
    (3,  "Responsive Quality-Tone"),
    (4,  "Dual-Quality Awareness"),
    (5,  "Triadic Quality-Field"),
    (6,  "Drive-Quality Emergence"),
    (7,  "Affective Quality-Tone"),
    (8,  "Layered Quality-Interiority"),
    (9,  "Proto-Symbolic Quality"),
    (10, "Full Quality-Spectrum"),
    (11, "Quality-Norm Formation"),
    (12, "Stable Quality-Structure"),
    (13, "Proto-Logical Quality"),
    (14, "Formal Quality-System"),
    (15, "Meta-Quality System"),
    (16, "Crystallized Quality-Form"),
    (17, "Integrative Quality-Awareness"),
    (18, "Meta-Causal Awareness"),
    (19, "Complete Causal Consciousness"),
]

# ─── Subtle Realm Octave (19 levels) ─────────────────────────────
SUBTLE_OCTAVE_LEVELS = [
    (1,  "First Archetypal Self-Awareness"),
    (2,  "Elementary Archetypal Identity"),
    (3,  "Archetypal Polarity Awareness"),
    (4,  "Distinct Archetypal Function"),
    (5,  "Archetypal Relational Consciousness"),
    (6,  "Archetypal Kinship Awareness"),
    (7,  "Archetypal Rank Consciousness"),
    (8,  "Archetypal Story Consciousness"),
    (9,  "Complex Polarity Consciousness"),
    (10, "Complete Archetypal Self-Knowledge"),
    (11, "Archetypal Law Consciousness"),
    (12, "Graded Reality Consciousness"),
    (13, "Descent/Ascension Awareness"),
    (14, "Crystalline Archetypal Form"),
    (15, "Archetypal Syntax Consciousness"),
    (16, "Archetypal Number Consciousness"),
    (17, "Archetypal Unity Awareness"),
    (18, "Beyond-Archetype Consciousness"),
    (19, "Perfect Archetypal Self-Knowledge"),
]

# ─── Gross Realm Octave (19 levels) ─────────────────────────────
GROSS_OCTAVE_LEVELS = [
    (1,  "First Sub-Atomic Manifestation"),
    (2,  "Elementary Atomic Structure"),
    (3,  "Nascent Molecular Formation"),
    (4,  "Emergent Cellular Life"),
    (5,  "Complex Eukaryotic Life"),
    (6,  "Prototypical Neural Consciousness"),
    (7,  "Emotional-Affective Architecture"),
    (8,  "Complex Cortical Processing"),
    (9,  "Linguistic-Symbolic Awareness"),
    (10, "Abstract Conceptual Thought"),
    (11, "Social-Technical Integration"),
    (12, "Institutional-Civilization Structure"),
    (13, "Rational-Scientific Consciousness"),
    (14, "Cybernetic-Technological Systems"),
    (15, "Global Consciousness Network"),
    (16, "Planetary Holonic Infrastructure"),
    (17, "Integral Meta-Systemic Awareness"),
    (18, "Trans-Human Consciousness"),
    (19, "Complete Planetary Intelligence"),
]

# ─── Octave definition records ───────────────────────────────────
OCTAVE_DEFS = {
    "causal": {
        "slug_prefix": "causal-l",
        "holon_type": "concept",
        "type_code": "T00",
        "tetra_base": {"UL": "01", "UR": "01", "LL": "01", "LR": "01"},
        "parent_holon_id": "H.S00.T00.causal-realm",
        "levels": CAUSAL_OCTAVE_LEVELS,
        "framework_plugins": ["integral", "primordial"],
        "realm_slug": "causal-realm",
    },
    "subtle": {
        "slug_prefix": "subtle-l",
        "holon_type": "concept",
        "type_code": "T00",
        "tetra_base": {"UL": "03", "UR": "03", "LL": "03", "LR": "03"},
        "parent_holon_id": "H.S00.T00.subtle-realm",
        "levels": SUBTLE_OCTAVE_LEVELS,
        "framework_plugins": ["integral", "primordial"],
        "realm_slug": "subtle-realm",
    },
    "gross": {
        "slug_prefix": "gross-l",
        "holon_type": "civilization",
        "type_code": "T20",
        "tetra_base": {"UL": "19", "UR": "19", "LL": "19", "LR": "19"},
        "parent_holon_id": "H.S19.T20.universe",
        "levels": GROSS_OCTAVE_LEVELS,
        "framework_plugins": ["integral", "primordial"],
        "realm_slug": "universe",
    },
}


def scaffold_octave(octave_name: str, repo_root: Path | None = None, dry_run: bool = False) -> list[dict]:
    """Scaffold all 19 levels of an octave using the generic harness.

    Delegates to harness.scaffold_octave_levels() which auto-derives
    all ontological properties per level.
    """
    if octave_name not in OCTAVE_DEFS:
        raise ValueError(f"Unknown octave: {octave_name}. Known: {list(OCTAVE_DEFS.keys())}")

    cfg = OCTAVE_DEFS[octave_name]
    return scaffold_octave_levels(
        octave_id=octave_name,
        level_names=cfg["levels"],
        tetra_base=cfg["tetra_base"],
        parent_id=cfg["parent_holon_id"],
        prefix=cfg["slug_prefix"],
        holon_type=cfg["holon_type"],
        type_code=cfg["type_code"],
        dry_run=dry_run,
    )


def scaffold_causal_octave(repo_root: Path | None = None, dry_run: bool = False) -> list[dict]:
    return scaffold_octave("causal", repo_root, dry_run)


def scaffold_subtle_octave(repo_root: Path | None = None, dry_run: bool = False) -> list[dict]:
    return scaffold_octave("subtle", repo_root, dry_run)


def scaffold_both_octaves(repo_root: Path | None = None, dry_run: bool = False) -> list[dict]:
    results = scaffold_causal_octave(repo_root, dry_run)
    results += scaffold_subtle_octave(repo_root, dry_run)
    return results


def list_octaves() -> list[dict]:
    """Return summary info of all registered octaves."""
    return [
        {
            "name": name,
            "slug_prefix": cfg["slug_prefix"],
            "levels": len(cfg["levels"]),
            "realm": cfg["realm_slug"],
            "tetra_coordinates": cfg["tetra_base"],
        }
        for name, cfg in OCTAVE_DEFS.items()
    ]
