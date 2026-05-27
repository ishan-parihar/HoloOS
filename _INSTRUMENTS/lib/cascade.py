"""Cascade operations — reparent, delete, and propagate changes across holons.

Provides:
  - cascade_reparent(): change a holon's parent, updating all references
  - cascade_delete(): remove a holon and all references to it
  - cascade_propagate_state(): propagate a state change to all descendants
"""

import shutil
from pathlib import Path
from typing import Optional

from .holon import Holon, discover_holons, find_holon_by_id, load_meta, write_meta
from .edges import EdgeBlock, read_edges, write_edges
from .paths import find_repo_root


def _remove_from_children(holon_id: str, parent_holon: Holon) -> list[str]:
    """Remove a holon_id from parent's children lists. Returns list of changes."""
    changes: list[str] = []
    edges = read_edges(parent_holon)
    for category in ("interior", "exterior", "collective"):
        children = edges.children.get(category, [])
        if holon_id in children:
            children.remove(holon_id)
            changes.append(f"removed from parent {parent_holon.holon_id}.children.{category}")
    write_edges(parent_holon.path, edges)
    return changes


def _add_to_children(holon_id: str, parent_holon: Holon, quadrant: str = "exterior") -> list[str]:
    """Add a holon_id to parent's children list in the appropriate category."""
    changes: list[str] = []
    edges = read_edges(parent_holon)
    # Determine category from quadrant
    if quadrant in ("UL", "UR"):
        category = "interior"
    elif quadrant in ("LL", "LR"):
        category = "exterior"
    else:
        category = "collective"
    children = edges.children.get(category, [])
    if holon_id not in children:
        children.append(holon_id)
        edges.children[category] = children
        changes.append(f"added to parent {parent_holon.holon_id}.children.{category}")
    write_edges(parent_holon.path, edges)
    return changes


def _collect_descendants(holon_id: str) -> list[Holon]:
    """Recursively collect all descendant holons via children edges."""
    descendants: list[Holon] = []
    stack = [holon_id]
    visited = {holon_id}
    while stack:
        current_id = stack.pop()
        current = find_holon_by_id(current_id)
        if current is None:
            continue
        edges = read_edges(current)
        for cat_list in edges.children.values():
            for child_id in cat_list:
                if child_id not in visited:
                    visited.add(child_id)
                    child = find_holon_by_id(child_id)
                    if child:
                        descendants.append(child)
                        stack.append(child_id)
    return descendants


def _find_quadrant_for_holon(holon: Holon) -> str:
    """Determine the quadrant for a holon based on its type."""
    from .taxonomy import get_placement
    placement = get_placement(holon.holon_type)
    return placement.get("quadrant", "LR")


def cascade_reparent(holon_id: str, new_parent_id: str, dry_run: bool = False) -> dict:
    """Change a holon's parent and update all references to it.

    1. Update edges.parent on the holon itself
    2. Remove from old parent's children list
    3. Add to new parent's children list
    4. Update all semantic references pointing to this holon

    Args:
        holon_id: The holon to reparent.
        new_parent_id: The new parent holon_id.
        dry_run: If True, preview changes without writing.

    Returns:
        Dict of changes made.
    """
    changes: dict[str, list[str]] = {"holon": [], "old_parent": [], "new_parent": [], "semantic_refs": []}

    holon = find_holon_by_id(holon_id)
    if not holon:
        return {"error": f"Holon not found: {holon_id}"}

    new_parent = find_holon_by_id(new_parent_id)
    if not new_parent:
        return {"error": f"New parent not found: {new_parent_id}"}

    # 1. Read current edges to find old parent
    edges = read_edges(holon)
    old_parent_id = edges.parent
    changes["holon"].append(f"parent: {old_parent_id} -> {new_parent_id}")

    if not dry_run:
        edges.parent = new_parent_id
        write_edges(holon.path, edges)

    # 2. Remove from old parent's children
    if old_parent_id:
        old_parent = find_holon_by_id(old_parent_id)
        if old_parent:
            if dry_run:
                changes["old_parent"].append(f"would remove {holon_id} from {old_parent_id}.children")
            else:
                changes["old_parent"].extend(_remove_from_children(holon_id, old_parent))

    # 3. Add to new parent's children
    quadrant = _find_quadrant_for_holon(holon)
    if dry_run:
        changes["new_parent"].append(f"would add {holon_id} to {new_parent_id}.children ({quadrant})")
    else:
        changes["new_parent"].extend(_add_to_children(holon_id, new_parent, quadrant))

    # 4. Update semantic references: find all holons with refs to this holon_id
    if not dry_run:
        for other in discover_holons():
            if other.holon_id == holon_id:
                continue
            other_edges = read_edges(other)
            modified = False
            for rel_type in ("related", "influences", "influenced_by"):
                for entry in other_edges.semantic.get(rel_type, []):
                    if isinstance(entry, dict) and entry.get("id") == holon_id:
                        modified = True
            if modified:
                write_edges(other.path, other_edges)
                changes["semantic_refs"].append(f"updated refs in {other.holon_id}")

    return changes


