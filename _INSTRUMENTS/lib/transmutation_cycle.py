"""Transmutation cycle — 7-step catalyst processing pipeline.

Implements the Catalyst → Experience transmutation cycle as described in the
Universal Evolutionary Protocol (docs/06.3_Universal_Evolutionary_Protocol.md).

Each step transforms catalyst (raw environmental input) into progressively
more integrated experience, ultimately modifying the holon's contact boundary
and altering future catalyst ingestion patterns.

The 7 Steps
------------
1. **Penetration** — holon boundary opens; catalyst enters the Matrix
2. **Fermentation** — incubation; raw catalyst breaks down into base elements
3. **Disaggregation** — dissolved assumptions; sub-structures disintegrate
4. **Configural-Scanning** — recombination of fragments into new patterns
5. **Synthesis-Reconfiguration** — trial patterns consolidate into stable form
6. **Metabolization-Integration** — new structure assimilated into the Matrix
7. **Re-Emergence-Novel-Expression** — novel behavior / insight expressed

Storage per holon:
  _Transmutation_History/
    _current.yaml          latest transmutation state snapshot
    transmutation_log.jsonl  append-only log of step transitions and catalyst entries

Drive involvement at each step
-------------------------------
Step 1 (Penetration):  Agency opens boundary; Communion invites
Step 2 (Fermentation):  Agency holds form; Communion breaks down
Step 3 (Disaggregation): Eros ascends to release; Agape descends to hold
Step 4 (Configural-Scanning): Eros reaches for new patterns; Agape anchors
Step 5 (Synthesis):  Communion integrates; Agency consolidates
Step 6 (Metabolization):  Agape embraces; Agency absorbs
Step 7 (Re-Emergence):  Eros expresses; Communion shares
"""

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import yaml


# ── Transmutation steps ────────────────────────────────────────────────────

TRANSMUTATION_STEPS = [
    "penetration",
    "fermentation",
    "disaggregation",
    "configural_scanning",
    "synthesis_reconfiguration",
    "metabolization_integration",
    "re_emergence_novel_expression",
]

# Valid forward transitions; each step can regress to the previous
TRANSMUTATION_TRANSITIONS: dict[str, list[str]] = {
    "penetration":                     ["fermentation"],
    "fermentation":                    ["disaggregation", "penetration"],
    "disaggregation":                  ["configural_scanning", "fermentation"],
    "configural_scanning":             ["synthesis_reconfiguration", "disaggregation"],
    "synthesis_reconfiguration":       ["metabolization_integration", "configural_scanning"],
    "metabolization_integration":      ["re_emergence_novel_expression", "synthesis_reconfiguration"],
    "re_emergence_novel_expression":   [],  # terminal — cycle completes
}

# Drive signatures: which drives are primary at each step
DRIVE_SIGNATURES: dict[str, list[str]] = {
    "penetration":                     ["agency", "communion"],
    "fermentation":                    ["agency", "communion"],
    "disaggregation":                  ["eros", "agape"],
    "configural_scanning":             ["eros", "agape"],
    "synthesis_reconfiguration":       ["communion", "agency"],
    "metabolization_integration":      ["agape", "agency"],
    "re_emergence_novel_expression":   ["eros", "communion"],
}


# ── Precondition checks ────────────────────────────────────────────────────

def _check_preconditions(
    holon_meta: dict,
    catalyst_entry: Optional[dict] = None,
) -> list[str]:
    """Return list of unmet precondition strings (empty = ok to begin cycle)."""
    errors = []

    md = holon_meta.get("metabolic_dynamics", {})
    cb = md.get("contact_boundary", {})
    dist = cb.get("distortion_mode", "undetermined")

    # Cannot start a transmutation cycle if boundary is severely distorted
    if dist == "isolation":
        errors.append(
            "Cannot initiate transmutation: contact_boundary distortion_mode is 'isolation', "
            "holon is closed to catalyst"
        )
    if dist == "confluence":
        errors.append(
            "Cannot initiate transmutation: contact_boundary distortion_mode is 'confluence', "
            "holon lacks boundary integrity for processing"
        )

    # Catalyst must be registered if provided
    if catalyst_entry is not None:
        if "catalyst_id" not in catalyst_entry:
            errors.append("Catalyst entry missing required 'catalyst_id'")
        if "description" not in catalyst_entry:
            errors.append("Catalyst entry missing required 'description'")

    return errors


