#!/usr/bin/env python3
"""Migrate v4.0+ fields: compute real contact_boundary_coupling_cc and pathology_state.

Reads every _meta.yaml under _UNIVERSE/ that has a goldilocks_zone block,
computes contact_boundary_coupling_cc (Cc), pathology_state, and
scale_transition_status using heuristic rules from 06_Microcosmic_Metabolic_Architecture.md.

Usage:
    python3 _INSTRUMENTS/migrate_v4_populate_cc_pathology.py          # execute
    python3 _INSTRUMENTS/migrate_v4_populate_cc_pathology.py --dry-run  # preview only
"""

import sys
import math
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML is required. Run: pip install pyyaml", file=sys.stderr)
    sys.exit(1)

ROOT = Path(__file__).resolve().parent.parent  # _INSTRUMENTS/..
UNIVERSE = ROOT / "_UNIVERSE"


def deep_get(d, *keys, default=None):
    """Safely traverse nested dictionaries."""
    for key in keys:
        if not isinstance(d, dict):
            return default
        d = d.get(key, {})
    return d if d != {} else default


def _list_non_empty(lst):
    """Check if value is a non-empty list."""
    return isinstance(lst, list) and len(lst) > 0


def compute_cc(meta):
    """Compute contact_boundary_coupling_cc using heuristic rules.

    Rules (from 06_Microcosmic_Metabolic_Architecture.md):
    - Base: 0.5
    - Structural adjustments:
      - children non-empty: +0.1
      - semantic.related non-empty: +0.05
      - bridges non-empty: +0.05
      - active_bonds non-empty: +0.1
    - Type overrides:
      - universe:  0.95
      - theater:  0.3
      - cross_domain_pattern:  0.7
    - Cap at 0.9 (unless type override says otherwise), floor at 0.1
    """
    holon_type = meta.get("holon_type", "")

    # Type-based overrides take precedence
    if holon_type == "universe":
        return 0.95
    if holon_type == "theater":
        return 0.3
    if holon_type == "cross_domain_pattern":
        return 0.7

    # Start with healthy middle
    cc = 0.5

    # --- Structural adjustments ---
    # Check edges.children (dict with interior/exterior/collective lists)
    children = deep_get(meta, "edges", "children")
    if isinstance(children, dict):
        if any(_list_non_empty(v) for v in children.values()):
            cc += 0.1
    elif _list_non_empty(children):
        cc += 0.1

    # Check edges.semantic.related
    semantic = deep_get(meta, "edges", "semantic")
    if isinstance(semantic, dict):
        related = semantic.get("related", [])
        if _list_non_empty(related):
            cc += 0.05
    elif _list_non_empty(semantic):
        cc += 0.05

    # Check edges.bridges
    bridges = deep_get(meta, "edges", "bridges")
    if _list_non_empty(bridges):
        cc += 0.05

    # Check quantum_isomorphism.active_bonds
    active_bonds = deep_get(meta, "quantum_isomorphism", "active_bonds")
    if _list_non_empty(active_bonds):
        cc += 0.1

    # Clamp: floor 0.1, cap at 0.9 (never fully confluent)
    cc = max(0.1, min(0.9, cc))

    return round(cc, 4)


def compute_pathology(cc, holon_type=None):
    """Compute pathology_state from Cc threshold rules.

    - Cc < 0.2 → "isolation"
    - Cc > 0.8 → "confluence"
    - Cc ∈ [0.2, 0.8] → "undetermined" (healthy range)

    Also handles special type-based pathology mappings from the extension
    rules: retroflection and projection are not applicable here since
    drives are all undetermined.
    """
    if cc < 0.2:
        return "isolation"
    if cc > 0.8:
        return "confluence"
    return "undetermined"


def compute_scale_transition_status(cc):
    """Compute scale_transition_status from Cc.

    - Cc < 0.2 → "contracting"
    - Cc > 0.8 → "expanding"
    - Cc ∈ [0.2, 0.8] → "stable"
    """
    if cc < 0.2:
        return "contracting"
    if cc > 0.8:
        return "expanding"
    return "stable"


