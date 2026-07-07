"""Vault initialization: scaffold a clean ontological holarchy from scratch.

Usage: HOLOS_VAULT=vault ./holos vault init

Creates the full primordial chain:
  Causal Realm (root, tetra -01) → Logos (tetra 00) → Subtle Realm (tetra 03)
  → Dimensional Emergence (tetra 06) → Primary Logos (tetra 09) → Sub-Logos (tetra 12)
  → Sub-Sub-Logos (tetra 15) → Universe (tetra 19)

NOW uses harness.scaffold_at() with OntologicalPosition.derive_full_meta()
so EVERY holon gets position-derived full content — NOT bare stubs.
"""

from pathlib import Path
from typing import Optional

from .ontology import OntologicalPosition
from .harness import scaffold_at
from .paths import vault_dir
from .octave_scaffold import OCTAVE_DEFS, scaffold_octave


# ─── Primordial Chain Definition ────────────────────────────────
# Each entry maps to an OntologicalPosition for content derivation.
PRIMORDIAL_CHAIN = [
    {
        "slug": "causal-realm",
        "name": "Causal Realm",
        "tetra": {"UL": "-01", "UR": "-01", "LL": "-01", "LR": "-01"},
        "parent_id": None,
        "aliases": ["Causal", "Formless Realm", "Pure Consciousness"],
    },
    {
        "slug": "logos",
        "name": "Logos",
        "tetra": {"UL": "00", "UR": "00", "LL": "00", "LR": "00"},
        "parent_id": "H.S00.T00.causal-realm",
        "aliases": ["The Logos", "Second Distortion", "Love"],
    },
    {
        "slug": "subtle-realm",
        "name": "Subtle Realm",
        "tetra": {"UL": "03", "UR": "03", "LL": "03", "LR": "03"},
        "parent_id": "H.S00.T00.logos",
        "aliases": ["Archetypal Realm", "Mundus Imaginalis", "Yetzirah"],
    },
    {
        "slug": "dimensional-emergence",
        "name": "Dimensional Emergence",
        "tetra": {"UL": "06", "UR": "06", "LL": "06", "LR": "06"},
        "parent_id": "H.S00.T00.subtle-realm",
        "aliases": ["Space-Time Spectrum Emergence"],
    },
    {
        "slug": "primary-logos",
        "name": "Primary Logos",
        "tetra": {"UL": "09", "UR": "09", "LL": "09", "LR": "09"},
        "parent_id": "H.S00.T00.dimensional-emergence",
        "aliases": ["Galactic Logos"],
    },
    {
        "slug": "sub-logos",
        "name": "Sub-Logos",
        "tetra": {"UL": "12", "UR": "12", "LL": "12", "LR": "12"},
        "parent_id": "H.S00.T00.primary-logos",
        "aliases": ["Solar Logos"],
    },
    {
        "slug": "sub-sub-logos",
        "name": "Sub-Sub-Logos",
        "tetra": {"UL": "15", "UR": "15", "LL": "15", "LR": "15"},
        "parent_id": "H.S00.T00.sub-logos",
        "aliases": ["Individual Logos"],
    },
    {
        "slug": "universe",
        "name": "Universe",
        "tetra": {"UL": "19", "UR": "19", "LL": "19", "LR": "19"},
        "parent_id": "H.S00.T00.sub-sub-logos",
        "aliases": [],
    },
]


def init_vault(vault_path: Optional[Path] = None, dry_run: bool = False) -> dict:
    """Initialize a clean vault with the full primordial chain.

    Each holon gets position-derived full content via derive_full_meta().
    """
    vd = vault_path or vault_dir()

    results: dict = {"primordial": [], "causal_octave": [], "subtle_octave": [], "gross_octave": []}

    for entry in PRIMORDIAL_CHAIN:
        slug = entry["slug"]
        tc = entry["tetra"]

        # Build OntologicalPosition (non-level point positions)
        pos = OntologicalPosition(tetra_coordinates=tc)

        extra = {}
        if entry.get("aliases"):
            extra["aliases"] = entry["aliases"]

        holon_type = "concept"
        type_code = "T00"
        if slug == "universe":
            holon_type = "civilization"
            type_code = "T20"

        try:
            result = scaffold_at(
                pos, entry["name"], slug,
                vault_path=vd,
                holon_type=holon_type,
                type_code=type_code,
                parent_id=entry["parent_id"],
                extra_meta=extra,
                dry_run=dry_run,
            )
            results["primordial"].append(result)
        except Exception as e:
            results["primordial"].append({
                "slug": slug, "name": entry["name"], "status": "error", "error": str(e)
            })

    return results


def init_full_vault(vault_path: Optional[Path] = None, dry_run: bool = False) -> dict:
    """Initialize vault with primordial chain + ALL octave sub-levels.

    Scaffolds: 8 primordial holons + 7×7×4 Causal + Subtle + Gross octaves.
    """
    results = init_vault(vault_path, dry_run)

    # Causal octave: 7 densities × 7 sub-densities × 4 quadrants
    results["causal_octave"] = scaffold_octave("causal", dry_run=dry_run)

    # Subtle octave: 7 densities × 7 sub-densities × 4 quadrants
    results["subtle_octave"] = scaffold_octave("subtle", dry_run=dry_run)

    # Gross octave: 7 densities × 7 sub-densities × 4 quadrants
    results["gross_octave"] = scaffold_octave("gross", dry_run=dry_run)

    return results