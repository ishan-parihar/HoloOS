#!/usr/bin/env python3
"""
Fix boundary_depth_n values in all _meta.yaml files under _UNIVERSE/.

Uses the canonical _scale_to_boundary_depth mapping from scaffold.py:
  - S00 → n=1, S01 → n=1, S02 → n=2, S03 → n=3, S04 → n=4,
    S10 → n=10, S11 → n=11, S12 → n=12, S13 → n=13,
    S20..S80 → n=19 (capped)

Also updates symmetry_geometry_l based on n:
  - n=1-3 → "s", n=4-6 → "p", n=7-11 → "d", n=12-19 → "f"

Usage:
  python3 _INSTRUMENTS/fix_boundary_depth_n.py [--dry-run]
"""

import re
import sys
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
UNIVERSE_DIR = REPO_ROOT / "_UNIVERSE"


def scale_to_boundary_depth(scale_code: str) -> int:
    """Map holon scale code (S00-S80) to QIM boundary depth n (1-19)."""
    m = re.search(r'\d+', str(scale_code))
    if m:
        n = int(m.group())
        if n == 0:
            return 1
        return min(n, 19)
    return 1


def boundary_depth_to_subshell(n: int) -> str:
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


def extract_scale_from_holon_id(holon_id: str) -> str | None:
    """Extract scale code (e.g., S11) from holon_id (e.g., H.S11.T01.india)."""
    m = re.match(r'H\.(S\d+)\.', holon_id)
    if m:
        return m.group(1)
    return None


def process_file(path: Path, dry_run: bool) -> dict:
    """Process a single _meta.yaml file. Returns change info dict."""
    import yaml

    with open(path, 'r') as f:
        content = f.read()

    data = yaml.safe_load(content)
    if not data or not isinstance(data, dict):
        return {"path": str(path), "status": "skipped", "reason": "not a valid YAML dict"}

    holon_id = data.get("holon_id")
    if not holon_id:
        return {"path": str(path), "status": "skipped", "reason": "no holon_id"}

    scale_code = extract_scale_from_holon_id(str(holon_id))
    if not scale_code:
        return {"path": str(path), "status": "skipped", "reason": f"cannot parse scale from {holon_id}"}

    expected_n = scale_to_boundary_depth(scale_code)
    expected_l = boundary_depth_to_subshell(expected_n)

    qi = data.get("quantum_isomorphism", {})
    if not isinstance(qi, dict):
        return {"path": str(path), "status": "skipped", "reason": "quantum_isomorphism not a dict"}

    current_n = qi.get("boundary_depth_n")
    current_l = qi.get("symmetry_geometry_l")

    changes = {}
    if current_n != expected_n:
        changes["boundary_depth_n"] = (current_n, expected_n)
    if current_l != expected_l:
        changes["symmetry_geometry_l"] = (current_l, expected_l)

    if not changes:
        return {
            "path": str(path),
            "status": "ok",
            "holon_id": holon_id,
            "scale": scale_code,
            "current_n": current_n,
            "expected_n": expected_n,
        }

    if not dry_run:
        new_content = content
        for key, (old_val, new_val) in changes.items():
            pattern = rf'(\s+{key}:)\s*{re.escape(str(old_val))}\b'
            replacement = rf'\1 {new_val}'
            new_content = re.sub(pattern, replacement, new_content)

        with open(path, 'w') as f:
            f.write(new_content)

    return {
        "path": str(path),
        "status": "changed",
        "holon_id": holon_id,
        "scale": scale_code,
        "changes": changes,
    }


def main():
    dry_run = "--dry-run" in sys.argv

    meta_files = sorted(UNIVERSE_DIR.rglob("_meta.yaml"))

    results = {"changed": [], "ok": [], "skipped": [], "errors": []}

    for path in meta_files:
        try:
            result = process_file(path, dry_run)
            status = result.get("status", "error")
            if status == "changed":
                results["changed"].append(result)
            elif status == "ok":
                results["ok"].append(result)
            elif status == "skipped":
                results["skipped"].append(result)
            else:
                results["errors"].append(result)
        except Exception as e:
            results["errors"].append({"path": str(path), "error": str(e)})

    # Print summary
    print(f"=== boundary_depth_n Fix Report ===")
    print(f"Total _meta.yaml files scanned: {len(meta_files)}")
    print(f"Already correct: {len(results['ok'])}")
    print(f"Changed: {len(results['changed'])}")
    print(f"Skipped (no holon_id/scale): {len(results['skipped'])}")
    print(f"Errors: {len(results['errors'])}")
    print()

    if results["changed"]:
        print("--- Changes Made ---")
        for r in results["changed"]:
            print(f"  {r['holon_id']} ({r['scale']}):")
            for key, (old_v, new_v) in r["changes"].items():
                print(f"    {key}: {old_v} → {new_v}")
        print()

    if results["errors"]:
        print("--- Errors ---")
        for r in results["errors"]:
            print(f"  {r['path']}: {r.get('error', r.get('reason', 'unknown'))}")
        print()

    if dry_run and results["changed"]:
        print(f"[DRY RUN] {len(results['changed'])} file(s) would be updated.")
        print("Run without --dry-run to apply changes.")
    elif not dry_run:
        print(f"Applied changes to {len(results['changed'])} file(s).")

    return len(results["changed"])


if __name__ == "__main__":
    sys.exit(main())