# ── Storage helpers ────────────────────────────────────────────────────────

def _transmutation_dir(holon_path: Path) -> Path:
    return holon_path / "_Transmutation_History"


def get_current_transmutation_state(holon_path: Path) -> dict:
    """Read _current.yaml from _Transmutation_History/. Returns defaults."""
    current_file = _transmutation_dir(holon_path) / "_current.yaml"
    if current_file.exists():
        try:
            data = yaml.safe_load(current_file.read_text(encoding="utf-8")) or {}
            return data
        except Exception:
            pass
    return {
        "cycle_active": False,
        "current_step": None,
        "catalyst_id": None,
        "cycle_started_at": None,
        "completed_cycles": 0,
    }


def _write_current(holon_path: Path, state: dict) -> None:
    sd = _transmutation_dir(holon_path)
    sd.mkdir(exist_ok=True)
    current_file = sd / "_current.yaml"
    tmp = current_file.with_suffix(".yaml.tmp")
    tmp.write_text(yaml.dump(state, default_flow_style=False, allow_unicode=True), encoding="utf-8")
    tmp.replace(current_file)


def _append_event(holon_path: Path, event: dict) -> None:
    sd = _transmutation_dir(holon_path)
    sd.mkdir(exist_ok=True)
    log_file = sd / "transmutation_log.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(event, default=str) + "\n")


def read_transmutation_history(holon_path: Path) -> list[dict]:
    """Read all transmutation events from a holon's log."""
    log_file = _transmutation_dir(holon_path) / "transmutation_log.jsonl"
    if not log_file.exists():
        return []
    events = []
    for line in log_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return events


# ── Catalyst processing helpers ─────────────────────────────────────────────

def _compute_step_drive_alignment(step: str, drives: dict) -> float:
    """Compute how well current drive configuration matches the step's signature.

    Returns a score 0.0–1.0 (1.0 = perfect alignment).
    """
    expected = DRIVE_SIGNATURES.get(step, [])
    if not expected:
        return 1.0

    # Extract drive momentum/balance indicators
    agency_dominant = drives.get("agency_communion_balance", "") in ("agency_dominant",)
    eros_active = drives.get("eros_agape_balance", "") in ("ascending_dominant",)
    communion_dominant = drives.get("agency_communion_balance", "") in ("communion_dominant",)
    agape_active = drives.get("eros_agape_balance", "") in ("descending_dominant",)

    alignment_map = {
        "agency": agency_dominant,
        "communion": communion_dominant,
        "eros": eros_active,
        "agape": agape_active,
    }

    matches = sum(1 for d in expected if alignment_map.get(d, False))
    return matches / len(expected) if expected else 0.0


def estimate_catalyst_intake_rate(holon_meta: dict) -> float:
    """Estimate the catalyst ingestion rate from metabolic dynamics metadata.

    Returns a float 0.0–1.0 where 1.0 means maximum intake capacity.
    """
    md = holon_meta.get("metabolic_dynamics", {})
    ei = md.get("environmental_inputs", {})
    rate = ei.get("catalyst_ingestion_rate", "undetermined")
    if rate == "undetermined":
        return 0.5
    try:
        rate = float(rate)
    except (TypeError, ValueError):
        return 0.5
    return max(0.0, min(1.0, rate))


def estimate_processing_quality(holon_meta: dict) -> float:
    """Estimate the quality of catalyst processing from metabolic dynamics.

    Returns a float 0.0–1.0 where 1.0 means maximum processing fidelity.
    """
    md = holon_meta.get("metabolic_dynamics", {})
    ei = md.get("environmental_inputs", {})
    quality = ei.get("processing_quality", "undetermined")
    if quality == "undetermined":
        return 0.5
    try:
        quality = float(quality)
    except (TypeError, ValueError):
        return 0.5
    return max(0.0, min(1.0, quality))


# ── Core cycle operations ───────────────────────────────────────────────────

