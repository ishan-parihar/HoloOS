"""Timeline event data model, I/O, and compilation for _TIMELINE.yaml.

Every holon may carry a ``_TIMELINE.yaml`` with a chronological sequence of
notable events.  The ``temporal`` block in ``_meta.yaml`` serves as a lightweight
index into this file — it does **not** duplicate the events.

Design principles
-----------------
- **YAML-native**: events live in ``_TIMELINE.yaml``, not SQLite.
- **Lightweight metadata**: ``_meta.yaml`` ``temporal`` block is derived from the
  timeline file and kept in sync by ``compile_timeline_sync()``.
- **Optional**: a holon with zero events simply has no ``_TIMELINE.yaml`` and
  ``temporal.timeline_present`` is ``false``.
"""

import copy
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Optional

import yaml

from .holon import load_meta, write_meta


# ═══════════════════════════════════════════════════════════════
# Data model
# ═══════════════════════════════════════════════════════════════

VALID_EVENT_TYPES = {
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
}


@dataclass
class TimelineEvent:
    """A single dated event in a holon's timeline."""

    date: str                       # ISO 8601 date (e.g. "1947-08-15")
    title: str                      # Short headline
    description: str = ""           # Longer narrative
    era: str = ""                   # Era/epoch label (e.g. "post-colonial")
    event_type: str = "other"       # One of VALID_EVENT_TYPES
    significance: float = 0.5       # 0.0–1.0 importance score
    sources: list = field(default_factory=list)  # Evidence file paths or URLs

    def __post_init__(self):
        if self.event_type not in VALID_EVENT_TYPES:
            raise ValueError(f"Invalid event_type: {self.event_type!r}. "
                             f"Must be one of: {sorted(VALID_EVENT_TYPES)}")

    @classmethod
    def from_dict(cls, d: dict) -> "TimelineEvent":
        return cls(
            date=d.get("date", ""),
            title=d.get("title", ""),
            description=d.get("description", ""),
            era=d.get("era", ""),
            event_type=d.get("event_type", "other"),
            significance=d.get("significance", 0.5),
            sources=d.get("sources", []),
        )

    def to_dict(self) -> dict:
        return {k: v for k, v in asdict(self).items() if v}


# ═══════════════════════════════════════════════════════════════
# I/O
# ═══════════════════════════════════════════════════════════════

TIMELINE_FILENAME = "_TIMELINE.yaml"


def timeline_path(holon_path: Path) -> Path:
    return holon_path / TIMELINE_FILENAME


def read_timeline(holon_path: Path) -> list[TimelineEvent]:
    """Read _TIMELINE.yaml and return its events (empty list if missing/invalid)."""
    tpath = timeline_path(holon_path)
    if not tpath.exists():
        return []
    try:
        with open(tpath) as f:
            data = yaml.safe_load(f) or {}
        events_raw = data.get("events", [])
        return [TimelineEvent.from_dict(e) for e in events_raw if isinstance(e, dict)]
    except (yaml.YAMLError, Exception):
        return []


def write_timeline(holon_path: Path, events: list[TimelineEvent]) -> None:
    """Write events to _TIMELINE.yaml (sorted by date)."""
    tpath = timeline_path(holon_path)
    sorted_events = sorted(events, key=lambda e: e.date)
    data = {"events": [e.to_dict() for e in sorted_events]}
    tmp = tpath.with_suffix(".yaml.tmp")
    with open(tmp, "w") as f:
        yaml.safe_dump(data, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
    tmp.replace(tpath)


# ═══════════════════════════════════════════════════════════════
# Compilation — sync _TIMELINE.yaml → _meta.yaml temporal block
# ═══════════════════════════════════════════════════════════════

def compile_timeline_sync(holon_path: Path, *, dry_run: bool = False) -> dict:
    """Sync _TIMELINE.yaml data into _meta.yaml ``temporal`` block.

    Derives:
        ``temporal.timeline_present`` — whether the file exists with ≥1 event
        ``temporal.last_event_date`` — ISO date of the most recent event
        ``temporal.current_era`` — era label of the most recent event (if any)

    Returns a dict of changes made (for preview/dry-run).
    """
    events = read_timeline(holon_path)
    meta = load_meta(holon_path)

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
            "last_event_date": latest.date,
            "current_era": latest.era or None,
        }

    old_temporal = meta.get("temporal", {}) or {}
    if old_temporal == new_temporal:
        return {"changed": False, "changes": {}}

    if not dry_run:
        meta["temporal"] = new_temporal
        write_meta(holon_path, meta)

    return {
        "changed": True,
        "changes": {
            "temporal": {"old": old_temporal, "new": new_temporal},
        },
    }


def validate_timeline(holon_path: Path) -> list[tuple[str, str, str]]:
    """Validate _TIMELINE.yaml data fidelity.

    Returns list of (severity, rule, message).
    """
    issues = []
    events = read_timeline(holon_path)
    if not events:
        return issues

    seen_dates = {}
    for i, ev in enumerate(events):
        # Date format
        try:
            datetime.strptime(ev.date, "%Y-%m-%d")
        except ValueError:
            issues.append(("error", "timeline-date-format",
                           f"Event {i}: invalid date format {ev.date!r} (expected YYYY-MM-DD)"))

        # Event type
        if ev.event_type not in VALID_EVENT_TYPES:
            issues.append(("warning", "timeline-event-type",
                           f"Event {i}: unknown event_type {ev.event_type!r}"))

        # Significance range
        if not (0.0 <= ev.significance <= 1.0):
            issues.append(("warning", "timeline-significance",
                           f"Event {i}: significance {ev.significance} out of [0.0, 1.0]"))

        # Duplicate date warning
        if ev.date in seen_dates:
            prev = seen_dates[ev.date]
            issues.append(("info", "timeline-duplicate-date",
                           f"Event {i}: date {ev.date!r} same as event {prev}"))
        else:
            seen_dates[ev.date] = i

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


# ═══════════════════════════════════════════════════════════════
# Timeline analysis helpers
# ═══════════════════════════════════════════════════════════════

def get_eras(events: list[TimelineEvent]) -> list[dict]:
    """Extract distinct eras from events with date range."""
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
        entry["start"] = min(entry["start"], ev.date)
        entry["end"] = max(entry["end"], ev.date)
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
