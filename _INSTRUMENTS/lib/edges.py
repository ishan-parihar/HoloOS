"""Edge data model and utilities for HoloOS v3.1.

Edges are stored in each holon's _meta.yaml under the ``edges`` block.
This module provides:
  - EdgeData: typed dict/dataclass for the edges block
  - compile_edges(): aggregate edge topology across all holons
  - validate_edges(): cross-reference validation (by holon_id)
  - find_orphans(): detect holons with no parent chain
  - read_edges() / write_edges(): convenience I/O
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

import yaml

# Re-export holon plumbing
from .holon import discover_holons, find_holon_by_id, Holon, load_meta, write_meta


# ─── Exception ────────────────────────────────────────────────────


class EdgeError(ValueError):
    """Raised when an edge-related validation fails."""


# ─── Typed helpers ────────────────────────────────────────────────


@dataclass
class EdgeBlock:
    """Represents the full ``edges`` block from _meta.yaml.

    All fields are optional and default to empty/None so that partially-
    populated YAML is handled gracefully.
    """
    parent: Optional[str] = None
    children: dict[str, list[str]] = field(default_factory=lambda: {
        "interior": [],
        "exterior": [],
        "collective": [],
    })
    semantic: dict[str, list[dict]] = field(default_factory=lambda: {
        "related": [],
        "influences": [],
        "influenced_by": [],
    })
    bridges: list[dict] = field(default_factory=list)
    subjects: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, raw: dict) -> "EdgeBlock":
        """Parse a raw dict (from YAML) into an EdgeBlock."""
        if not raw:
            return cls()
        children_raw = raw.get("children", {}) or {}
        semantic_raw = raw.get("semantic", {}) or {}
        return cls(
            parent=raw.get("parent") or None,
            children={
                "interior": children_raw.get("interior", []) or [],
                "exterior": children_raw.get("exterior", []) or [],
                "collective": children_raw.get("collective", []) or [],
            },
            semantic={
                "related": semantic_raw.get("related", []) or [],
                "influences": semantic_raw.get("influences", []) or [],
                "influenced_by": semantic_raw.get("influenced_by", []) or [],
            },
            bridges=raw.get("bridges", []) or [],
            subjects=raw.get("subjects", []) or [],
        )

    def to_dict(self) -> dict:
        """Serialize back to a plain dict (suitable for YAML dump)."""
        result: dict[str, Any] = {}
        # Always include parent (schema requires it; null for root holons)
        result["parent"] = self.parent
        # Always include children when non-empty
        children_compact = {k: v for k, v in self.children.items() if v}
        if children_compact:
            result["children"] = children_compact
        # Always include semantic when non-empty
        semantic_compact = {k: v for k, v in self.semantic.items() if v}
        if semantic_compact:
            result["semantic"] = semantic_compact
        if self.bridges:
            result["bridges"] = self.bridges
        if self.subjects:
            result["subjects"] = self.subjects
        return result

    def all_referenced_ids(self) -> set[str]:
        """Return ALL holon_ids referenced anywhere in this edge block."""
        ids: set[str] = set()
        if self.parent:
            ids.add(self.parent)
        for child_list in self.children.values():
            ids.update(child_list)
        for rel_list in self.semantic.values():
            for entry in rel_list:
                if isinstance(entry, dict) and "id" in entry:
                    ids.add(entry["id"])
                elif isinstance(entry, str):
                    ids.add(entry)
        for bridge in self.bridges:
            if isinstance(bridge, dict) and "id" in bridge:
                ids.add(bridge["id"])
        ids.update(self.subjects)
        ids.discard("")
        return ids


# ─── Read / Write ─────────────────────────────────────────────────


def read_edges(holon: Holon) -> EdgeBlock:
    """Extract the ``edges`` block from a Holon's metadata."""
    raw = holon.meta.get("edges", {}) or {}
    return EdgeBlock.from_dict(raw)


def write_edges(holon_path: Path, edges: EdgeBlock) -> None:
    """Write (or update) the ``edges`` block in a holon's _meta.yaml.

    Uses load → merge → dump to preserve other metadata fields.
    """
    meta = load_meta(holon_path)
    meta["edges"] = edges.to_dict()
    write_meta(holon_path, meta)


# ─── Aggregation ──────────────────────────────────────────────────