def begin_cycle(
    holon_path: Path,
    holon_meta: dict,
    catalyst_entry: Optional[dict] = None,
    agent: str = "holos-cli",
    dry_run: bool = False,
) -> tuple[bool, list[str], Optional[str]]:
    """Begin a new transmutation cycle for a holon.

    Returns (success, log_messages, catalyst_id).
    A unique catalyst_id is auto-generated if not provided.
    """
    logs = []
    current = get_current_transmutation_state(holon_path)

    if current.get("cycle_active"):
        return False, ["A transmutation cycle is already active"], None

    errors = _check_preconditions(holon_meta, catalyst_entry)
    if errors:
        return False, errors, None

    catalyst_id = (
        catalyst_entry.get("catalyst_id")
        if catalyst_entry and "catalyst_id" in catalyst_entry
        else str(uuid.uuid4())
    )

    event = {
        "ts": datetime.now(tz=timezone.utc).isoformat(),
        "type": "cycle_begin",
        "catalyst_id": catalyst_id,
        "catalyst_description": (catalyst_entry or {}).get("description", ""),
        "source_quadrant": (catalyst_entry or {}).get("source_quadrant", "undetermined"),
        "agent": agent,
    }
    logs.append(f"Transmutation cycle started — catalyst {catalyst_id}")
    if catalyst_entry:
        logs.append(f"  Description: {catalyst_entry.get('description', '')}")

    if not dry_run:
        current["cycle_active"] = True
        current["current_step"] = TRANSMUTATION_STEPS[0]
        current["catalyst_id"] = catalyst_id
        current["cycle_started_at"] = event["ts"]
        current["updated_at"] = event["ts"]
        _write_current(holon_path, current)
        _append_event(holon_path, event)

    return True, logs, catalyst_id


def advance_step(
    holon_path: Path,
    holon_meta: dict,
    reason: str = "",
    agent: str = "holos-cli",
    dry_run: bool = False,
) -> tuple[bool, list[str], Optional[str]]:
    """Advance the transmutation cycle to the next step.

    Returns (success, log_messages, new_step).
    """
    logs = []
    current = get_current_transmutation_state(holon_path)

    if not current.get("cycle_active"):
        return False, ["No active transmutation cycle to advance"], None

    current_step = current.get("current_step")
    if current_step is None:
        return False, ["Current step is None; cannot advance"], None

    # Determine next step
    allowed = TRANSMUTATION_TRANSITIONS.get(current_step, [])
    if not allowed:
        return False, [
            f"Step '{current_step}' has no forward transitions. "
            f"Use complete_cycle() to finalize."
        ], None

    next_step = allowed[0]  # first entry is always the forward transition

    # Compute drive alignment for diagnostic purposes
    dd = holon_meta.get("drives_and_shadows", {}).get("drives", {})
    alignment = _compute_step_drive_alignment(next_step, dd)

    # Determine step quality based on processing_quality
    quality = estimate_processing_quality(holon_meta)

    event = {
        "ts": datetime.now(tz=timezone.utc).isoformat(),
        "type": "step_advance",
        "from_step": current_step,
        "to_step": next_step,
        "drive_alignment": round(alignment, 3),
        "processing_quality": round(quality, 3),
        "catalyst_id": current.get("catalyst_id"),
        "reason": reason,
        "agent": agent,
    }
    logs.append(f"Transmutation: {current_step} → {next_step}")
    logs.append(f"  Drive alignment: {alignment:.2f}, quality: {quality:.2f}")
    if reason:
        logs.append(f"  Reason: {reason}")

    if not dry_run:
        current["current_step"] = next_step
        current["updated_at"] = event["ts"]
        _write_current(holon_path, current)
        _append_event(holon_path, event)

    return True, logs, next_step


def regress_step(
    holon_path: Path,
    reason: str = "",
    agent: str = "holos-cli",
    dry_run: bool = False,
) -> tuple[bool, list[str], Optional[str]]:
    """Regress the transmutation cycle to the previous step.

    Returns (success, log_messages, new_step).
    """
    logs = []
    current = get_current_transmutation_state(holon_path)

    if not current.get("cycle_active"):
        return False, ["No active transmutation cycle to regress"], None

    current_step = current.get("current_step")
    if current_step is None:
        return False, ["Current step is None; cannot regress"], None

    # The regression target is the second entry in the allowed transitions
    allowed = TRANSMUTATION_TRANSITIONS.get(current_step, [])
    if len(allowed) < 2:
        return False, [
            f"Step '{current_step}' has no regression path. "
            f"Cannot regress further."
        ], None

    prev_step = allowed[1]

    event = {
        "ts": datetime.now(tz=timezone.utc).isoformat(),
        "type": "step_regress",
        "from_step": current_step,
        "to_step": prev_step,
        "catalyst_id": current.get("catalyst_id"),
        "reason": reason,
        "agent": agent,
    }
    logs.append(f"Transmutation regression: {current_step} → {prev_step}")
    if reason:
        logs.append(f"  Reason: {reason}")

    if not dry_run:
        current["current_step"] = prev_step
        current["updated_at"] = event["ts"]
        _write_current(holon_path, current)
        _append_event(holon_path, event)

    return True, logs, prev_step