def process_holon(meta_path, dry_run=False, stats=None):
    """Read a _meta.yaml, compute goldilocks_zone fields, write back if changed.

    Returns True if the file was (or would be) modified.
    """
    with open(meta_path, "r", encoding="utf-8") as f:
        meta = yaml.safe_load(f)

    if meta is None:
        return False

    # Only process files with a goldilocks_zone block
    goldilocks = meta.get("goldilocks_zone")
    if goldilocks is None:
        return False

    holon_type = meta.get("holon_type", "unknown")
    slug = meta.get("slug", meta_path.stem)

    # Compute new values
    cc = compute_cc(meta)
    pathology = compute_pathology(cc, holon_type)
    scale_status = compute_scale_transition_status(cc)

    # Read current values
    old_cc = goldilocks.get("contact_boundary_coupling_cc", 0.5)
    old_pathology = goldilocks.get("pathology_state", "undetermined")
    old_scale_status = goldilocks.get("scale_transition_status", "stable")

    # Only update if changes are meaningful:
    # - Always update if type override applies (universe, theater, cross_domain_pattern)
    # - For others: only update if current value is the default (0.5, undetermined, stable)
    holon_type = meta.get("holon_type", "")
    is_type_override = holon_type in ("universe", "theater", "cross_domain_pattern")
    is_default_cc = (old_cc == 0.5)
    is_default_pathology = (old_pathology == "undetermined")
    is_default_scale = (old_scale_status == "stable")

    # Determine if we should modify each field
    modify_cc = is_type_override or is_default_cc
    modify_pathology = is_type_override or is_default_pathology
    modify_scale = is_type_override or is_default_scale

    changed = False
    if modify_cc and old_cc != cc:
        goldilocks["contact_boundary_coupling_cc"] = cc
        changed = True
    if modify_pathology and old_pathology != pathology:
        goldilocks["pathology_state"] = pathology
        changed = True
    if modify_scale and old_scale_status != scale_status:
        goldilocks["scale_transition_status"] = scale_status
        changed = True

    if not changed:
        return False

    # Track stats
    if stats is not None:
        stats["total"] += 1
        if cc < 0.2:
            stats["isolation"] += 1
        elif cc > 0.8:
            stats["confluence"] += 1
        else:
            stats["healthy"] += 1
        stats["by_type"][holon_type] = stats["by_type"].get(holon_type, 0) + 1
        stats["changes"].append((slug, holon_type, old_cc, cc, old_pathology, pathology))

    if dry_run:
        print(f"[DRY-RUN] {slug:40s} ({holon_type:22s}) Cc: {old_cc} → {cc}  pathology: {old_pathology} → {pathology}  scale: {old_scale_status} → {scale_status}")
    else:
        with open(meta_path, "w", encoding="utf-8") as f:
            yaml.dump(meta, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
        print(f"[UPDATED] {slug:40s} ({holon_type:22s}) Cc: {old_cc} → {cc}  pathology: {old_pathology} → {pathology}  scale: {old_scale_status} → {scale_status}")

    return True


def main():
    dry_run = "--dry-run" in sys.argv

    stats = {
        "total": 0,
        "isolation": 0,
        "healthy": 0,
        "confluence": 0,
        "by_type": {},
        "changes": [],
    }

    meta_paths = sorted(UNIVERSE.rglob("_meta.yaml"))
    processed = 0
    skipped_no_block = 0
    skipped_no_change = 0

    print(f"Scanning {len(meta_paths)} _meta.yaml files under {UNIVERSE}...")
    if dry_run:
        print("=" * 80)
        print("DRY RUN — no files will be modified")
        print("=" * 80)

    for meta_path in meta_paths:
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = yaml.safe_load(f)

        if meta is None or meta.get("goldilocks_zone") is None:
            skipped_no_block += 1
            continue

        changed = process_holon(meta_path, dry_run=dry_run, stats=stats)
        if changed:
            processed += 1
        else:
            skipped_no_change += 1

    # Print summary
    print()
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total _meta.yaml files:       {len(meta_paths)}")
    print(f"  With goldilocks_zone block: {processed + skipped_no_change}")
    print(f"    - Updated:                {processed}")
    print(f"    - No change needed:       {skipped_no_change}")
    print(f"  Without goldilocks_zone:    {skipped_no_block}")
    print()

    if stats["total"] > 0:
        print("Cc Distribution:")
        print(f"  Isolation (Cc < 0.2):         {stats['isolation']}")
        print(f"  Healthy   (Cc ∈ [0.2, 0.8]):  {stats['healthy']}")
        print(f"  Confluence (Cc > 0.8):        {stats['confluence']}")
        print()
        print("By holon_type:")
        for ht, count in sorted(stats["by_type"].items(), key=lambda x: -x[1]):
            print(f"  {ht:30s}: {count}")

    if dry_run:
        print()
        print("=" * 80)
        print(f"DRY RUN COMPLETE — {processed} holons would be updated")
        print("Run without --dry-run to apply changes")
    else:
        print()
        print("=" * 80)
        print("MIGRATION COMPLETE")

    return 0 if processed > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
