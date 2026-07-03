"""Cross-holon structural comparison utilities.

Provides:
  - HolonDiff: dataclass capturing structural differences
  - compare_holons(): field-by-field comparison of two holons
  - compare_to_stage_baseline(): compare against stage/scale peer baseline
  - find_global_gaps(): identify fields undetermined across ALL holons
"""

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Optional

from .holon import Holon, discover_holons, find_holon_by_id


FIELD_BLACKLIST = {
    "kb", "_load_error", "synthesis", "archetypal_mind",
    "relations", "aliases",
}


def _is_undetermined(val: Any) -> bool:
    if val is None:
        return True
    if isinstance(val, str) and val.strip() in ("undetermined", "", "—"):
        return True
    return False


def _walk_meta(meta: dict, prefix: str = "") -> list[tuple[str, Any]]:
    """Walk a meta dict recursively, yielding (dotted_path, value) pairs for leaf values."""
    results: list[tuple[str, Any]] = []
    for key, val in meta.items():
        if key in FIELD_BLACKLIST:
            continue
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(val, dict):
            # If dict has no sub-dicts (leaf values only), yield the path
            has_sub = any(isinstance(v, dict) for v in val.values() if not isinstance(v, dict) or len(v) > 0)
            if has_sub:
                results.extend(_walk_meta(val, path))
            else:
                results.append((path, val))
        else:
            results.append((path, val))
    return results


@dataclass
class HolonDiff:
    """Differences between two holons or between a holon and a stage baseline."""
    field_diffs: list[dict] = field(default_factory=list)
    structure_diffs: list[dict] = field(default_factory=list)
    stage_diffs: list[dict] = field(default_factory=list)


def _extract_fields(meta: dict) -> dict[str, Any]:
    """Flatten a meta dict to dotted paths, filtering blacklist."""
    result: dict[str, Any] = {}
    for path, val in _walk_meta(meta):
        # Skip blacklisted top-level blocks
        top = path.split(".")[0]
        if top in FIELD_BLACKLIST:
            continue
        result[path] = val
    return result


def compare_holons(holon_a: Holon, holon_b: Holon) -> HolonDiff:
    """Compare two holons: flag fields where one is populated and the other is not.

    A field is considered "populated" if it is not undetermined, empty, or missing.
    """
    diff = HolonDiff()
    fields_a = _extract_fields(holon_a.meta)
    fields_b = _extract_fields(holon_b.meta)
    all_paths = sorted(set(fields_a.keys()) | set(fields_b.keys()))

    for path in all_paths:
        val_a = fields_a.get(path)
        val_b = fields_b.get(path)
        a_pop = val_a is not None and not _is_undetermined(val_a)
        b_pop = val_b is not None and not _is_undetermined(val_b)

        if a_pop and not b_pop:
            diff.field_diffs.append({
                "path": path,
                "populated_in": holon_a.holon_id,
                "undetermined_in": holon_b.holon_id,
                "value": str(val_a)[:100],
            })
        elif b_pop and not a_pop:
            diff.field_diffs.append({
                "path": path,
                "populated_in": holon_b.holon_id,
                "undetermined_in": holon_a.holon_id,
                "value": str(val_b)[:100],
            })

    # Structure diffs: entire blocks present in one but not the other
    def _block_names(meta: dict) -> set[str]:
        return {k for k in meta if isinstance(meta[k], dict) and k not in FIELD_BLACKLIST}

    blocks_a = _block_names(holon_a.meta)
    blocks_b = _block_names(holon_b.meta)
    only_a = blocks_a - blocks_b
    only_b = blocks_b - blocks_a
    for b in only_a:
        diff.structure_diffs.append({
            "block": b,
            "present_in": holon_a.holon_id,
            "absent_in": holon_b.holon_id,
        })
    for b in only_b:
        diff.structure_diffs.append({
            "block": b,
            "present_in": holon_b.holon_id,
            "absent_in": holon_a.holon_id,
        })

    return diff


def compare_to_stage_baseline(holon: Holon) -> HolonDiff:
    """Compare a holon against what's expected for its stage/type.

    Baseline: gather all holons at the same scale_code and same type_code.
    A field is "expected" if >50% of peers have it populated (not undetermined).
    """
    diff = HolonDiff()
    hid = holon.holon_id
    scale = holon.scale_code
    htype = holon.type_code

    peers = [
        h for h in discover_holons()
        if h.holon_id != hid and h.scale_code == scale and h.type_code == htype
    ]

    if not peers:
        return diff

    # Count field population across peers
    field_counts: dict[str, int] = defaultdict(int)
    peer_count = len(peers)

    for peer in peers:
        fields = _extract_fields(peer.meta)
        for path, val in fields.items():
            if not _is_undetermined(val):
                field_counts[path] += 1

    expected_threshold = peer_count * 0.5
    holon_fields = _extract_fields(holon.meta)

    for path, count in field_counts.items():
        if count >= expected_threshold:
            current = holon_fields.get(path)
            if _is_undetermined(current):
                diff.stage_diffs.append({
                    "path": path,
                    "peer_population_pct": round(count / peer_count * 100, 1),
                    "holon_value": str(current),
                    "recommendation": "populate from peer baseline",
                })

    return diff


def find_global_gaps() -> dict[str, list[str]]:
    """Find fields that are 'undetermined' across ALL holons.

    Returns dict of {field_path: [holon_ids]} where field path lists
    ALL holons that have it as undetermined. If every holon has it
    undetermined, it's a systemic gap.
    """
    all_fields: dict[str, list[str]] = defaultdict(list)
    total_holons = 0

    for holon in discover_holons():
        hid = holon.holon_id
        if not hid:
            continue
        total_holons += 1
        fields = _extract_fields(holon.meta)
        for path, val in fields.items():
            if _is_undetermined(val):
                all_fields[path].append(hid)

    # Only return fields undetermined in ALL holons
    systemic_gaps: dict[str, list[str]] = {}
    for path, holons_list in all_fields.items():
        if len(holons_list) == total_holons:
            systemic_gaps[path] = sorted(holons_list)

    return systemic_gaps
