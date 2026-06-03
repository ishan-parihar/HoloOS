#!/usr/bin/env python3
"""Migrate v4.0+ fields: compute real polarity_ms, holonic_charge_z, valence.

Computes:
  - polarity_ms (STO/STS/undetermined) from holon_type (proxy for teleological orientation)
  - holonic_charge_z (integer) = number of direct child holons (interior + exterior)
  - valence (integer) = 2*boundary_depth_n² - filled_slots (preserve existing non-zero)

Usage:
  python3 _INSTRUMENTS/migrate_v4_populate_real_values.py [--dry-run]
"""

import sys
from pathlib import Path
from datetime import datetime, timezone

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "_INSTRUMENTS"))

import yaml


# ─── Polarity mapping: holon_type → STO/STS/undetermined ─────────────
# From 10_Holonic_Typology_Derivator.md:
#   STO  = Service to Others (Agape/Communion dominant)
#   STS  = Service to Self (Agency/Eros dominant)
#   undetermined = mixed orientation or unknown

POLARITY_STO = {
    # Natural / physical order
    "universe", "galaxy_cluster", "galaxy", "stellar_structure", "stellar_system",
    "planetary_system", "planet", "biosphere", "ecosystem", "population",
    "multicellular_organism", "eukaryotic_cell", "prokaryotic_cell",
    "molecule", "atom", "sub_atomic_particle", "organic_chemistry",
    # Collective meaning-making
    "religion", "ideology", "cross_domain_pattern", "concept",
    # Tools serving users
    "technology", "legal_document",
}

POLARITY_UNDETERMINED = {
    # Mixed-orientation social structures
    "civilization_bloc", "civilization", "state", "city",
    "inter_govt_org", "trans_national", "organization",
    "person", "theater", "network", "village",
    # Newly created types (all undetermined)
    "foraging_bands", "tribes", "chiefdoms", "city_states",
    "empires", "nation_states",
    "artificial_intelligence", "cyborg_systems",
    "digital_collectives", "post_human", "violet_ray_sages",
}


def compute_polarity(holon_type: str) -> str:
    """Map holon_type to polarity_ms value."""
    if holon_type in POLARITY_STO:
        return "STO"
    elif holon_type in POLARITY_UNDETERMINED:
        return "undetermined"
    else:
        return "undetermined"


def count_children(meta: dict) -> int:
    """Count direct child holons.

    Prefers edges.children (v3.1+ canonical), falls back to
    relations.vertical.substrates (legacy).
    """
    total = 0

    # Try edges.children first
    edges = meta.get("edges", {})
    children = edges.get("children", {})
    if children:
        for key in ("interior", "exterior", "collective"):
            items = children.get(key, [])
            if isinstance(items, list):
                total += len(items)

    if total > 0:
        return total

    # Fallback: relations.vertical.substrates
    relations = meta.get("relations", {})
    vertical = relations.get("vertical", {})
    substrates = vertical.get("substrates", {})
    if substrates:
        for key in ("interior", "exterior"):
            items = substrates.get(key, [])
            if isinstance(items, list):
                total += len(items)

    return total


def compute_valence(boundary_depth_n: int, filled_slots: int = 0) -> int:
    """Compute valence = 2n² - filled_slots.

    From 10_Holonic_Typology_Derivator.md:
      Valence = 2n² - Filled Relational Slots
    where filled_slots is the count of existing active_bonds.
    """
    return 2 * boundary_depth_n * boundary_depth_n - filled_slots