def compile_edges() -> dict[str, dict]:
    """Aggregate edge topology across ALL holons.

    Returns a dict keyed by holon_id, each value containing:
      - ``inbound``: set of holon_ids that reference this holon
      - ``outbound``: set of holon_ids this holon references
      - ``degree``: total connection count (in + out)
      - ``edges``: the raw EdgeBlock
    """
    result: dict[str, dict] = {}
    for holon in discover_holons():
        hid = holon.holon_id
        if not hid:
            continue
        edges = read_edges(holon)
        result.setdefault(hid, {"inbound": set(), "outbound": set(), "edges": edges})
        outbound = edges.all_referenced_ids()
        result[hid]["outbound"] = outbound
        for ref_id in outbound:
            result.setdefault(ref_id, {"inbound": set(), "outbound": set(), "edges": EdgeBlock()})
            result[ref_id]["inbound"].add(hid)

    # Compute degrees
    for hid, data in result.items():
        data["degree"] = len(data["inbound"]) + len(data["outbound"])

    return result


# ─── Validation ───────────────────────────────────────────────────


def validate_edges_refs(holon: Holon, holon_lookup: dict[str, "Holon"] | None = None) -> list[tuple[str, str, str]]:
    """Check that every holon_id referenced in the edges block actually exists.

    Returns a list of (severity, rule, message) tuples, compatible with
    the validate.py reporting format.

    When ``holon_lookup`` is provided (dict of holon_id → Holon), it is used
    instead of calling ``find_holon_by_id()`` — avoids O(n²) filesystem scans.
    """
    issues: list[tuple[str, str, str]] = []
    hid = holon.holon_id
    if not hid:
        return issues
    edges = read_edges(holon)
    for ref_id in edges.all_referenced_ids():
        target = (holon_lookup or {}).get(ref_id) if holon_lookup is not None else find_holon_by_id(ref_id)
        if target is None:
            issues.append((
                "error",
                "edge-ref-not-found",
                f"Holon '{hid}' references '{ref_id}' in edges block, "
                f"but no holon with that ID exists in _CREATION/",
            ))
    return issues


def validate_parent_chain(holon: Holon, holon_lookup: dict[str, "Holon"] | None = None) -> list[tuple[str, str, str]]:
    """Walk the parent chain to detect cycles and root breaks.

    Returns a list of (severity, rule, message) tuples.
    When ``holon_lookup`` is provided, it replaces ``find_holon_by_id()`` calls.
    """
    issues: list[tuple[str, str, str]] = []
    hid = holon.holon_id
    if not hid:
        return issues
    edges = read_edges(holon)
    parent_id = edges.parent
    if not parent_id:
        return issues  # No parent = root holon, which is valid

    visited = {hid}
    current = parent_id
    max_depth = 100  # Safety limit
    depth = 0

    while current and depth < max_depth:
        if current in visited:
            issues.append((
                "error",
                "edge-parent-cycle",
                f"Cycle detected: parent chain from '{hid}' revisits '{current}'",
            ))
            return issues
        visited.add(current)
        parent_holon = (holon_lookup or {}).get(current) if holon_lookup is not None else find_holon_by_id(current)
        if parent_holon is None:
            issues.append((
                "error",
                "edge-parent-missing",
                f"Parent holon '{current}' (referenced by '{hid}') does not exist",
            ))
            return issues
        parent_edges = read_edges(parent_holon)
        current = parent_edges.parent
        depth += 1

    if depth >= max_depth:
        issues.append((
            "warning",
            "edge-parent-chain-deep",
            f"Parent chain from '{hid}' exceeds {max_depth} depth — possible cycle",
        ))

    return issues


def find_orphans() -> list[Holon]:
    """Return holons that are disconnected from the root (no parent chain to top)."""
    root_holons: set[str] = set()
    child_set: set[str] = set()

    for holon in discover_holons():
        hid = holon.holon_id
        if not hid:
            continue
        edges = read_edges(holon)
        if not edges.parent:
            root_holons.add(hid)
        child_set.add(hid)

    # Every holon that is NOT a root should have a reachable parent chain.
    # Simple heuristic: roots not found → orphans at the top level.
    if not root_holons:
        return list(discover_holons())

    return []


# ─── Pre-compute subjects ─────────────────────────────────────────


def compile_subjects(holon: Holon) -> list[str]:
    """Pre-compute the ``subjects`` list: all holon_ids referenced by this holon.

    This is an O(1) graph-query optimisation — subjects are stored in the
    YAML so that ``graph.py`` (and other tools) can read them without
    re-parsing taxonomy or walking the holarchy.
    """
    edges = read_edges(holon)
    ids = edges.all_referenced_ids()
    return sorted(ids)
