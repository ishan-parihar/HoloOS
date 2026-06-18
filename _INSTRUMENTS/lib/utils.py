"""Shared utilities for HoloOS lib modules.

Centralizes repeated patterns: undetermined-value checking, dict traversal,
reservoir fill reading, JSONL event appending, timestamps, and meta walking.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


# ── Undetermined-value checking ──────────────────────────────────────────────

def is_undetermined(val: object) -> bool:
    """Check if a value is effectively 'undetermined' (None, empty, or sentinel string)."""
    if val is None:
        return True
    if isinstance(val, str) and val.strip() in ("undetermined", "", "—"):
        return True
    return False


# ── Dict traversal ──────────────────────────────────────────────────────────

def dict_get(meta: dict, dotted_path: str) -> object:
    """Traverse nested dict by dotted path, returning the value or None."""
    keys = dotted_path.split(".")
    current = meta
    for key in keys:
        if not isinstance(current, dict):
            return None
        current = current.get(key)
    return current


def dict_set(meta: dict, dotted_path: str, value: object) -> None:
    """Set a value at a dotted path in a nested dict (creates intermediate dicts)."""
    keys = dotted_path.split(".")
    current = meta
    for key in keys[:-1]:
        if key not in current or not isinstance(current[key], dict):
            current[key] = {}
        current = current[key]
    current[keys[-1]] = value


# ── Reservoir fill-level reading ────────────────────────────────────────────

def read_reservoir_fill(block: dict, key: str = "fill_level", default: float = 0.5) -> float:
    """Read a fill-level value from a reservoir block, coercing to float."""
    v = block.get(key, default)
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


# ── Timestamps ──────────────────────────────────────────────────────────────

def utc_now_iso() -> str:
    """Return current UTC time as ISO 8601 string."""
    return datetime.now(tz=timezone.utc).isoformat()


def utc_now_strftime(fmt: str = "%Y-%m-%dT%H:%M:%SZ") -> str:
    """Return current UTC time formatted by strftime pattern."""
    return datetime.now(timezone.utc).strftime(fmt)


# ── JSONL event appending ──────────────────────────────────────────────────

def append_jsonl(filepath: Path, event: dict) -> None:
    """Append a JSON event to a JSONL file, creating parent dirs if needed."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "a", encoding="utf-8") as f:
        f.write(json.dumps(event, default=str) + "\n")


def read_jsonl(filepath: Path) -> list[dict]:
    """Read all events from a JSONL file."""
    if not filepath.exists():
        return []
    events = []
    for line in filepath.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return events


# ── Meta dict walking/flattening ──────────────────────────────────────────

# Keys to skip when walking meta dicts (large sub-structures, non-leaf data)
META_WALK_BLACKLIST = frozenset({
    "kb", "_load_error", "synthesis", "archetypal_mind",
    "relations", "aliases",
})


def walk_meta(
    meta: dict,
    prefix: str = "",
    blacklist: frozenset[str] | None = None,
) -> list[tuple[str, Any]]:
    """Walk a meta dict recursively, yielding (dotted_path, value) for leaf values.

    Args:
        meta: The dict to walk.
        prefix: Current dotted path prefix.
        blacklist: Keys to skip entirely. Defaults to META_WALK_BLACKLIST.
    """
    if blacklist is None:
        blacklist = META_WALK_BLACKLIST
    results: list[tuple[str, Any]] = []
    for key, val in meta.items():
        if key in blacklist:
            continue
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(val, dict):
            has_sub = any(isinstance(v, dict) for v in val.values())
            if has_sub:
                results.extend(walk_meta(val, path, blacklist))
            else:
                results.append((path, val))
        else:
            results.append((path, val))
    return results