def process_holon(meta_path: Path, dry_run: bool = False) -> dict:
    """Process a single _meta.yaml file. Returns summary dict."""
    with open(meta_path) as f:
        meta = yaml.safe_load(f)

    if not isinstance(meta, dict):
        return {"path": str(meta_path), "status": "error", "reason": "not a dict"}

    qi = meta.get("quantum_isomorphism")
    if not isinstance(qi, dict):
        return {"path": str(meta_path), "status": "skipped", "reason": "no quantum_isomorphism block"}

    holon_id = meta.get("holon_id", meta_path.parent.name)
    holon_type = meta.get("holon_type")
    bdn = qi.get("boundary_depth_n", 1)
    changes = []

    # ── 1. polarity_ms ──────────────────────────────────────────
    current_pol = qi.get("polarity_ms", "undetermined")
    if holon_type and current_pol == "undetermined":
        new_pol = compute_polarity(holon_type)
        if new_pol != current_pol:
            qi["polarity_ms"] = new_pol
            changes.append(f"polarity_ms: {current_pol} → {new_pol}")

    # ── 2. holonic_charge_z ──────────────────────────────────────
    current_hcz = qi.get("holonic_charge_z", None)
    if current_hcz is None or current_hcz == 0:
        new_hcz = count_children(meta)
        if current_hcz != new_hcz:
            qi["holonic_charge_z"] = new_hcz
            changes.append(f"holonic_charge_z: {current_hcz} → {new_hcz}")

    # ── 3. valence ───────────────────────────────────────────────
    current_val = qi.get("valence", None)
    if current_val is None or current_val == 0:
        active_bonds = qi.get("active_bonds", [])
        filled_slots = len(active_bonds) if isinstance(active_bonds, list) else 0
        new_val = compute_valence(bdn if isinstance(bdn, int) else 1, filled_slots)
        qi["valence"] = new_val
        changes.append(f"valence: {current_val} → {new_val}")
    # else: preserve existing non-zero value

    if not changes:
        return {"path": str(meta_path), "status": "skipped", "reason": "no changes needed",
                "holon_id": holon_id}

    if dry_run:
        return {"path": str(meta_path), "status": "would_change", "changes": changes,
                "holon_id": holon_id}

    # Write back
    try:
        with open(meta_path, "w") as f:
            yaml.dump(meta, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
        return {"path": str(meta_path), "status": "updated", "changes": changes,
                "holon_id": holon_id}
    except Exception as e:
        return {"path": str(meta_path), "status": "error", "reason": f"write error: {e}",
                "holon_id": holon_id}


def main():
    dry_run = "--dry-run" in sys.argv
    verbose = "-v" in sys.argv or "--verbose" in sys.argv

    universe_dir = REPO / "_UNIVERSE"
    if not universe_dir.exists():
        print(f"ERROR: {universe_dir} not found")
        sys.exit(1)

    # Gather all _meta.yaml files
    all_meta = sorted(universe_dir.rglob("_meta.yaml"))
    print(f"Found {len(all_meta)} _meta.yaml files")

    if dry_run:
        print("DRY RUN — no files will be modified\n")

    # Summary counters
    counts = {"updated": 0, "would_change": 0, "skipped": 0, "error": 0}
    pol_changed = 0
    hcz_changed = 0
    val_changed = 0

    for meta_path in all_meta:
        result = process_holon(meta_path, dry_run=dry_run)
        status = result["status"]
        counts[status] = counts.get(status, 0) + 1
        hi = result.get("holon_id", meta_path.parent.name)

        if status == "error":
            print(f"  ✗ [{status:15s}] {hi:50s} — {result.get('reason', '?')}")
        elif status == "skipped":
            if verbose:
                print(f"  ○ [{status:15s}] {hi:50s} — {result.get('reason', '')}")
        else:
            changes = result.get("changes", [])
            for c in changes:
                if c.startswith("polarity_ms:"):
                    pol_changed += 1
                elif c.startswith("holonic_charge_z:"):
                    hcz_changed += 1
                elif c.startswith("valence:"):
                    val_changed += 1
            print(f"  {'●' if dry_run else '✓'} [{'would_change' if dry_run else 'updated':15s}] {hi:50s} — {'; '.join(changes)}")

    print(f"\n{'DRY RUN ' if dry_run else ''}Results:")
    print(f"  Total meta files scanned:  {len(all_meta)}")
    print(f"  Updated/would change:     {counts.get('updated', 0) + counts.get('would_change', 0)}")
    print(f"  Skipped:                  {counts.get('skipped', 0)}")
    print(f"  Errors:                   {counts.get('error', 0)}")
    print(f"  polarity_ms changed:      {pol_changed}")
    print(f"  holonic_charge_z changed: {hcz_changed}")
    print(f"  valence changed:          {val_changed}")

    if not dry_run and counts.get("error", 0) == 0:
        print("\nMigration complete. Run `./holos check` to validate.")


if __name__ == "__main__":
    main()
