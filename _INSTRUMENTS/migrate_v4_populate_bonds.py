#!/usr/bin/env python3
"""
migrate_v4_populate_bonds.py — Populate active_bonds for key holons.

Adds an `active_bonds` field to holon _meta.yaml files based on existing
`edges` relationships. Each bond captures an actualized relationship between
two holons with bond_type (ionic/covalent/coordinate/metallic) and strength.

Bond type mapping from edges:
  - edges.parent                       → metallic (structural pooling), strength=0.8
  - edges.children.interior            → metallic (structural pooling), strength=0.8
  - edges.children.exterior            → metallic (structural pooling), strength=0.8
  - edges.semantic.influences          → ionic (directed influence), strength=0.6
  - edges.semantic.influenced_by       → ionic (receiving influence), strength=0.6
  - edges.semantic.related             → covalent (mutual sharing), strength=0.5
  - edges.bridges                      → coordinate (cross-domain), strength=0.3

Usage:
  python3 _INSTRUMENTS/migrate_v4_populate_bonds.py              # execute
  python3 _INSTRUMENTS/migrate_v4_populate_bonds.py --dry-run    # preview only
  python3 _INSTRUMENTS/migrate_v4_populate_bonds.py --verbose    # detailed output
"""

import argparse
import glob
import os
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("❌ Requires PyYAML. Install: pip install pyyaml")
    sys.exit(1)


# ── Bond type mappings ──────────────────────────────────────────

# Each entry: (edges_path, bond_type, default_strength)
BOND_RULES = [
    # Parent-child: structural pooling = metallic
    ("parent", "metallic", 0.8, "structural parent bond"),
    # Children: structural pooling = metallic
    ("children.interior", "metallic", 0.8, "structural child bond (interior)"),
    ("children.exterior", "metallic", 0.8, "structural child bond (exterior)"),
    # Semantic: influence = ionic (directed electron transfer)
    ("semantic.influences", "ionic", 0.6, "directed influence"),
    ("semantic.influenced_by", "ionic", 0.6, "receiving influence"),
    # Semantic: related = covalent (mutual sharing)
    ("semantic.related", "covalent", 0.5, "peer relation"),
    # Bridges: cross-domain = coordinate
    ("bridges", "coordinate", 0.3, "cross-domain bridge"),
]


def resolve_dotted(data, dotted_path):
    """Resolve a dotted path like 'children.interior' in a dict."""
    parts = dotted_path.split(".")
    current = data
    for part in parts:
        if not isinstance(current, dict):
            return None
        current = current.get(part)
    return current


def resolve_bridges_targets(bridges_list):
    """Extract target holon IDs from bridges entries (which may be dicts)."""
    targets = []
    for entry in bridges_list if bridges_list else []:
        if isinstance(entry, str):
            targets.append(entry)
        elif isinstance(entry, dict):
            targets.append(entry.get("target") or entry.get("target_holon_id") or entry.get("id", ""))
    return [t for t in targets if t]


def generate_bonds(meta):
    """Generate active_bonds list from edges data in a holon's _meta.yaml."""
    edges = meta.get("edges")
    if not edges:
        return []

    holon_id = meta.get("holon_id", "unknown")
    bonds = []
    seen_targets = set()  # Avoid duplicate bonds to the same target

    for edge_path, bond_type, strength, label in BOND_RULES:
        if edge_path == "bridges":
            # Bridges are a list of dicts — special handling
            bridges = edges.get("bridges", [])
            targets = resolve_bridges_targets(bridges)
        else:
            value = resolve_dotted(edges, edge_path)
            if value is None:
                continue
            if isinstance(value, str):
                # Single holon_id (e.g., parent)
                targets = [value]
            elif isinstance(value, list):
                # List of holon_ids
                targets = value
            else:
                continue

        for target in targets:
            if not target or not isinstance(target, str):
                continue
            # Skip self-references
            if target == holon_id:
                continue
            bond_key = (target, bond_type)
            if bond_key not in seen_targets:
                seen_targets.add(bond_key)
                bonds.append({
                    "target_holon_id": target,
                    "bond_type": bond_type,
                    "strength": strength,
                })

    return bonds


def find_meta_files(repo_root):
    """Find all _meta.yaml files containing an edges block."""
    pattern = os.path.join(repo_root, "_UNIVERSE", "**", "_meta.yaml")
    for fpath in glob.glob(pattern, recursive=True):
        yield Path(fpath)


def main():
    parser = argparse.ArgumentParser(
        description="Populate active_bonds from edges relationships in holon _meta.yaml"
    )
    parser.add_argument("--dry-run", action="store_true",
                        help="Preview changes without writing")
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="Detailed output per holon")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent  # _INSTRUMENTS/../ = repo root
    meta_files = list(find_meta_files(repo_root))
    total_bonds_added = 0
    holons_modified = 0
    holons_skipped_no_edges = 0
    holons_skipped_already_has_bonds = 0

    for mf_path in meta_files:
        rel_path = mf_path.relative_to(repo_root)
        try:
            with open(mf_path) as f:
                meta = yaml.safe_load(f)
        except Exception as e:
            if args.verbose:
                print(f"  ⚠️  Skipping {rel_path}: {e}")
            continue

        if not meta or not isinstance(meta, dict):
            continue

        # Skip if no edges at all
        edges = meta.get("edges")
        if not edges:
            holons_skipped_no_edges += 1
            continue

        # Skip if already has active_bonds (non-empty)
        existing_bonds = meta.get("active_bonds")
        if existing_bonds:
            holons_skipped_already_has_bonds += 1
            if args.verbose:
                hid = meta.get("holon_id", "?")
                print(f"  ⏭️  {hid}: already has {len(existing_bonds)} active_bonds ({rel_path})")
            continue

        bonds = generate_bonds(meta)
        if not bonds:
            if args.verbose:
                hid = meta.get("holon_id", "?")
                print(f"  ⏭️  {hid}: no bond-generating edges ({rel_path})")
            continue

        total_bonds_added += len(bonds)
        holons_modified += 1
        hid = meta.get("holon_id", "?")

        if args.verbose or args.dry_run:
            print(f"  {'🔍' if args.dry_run else '📝'} {hid}: {len(bonds)} bonds ({rel_path})")
            for b in bonds:
                print(f"       → {b['target_holon_id']}  [{b['bond_type']}]  strength={b['strength']}")

        if not args.dry_run:
            # Add active_bonds to meta
            meta["active_bonds"] = bonds
            # Write back
            try:
                with open(mf_path, "w") as f:
                    yaml.dump(meta, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
            except Exception as e:
                print(f"  ❌ Error writing {rel_path}: {e}")

    # ── Summary ──
    print(f"\n{'='*60}")
    print(f"  Mode:              {'DRY RUN (no changes)' if args.dry_run else 'EXECUTED'}")
    print(f"  Meta files scanned: {len(meta_files)}")
    print(f"  Holons with edges:  {holons_modified + holons_skipped_no_edges + holons_skipped_already_has_bonds}")
    print(f"  Holons modified:    {holons_modified}")
    print(f"  Total bonds added:  {total_bonds_added}")
    print(f"  Skipped (no edges): {holons_skipped_no_edges}")
    print(f"  Skipped (had bonds):{holons_skipped_already_has_bonds}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
