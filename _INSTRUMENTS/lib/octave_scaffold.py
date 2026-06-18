"""Scaffold octave sub-levels using the 7×7×4 architecture.

Each octave has 7 Densities, each Density has 7 Sub-Densities,
each Sub-Density has 4 Quadrants (UL, UR, LL, LR).

Total per octave: 7 × 7 × 4 = 196 level-positions.
Total across 3 octaves: 588 level-positions.
"""

from pathlib import Path
from typing import Optional

from .harness import scaffold_octave_levels


# ─── Density definitions per octave ─────────────────────────────

DENSITY_NAMES = {
    1: "D1",
    2: "D2",
    3: "D3",
    4: "D4",
    5: "D5",
    6: "D6",
    7: "D7",
}

# ─── Causal Realm Octave: 7 Densities × 7 Sub-Densities ────────

CAUSAL_DENSITIES = {
    "D1": {
        "name": "Primordial Distinction",
        "description": "First crack in the Absolute — barest distinction from the Logos",
        "sub_densities": [
            (1, "Quantum Fluctuation of Awareness"),
            (2, "Elementary Interiority"),
            (3, "Reactive Quality-Tone"),
            (4, "Dual-Quality Awareness"),
            (5, "Triadic Quality-Field"),
            (6, "Drive-Quality Emergence"),
            (7, "Bridge to D2 — Quality Polarization"),
        ],
    },
    "D2": {
        "name": "Primal Polarization",
        "description": "Qualities polarize into sattva/rajas/tamas threads; Potentiator awakens",
        "sub_densities": [
            (1, "Affective Quality-Tone"),
            (2, "Layered Quality-Interiority"),
            (3, "Proto-Symbolic Quality"),
            (4, "Full Quality-Spectrum"),
            (5, "Quality-Norm Formation"),
            (6, "Stable Quality-Structure"),
            (7, "Bridge to D3 — Triune Architecture"),
        ],
    },
    "D3": {
        "name": "Triune Architecture",
        "description": "THE LOGOS EMERGES. M+P+Ch founded. First Distortion crystallizes.",
        "sub_densities": [
            (1, "Proto-Logical Quality"),
            (2, "Formal Quality-System"),
            (3, "Meta-Quality System"),
            (4, "Crystallized Quality-Form"),
            (5, "Integrative Quality-Awareness"),
            (6, "Meta-Causal Awareness"),
            (7, "Bridge to D4 — Causal Coherence"),
        ],
    },
    "D4": {
        "name": "Causal Coherence",
        "description": "Unified Light field emerges; C and E differentiate",
        "sub_densities": [
            (1, "HYPOTHESIS — TO BE RESEARCHED"),
            (2, "HYPOTHESIS — TO BE RESEARCHED"),
            (3, "HYPOTHESIS — TO BE RESEARCHED"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to D5"),
        ],
    },
    "D5": {
        "name": "Qualitative Articulation",
        "description": "Attribute spectrum crystallizes; Significator begins",
        "sub_densities": [
            (1, "HYPOTHESIS — TO BE RESEARCHED"),
            (2, "HYPOTHESIS — TO BE RESEARCHED"),
            (3, "HYPOTHESIS — TO BE RESEARCHED"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to D6"),
        ],
    },
    "D6": {
        "name": "Relational Synthesis",
        "description": "Qualities recognize relations; T and G emerge",
        "sub_densities": [
            (1, "HYPOTHESIS — TO BE RESEARCHED"),
            (2, "HYPOTHESIS — TO BE RESEARCHED"),
            (3, "HYPOTHESIS — TO BE RESEARCHED"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to D7"),
        ],
    },
    "D7": {
        "name": "Causal Consummation",
        "description": "Quality-spectrum complete; bridge to Subtle Realm",
        "sub_densities": [
            (1, "HYPOTHESIS — TO BE RESEARCHED"),
            (2, "HYPOTHESIS — TO BE RESEARCHED"),
            (3, "HYPOTHESIS — TO BE RESEARCHED"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to Subtle Realm Octave"),
        ],
    },
}

# ─── Subtle Realm Octave: 7 Densities × 7 Sub-Densities ────────

SUBTLE_DENSITIES = {
    "D1": {
        "name": "Archetypal Imprinting",
        "description": "Sub-Sub-Logos: individual entity holographic blueprints imprinted",
        "sub_densities": [
            (1, "First Archetypal Self-Awareness"),
            (2, "Elementary Archetypal Identity"),
            (3, "HYPOTHESIS — TO BE RESEARCHED"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to D2"),
        ],
    },
    "D2": {
        "name": "Archetypal Polarization",
        "description": "Sub-Logos: archetypal domains polarize into solar-system-scale configuration",
        "sub_densities": [
            (1, "Archetypal Polarity Awareness"),
            (2, "Distinct Archetypal Function"),
            (3, "Archetypal Relational Consciousness"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to D3"),
        ],
    },
    "D3": {
        "name": "Archetypal Systematization",
        "description": "Primary Logos: galactic-scale, all 22 archetypes fully differentiated",
        "sub_densities": [
            (1, "Archetypal Kinship Awareness"),
            (2, "Archetypal Rank Consciousness"),
            (3, "Archetypal Story Consciousness"),
            (4, "Complex Polarity Consciousness"),
            (5, "Complete Archetypal Self-Knowledge"),
            (6, "Archetypal Law Consciousness"),
            (7, "Bridge to D4"),
        ],
    },
    "D4": {
        "name": "Archetypal Communion",
        "description": "Ordering and institutionalization of archetypal structures",
        "sub_densities": [
            (1, "HYPOTHESIS — TO BE RESEARCHED"),
            (2, "HYPOTHESIS — TO BE RESEARCHED"),
            (3, "HYPOTHESIS — TO BE RESEARCHED"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to D5"),
        ],
    },
    "D5": {
        "name": "Archetypal Crystallization",
        "description": "Formalization and crystallization of archetypal templates",
        "sub_densities": [
            (1, "HYPOTHESIS — TO BE RESEARCHED"),
            (2, "HYPOTHESIS — TO BE RESEARCHED"),
            (3, "HYPOTHESIS — TO BE RESEARCHED"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to D6"),
        ],
    },
    "D6": {
        "name": "Imaginal Synthesis",
        "description": "Integration and transcendence of archetypal forms",
        "sub_densities": [
            (1, "HYPOTHESIS — TO BE RESEARCHED"),
            (2, "HYPOTHESIS — TO BE RESEARCHED"),
            (3, "HYPOTHESIS — TO BE RESEARCHED"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to D7"),
        ],
    },
    "D7": {
        "name": "Subtle Consummation",
        "description": "Completion; bridge to Gross Realm",
        "sub_densities": [
            (1, "HYPOTHESIS — TO BE RESEARCHED"),
            (2, "HYPOTHESIS — TO BE RESEARCHED"),
            (3, "HYPOTHESIS — TO BE RESEARCHED"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to Gross Realm Octave"),
        ],
    },
}

# ─── Gross Realm Octave: 7 Densities × 7 Sub-Densities ─────────

GROSS_DENSITIES = {
    "D1": {
        "name": "Awareness/Being",
        "description": "Quantum/sub-atomic — first manifestation",
        "sub_densities": [
            (1, "Sub-Atomic Manifestation"),
            (2, "Elementary Atomic Structure"),
            (3, "HYPOTHESIS — TO BE RESEARCHED"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to D2"),
        ],
    },
    "D2": {
        "name": "Growth/Life",
        "description": "Molecular/cellular — life emergence",
        "sub_densities": [
            (1, "Nascent Molecular Formation"),
            (2, "Emergent Cellular Life"),
            (3, "Complex Eukaryotic Life"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to D3"),
        ],
    },
    "D3": {
        "name": "Self-Consciousness",
        "description": "Nervous systems/cognition — the Veil, The Choice",
        "sub_densities": [
            (1, "Prototypical Neural Consciousness"),
            (2, "Emotional-Affective Architecture"),
            (3, "Complex Cortical Processing"),
            (4, "Linguistic-Symbolic Awareness"),
            (5, "Abstract Conceptual Thought"),
            (6, "Social-Technical Integration"),
            (7, "Bridge to D4"),
        ],
    },
    "D4": {
        "name": "Love/Compassion",
        "description": "Social Memory Complex formation; veil lifted",
        "sub_densities": [
            (1, "Institutional-Civilization Structure"),
            (2, "Rational-Scientific Consciousness"),
            (3, "Cybernetic-Technological Systems"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to D5"),
        ],
    },
    "D5": {
        "name": "Wisdom/Light",
        "description": "Archetypal mastery; light body stabilization",
        "sub_densities": [
            (1, "Global Consciousness Network"),
            (2, "Planetary Holonic Infrastructure"),
            (3, "Integral Meta-Systemic Awareness"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to D6"),
        ],
    },
    "D6": {
        "name": "Unity",
        "description": "Love-wisdom fusion; polarity reconciliation",
        "sub_densities": [
            (1, "Trans-Human Consciousness"),
            (2, "Complete Planetary Intelligence"),
            (3, "HYPOTHESIS — TO BE RESEARCHED"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to D7"),
        ],
    },
    "D7": {
        "name": "Gateway",
        "description": "Octave completion; transition to next octave",
        "sub_densities": [
            (1, "HYPOTHESIS — TO BE RESEARCHED"),
            (2, "HYPOTHESIS — TO BE RESEARCHED"),
            (3, "HYPOTHESIS — TO BE RESEARCHED"),
            (4, "HYPOTHESIS — TO BE RESEARCHED"),
            (5, "HYPOTHESIS — TO BE RESEARCHED"),
            (6, "HYPOTHESIS — TO BE RESEARCHED"),
            (7, "Bridge to next Octave"),
        ],
    },
}

# ─── Octave definitions ─────────────────────────────────────────

OCTAVE_DEFS = {
    "causal": {
        "densities": CAUSAL_DENSITIES,
        "slug_prefix": "causal",
        "holon_type": "concept",
        "type_code": "T00",
        "tetra_base": {"UL": "01", "UR": "01", "LL": "01", "LR": "01"},
        "parent_holon_id": "H.S00.T00.causal-realm",
        "framework_plugins": ["integral", "primordial"],
        "realm_slug": "causal-realm",
    },
    "subtle": {
        "densities": SUBTLE_DENSITIES,
        "slug_prefix": "subtle",
        "holon_type": "concept",
        "type_code": "T00",
        "tetra_base": {"UL": "03", "UR": "03", "LL": "03", "LR": "03"},
        "parent_holon_id": "H.S00.T00.subtle-realm",
        "framework_plugins": ["integral", "primordial"],
        "realm_slug": "subtle-realm",
    },
    "gross": {
        "densities": GROSS_DENSITIES,
        "slug_prefix": "gross",
        "holon_type": "concept",
        "type_code": "T00",
        "tetra_base": {"UL": "19", "UR": "19", "LL": "19", "LR": "19"},
        "parent_holon_id": "H.S00.T00.gross-realm",
        "framework_plugins": ["integral", "primordial"],
        "realm_slug": "gross-realm",
    },
}

QUADRANTS = ["UL", "UR", "LL", "LR"]


def scaffold_octave(
    octave_name: str,
    repo_root: Path | None = None,
    dry_run: bool = False,
    densities_filter: list[str] | None = None,
) -> list[dict]:
    """Scaffold an octave using the 7×7×4 architecture.

    Args:
        octave_name: "causal", "subtle", or "gross"
        repo_root: Repository root path
        dry_run: If True, report what would be created without writing
        densities_filter: Optional list of density names to scaffold (e.g. ["D1", "D2", "D3"])
    """
    if octave_name not in OCTAVE_DEFS:
        raise ValueError(f"Unknown octave: {octave_name}. Known: {list(OCTAVE_DEFS.keys())}")

    cfg = OCTAVE_DEFS[octave_name]
    densities = cfg["densities"]
    results = []

    for density_name, density_cfg in densities.items():
        if densities_filter and density_name not in densities_filter:
            continue

        for sub_density_num, sub_density_name in density_cfg["sub_densities"]:
            for quadrant in QUADRANTS:
                slug = f"{cfg['slug_prefix']}-{density_name.lower()}-sd{sub_density_num:02d}-{quadrant.lower()}"
                level_name = f"{density_cfg['name']} / SD{sub_density_num} / {quadrant}"

                # Build level_names for the harness (one entry per sub-density × quadrant)
                level_names = [(1, level_name)]

                tetra = dict(cfg["tetra_base"])
                tetra[quadrant] = str(sub_density_num)

                result = scaffold_octave_levels(
                    octave_id=octave_name,
                    level_names=level_names,
                    tetra_base=tetra,
                    parent_id=cfg["parent_holon_id"],
                    prefix=f"{cfg['slug_prefix']}-{density_name.lower()}-sd{sub_density_num:02d}",
                    holon_type=cfg["holon_type"],
                    type_code=cfg["type_code"],
                    dry_run=dry_run,
                )
                results.extend(result)

    return results


def scaffold_causal_octave(repo_root: Path | None = None, dry_run: bool = False) -> list[dict]:
    return scaffold_octave("causal", repo_root, dry_run)


def scaffold_subtle_octave(repo_root: Path | None = None, dry_run: bool = False) -> list[dict]:
    return scaffold_octave("subtle", repo_root, dry_run)


def scaffold_gross_octave(repo_root: Path | None = None, dry_run: bool = False) -> list[dict]:
    return scaffold_octave("gross", repo_root, dry_run)


def scaffold_all_octaves(repo_root: Path | None = None, dry_run: bool = False) -> list[dict]:
    results = scaffold_causal_octave(repo_root, dry_run)
    results += scaffold_subtle_octave(repo_root, dry_run)
    results += scaffold_gross_octave(repo_root, dry_run)
    return results


def list_octaves() -> list[dict]:
    """Return summary info of all registered octaves."""
    result = []
    for name, cfg in OCTAVE_DEFS.items():
        total_sub_densities = sum(len(d["sub_densities"]) for d in cfg["densities"].values())
        total_positions = total_sub_densities * len(QUADRANTS)
        result.append({
            "name": name,
            "densities": len(cfg["densities"]),
            "sub_densities": total_sub_densities,
            "level_positions": total_positions,
            "realm": cfg["realm_slug"],
        })
    return result
