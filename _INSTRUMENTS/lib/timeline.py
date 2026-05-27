"""Timeline event data model, I/O, compilation, and analytics for _TIMELINE.yaml.

v2 adds:
- ``_timeline_meta`` frontmatter block with analytics, compilation tracking, and state machine bridge
- Enriched events with catalysts, shadow_links, phase_transition, sub_holon_events, affected_quadrants
- Analytics computation: event_density, coverage_years, crisis_periods, transformation_events, era_distribution
- Crisis period detection via sliding window algorithm
- Sub-holon event merging with annotation
- Backward compatible: v1 flat event lists still work via read_timeline() / write_timeline()

Every holon may carry a ``_TIMELINE.yaml`` with a chronological sequence of
notable events.  The ``temporal`` block in ``_meta.yaml`` serves as a lightweight
index into this file — it does **not** duplicate the events.

Design principles
-----------------
- **YAML-native**: events live in ``_TIMELINE.yaml``, not SQLite.
- **Frontmatter metadata**: ``_timeline_meta`` tracks compilation state, analytics,
  and state machine sync.
- **Backward compatible**: v1 flat event lists are auto-detected and handled
  transparently by v1 accessors.
- **Optional**: a holon with zero events simply has no ``_TIMELINE.yaml`` and
  ``temporal.timeline_present`` is ``false``.

Dependencies
------------
- pyyaml
- dataclasses (stdlib), datetime, pathlib, typing (all stdlib)
"""

import copy
import re
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Optional

import yaml

from .holon import find_holon_by_id, load_meta, write_meta
from . import state_machine


# ═══════════════════════════════════════════════════════════════
# Data model
# ═══════════════════════════════════════════════════════════════

VALID_EVENT_TYPES = {
    # v1 types (backward compat)
    "political_transformation",
    "economic_shift",
    "social_movement",
    "technological_breakthrough",
    "cultural_milestone",
    "environmental_event",
    "conflict",
    "founding",
    "dissolution",
    "leadership_change",
    "treaty_agreement",
    "crisis",
    "other",
    # v2 new types from timeline.schema.json
    "collapse",
    "reform",
    "intellectual_development",
    "legal_change",
    "demographic_shift",
    "phase_transition",
    "catalyst_activation",
    "shadow_eruption",
    "drive_reorientation",
}


@dataclass
class TimelineEvent:
    """A single dated event in a holon's timeline.

    v2 adds: id, catalysts, shadow_links, phase_transition,
    sub_holon_events, affected_quadrants, notes.
    All new fields default to None/empty for backward compat.
    """

    date: str = ""                      # ISO 8601 date (e.g. "1947-08-15")
    title: str = ""                     # Short headline
    description: str = ""               # Longer narrative
    era: str = ""                       # Era/epoch label (e.g. "post-colonial")
    event_type: str = "other"           # One of VALID_EVENT_TYPES
    significance: float = 0.5           # 0.0–1.0 importance score
    sources: list = field(default_factory=list)   # Evidence file paths or URLs
    # v2 new fields
    id: Optional[int] = None            # Sequential event ID (1-based, v2 schema)
    catalysts: list = field(default_factory=list)  # Catalyst labels that triggered event
    shadow_links: list = field(default_factory=list)  # {shadow_aspect, description}
    phase_transition: Optional[dict] = None  # {from_stage, to_stage, cycle}
    sub_holon_events: list = field(default_factory=list)  # [{holon_id, event_id, title}]
    affected_quadrants: list = field(default_factory=list)  # ["UL","UR","LL","LR"]
    notes: str = ""

    def __post_init__(self):
        if self.event_type not in VALID_EVENT_TYPES:
            raise ValueError(f"Invalid event_type: {self.event_type!r}. "
                             f"Must be one of: {sorted(VALID_EVENT_TYPES)}")

    @classmethod
    def from_dict(cls, d: dict) -> "TimelineEvent":
        """Create TimelineEvent from dict, handling both v1 and v2 formats."""
        return cls(
            date=d.get("date") or "",
            title=d.get("title", ""),
            description=d.get("description", ""),
            era=d.get("era") or "",
            event_type=d.get("event_type", "other"),
            significance=d.get("significance", 0.5),
            sources=d.get("sources", []),
            id=d.get("id"),
            catalysts=d.get("catalysts", []),
            shadow_links=d.get("shadow_links", []),
            phase_transition=d.get("phase_transition"),
            sub_holon_events=d.get("sub_holon_events", []),
            affected_quadrants=d.get("affected_quadrants", []),
            notes=d.get("notes", ""),
        )

    def to_dict(self) -> dict:
        """Serialize to dict, omitting empty/falsy fields (v1 compat)."""
        d = {k: v for k, v in asdict(self).items() if v}
        # Ensure id is included when explicitly set (even 0 which is falsy but valid)
        if self.id is not None:
            d["id"] = self.id
        return d


# ═══════════════════════════════════════════════════════════════
# Constants
# ═══════════════════════════════════════════════════════════════

TIMELINE_FILENAME = "_TIMELINE.yaml"

TIMELINE_META_DEFAULTS = {
    "schema_version": 2,
    "last_compiled_at": None,
    "compilation_depth": 0,
    "event_count": 0,
    "sub_holon_sources": [],
    "total_sub_holon_events_merged": 0,
    "analytics": {
        "event_density": 0.0,
        "coverage_years": 0.0,
        "crisis_periods": [],
        "transformation_events": [],
        "era_distribution": [],
    },
    "state_machine_bridge": {
        "last_sync_at": None,
        "lesser_cycle_phases_synced": 0,
        "greater_cycle_phases_synced": 0,
    },
}


# ═══════════════════════════════════════════════════════════════
# I/O — shared helpers
# ═══════════════════════════════════════════════════════════════

def timeline_path(holon_path: Path) -> Path:
    """Return the absolute path to _TIMELINE.yaml for the given holon."""
    return holon_path / TIMELINE_FILENAME


