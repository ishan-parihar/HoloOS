"""Holon state machine — lesser and greater cycle phase tracking.

Storage per holon:
  _State_History/
    lesser_cycle.jsonl     append-only state-transition events
    greater_cycle.jsonl    append-only state-transition events
    _current.yaml          latest state snapshot for fast reads

Phase graphs define the valid transitions for each cycle.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import yaml


# ── Phase definitions ─────────────────────────────────────────────────────────

LESSER_PHASES = [
    "dormant",
    "ingesting",
    "processing-skewed",
    "processing-integrated",
    "integrating",
    "quiescent",
]

GREATER_PHASES = [
    "significator-forming",
    "significator-stable",
    "transformation-pre-crucible",
    "transformation-crucible",
    "transformation-reintegration",
    "great-way-aligned",
    "great-way-friction",
    "choice-polarizing",
    "choice-locked",
]

# Valid forward transitions (directed graph); None = any target allowed from source
LESSER_TRANSITIONS: dict[str, list[str]] = {
    "dormant":                 ["ingesting"],
    "ingesting":               ["processing-skewed", "processing-integrated", "dormant"],
    "processing-skewed":       ["integrating", "ingesting"],
    "processing-integrated":   ["integrating"],
    "integrating":             ["quiescent", "processing-skewed"],
    "quiescent":               ["dormant", "ingesting"],
}

GREATER_TRANSITIONS: dict[str, list[str]] = {
    "significator-forming":        ["significator-stable"],
    "significator-stable":         ["transformation-pre-crucible", "significator-forming"],
    "transformation-pre-crucible": ["transformation-crucible", "significator-stable"],
    "transformation-crucible":     ["transformation-reintegration"],
    "transformation-reintegration":["great-way-aligned", "great-way-friction"],
    "great-way-aligned":           ["choice-polarizing", "transformation-pre-crucible"],
    "great-way-friction":          ["transformation-pre-crucible", "great-way-aligned"],
    "choice-polarizing":           ["choice-locked", "great-way-aligned"],
    "choice-locked":               ["significator-forming"],   # full cycle completion
}


# ── Validation guards ─────────────────────────────────────────────────────────

def _check_preconditions(
    holon_meta: dict,
    cycle: str,
    to_phase: str,
) -> list[str]:
    """Return list of unmet precondition strings (empty = ok to proceed)."""
    errors = []

    if cycle == "greater":
        if to_phase == "transformation-crucible":
            from . import meta_compat as mc
            t = mc.transformation(holon_meta)
            intensity = t.get("crucible_intensity", "undetermined")
            if intensity not in ("moderate", "acute"):
                errors.append(
                    f"Cannot enter transformation-crucible: crucible_intensity must be "
                    f"'moderate' or 'acute' (got '{intensity}')"
                )

        if to_phase == "choice-locked":
            from . import meta_compat as mc
            cp = mc.choice_polarity(holon_meta)
            ratio = cp.get("crystallization_ratio", 0.0)
            if ratio < 0.7:
                errors.append(
                    f"Cannot enter choice-locked: crystallization_ratio must be ≥ 0.7 (got {ratio})"
                )

    return errors


# ── Storage helpers ───────────────────────────────────────────────────────────

def _state_dir(holon_path: Path) -> Path:
    return holon_path / "_State_History"


def get_current_state(holon_path: Path) -> dict:
    """Read _current.yaml. Returns {lesser_phase, greater_phase} with defaults."""
    current_file = _state_dir(holon_path) / "_current.yaml"
    if current_file.exists():
        try:
            data = yaml.safe_load(current_file.read_text(encoding="utf-8")) or {}
            return data
        except Exception:
            pass
    return {
        "lesser_phase": "dormant",
        "greater_phase": "significator-forming",
    }


def _write_current(holon_path: Path, state: dict) -> None:
    sd = _state_dir(holon_path)
    sd.mkdir(exist_ok=True)
    current_file = sd / "_current.yaml"
    tmp = current_file.with_suffix(".yaml.tmp")
    tmp.write_text(yaml.dump(state, default_flow_style=False, allow_unicode=True), encoding="utf-8")
    tmp.replace(current_file)


def _append_event(holon_path: Path, cycle: str, event: dict) -> None:
    sd = _state_dir(holon_path)
    sd.mkdir(exist_ok=True)
    log_file = sd / f"{cycle}_cycle.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(event, default=str) + "\n")


def read_history(holon_path: Path, cycle: str) -> list[dict]:
    """Read all events from a cycle's JSONL log."""
    log_file = _state_dir(holon_path) / f"{cycle}_cycle.jsonl"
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


