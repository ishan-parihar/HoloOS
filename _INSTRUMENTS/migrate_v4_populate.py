#!/usr/bin/env python3
"""Migration script: populate v4.0+ fields (quantum_isomorphism, goldilocks_zone)
for all existing holons in _UNIVERSE/.

Usage: python3 migrate_v4_populate.py [--dry-run]
"""

import sys
import os
import re
from pathlib import Path
from datetime import datetime, timezone

# Add project root to path
REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "_INSTRUMENTS"))

import yaml


# ─── QIM mapping functions (mirrors scaffold.py) ────────────────
def _scale_to_boundary_depth(scale_code: str) -> int:
    """Map holon scale code (S00-S80) to QIM boundary depth n (1-19)."""
    m = re.search(r'\d+', str(scale_code))
    if m:
        n = int(m.group())
        if n == 0:
            return 1
        return min(n, 19)
    return 1


def _boundary_depth_to_subshell(n: int) -> str:
    """Map boundary depth n to subshell geometry l."""
    if 1 <= n <= 3:
        return "s"
    elif 4 <= n <= 6:
        return "p"
    elif 7 <= n <= 11:
        return "d"
    elif 12 <= n <= 19:
        return "f"
    return "s"


def _extract_scale_code(holon_id: str) -> str:
    """Extract S-code from holon ID like H.S11.T01.india → S11."""
    m = re.search(r'(S\d+[a-z]*)', holon_id)
    return m.group(1) if m else "S01"


def _make_qim_block(scale_code: str) -> dict:
    """Create quantum_isomorphism block with defaults derived from scale."""
    n = _scale_to_boundary_depth(scale_code)
    l = _boundary_depth_to_subshell(n)
    return {
        "boundary_depth_n": n,
        "symmetry_geometry_l": l,
        "relational_alignment_ml": 0,
        "polarity_ms": "undetermined",
    }


def _make_goldilocks_block() -> dict:
    """Create goldilocks_zone block with system defaults."""
    return {
        "contact_boundary_coupling_cc": 0.5,
        "environmental_catalyst_delta_phi": 0.5,
        "resonance_intensity_i_res": 0.5,
        "gamma_scaling_constant": 1.0,
        "coupling_threshold_min": 0.2,
        "coupling_threshold_max": 0.8,
        "pathology_state": "undetermined",
        "scale_transition_status": "stable",
    }


def discover_holons(universe_dir: Path) -> list:
    """Find all holon directories containing _meta.yaml."""
    holons = []
    for meta in sorted(universe_dir.rglob("_meta.yaml")):
        holons.append(meta.parent)
    return holons


def migrate_holon(holon_path: Path, dry_run: bool = False) -> dict:
    """Migrate a single holon's _meta.yaml with v4.0+ fields.
    
    Returns: {"path": ..., "action": "updated"|"skipped"|"error", "details": ...}
    """
    meta_file = holon_path / "_meta.yaml"
    if not meta_file.exists():
        return {"path": str(holon_path), "action": "error", "details": "_meta.yaml not found"}

    try:
        with open(meta_file, "r") as f:
            meta = yaml.safe_load(f)
    except Exception as e:
        return {"path": str(holon_path), "action": "error", "details": f"YAML parse error: {e}"}

    if not isinstance(meta, dict):
        return {"path": str(holon_path), "action": "error", "details": "Meta is not a dict"}

    holon_id = meta.get("holon_id", holon_path.name)
    scale_code = _extract_scale_code(holon_id)

    changes = []

    # Add quantum_isomorphism if missing
    if "quantum_isomorphism" not in meta:
        meta["quantum_isomorphism"] = _make_qim_block(scale_code)
        changes.append("quantum_isomorphism")

    # Add goldilocks_zone if missing
    if "goldilocks_zone" not in meta:
        meta["goldilocks_zone"] = _make_goldilocks_block()
        changes.append("goldilocks_zone")

    # Update kb schema_version to 4.0
    kb = meta.get("kb", {})
    if isinstance(kb, dict) and kb.get("schema_version", "3.1") != "4.0":
        kb["schema_version"] = "4.0"
        meta["kb"] = kb
        changes.append("kb.schema_version→4.0")

    if not changes:
        return {"path": str(holon_path), "action": "skipped", "details": "Already has v4.0+ fields"}

    if dry_run:
        return {"path": str(holon_path), "action": "would_update", "details": f"Add: {', '.join(changes)}", "holon_id": holon_id}

    # Write back
    try:
        with open(meta_file, "w") as f:
            yaml.dump(meta, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
        return {"path": str(holon_path), "action": "updated", "details": f"Added: {', '.join(changes)}", "holon_id": holon_id}
    except Exception as e:
        return {"path": str(holon_path), "action": "error", "details": f"Write error: {e}"}


def main():
    dry_run = "--dry-run" in sys.argv
    universe_dir = REPO / "_UNIVERSE"

    if not universe_dir.exists():
        print(f"ERROR: {universe_dir} not found")
        sys.exit(1)

    holons = discover_holons(universe_dir)
    print(f"Found {len(holons)} holons with _meta.yaml files")

    if dry_run:
        print("DRY RUN — no files will be modified\n")

    results = {"updated": 0, "skipped": 0, "would_update": 0, "error": 0}

    for holon_path in holons:
        result = migrate_holon(holon_path, dry_run=dry_run)
        status = result["action"]
        results[status] = results.get(status, 0) + 1
        holon_id = result.get("holon_id", holon_path.name)
        marker = "✓" if status in ("updated", "would_update") else "○" if status == "skipped" else "✗"
        print(f"  {marker} [{status:15s}] {holon_id:50s} — {result['details']}")

    print(f"\n{'DRY RUN ' if dry_run else ''}Results:")
    print(f"  Updated:      {results.get('updated', 0) + results.get('would_update', 0)}")
    print(f"  Skipped:      {results.get('skipped', 0)}")
    print(f"  Errors:       {results.get('error', 0)}")

    if not dry_run and results.get("error", 0) == 0:
        print("\nMigration complete. Run `./holos check` to validate.")


if __name__ == "__main__":
    main()