def _load_timeline_raw(holon_path: Path) -> dict:
    """Load raw YAML content from _TIMELINE.yaml (empty dict if missing/invalid)."""
    tpath = timeline_path(holon_path)
    if not tpath.exists():
        return {}
    try:
        with open(tpath) as f:
            data = yaml.safe_load(f) or {}
        return data
    except (yaml.YAMLError, Exception):
        return {}


def _is_v2_format(data: dict) -> bool:
    """Detect whether the raw timeline data uses v2 (_timeline_meta) format."""
    return "_timeline_meta" in data


def _ensure_event_id(events: list[dict]) -> list[dict]:
    """Assign sequential 1-based IDs to events that lack an ``id`` field."""
    next_id = 1
    for ev in events:
        if ev.get("id") is None:
            ev["id"] = next_id
        next_id = max(next_id, (ev["id"] or 0) + 1)
    return events


def _min_date(d1: str, d2: str) -> str:
    """Return the earlier of two ISO date strings."""
    if not d1:
        return d2
    if not d2:
        return d1
    return d1 if d1 < d2 else d2


def _max_date(d1: str, d2: str) -> str:
    """Return the later of two ISO date strings."""
    if not d1:
        return d2
    if not d2:
        return d1
    return d1 if d1 > d2 else d2


# ═══════════════════════════════════════════════════════════════
# I/O — v1 backward compat
# ═══════════════════════════════════════════════════════════════

def read_timeline(holon_path: Path) -> list[TimelineEvent]:
    """Read _TIMELINE.yaml and return its events (empty list if missing/invalid).

    Handles both v1 flat format (``events: [...]``) and v2 format
    (``_timeline_meta: {...}`` + ``events: [...]``). Returns v1-style
    TimelineEvent objects for backward compatibility.
    """
    data = _load_timeline_raw(holon_path)
    if not data:
        return []
    events_raw = data.get("events", [])
    return [TimelineEvent.from_dict(e) for e in events_raw if isinstance(e, dict)]