# ── Core transition ───────────────────────────────────────────────────────────

def transition_phase(
    holon_path: Path,
    holon_meta: dict,
    cycle: str,
    to_phase: str,
    reason: str = "",
    agent: str = "holos-cli",
    dry_run: bool = False,
) -> tuple[bool, list[str]]:
    """Execute a cycle phase transition.

    Returns (success, log_messages).
    Writes to _State_History/ unless dry_run=True.
    """
    logs = []

    if cycle not in ("lesser", "greater"):
        return False, [f"Unknown cycle '{cycle}'. Must be 'lesser' or 'greater'."]

    phase_list = LESSER_PHASES if cycle == "lesser" else GREATER_PHASES
    transitions = LESSER_TRANSITIONS if cycle == "lesser" else GREATER_TRANSITIONS

    if to_phase not in phase_list:
        return False, [
            f"Unknown {cycle}-cycle phase '{to_phase}'. "
            f"Valid phases: {phase_list}"
        ]

    current = get_current_state(holon_path)
    phase_key = f"{cycle}_phase"
    from_phase = current.get(phase_key, phase_list[0])

    # Validate transition is allowed
    allowed = transitions.get(from_phase, [])
    if to_phase not in allowed:
        return False, [
            f"Invalid transition: {from_phase} → {to_phase} in {cycle} cycle. "
            f"Allowed next states: {allowed}"
        ]

    # Check domain preconditions
    errors = _check_preconditions(holon_meta, cycle, to_phase)
    if errors:
        return False, errors

    event = {
        "ts": datetime.now(tz=timezone.utc).isoformat(),
        "from": from_phase,
        "to": to_phase,
        "reason": reason,
        "agent": agent,
    }
    logs.append(f"{cycle} cycle: {from_phase} → {to_phase}")
    if reason:
        logs.append(f"  Reason: {reason}")

    if not dry_run:
        current[phase_key] = to_phase
        current["updated_at"] = event["ts"]
        _write_current(holon_path, current)
        _append_event(holon_path, cycle, event)

    return True, logs


# ── Init helper (called by scaffold) ─────────────────────────────────────────

def init_state_history(holon_path: Path) -> None:
    """Create _State_History/ with default _current.yaml if not already present."""
    sd = _state_dir(holon_path)
    sd.mkdir(exist_ok=True)
    current_file = sd / "_current.yaml"
    if not current_file.exists():
        _write_current(holon_path, {
            "lesser_phase": "dormant",
            "greater_phase": "significator-forming",
            "created_at": datetime.now(tz=timezone.utc).isoformat(),
        })


# ── Query helpers ─────────────────────────────────────────────────────────────

# ── Scale-transition inference (dynamic, v4.0+) ──────────────

def infer_scale_transition_status(holon_meta: dict) -> str:
    """Dynamically infer scale transition status from Goldilocks Zone parameters.

    Uses Cc (contact_boundary_coupling_cc) relative to coupling thresholds:
      - Cc < threshold_min           → 'in_isolation'
      - Cc within 0.05 of threshold_min → 'approaching_isolation'
      - Cc within 0.05 of threshold_max → 'approaching_confluence'
      - Cc > threshold_max           → 'in_confluence'
      - Otherwise                    → 'stable'

    Returns a string status (not stored in _meta.yaml — computed on query).
    """
    gz = holon_meta.get("goldilocks_zone", {}) or {}
    cc = gz.get("contact_boundary_coupling_cc")
    if cc is None:
        return "undetermined"
    cc_min = gz.get("coupling_threshold_min", 0.2)
    cc_max = gz.get("coupling_threshold_max", 0.8)
    try:
        cc = float(cc)
        cc_min = float(cc_min)
        cc_max = float(cc_max)
    except (TypeError, ValueError):
        return "undetermined"

    margin = 0.05

    if cc < cc_min:
        if cc >= cc_min - margin:
            return "approaching_isolation"
        return "in_isolation"
    if cc > cc_max:
        if cc <= cc_max + margin:
            return "approaching_confluence"
        return "in_confluence"
    return "stable"


def find_by_phase(
    holons,
    cycle: str,
    phase: str,
) -> list:
    """Filter holons to those currently in the given phase."""
    from .holon import Holon
    key = f"{cycle}_phase"
    result = []
    for h in holons:
        state = get_current_state(h.path)
        if state.get(key) == phase:
            result.append(h)
    return result