def cascade_delete(holon_id: str, dry_run: bool = False) -> dict:
    """Remove a holon and all references to it.

    1. Remove from parent's children list
    2. Remove from all edges.semantic.* and edges.bridges references
    3. Move the holon dir to 99_ARCHIVE/ (don't delete)

    Args:
        holon_id: The holon to delete.
        dry_run: If True, preview changes without writing.

    Returns:
        Dict of changes made.
    """
    changes: dict[str, list[str]] = {"parent_removal": [], "semantic_refs": [], "archive": []}

    holon = find_holon_by_id(holon_id)
    if not holon:
        return {"error": f"Holon not found: {holon_id}"}

    repo = find_repo_root()
    archive_dir = repo / "99_ARCHIVE"
    rel_path = holon.relative_path

    # 1. Remove from parent's children
    edges = read_edges(holon)
    parent_id = edges.parent
    if parent_id:
        parent = find_holon_by_id(parent_id)
        if parent:
            if dry_run:
                changes["parent_removal"].append(f"would remove {holon_id} from {parent_id}.children")
            else:
                changes["parent_removal"].extend(_remove_from_children(holon_id, parent))

    # 2. Remove from all semantic references and bridges
    if not dry_run:
        for other in discover_holons():
            if other.holon_id == holon_id:
                continue
            other_edges = read_edges(other)
            modified = False
            for rel_type in ("related", "influences", "influenced_by"):
                other_edges.semantic[rel_type] = [
                    e for e in other_edges.semantic.get(rel_type, [])
                    if (isinstance(e, dict) and e.get("id") != holon_id)
                    or (isinstance(e, str) and e != holon_id)
                ]
                if not modified and any(e != orig for e, orig in zip(
                    other_edges.semantic[rel_type],
                    read_edges(other).semantic.get(rel_type, [])
                )):
                    modified = True
            other_edges.bridges = [
                b for b in other_edges.bridges
                if b.get("id") != holon_id
            ]
            # Also remove from subjects
            if holon_id in other_edges.subjects:
                other_edges.subjects.remove(holon_id)
                modified = True
            if modified:
                write_edges(other.path, other_edges)
                changes["semantic_refs"].append(f"removed refs from {other.holon_id}")

    # 3. Move to 99_ARCHIVE
    archive_target = archive_dir / str(rel_path)
    if dry_run:
        changes["archive"].append(f"would move {rel_path} -> 99_ARCHIVE/{rel_path}")
    else:
        archive_target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(holon.path), str(archive_target))
        changes["archive"].append(f"moved {rel_path} -> 99_ARCHIVE/{rel_path}")

    return changes


def cascade_propagate_state(holon_id: str, field_path: str, value: str, dry_run: bool = False) -> dict:
    """Propagate a state change to all descendant holons.

    1. Update field on the specified holon
    2. Find all descendant holons (recursively via children edges)
    3. Set the same field on all descendants (only if currently "undetermined")

    Args:
        holon_id: The root holon to propagate from.
        field_path: Dotted field path (e.g. "metabolic_dynamics.conscious_will_matrix").
        value: The value to set.
        dry_run: If True, preview changes without writing.

    Returns:
        Dict of {holon_id: {field_path: (old_value, new_value)}}.
    """
    results: dict[str, dict] = {}

    root = find_holon_by_id(holon_id)
    if not root:
        return {"error": f"Holon not found: {holon_id}"}

    # 1. Update the root holon
    meta = load_meta(root.path) if dry_run else root.meta
    keys = field_path.split(".")
    current = meta
    for key in keys[:-1]:
        if key not in current or not isinstance(current[key], dict):
            default_val = {} if dry_run else {}
            current[key] = default_val
        current = current[key]
    old_val = current.get(keys[-1])
    if old_val is None or (isinstance(old_val, str) and old_val.strip() in ("undetermined", "")):
        results[holon_id] = {field_path: (old_val, value)}
        if not dry_run:
            current[keys[-1]] = value
            write_meta(root.path, meta)

    # 2. Find all descendants
    descendants = _collect_descendants(holon_id)

    # 3. Set field on descendants (only if undetermined)
    for desc in descendants:
        desc_meta = load_meta(desc.path)
        current_d = desc_meta
        for key in keys[:-1]:
            if key not in current_d or not isinstance(current_d[key], dict):
                current_d[key] = {}
            current_d = current_d[key]
        old_val_d = current_d.get(keys[-1])
        if old_val_d is None or (isinstance(old_val_d, str) and old_val_d.strip() in ("undetermined", "")):
            results.setdefault(desc.holon_id, {})[field_path] = (old_val_d, value)
            if not dry_run:
                current_d[keys[-1]] = value
                write_meta(desc.path, desc_meta)

    return results
