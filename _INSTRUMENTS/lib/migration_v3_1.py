"""Migration v3.1: Populate edges block from legacy relations.

Non-full mode (default): Populate edges.parent from directory hierarchy.
Full mode (full=True): Populate ALL edges fields (children, semantic, subjects)
  from the legacy ``relations`` block, protecting existing data from overwrite.
"""

from pathlib import Path
from typing import Optional

from .edges import EdgeBlock, read_edges, write_edges
from .holon import discover_holons, Holon
from .paths import SKIP_DIRS


# ─── Helpers ─────────────────────────────────────────────────────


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


def _semantic_strs_to_dicts(str_list: list) -> list[dict]:
    """Convert legacy list-of-strings semantic entries to v3.1 list-of-dicts format.

    Handles both plain strings and already-converted dicts, ensuring
    defaults for missing keys.
    """
    result: list[dict] = []
    for entry in str_list:
        if isinstance(entry, str):
            result.append({
                "id": entry,
                "strength": 1.0,
                "type": "unspecified",
                "direction": "undirected",
            })
        elif isinstance(entry, dict):
            result.append({
                "id": entry.get("id", ""),
                "strength": entry.get("strength", 1.0),
                "type": entry.get("type", "unspecified"),
                "direction": entry.get("direction", "undirected"),
            })
    return result


# ─── Main migration ─────────────────────────────────────────────


def run_migration_v3_1(
    universe_root: Optional[Path] = None,
    dry_run: bool = False,
    skip_existing: bool = True,
    full: bool = False,
) -> dict[str, list[str]]:
    """Populate ``edges`` blocks from legacy ``relations`` data.

    Parameters
    ----------
    universe_root:
        Root of the _CREATION tree (auto-detected if None).
    dry_run:
        If True, only log what would change without writing.
    skip_existing:
        (Non-full only) Skip holons that already have ``edges.parent`` set.
    full:
        If True, migrate ALL edges fields (parent, children, semantic, subjects).
        Only populates fields that are currently empty/None — never overwrites.

    Returns
    -------
    dict[str, list[str]]
        Map of holon_id → list of log messages per holon.
    """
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
        meta = h.meta
        relations = meta.get("relations", {}) or {}
        vertical = relations.get("vertical", {}) or {}
        semantic = relations.get("semantic", {}) or {}
        logs: list[str] = []

        # ── FULL mode: migrate all edges fields ──────────────────
        if full:
            changed = False

            # 1. parent (only if currently None)
            if not edges.parent:
                superstrate = vertical.get("superstrate")
                if superstrate and str(superstrate).strip() not in ("", "None", "null"):
                    edges.parent = str(superstrate)
                    changed = True
                    pfx = "DRY: would set" if dry_run else "setting"
                    logs.append(f"  {pfx} {hid}: edges.parent = {edges.parent!r} (from superstrate)")

            # If still no parent, try motif default (H.S70.T36.* → universe)
            if not edges.parent:
                if hid.startswith("H.S70.T36."):
                    edges.parent = "H.S00.T20.universe"
                    changed = True
                    pfx = "DRY: would set" if dry_run else "setting"
                    logs.append(f"  {pfx} {hid}: edges.parent = {edges.parent!r} (motif default)")
                # universe root (H.S00.T20.universe) stays without parent — it's the root

            # 2. children.interior
            legacy_interior = vertical.get("substrates", {}).get("interior", []) or []
            if legacy_interior and not edges.children.get("interior"):
                edges.children["interior"] = list(legacy_interior)
                changed = True
                pfx = "DRY: would set" if dry_run else "setting"
                logs.append(f"  {pfx} {hid}: edges.children.interior ({len(legacy_interior)} entries)")

            # 3. children.exterior
            legacy_exterior = vertical.get("substrates", {}).get("exterior", []) or []
            if legacy_exterior and not edges.children.get("exterior"):
                edges.children["exterior"] = list(legacy_exterior)
                changed = True
                pfx = "DRY: would set" if dry_run else "setting"
                logs.append(f"  {pfx} {hid}: edges.children.exterior ({len(legacy_exterior)} entries)")

            # 4. semantic.related
            legacy_related = semantic.get("related", []) or []
            if legacy_related and not edges.semantic.get("related"):
                edges.semantic["related"] = _semantic_strs_to_dicts(legacy_related)
                changed = True
                pfx = "DRY: would set" if dry_run else "setting"
                logs.append(f"  {pfx} {hid}: edges.semantic.related ({len(legacy_related)} entries)")

            # 5. semantic.influences
            legacy_influences = semantic.get("influences", []) or []
            if legacy_influences and not edges.semantic.get("influences"):
                edges.semantic["influences"] = _semantic_strs_to_dicts(legacy_influences)
                changed = True
                pfx = "DRY: would set" if dry_run else "setting"
                logs.append(f"  {pfx} {hid}: edges.semantic.influences ({len(legacy_influences)} entries)")

            # 6. semantic.influenced_by
            legacy_influenced_by = semantic.get("influenced_by", []) or []
            if legacy_influenced_by and not edges.semantic.get("influenced_by"):
                edges.semantic["influenced_by"] = _semantic_strs_to_dicts(legacy_influenced_by)
                changed = True
                pfx = "DRY: would set" if dry_run else "setting"
                logs.append(f"  {pfx} {hid}: edges.semantic.influenced_by ({len(legacy_influenced_by)} entries)")

            # 7. bridges — from relations.semantic.bridges
            legacy_bridges = semantic.get("bridges", []) or []
            if legacy_bridges and not edges.bridges:
                edges.bridges = list(legacy_bridges)
                changed = True
                pfx = "DRY: would set" if dry_run else "setting"
                logs.append(f"  {pfx} {hid}: edges.bridges ({len(legacy_bridges)} entries)")

            # 8. subjects — always recompute (derived cache of all referenced IDs)
            new_subjects = sorted(edges.all_referenced_ids())
            if new_subjects != edges.subjects:
                edges.subjects = new_subjects
                changed = True
                pfx = "DRY: would update" if dry_run else "updating"
                logs.append(f"  {pfx} {hid}: edges.subjects ({len(new_subjects)} entries)")

            # Write if anything changed
            if changed:
                if not dry_run:
                    write_edges(path, edges)
                    logs.append(f"    OK {hid}")

            results[hid] = logs

        # ── NON-FULL mode: original behavior (parent from directory hierarchy) ──
        else:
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
    changed = sum(1 for logs in results.values() if any("DRY" in l or "setting" in l or "updating" in l for l in logs))
    print(f"Scanned {total} holons, {changed} {'would change' if dry_run else 'changed'}.")
    return results