def write_timeline(holon_path: Path, events: list[TimelineEvent]) -> None:
    """Write events to _TIMELINE.yaml in v1 flat format (sorted by date).

    For v2 output use :func:`write_timeline_v2` instead.
    """
    tpath = timeline_path(holon_path)
    sorted_events = sorted(events, key=lambda e: e.date)
    data = {"events": [e.to_dict() for e in sorted_events]}
    tmp = tpath.with_suffix(".yaml.tmp")
    with open(tmp, "w") as f:
        yaml.safe_dump(data, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
    tmp.replace(tpath)


# ═══════════════════════════════════════════════════════════════
# I/O — v2 frontmatter
# ═══════════════════════════════════════════════════════════════

def read_timeline_v2(holon_path: Path) -> tuple[dict, list[dict]]:
    """Read _TIMELINE.yaml and return ``(frontmatter_dict, events_list_of_dicts)``.

    Detects both v1 (flat ``events``) and v2 (with ``_timeline_meta``) formats.

    - For v1 files, returns an empty frontmatter dict and auto-assigns
      sequential 1-based event IDs.
    - For v2 files, returns the frontmatter as-is and events as plain dicts
      conforming to ``timeline.schema.json``.
    - Events are **always** returned as plain dicts (not TimelineEvent objects),
      sorted by date.

    Returns
    -------
    tuple[dict, list[dict]]
        ``(frontmatter, events)`` — frontmatter is empty dict for v1 files.
    """
    data = _load_timeline_raw(holon_path)
    if not data:
        return {}, []

    frontmatter = data.get("_timeline_meta", {})
    events_raw = data.get("events", [])
    events = [e for e in events_raw if isinstance(e, dict)]

    # Auto-assign IDs for events that lack them (v1 compat)
    _ensure_event_id(events)

    # Sort by date
    events.sort(key=lambda e: e.get("date") or "")

    return frontmatter, events


def write_timeline_v2(
    holon_path: Path,
    events,
    frontmatter_overrides: Optional[dict] = None,
) -> dict:
    """Write _TIMELINE.yaml in v2 format with ``_timeline_meta`` + ``events``.

    Parameters
    ----------
    holon_path : Path
        Path to the holon directory.
    events : list[TimelineEvent] or list[dict]
        Events to write. Accepts both TimelineEvent objects and plain dicts.
    frontmatter_overrides : dict or None
        Optional overrides for ``_timeline_meta`` fields.  Useful for setting
        ``holon_id``, ``compilation_depth``, or ``state_machine_bridge``.

    Returns
    -------
    dict
        The ``_timeline_meta`` block that was written (for inspection).
    """
    tpath = timeline_path(holon_path)

    # Normalize events to dicts and sort by date
    events_dicts = []
    for e in events:
        if isinstance(e, TimelineEvent):
            events_dicts.append(e.to_dict())
        elif isinstance(e, dict):
            events_dicts.append(dict(e))
        else:
            raise TypeError(f"Expected TimelineEvent or dict, got {type(e).__name__}")

    events_dicts.sort(key=lambda e: e.get("date") or "")

    # Assign sequential IDs to events that lack them
    _ensure_event_id(events_dicts)

    # Derive holon_id from _meta.yaml if not provided
    holon_id = None
    if frontmatter_overrides and "holon_id" in frontmatter_overrides:
        holon_id = frontmatter_overrides["holon_id"]
    else:
        try:
            meta = load_meta(holon_path)
            holon_id = meta.get("holon_id")
        except Exception:
            holon_id = None

    # Compute analytics from the events
    analytics = compute_frontmatter_analytics(events_dicts)

    # Count merged sub-holon events
    total_merged = sum(
        len(e.get("sub_holon_events", []))
        for e in events_dicts
    )

    # Build _timeline_meta
    meta_block = dict(TIMELINE_META_DEFAULTS)
    meta_block.update({
        "holon_id": holon_id or str(holon_path.name),
        "schema_version": 2,
        "last_compiled_at": datetime.now().strftime("%Y-%m-%d"),
        "compilation_depth": 0,
        "event_count": len(events_dicts),
        "sub_holon_sources": [],
        "total_sub_holon_events_merged": total_merged,
        "analytics": analytics,
        "state_machine_bridge": {
            "last_sync_at": None,
            "lesser_cycle_phases_synced": 0,
            "greater_cycle_phases_synced": 0,
        },
    })

    # Apply frontmatter overrides
    if frontmatter_overrides:
        for key, value in frontmatter_overrides.items():
            if key == "state_machine_bridge" and isinstance(value, dict):
                meta_block["state_machine_bridge"].update(value)
            elif key == "analytics" and isinstance(value, dict):
                meta_block["analytics"].update(value)
            else:
                meta_block[key] = value

    # Write YAML
    write_data = {
        "_timeline_meta": meta_block,
        "events": events_dicts,
    }
    tmp = tpath.with_suffix(".yaml.tmp")
    with open(tmp, "w") as f:
        yaml.safe_dump(write_data, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
    tmp.replace(tpath)

    return meta_block


# ═══════════════════════════════════════════════════════════════
# Analytics
# ═══════════════════════════════════════════════════════════════

def compute_frontmatter_analytics(events) -> dict:
    """Compute the analytics block from event data.

    Accepts either a list of TimelineEvent objects or a list of event dicts.

    Returns
    -------
    dict
        Analytics block matching the JSON schema, containing:
        - ``event_density`` (float): events per year of coverage
        - ``coverage_years`` (float): total year span of timeline data
        - ``crisis_periods`` (list): detected high-density event clusters
        - ``transformation_events`` (list): events with phase_transition set
        - ``era_distribution`` (list): event count per era with date ranges
    """
    # Normalize to dicts
    if events and hasattr(events[0], "to_dict"):
        events_dicts = [e.to_dict() for e in events]
    else:
        events_dicts = list(events)

    if not events_dicts:
        return {
            "event_density": 0.0,
            "coverage_years": 0.0,
            "crisis_periods": [],
            "transformation_events": [],
            "era_distribution": [],
        }

    # ── Coverage years ────────────────────────────────────────────
    dated = [e for e in events_dicts if e.get("date")]
    dated.sort(key=lambda e: e["date"])

    if len(dated) < 2:
        coverage_years = 1.0
    else:
        try:
            start_year = int(dated[0]["date"][:4])
            end_year = int(dated[-1]["date"][:4])
            coverage_years = max(float(end_year - start_year), 1.0)
        except (ValueError, IndexError):
            coverage_years = 1.0

    event_density = round(len(events_dicts) / coverage_years, 4) if coverage_years > 0 else 0.0

    # ── Crisis periods ────────────────────────────────────────────
    crisis_periods = detect_crisis_periods(events_dicts)

    # ── Transformation events ─────────────────────────────────────
    transformation_events = []
    for ev in events_dicts:
        pt = ev.get("phase_transition")
        if pt:
            transformation_events.append({
                "event_id": ev.get("id", 0),
                "title": ev.get("title", ""),
                "phase_shift_type": pt.get("cycle", "lesser"),
            })

    # ── Era distribution ──────────────────────────────────────────
    era_map: dict[str, dict] = {}
    for ev in events_dicts:
        era = ev.get("era") or "unknown"
        if era not in era_map:
            era_map[era] = {
                "era": era,
                "count": 0,
                "start_date": ev.get("date") or "",
                "end_date": ev.get("date") or "",
            }
        era_map[era]["count"] += 1
        if ev.get("date"):
            if not era_map[era]["start_date"] or ev["date"] < era_map[era]["start_date"]:
                era_map[era]["start_date"] = ev["date"]
            if not era_map[era]["end_date"] or ev["date"] > era_map[era]["end_date"]:
                era_map[era]["end_date"] = ev["date"]

    return {
        "event_density": event_density,
        "coverage_years": coverage_years,
        "crisis_periods": crisis_periods,
        "transformation_events": transformation_events,
        "era_distribution": sorted(era_map.values(), key=lambda x: x["start_date"]),
    }


def detect_crisis_periods(
    events,
    window_years: float = 50.0,
    min_events_per_window: int = 3,
) -> list[dict]:
    """Detect high-density event clusters (crisis periods) using a sliding window.

    For each event's year, a window of ``window_years`` (centered) is examined.
    If the window contains ``>= min_events_per_window`` events, it is flagged as
    a crisis cluster.  Overlapping clusters are merged.

    Parameters
    ----------
    events : list[TimelineEvent] or list[dict]
        Events to analyze.
    window_years : float
        Width of the sliding window in years (default: 50).
    min_events_per_window : int
        Minimum events in a window to qualify as a crisis period (default: 3).

    Returns
    -------
    list[dict]
        Each dict has keys: ``label``, ``start``, ``end``, ``event_ids``.
        Each entry conforms to the ``crisis_periods`` item schema.
    """
    # Normalize to dicts
    if events and hasattr(events[0], "to_dict"):
        events_dicts = [e.to_dict() for e in events]
    else:
        events_dicts = list(events)

    # Extract dated events with ID and year
    dated_entries = []  # list of (event_id, event_dict, year)
    for idx, ev in enumerate(events_dicts):
        date_str = ev.get("date")
        if not date_str:
            continue
        try:
            year = int(date_str[:4])
        except (ValueError, IndexError):
            continue
        event_id = ev.get("id", idx + 1)
        dated_entries.append((event_id, ev, year))

    dated_entries.sort(key=lambda x: x[2])  # sort by year

    if len(dated_entries) < min_events_per_window:
        return []

    # Sliding window: for each event, count events within half-window
    half_window = window_years / 2.0
    clusters_raw = []

    for i, (eid, ev, year) in enumerate(dated_entries):
        window_indices = []
        for j in range(len(dated_entries)):
            if abs(dated_entries[j][2] - year) <= half_window:
                window_indices.append(j)

        if len(window_indices) >= min_events_per_window:
            cluster_events = [dated_entries[j][1] for j in window_indices]
            start = _min_date(
                min(e.get("date", "") for e in cluster_events if e.get("date")),
                dated_entries[window_indices[0]][1].get("date", ""),
            )
            end = _max_date(
                max(e.get("date", "") for e in cluster_events if e.get("date")),
                dated_entries[window_indices[-1]][1].get("date", ""),
            )
            event_ids = sorted({dated_entries[j][0] for j in window_indices})
            clusters_raw.append({
                "label": f"Crisis period (c.{year})",
                "start": start,
                "end": end,
                "event_ids": event_ids,
            })

    if not clusters_raw:
        return []

    # Sort by start date
    clusters_raw.sort(key=lambda c: c["start"])

    # Merge overlapping clusters
    merged = [clusters_raw[0]]
    for c in clusters_raw[1:]:
        if c["start"] <= merged[-1]["end"] and c["end"] >= merged[-1]["start"]:
            merged[-1]["end"] = _max_date(merged[-1]["end"], c["end"])
            merged[-1]["start"] = _min_date(merged[-1]["start"], c["start"])
            merged[-1]["event_ids"] = sorted(set(merged[-1]["event_ids"] + c["event_ids"]))
            merged[-1]["label"] = merged[-1]["label"].rsplit("–", 1)[0] + f"–{c['start'][:4]}" if "–" in merged[-1]["label"] else f"Crisis cluster ({merged[-1]['start'][:4]}–{c['end'][:4]})"
        else:
            merged.append(c)

    # Normalize labels
    for c in merged:
        if c["start"] and c["end"] and c["start"] != c["end"]:
            yr_start = c["start"][:4]
            yr_end = c["end"][:4]
            c["label"] = f"Crisis cluster ({yr_start}–{yr_end})"

    # Trim to schema fields only
    return [
        {"label": c["label"], "start": c["start"], "end": c["end"], "event_ids": sorted(c["event_ids"])}
        for c in merged
    ]


def merge_sub_holon_events(
    parent_events: list,
    sub_holon_events_map: dict[str, list],
) -> list[dict]:
    """Merge sub-holon events into parent events, annotating with sub_holon_sources.

    For each parent event, events from sub-holons with matching or nearby dates
    are appended to its ``sub_holon_events`` array.

    Parameters
    ----------
    parent_events : list[TimelineEvent] or list[dict]
        The parent holon's event list.
    sub_holon_events_map : dict[str, list]
        Mapping of ``sub_holon_id -> list[dict]`` of events from that sub-holon.

    Returns
    -------
    list[dict]
        Enriched parent events as plain dicts with ``sub_holon_events`` populated.
    """
    # Normalize parent events to dicts
    parent_dicts = []
    for e in parent_events:
        if isinstance(e, TimelineEvent):
            parent_dicts.append(e.to_dict())
        elif isinstance(e, dict):
            parent_dicts.append(dict(e))
        else:
            raise TypeError(f"Expected TimelineEvent or dict, got {type(e).__name__}")

    # Ensure parent events have IDs
    _ensure_event_id(parent_dicts)

    # Build lookup: for each sub-holon, pre-convert events to references
    sub_refs: dict[str, list[dict]] = {}
    for sub_id, sub_events in sub_holon_events_map.items():
        refs = []
        for se in sub_events:
            if isinstance(se, TimelineEvent):
                se_dict = se.to_dict()
            elif isinstance(se, dict):
                se_dict = se
            else:
                continue
            refs.append({
                "holon_id": sub_id,
                "event_id": se_dict.get("id"),
                "title": se_dict.get("title", ""),
                "date": se_dict.get("date", ""),
            })
        sub_refs[sub_id] = refs

    # Annotate: find approximate date matches
    # Group sub-holon events by year for efficient lookup
    from collections import defaultdict
    sub_by_year: dict[str, dict[int, list[dict]]] = {}
    for sub_id, refs in sub_refs.items():
        year_map: dict[int, list[dict]] = defaultdict(list)
        for ref in refs:
            try:
                year = int(ref["date"][:4]) if ref.get("date") else 0
            except (ValueError, IndexError):
                year = 0
            year_map[year].append(ref)
        sub_by_year[sub_id] = dict(year_map)

    for p_ev in parent_dicts:
        try:
            p_year = int(p_ev.get("date", "")[:4]) if p_ev.get("date") else 0
        except (ValueError, IndexError):
            p_year = 0

        matched_refs = []
        for sub_id, year_map in sub_by_year.items():
            # Check exact year and ±1 year
            for offset in (0, -1, 1):
                candidates = year_map.get(p_year + offset, [])
                matched_refs.extend(candidates)

        if matched_refs:
            existing_ids = {
                (r.get("holon_id"), r.get("event_id"))
                for r in p_ev.get("sub_holon_events", [])
            }
            for ref in matched_refs:
                key = (ref["holon_id"], ref["event_id"])
                if key not in existing_ids:
                    p_ev.setdefault("sub_holon_events", []).append({
                        "holon_id": ref["holon_id"],
                        "event_id": ref["event_id"],
                        "title": ref["title"],
                    })
                    existing_ids.add(key)

    return parent_dicts


# ═══════════════════════════════════════════════════════════════
# Compilation — sync _TIMELINE.yaml ↔ _meta.yaml
# ═══════════════════════════════════════════════════════════════

def _build_timeline_meta(
    holon_path: Path,
    events: list[TimelineEvent],
    analytics: dict,
    frontmatter_overrides: Optional[dict] = None,
) -> dict:
    """Build a ``_timeline_meta`` frontmatter dict for writing."""
    meta = dict(TIMELINE_META_DEFAULTS)

    # Derive holon_id from _meta.yaml
    holon_id = None
    try:
        m = load_meta(holon_path)
        holon_id = m.get("holon_id")
    except Exception:
        holon_id = None

    # Count merged sub-holon events
    total_merged = sum(len(e.sub_holon_events) for e in events)

    meta.update({
        "holon_id": holon_id or str(holon_path.name),
        "schema_version": 2,
        "last_compiled_at": datetime.now().strftime("%Y-%m-%d"),
        "compilation_depth": 0,
        "event_count": len(events),
        "sub_holon_sources": [],
        "total_sub_holon_events_merged": total_merged,
        "analytics": analytics,
        "state_machine_bridge": {
            "last_sync_at": None,
            "lesser_cycle_phases_synced": 0,
            "greater_cycle_phases_synced": 0,
        },
    })

    if frontmatter_overrides:
        for key, value in frontmatter_overrides.items():
            if key == "state_machine_bridge" and isinstance(value, dict):
                meta["state_machine_bridge"].update(value)
            elif key == "analytics" and isinstance(value, dict):
                meta["analytics"].update(value)
            else:
                meta[key] = value

    return meta


def compile_timeline_sync(holon_path: Path, *, dry_run: bool = False) -> dict:
    """Sync _TIMELINE.yaml data into ``_meta.yaml`` ``temporal`` block.

    For v2 format files, additionally updates ``_timeline_meta`` in
    _TIMELINE.yaml with fresh analytics, compilation timestamps, and
    state machine bridge fields.  v1 flat files are upgraded to v2 format
    during compilation.

    Derives:
        _meta.yaml ``temporal``:
            - ``timeline_present``  — whether the file exists with ≥1 event
            - ``last_event_date``   — ISO date of the most recent event
            - ``current_era``       — era label of the most recent event (if any)
        _TIMELINE.yaml ``_timeline_meta`` (v2):
            - All 8 frontmatter fields with computed analytics

    Returns a dict of changes made (for preview/dry-run).
    """
    tpath = timeline_path(holon_path)
    raw_data = _load_timeline_raw(holon_path)
    is_v2 = _is_v2_format(raw_data)

    events = read_timeline(holon_path)
    meta = load_meta(holon_path)

    # ── Compute temporal block for _meta.yaml ─────────────────────
    if not events:
        new_temporal = {
            "timeline_present": False,
            "last_event_date": None,
            "current_era": None,
        }
    else:
        sorted_ev = sorted(events, key=lambda e: e.date, reverse=True)
        latest = sorted_ev[0]
        new_temporal = {
            "timeline_present": True,
            "last_event_date": latest.date or None,
            "current_era": latest.era or None,
        }

    old_temporal = meta.get("temporal", {}) or {}
    temporal_changed = old_temporal != new_temporal

    # ── Compute analytics ─────────────────────────────────────────
    analytics = compute_frontmatter_analytics(events)

    # ── Read existing _timeline_meta (if v2) ──────────────────────
    old_timeline_meta = raw_data.get("_timeline_meta", {})

    # Build new _timeline_meta
    new_timeline_meta = _build_timeline_meta(
        holon_path, events, analytics,
        frontmatter_overrides={"compilation_depth": 1},
    )
    timeline_meta_changed = old_timeline_meta != new_timeline_meta

    # ── Apply changes ─────────────────────────────────────────────
    meta_changed = False
    tl_changed = False

    if temporal_changed and not dry_run:
        meta["temporal"] = new_temporal
        write_meta(holon_path, meta)
        meta_changed = True

    if (temporal_changed or timeline_meta_changed or not is_v2) and not dry_run and events:
        # Write/upgrade _TIMELINE.yaml with _timeline_meta + events
        events_dicts = [e.to_dict() for e in events]
        _ensure_event_id(events_dicts)
        write_data = {
            "_timeline_meta": new_timeline_meta,
            "events": events_dicts,
        }
        tmp = tpath.with_suffix(".yaml.tmp")
        with open(tmp, "w") as f:
            yaml.safe_dump(write_data, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
        tmp.replace(tpath)
        tl_changed = True

    changed = temporal_changed or timeline_meta_changed or (events and not is_v2)

    return {
        "changed": bool(changed or meta_changed or tl_changed),
        "changes": {
            "temporal": {"old": old_temporal, "new": new_temporal} if temporal_changed else {},
            "timeline_meta": {"old": old_timeline_meta, "new": new_timeline_meta} if (timeline_meta_changed or not is_v2) else {},
            "format_upgrade": "v1→v2" if (not is_v2 and events) else "",
        },
    }


# ═══════════════════════════════════════════════════════════════
# Compilation — recursive (N-depth sub-holon temporal merging)
# ═══════════════════════════════════════════════════════════════


def compile_timeline_recursive(
    holon_path: Path,
    depth: int = 0,
    *,
    dry_run: bool = False,
) -> dict:
    """Recursively compile timeline for N-depth sub-holon temporal merging.

    When ``depth=0``: behaves identically to :func:`compile_timeline_sync`
    (local-only compilation with no child traversal).

    When ``depth>0``: walks children via ``edges.children`` from the parent's
    ``_meta.yaml``, locates each child holon via :func:`find_holon_by_id`,
    recursively compiles each child at ``depth-1``, reads their
    ``_TIMELINE.yaml`` v2 events, and merges them into the parent timeline
    as ``sub_holon_events`` annotations.  After merging, analytics are
    recomputed on the enriched event set.

    Parameters
    ----------
    holon_path : Path
        Path to the holon directory to compile.
    depth : int
        Recursion depth.  0 = local only.  1 = direct children.  2 = grandchildren, etc.
    dry_run : bool
        If True, preview changes without writing any files (default: False).

    Returns
    -------
    dict
        Report of what was compiled and merged:
        - ``holon_path`` — str path of this holon
        - ``depth`` — recursion depth used
        - ``local_changed`` — whether local timeline changed
        - ``children_compiled`` — list of per-child compilation results
        - ``sub_holon_events_merged`` — total child event references merged
        - ``merge_occurred`` — whether any merge was performed
        - ``child_sources`` — list of child holon IDs that contributed events
    """
    # Step 1 — always run local compilation first
    local_result = compile_timeline_sync(holon_path, dry_run=dry_run)

    # Base case: depth <= 0 means local-only
    if depth <= 0:
        return {
            "holon_path": str(holon_path),
            "depth": 0,
            "local_changed": local_result.get("changed", False),
            "children_compiled": [],
            "sub_holon_events_merged": 0,
            "merge_occurred": False,
            "child_sources": [],
        }

    # Step 2 — discover children via edges.children in _meta.yaml
    meta = load_meta(holon_path)
    edges = meta.get("edges", {}) or {}
    children_map = edges.get("children", {}) or {}

    child_ids: list[str] = []
    for group_key in ("interior", "exterior", "collective"):
        group = children_map.get(group_key, [])
        if isinstance(group, list):
            child_ids.extend(group)

    # Step 3 — recursively compile each child
    children_compiled: list[dict] = []
    all_child_events: dict[str, list[dict]] = {}

    for child_id in child_ids:
        try:
            child_holon = find_holon_by_id(child_id)
            if child_holon is None:
                children_compiled.append({
                    "holon_id": child_id,
                    "status": "not_found",
                })
                continue

            child_path = Path(child_holon.path)

            # Recursively compile this child at depth-1
            child_result = compile_timeline_recursive(
                child_path, depth=depth - 1, dry_run=dry_run,
            )

            # Read the child's events after compilation
            _, child_events = read_timeline_v2(child_path)

            if child_events:
                all_child_events[child_id] = child_events

            children_compiled.append({
                "holon_id": child_id,
                "status": "compiled",
                "event_count": len(child_events),
                "sub_result": {
                    "depth": child_result.get("depth", 0),
                    "local_changed": child_result.get("local_changed", False),
                    "children_compiled_count": len(child_result.get("children_compiled", [])),
                    "sub_holon_events_merged": child_result.get("sub_holon_events_merged", 0),
                },
            })

        except Exception as exc:
            children_compiled.append({
                "holon_id": child_id,
                "status": "error",
                "error": str(exc),
            })

    # Step 4 — merge child events into parent timeline
    total_merged = 0
    merge_occurred = False

    if all_child_events:
        parent_fm, parent_events = read_timeline_v2(holon_path)

        if parent_events or any(all_child_events.values()):
            merged = merge_sub_holon_events(parent_events, all_child_events)
            analytics = compute_frontmatter_analytics(merged)

            total_merged = sum(
                len(e.get("sub_holon_events", []))
                for e in merged
            )

            sub_sources = sorted(
                cid for cid, evts in all_child_events.items() if evts
            )

            if not dry_run:
                overrides = {
                    "compilation_depth": depth,
                    "sub_holon_sources": sub_sources,
                    "total_sub_holon_events_merged": total_merged,
                    "analytics": analytics,
                }
                write_timeline_v2(
                    holon_path, merged,
                    frontmatter_overrides=overrides,
                )

            merge_occurred = bool(merged)

    return {
        "holon_path": str(holon_path),
        "depth": depth,
        "local_changed": local_result.get("changed", False),
        "children_compiled": children_compiled,
        "sub_holon_events_merged": total_merged,
        "merge_occurred": merge_occurred,
        "child_sources": sorted(all_child_events.keys()),
    }


# ═══════════════════════════════════════════════════════════════
# Validation
# ═══════════════════════════════════════════════════════════════

def validate_timeline(holon_path: Path) -> list[tuple[str, str, str]]:
    """Validate _TIMELINE.yaml data fidelity (v1/v2 compatible).

    Returns list of ``(severity, rule, message)`` tuples.
    """
    issues: list[tuple[str, str, str]] = []
    events = read_timeline(holon_path)
    if not events:
        return issues

    seen_dates: dict[str, int] = {}
    for i, ev in enumerate(events):
        # Date format
        if ev.date:
            if not re.match(r'^\d{4}-\d{2}-\d{2}$', ev.date) and not ev.date.startswith('~'):
                issues.append(("error", "timeline-date-format",
                               f"Event {i}: invalid date format {ev.date!r} (expected YYYY-MM-DD)"))

        # Event type
        if ev.event_type not in VALID_EVENT_TYPES:
            issues.append(("warning", "timeline-event-type",
                           f"Event {i}: unknown event_type {ev.event_type!r}"))

        # Significance range (0.0–1.0 scale, no >= 7 legacy bug)
        if not (0.0 <= ev.significance <= 1.0):
            issues.append(("warning", "timeline-significance",
                           f"Event {i}: significance {ev.significance} out of [0.0, 1.0]"))

        # Duplicate date warning
        if ev.date and ev.date in seen_dates:
            prev = seen_dates[ev.date]
            issues.append(("info", "timeline-duplicate-date",
                           f"Event {i}: date {ev.date!r} same as event {prev}"))
        elif ev.date:
            seen_dates[ev.date] = i

        # Validate phase_transition if present
        if ev.phase_transition:
            pt = ev.phase_transition
            if not isinstance(pt, dict):
                issues.append(("warning", "timeline-phase-transition",
                               f"Event {i}: phase_transition must be a dict"))
            else:
                if "from_stage" not in pt or "to_stage" not in pt:
                    issues.append(("warning", "timeline-phase-transition",
                                   f"Event {i}: phase_transition missing from_stage or to_stage"))
                if pt.get("cycle") not in (None, "lesser", "greater"):
                    issues.append(("warning", "timeline-phase-transition",
                                   f"Event {i}: phase_transition.cycle must be 'lesser' or 'greater'"))

        # Validate affected_quadrants if present
        if ev.affected_quadrants:
            valid_qs = {"UL", "UR", "LL", "LR"}
            for q in ev.affected_quadrants:
                if q not in valid_qs:
                    issues.append(("warning", "timeline-quadrant",
                                   f"Event {i}: invalid quadrant {q!r}"))

    # Check _meta.yaml temporal consistency
    meta = load_meta(holon_path)
    temporal = meta.get("temporal", {}) or {}
    if temporal.get("timeline_present") is False and events:
        issues.append(("error", "timeline-meta-desync",
                       "temporal.timeline_present is false but _TIMELINE.yaml has events"))
    if temporal.get("timeline_present") is True and not events:
        issues.append(("error", "timeline-meta-desync",
                       "temporal.timeline_present is true but _TIMELINE.yaml has no events"))

    return issues


def validate_timeline_v2(holon_path: Path) -> list[tuple[str, str, str]]:
    """Validate v2 _TIMELINE.yaml frontmatter consistency.

    Checks:
    - ``holon_id`` in ``_timeline_meta`` matches ``_meta.yaml``
    - ``schema_version >= 2``
    - Analytics block is coherent with actual event data
    - ``event_count`` matches actual event list length
    - All events have sequential 1-based IDs

    Returns list of ``(severity, rule, message)`` tuples.
    """
    issues: list[tuple[str, str, str]] = []
    tpath = timeline_path(holon_path)

    if not tpath.exists():
        return issues  # no timeline to validate — not an error

    data = _load_timeline_raw(holon_path)
    if not data or "_timeline_meta" not in data:
        return issues  # v1 format — skip v2-specific checks

    frontmatter = data.get("_timeline_meta", {})
    events = data.get("events", [])

    # 1. schema_version >= 2
    sv = frontmatter.get("schema_version", 0)
    if sv < 2:
        issues.append(("error", "timeline-v2-schema-version",
                       f"_timeline_meta.schema_version is {sv}, expected >= 2"))

    # 2. holon_id matches _meta.yaml
    fm_id = frontmatter.get("holon_id")
    try:
        meta = load_meta(holon_path)
        meta_id = meta.get("holon_id")
        if fm_id and meta_id and fm_id != meta_id:
            issues.append(("error", "timeline-v2-holon-id",
                           f"_timeline_meta.holon_id {fm_id!r} != _meta.yaml.holon_id {meta_id!r}"))
    except Exception:
        pass

    # 3. event_count matches
    ec = frontmatter.get("event_count", -1)
    actual_count = len(events)
    if ec != actual_count:
        issues.append(("warning", "timeline-v2-event-count",
                       f"_timeline_meta.event_count is {ec} but _TIMELINE.yaml has {actual_count} events"))

    # 4. All events have sequential 1-based IDs
    for i, ev in enumerate(events):
        if not isinstance(ev, dict):
            continue
        eid = ev.get("id")
        if eid is None:
            issues.append(("warning", "timeline-v2-event-id",
                           f"Event {i}: missing 'id' field"))
        elif not isinstance(eid, int) or eid < 1:
            issues.append(("warning", "timeline-v2-event-id",
                           f"Event {i}: invalid id {eid!r}, expected positive integer"))

    # 5. Analytics coherence: crisis_period event_ids should reference real events
    analytics = frontmatter.get("analytics", {})
    all_event_ids = {ev.get("id") for ev in events if isinstance(ev, dict)}
    for cp in analytics.get("crisis_periods", []):
        for eid in cp.get("event_ids", []):
            if eid not in all_event_ids:
                issues.append(("warning", "timeline-v2-crisis-event-id",
                               f"Crisis period {cp.get('label', '?')}: event_id {eid} not found in events"))

    # 6. Days since last compile
    lca = frontmatter.get("last_compiled_at")
    if lca:
        try:
            compiled = datetime.strptime(lca, "%Y-%m-%d")
            days_since = (datetime.now() - compiled).days
            if days_since > 30:
                issues.append(("info", "timeline-v2-stale-compile",
                               f"Timeline last compiled {days_since} days ago ({lca})"))
        except ValueError:
            pass

    return issues


# ═══════════════════════════════════════════════════════════════
# Timeline analysis helpers (preserved from v1)
# ═══════════════════════════════════════════════════════════════

def get_eras(events: list[TimelineEvent]) -> list[dict]:
    """Extract distinct eras from events with date range.

    Returns list of dicts sorted by start date:
    ``{era, start, end, events}``.
    """
    if not events:
        return []
    sorted_ev = sorted(events, key=lambda e: e.date)
    era_map: dict[str, dict] = {}
    for ev in sorted_ev:
        if not ev.era:
            continue
        if ev.era not in era_map:
            era_map[ev.era] = {"era": ev.era, "start": ev.date, "end": ev.date, "events": 0}
        entry = era_map[ev.era]
        entry["start"] = _min_date(entry["start"], ev.date)
        entry["end"] = _max_date(entry["end"], ev.date)
        entry["events"] += 1
    return sorted(era_map.values(), key=lambda e: e["start"])


def get_current_era(events: list[TimelineEvent]) -> str:
    """Return the era label of the most recent event."""
    if not events:
        return ""
    latest = max(events, key=lambda e: e.date)
    return latest.era or ""


def get_last_event_date(events: list[TimelineEvent]) -> Optional[str]:
    """Return the ISO date of the most recent event (or None)."""
    if not events:
        return None
    latest = max(events, key=lambda e: e.date)
    return latest.date


# ═══════════════════════════════════════════════════════════════
# State Machine Bridge — bidirectional sync
# ═══════════════════════════════════════════════════════════════

def timeline_to_state_machine(holon_path: Path) -> dict:
    """Push timeline phase_transition events into the state machine.

    Reads _TIMELINE.yaml v2 events, finds those with ``phase_transition``
    metadata, and calls ``state_machine.transition_phase()`` for each
    transition that hasn't already been recorded in the state machine.

    Returns
    -------
    dict
        ``{"synced": int, "synced_lesser": int, "synced_greater": int, "errors": list}``
    """
    frontmatter, events = read_timeline_v2(holon_path)
    if not events:
        return {"synced": 0, "synced_lesser": 0, "synced_greater": 0, "errors": []}

    try:
        holon_meta = load_meta(holon_path)
    except Exception as exc:
        return {"synced": 0, "synced_lesser": 0, "synced_greater": 0,
                "errors": [f"Failed to load _meta.yaml: {exc}"]}

    lesser_history = state_machine.read_history(holon_path, "lesser")
    greater_history = state_machine.read_history(holon_path, "greater")

    def _already_in_sm(pt: dict) -> bool:
        cycle = pt.get("cycle", "lesser")
        history = lesser_history if cycle == "lesser" else greater_history
        from_stage = pt.get("from_stage", "")
        to_stage = pt.get("to_stage", "")
        return any(
            h.get("from") == from_stage and h.get("to") == to_stage
            for h in history
        )

    synced = 0
    synced_lesser = 0
    synced_greater = 0
    errors = []

    for event in events:
        pt = event.get("phase_transition")
        if not isinstance(pt, dict):
            continue

        cycle = pt.get("cycle", "lesser")
        from_stage = pt.get("from_stage", "")
        to_stage = pt.get("to_stage", "")

        if not to_stage:
            eid = event.get("id", "?")
            errors.append(f"Event {eid}: phase_transition missing to_stage")
            continue

        if _already_in_sm(pt):
            continue

        title = event.get("title", event.get("description", ""))
        reason = f"Timeline sync: from {from_stage} → {to_stage} ({title})"[:200]

        try:
            success, logs = state_machine.transition_phase(
                holon_path,
                holon_meta,
                cycle,
                to_stage,
                reason=reason,
                agent="timeline-bridge",
            )
            if success:
                synced += 1
                if cycle == "lesser":
                    synced_lesser += 1
                else:
                    synced_greater += 1
            else:
                errors.extend(logs)
        except Exception as exc:
            eid = event.get("id", "?")
            errors.append(f"Event {eid}: {exc}")

    return {
        "synced": synced,
        "synced_lesser": synced_lesser,
        "synced_greater": synced_greater,
        "errors": errors,
    }


def state_machine_to_timeline(holon_path: Path) -> dict:
    """Pull state machine phase transitions into _TIMELINE.yaml events.

    Reads ``lesser_cycle.jsonl`` and ``greater_cycle.jsonl`` from the
    state machine history and creates timeline events with
    ``phase_transition`` metadata for any transition that doesn't
    already have a matching event in the timeline.

    Returns
    -------
    dict
        ``{"added": int, "skipped": int}``
    """
    frontmatter, existing_events = read_timeline_v2(holon_path)

    existing_transitions: set[tuple[str, str, str]] = set()
    for ev in existing_events:
        pt = ev.get("phase_transition")
        if isinstance(pt, dict):
            existing_transitions.add((
                pt.get("from_stage", ""),
                pt.get("to_stage", ""),
                pt.get("cycle", "lesser"),
            ))

    added_lesser = 0
    added_greater = 0
    skipped = 0

    for cycle in ("lesser", "greater"):
        history = state_machine.read_history(holon_path, cycle)
        for entry in history:
            from_phase = entry.get("from", "")
            to_phase = entry.get("to", "")

            if not to_phase:
                skipped += 1
                continue

            key = (from_phase, to_phase, cycle)
            if key in existing_transitions:
                skipped += 1
                continue

            ts = entry.get("ts", "")
            date_str = (
                ts[:10]
                if isinstance(ts, str) and len(ts) >= 10
                else datetime.now().strftime("%Y-%m-%d")
            )
            reason = entry.get("reason", "")

            title = f"{cycle.capitalize()} cycle: {from_phase} → {to_phase}"
            desc = reason or f"Phase transition in {cycle} cycle from {from_phase} to {to_phase}"

            new_event = {
                "date": date_str,
                "title": title,
                "description": desc,
                "event_type": "phase_transition",
                "era": "",
                "significance": 0.7,
                "phase_transition": {
                    "from_stage": from_phase,
                    "to_stage": to_phase,
                    "cycle": cycle,
                },
            }
            existing_events.append(new_event)
            existing_transitions.add(key)

            if cycle == "lesser":
                added_lesser += 1
            else:
                added_greater += 1

    added = added_lesser + added_greater
    if added > 0:
        bridge = dict(frontmatter.get("state_machine_bridge", {}))
        bridge.update({
            "last_sync_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "lesser_cycle_phases_synced": (
                bridge.get("lesser_cycle_phases_synced", 0) + added_lesser
            ),
            "greater_cycle_phases_synced": (
                bridge.get("greater_cycle_phases_synced", 0) + added_greater
            ),
        })
        write_timeline_v2(
            holon_path,
            existing_events,
            frontmatter_overrides={"state_machine_bridge": bridge},
        )

    return {"added": added, "skipped": skipped}


def sync_timeline_state_machine(holon_path: Path) -> dict:
    """Bidirectional sync between _TIMELINE.yaml and the state machine.

    1. Pushes timeline phase_transition events ──> state machine
    2. Pulls state machine phase transitions ──> _TIMELINE.yaml events
    3. Updates ``_timeline_meta.state_machine_bridge`` with cumulative
       sync counts and a timestamp.

    Returns
    -------
    dict
        ``{"timeline_to_sm": dict, "sm_to_timeline": dict}``
    """
    tl_to_sm = timeline_to_state_machine(holon_path)
    sm_to_tl = state_machine_to_timeline(holon_path)

    # Re-read events to get updated frontmatter after sm_to_tl write
    frontmatter, events = read_timeline_v2(holon_path)

    bridge = dict(frontmatter.get("state_machine_bridge", {}))
    bridge["last_sync_at"] = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    bridge["lesser_cycle_phases_synced"] = (
        bridge.get("lesser_cycle_phases_synced", 0)
        + tl_to_sm.get("synced_lesser", 0)
    )
    bridge["greater_cycle_phases_synced"] = (
        bridge.get("greater_cycle_phases_synced", 0)
        + tl_to_sm.get("synced_greater", 0)
    )

    if events:
        write_timeline_v2(
            holon_path,
            events,
            frontmatter_overrides={"state_machine_bridge": bridge},
        )

    return {
        "timeline_to_sm": tl_to_sm,
        "sm_to_timeline": sm_to_tl,
    }
