"""Migration v3.1: Populate edges.parent from directory hierarchy."""

from pathlib import Path
from typing import Optional

from .edges import EdgeBlock, read_edges, write_edges
from .holon import discover_holons, Holon
from .paths import SKIP_DIRS


def _find_parent_id(holon_path: Path, dir_to_id: dict[Path, str]) -> Optional[str]:
    current = holon_path.parent
    while current != current.parent:
        if current.name in SKIP_DIRS:
            current = current.parent
            continue
        if current in dir_to_id:
            return dir_to_id[current]
        current = current.parent
    return None


def _build_dir_index() -> dict[Path, str]:
    idx: dict[Path, str] = {}
    for h in discover_holons():
        hid = h.holon_id
        if not hid:
            continue
        hc = h.meta.get("holon_class", "")
        if hc in ("general", "module", "stage"):
            continue
        idx[h.path] = hid
    return idx


def run_migration_v3_1(
    universe_root: Optional[Path] = None,
    dry_run: bool = False,
    skip_existing: bool = True,
) -> dict[str, list[str]]:
    dir_to_id = _build_dir_index()
    holons = sorted(discover_holons(), key=lambda h: len(str(h.path)), reverse=True)
    results: dict[str, list[str]] = {}

    for h in holons:
        hid = h.holon_id
        if not hid:
            continue
        hc = h.meta.get("holon_class", "")
        if hc in ("general", "module", "stage"):
            continue

        path = h.path
        edges = read_edges(h)
        if skip_existing and edges.parent:
            continue

        parent_id = _find_parent_id(path, dir_to_id)
        if parent_id == edges.parent:
            continue

        prefix = "DRY: would update" if dry_run else "updating"
        logs = [f"  {prefix} {hid}: edges.parent: {edges.parent!r} -> {parent_id!r}"]
        edges.parent = parent_id
        edges.subjects = sorted(edges.all_referenced_ids())

        if not dry_run:
            write_edges(path, edges)
            logs.append(f"    OK {hid}")
        results[hid] = logs

    total = len(results)
    changed = sum(1 for logs in results.values() if len(logs) > 1 or "DRY" in logs[0])
    print(f"Scanned {total} holons, {changed} {'would change' if dry_run else 'changed'}.")
    return results
