"""Temporal query layer for holon timeline data.

Provides snapshot, range, and trend analysis queries over ``_TIMELINE.yaml``
data, built on top of :func:`timeline.read_timeline_v2`.

Every function accepts a ``holon_path`` (``Path`` to the holon directory) and
returns structured dicts (never modifies the timeline file).

Design
------
- **Read-only**: no file writes, no side effects.
- **Graceful degradation**: missing or empty ``_TIMELINE.yaml`` returns
  sensible empty/zero results — never raises.
- **ISO date comparison**: all date filtering uses lexicographic string
  comparison on ``YYYY-MM-DD`` strings, which is order-preserving.
- **Plain dicts**: works directly with the dicts returned by
  ``read_timeline_v2``, not ``TimelineEvent`` objects (no dataclass overhead
  for queries).
"""

from pathlib import Path
from typing import Any

from .timeline import read_timeline_v2


# ═══════════════════════════════════════════════════════════════
# Snapshot
# ═══════════════════════════════════════════════════════════════

def at_time(holon_path: Path, target_date: str) -> dict[str, Any]:
    """Return a snapshot of the holon's timeline at a point in time.

    Filters all events with ``date <= target_date`` and returns summary
    statistics for the state of the holon at that moment.

    Parameters
    ----------
    holon_path : Path
        Path to the holon directory (containing ``_TIMELINE.yaml``).
    target_date : str
        ISO date string (``YYYY-MM-DD``) for the snapshot point.

    Returns
    -------
    dict
        Keys:
        - ``date`` — the target date (echoed back)
        - ``event_count`` — number of events on or before the target date
        - ``events`` — filtered event dicts (sorted chronologically)
        - ``current_era`` — era label of the most recent event, or ``None``
        - ``event_density_so_far`` — events-per-year over the span of the
          filtered events (``0.0`` if fewer than 2 dated events)
    """
    _, events = read_timeline_v2(holon_path)

    # Filter to events on or before target_date
    filtered = [e for e in events if e.get("date") and e["date"] <= target_date]
    filtered.sort(key=lambda e: e.get("date") or "")

    # Current era: era of the most recent event in the snapshot
    current_era: str | None = None
    if filtered:
        last = filtered[-1]
        current_era = last.get("era") or None

    # Event density: events per year of coverage within the snapshot
    event_density_so_far = 0.0
    if len(filtered) >= 2:
        try:
            start = filtered[0].get("date", "")
            end = filtered[-1].get("date", "")
            if start and end:
                start_year = int(start[:4])
                end_year = int(end[:4])
                span = max(float(end_year - start_year), 1.0)
                event_density_so_far = round(len(filtered) / span, 4)
        except (ValueError, IndexError):
            event_density_so_far = 0.0
    elif len(filtered) == 1:
        event_density_so_far = 1.0

    return {
        "date": target_date,
        "event_count": len(filtered),
        "events": filtered,
        "current_era": current_era,
        "event_density_so_far": event_density_so_far,
    }


# ═══════════════════════════════════════════════════════════════
# Range query
# ═══════════════════════════════════════════════════════════════

def during_range(
    holon_path: Path,
    start_date: str,
    end_date: str,
) -> list[dict[str, Any]]:
    """Return all events within a date range (inclusive), sorted chronologically.

    Parameters
    ----------
    holon_path : Path
        Path to the holon directory.
    start_date : str
        ISO start date (``YYYY-MM-DD``), inclusive.
    end_date : str
        ISO end date (``YYYY-MM-DD``), inclusive.

    Returns
    -------
    list[dict]
        Chronologically sorted event dicts whose ``date`` falls within
        ``[start_date, end_date]``.  Empty list if no events match or
        the timeline is missing.
    """
    _, events = read_timeline_v2(holon_path)

    filtered = [
        e
        for e in events
        if e.get("date") and start_date <= e["date"] <= end_date
    ]
    filtered.sort(key=lambda e: e.get("date") or "")
    return filtered


# ═══════════════════════════════════════════════════════════════
# Evolution vector
# ═══════════════════════════════════════════════════════════════

def evolution_vector(
    holon_path: Path,
    start_date: str,
    end_date: str,
) -> dict[str, Any]:
    """Analyze events in a period for development trends.

    Examines all events within ``[start_date, end_date]`` and produces a
    structured summary of the holon's evolution over that window: which
    phase transitions occurred, how events break down by type, and a
    plain-text trend summary.

    Parameters
    ----------
    holon_path : Path
        Path to the holon directory.
    start_date : str
        ISO start date (inclusive).
    end_date : str
        ISO end date (inclusive).

    Returns
    -------
    dict
        Keys:
        - ``start`` — start date (echoed back)
        - ``end`` — end date (echoed back)
        - ``event_count`` — number of events in the window
        - ``phase_transitions`` — list of events that have a
          ``phase_transition`` dict populated
        - ``shifts`` — list of ``{"event_type": str, "count": int}``
          entries sorted by count descending
        - ``trend_summary`` — auto-generated plain-text summary
    """
    _, events = read_timeline_v2(holon_path)

    # Filter to date window
    window_events = [
        e
        for e in events
        if e.get("date") and start_date <= e["date"] <= end_date
    ]

    # Phase transitions
    phase_transitions = [
        e for e in window_events if e.get("phase_transition") is not None
    ]

    # Shifts: count by event_type
    type_counts: dict[str, int] = {}
    for e in window_events:
        et = e.get("event_type", "other")
        type_counts[et] = type_counts.get(et, 0) + 1

    shifts = sorted(
        [{"event_type": k, "count": v} for k, v in type_counts.items()],
        key=lambda x: x["count"],
        reverse=True,
    )

    # Auto-generate trend summary
    trend_summary = _build_trend_summary(window_events, phase_transitions, shifts)

    return {
        "start": start_date,
        "end": end_date,
        "event_count": len(window_events),
        "phase_transitions": phase_transitions,
        "shifts": shifts,
        "trend_summary": trend_summary,
    }


def _build_trend_summary(
    events: list[dict],
    phase_transitions: list[dict],
    shifts: list[dict],
) -> str:
    """Generate a readable trend summary from the evolution data."""
    parts: list[str] = []

    total = len(events)
    if total == 0:
        return "No events recorded in this period."

    parts.append(f"{total} event(s) recorded between the given dates.")

    if phase_transitions:
        labels = []
        for pt_ev in phase_transitions:
            pt = pt_ev.get("phase_transition", {}) or {}
            from_stage = pt.get("from_stage", "?")
            to_stage = pt.get("to_stage", "?")
            title = pt_ev.get("title", "Untitled")
            labels.append(f"\"{title}\" ({from_stage} → {to_stage})")
        if labels:
            parts.append(f"Phase transition(s): {'; '.join(labels)}.")

    # Dominant event type
    if shifts:
        top = shifts[0]
        pct = round(top["count"] / total * 100)
        parts.append(
            f"Dominant type: {top['event_type']} ({top['count']}/{total}, {pct}%)."
        )

    return " ".join(parts)