def complete_cycle(
    holon_path: Path,
    outcome: str = "integrated",
    notes: str = "",
    agent: str = "holos-cli",
    dry_run: bool = False,
) -> tuple[bool, list[str]]:
    """Complete the active transmutation cycle.

    Parameters
    ----------
    outcome:
        One of 'integrated', 'bypassed', 'rejected', 'partial'.
    notes:
        Free-text notes about the cycle outcome.
    """
    logs = []
    current = get_current_transmutation_state(holon_path)

    if not current.get("cycle_active"):
        return False, ["No active transmutation cycle to complete"]

    if outcome not in ("integrated", "bypassed", "rejected", "partial"):
        return False, [
            f"Unknown outcome '{outcome}'. "
            f"Must be one of: integrated, bypassed, rejected, partial"
        ]

    current_step = current.get("current_step")
    completed_cycles = current.get("completed_cycles", 0) + 1

    event = {
        "ts": datetime.now(tz=timezone.utc).isoformat(),
        "type": "cycle_complete",
        "catalyst_id": current.get("catalyst_id"),
        "final_step": current_step,
        "outcome": outcome,
        "completed_cycles": completed_cycles,
        "notes": notes,
        "agent": agent,
    }
    logs.append(f"Transmutation cycle complete — outcome: {outcome}")
    logs.append(f"  Final step: {current_step}, total completed: {completed_cycles}")
    if notes:
        logs.append(f"  Notes: {notes}")

    if not dry_run:
        current["cycle_active"] = False
        current["current_step"] = None
        current["catalyst_id"] = None
        current["completed_cycles"] = completed_cycles
        current["last_outcome"] = outcome
        current["updated_at"] = event["ts"]
        _write_current(holon_path, current)
        _append_event(holon_path, event)

    return True, logs


# ── Query helpers ───────────────────────────────────────────────────────────

def get_active_cycles(holons) -> list[dict]:
    """Return list of holons currently in an active transmutation cycle."""
    from .holon import Holon
    active = []
    for h in holons:
        state = get_current_transmutation_state(h.path)
        if state.get("cycle_active"):
            active.append({
                "holon_id": h.holon_id,
                "current_step": state.get("current_step"),
                "catalyst_id": state.get("catalyst_id"),
                "cycle_started_at": state.get("cycle_started_at"),
            })
    return active


def find_by_transmutation_step(holons, step: str) -> list:
    """Filter holons currently at a specific transmutation step."""
    if step not in TRANSMUTATION_STEPS:
        return []
    from .holon import Holon
    result = []
    for h in holons:
        state = get_current_transmutation_state(h.path)
        if state.get("cycle_active") and state.get("current_step") == step:
            result.append(h)
    return result


def get_transmutation_summary(holon_path: Path) -> dict[str, Any]:
    """Return a summary of transmutation activity for a holon."""
    state = get_current_transmutation_state(holon_path)
    history = read_transmutation_history(holon_path)

    completed = sum(1 for e in history if e.get("type") == "cycle_complete")
    outcomes = {}
    for e in history:
        if e.get("type") == "cycle_complete":
            o = e.get("outcome", "unknown")
            outcomes[o] = outcomes.get(o, 0) + 1

    return {
        "cycle_active": state.get("cycle_active", False),
        "current_step": state.get("current_step"),
        "catalyst_id": state.get("catalyst_id"),
        "total_completed_cycles": state.get("completed_cycles", 0),
        "completed_in_history": completed,
        "outcome_breakdown": outcomes,
        "total_events": len(history),
    }


# ── Init helper ─────────────────────────────────────────────────────────────

def init_transmutation_history(holon_path: Path) -> None:
    """Create _Transmutation_History/ with default state if not present."""
    sd = _transmutation_dir(holon_path)
    sd.mkdir(exist_ok=True)
    current_file = sd / "_current.yaml"
    if not current_file.exists():
        _write_current(holon_path, {
            "cycle_active": False,
            "current_step": None,
            "catalyst_id": None,
            "cycle_started_at": None,
            "completed_cycles": 0,
            "created_at": datetime.now(tz=timezone.utc).isoformat(),
        })
