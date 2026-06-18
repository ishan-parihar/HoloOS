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

from .utils import utc_now_iso, append_jsonl, read_jsonl
from .cycle_state import GenericCycleState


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
    """Return list of unmet precondition strings (empty = ok to proceed).

    Includes Doc 06 Section 10 coupling rules:
    - Stagnation Rule: isolation → η_M < 0.2, G_z < 30
    - Dissolution Rule: confluence → B_H < 0.2
    - Drainage Rule: active fractures → degrades η_M
    - Stalling Rule: active golden resistance → degrades η_P
    """
    errors = []
    from . import meta_compat as mc

    if cycle == "greater":
        if to_phase == "transformation-crucible":
            t = mc.transformation(holon_meta)
            intensity = t.get("crucible_intensity", "undetermined")
            if intensity not in ("moderate", "acute"):
                errors.append(
                    f"Cannot enter transformation-crucible: crucible_intensity must be "
                    f"'moderate' or 'acute' (got '{intensity}')"
                )

        if to_phase == "choice-locked":
            cp = mc.choice_polarity(holon_meta)
            ratio = cp.get("crystallization_ratio", 0.0)
            if ratio < 0.7:
                errors.append(
                    f"Cannot enter choice-locked: crystallization_ratio must be ≥ 0.7 (got {ratio})"
                )

    # Doc 06 Section 10: Stagnation Rule
    if cycle == "lesser" and to_phase in ("integrating", "quiescent"):
        cb = mc.contact_boundary(holon_meta)
        permeability = cb.get("permeability_state", "undetermined")
        if permeability == "isolation":
            errors.append(
                f"Cannot transition to {to_phase}: Stagnation Rule active "
                f"(boundary permeability is 'isolation' → η_M suppressed, G_z < 30)"
            )

    # Doc 06 Section 10: Dissolution Rule
    if cycle == "greater" and to_phase in ("great-way-aligned", "choice-polarizing"):
        cb = mc.contact_boundary(holon_meta)
        distortion = cb.get("distortion_mode", "undetermined")
        if distortion == "confluence":
            errors.append(
                f"Cannot transition to {to_phase}: Dissolution Rule active "
                f"(boundary distortion is 'confluence' → B_H < 0.2, primary_vector erratic)"
            )

    # Doc 06 Section 10: Drainage Rule
    if cycle == "lesser" and to_phase == "processing-integrated":
        shadows = mc.dark_fractures(holon_meta)
        if shadows and len(shadows) > 0:
            errors.append(
                f"Cannot transition to {to_phase}: Drainage Rule active "
                f"(active submergent_structural_fractures → η_M degraded)"
            )

    # Doc 06 Section 10: Stalling Rule
    if cycle == "greater" and to_phase in ("transformation-pre-crucible", "transformation-crucible"):
        horizon = mc.golden_horizon(holon_meta)
        active_resistance = {"rationalization", "isolation", "desacralizing", "substitution"}
        has_block = any(
            isinstance(item, dict) and item.get("resistance_mechanism") in active_resistance
            for item in (horizon or [])
        )
        if has_block:
            errors.append(
                f"Cannot transition to {to_phase}: Stalling Rule active "
                f"(active emergent_unconscious_horizon → η_P degraded, vertical stall)"
            )

    return errors


# ── Generic state instance ───────────────────────────────────────────────────

_state = GenericCycleState(
    '_State_History',
    LESSER_PHASES + GREATER_PHASES,
    {**LESSER_TRANSITIONS, **GREATER_TRANSITIONS},
    _check_preconditions,
)


# ── Storage helpers ───────────────────────────────────────────────────────────

def _state_dir(holon_path: Path) -> Path:
    return _state._state_dir(holon_path)


def get_current_state(holon_path: Path) -> dict:
    """Read _current.yaml. Returns {lesser_phase, greater_phase} with defaults."""
    return _state.get_current(holon_path, phase_key="lesser_phase")


def _write_current(holon_path: Path, state: dict) -> None:
    sd = _state._state_dir(holon_path)
    sd.mkdir(exist_ok=True)
    current_file = sd / "_current.yaml"
    tmp = current_file.with_suffix(".yaml.tmp")
    tmp.write_text(yaml.dump(state, default_flow_style=False, allow_unicode=True), encoding="utf-8")
    tmp.replace(current_file)


def _append_event(holon_path: Path, cycle: str, event: dict) -> None:
    log_file = _state._event_file(holon_path, cycle)
    append_jsonl(log_file, event)


def read_history(holon_path: Path, cycle: str) -> list[dict]:
    """Read all events from a cycle's JSONL log."""
    return _state.read_history(holon_path, cycle)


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
    """Execute a cycle phase transition with reservoir dynamics.

    Returns (success, log_messages).
    Writes to _State_History/ unless dry_run=True.
    Automatically updates reservoir fill levels and recomputes metrics.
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

    # Check domain preconditions (includes Doc 06 Section 10 rules)
    errors = _check_preconditions(holon_meta, cycle, to_phase)
    if errors:
        return False, errors

    event = {
        "ts": utc_now_iso(),
        "from": from_phase,
        "to": to_phase,
        "reason": reason,
        "agent": agent,
    }
    logs.append(f"{cycle} cycle: {from_phase} → {to_phase}")
    if reason:
        logs.append(f"  Reason: {reason}")

    # ── Reservoir dynamics: update fill levels based on phase transition ──
    if not dry_run:
        from .metrics import update_reservoir_fill, compute_all_metrics

        # Map phase transitions to reservoir events
        reservoir_event = _phase_to_reservoir_event(cycle, from_phase, to_phase)
        if reservoir_event:
            event_type, magnitude = reservoir_event
            update_reservoir_fill(holon_meta, event_type, magnitude)
            logs.append(f"  Reservoir update: {event_type} (magnitude={magnitude})")

            # Recompute and log metrics snapshot
            metrics = compute_all_metrics(holon_meta)
            event["metrics_snapshot"] = {
                "Gz": metrics["Gz"],
                "Pz": metrics["Pz"],
                "Az": metrics["Az"],
                "Cz": metrics["Cz"],
                "Gz_state": metrics["Gz_state"],
                "Pz_state": metrics["Pz_state"],
                "total_health": metrics["total_health"],
            }
            logs.append(
                f"  Metrics: G_z={metrics['Gz']:.1f} [{metrics['Gz_state']}] "
                f"P_z={metrics['Pz']:.1f} [{metrics['Pz_state']}] "
                f"health={metrics['total_health']:.1f}"
            )

        current[phase_key] = to_phase
        current["updated_at"] = event["ts"]
        _write_current(holon_path, current)
        _append_event(holon_path, cycle, event)

    return True, logs


def _phase_to_reservoir_event(
    cycle: str, from_phase: str, to_phase: str
) -> tuple[str, float] | None:
    """Map a phase transition to a reservoir event (event_type, magnitude).

    Returns None if no reservoir update is needed for this transition.
    """
    if cycle == "lesser":
        # Lesser cycle: catalyst processing dynamics
        lesser_events = {
            ("dormant", "ingesting"): ("ingest_catalyst", 0.2),
            ("ingesting", "processing-skewed"): ("ingest_catalyst", 0.15),
            ("ingesting", "processing-integrated"): ("process_experience", 0.25),
            ("processing-skewed", "integrating"): ("process_experience", 0.2),
            ("processing-integrated", "integrating"): ("process_experience", 0.3),
            ("integrating", "quiescent"): ("transform", 0.3),
            ("integrating", "processing-skewed"): ("ingest_catalyst", 0.1),
            ("quiescent", "dormant"): ("transform", 0.15),
            ("quiescent", "ingesting"): ("ingest_catalyst", 0.1),
        }
        return lesser_events.get((from_phase, to_phase))
    else:
        # Greater cycle: identity transformation dynamics
        greater_events = {
            ("significator-forming", "significator-stable"): ("process_experience", 0.2),
            ("significator-stable", "transformation-pre-crucible"): ("transform", 0.15),
            ("transformation-pre-crucible", "transformation-crucible"): ("transform", 0.35),
            ("transformation-crucible", "transformation-reintegration"): ("transform", 0.4),
            ("transformation-reintegration", "great-way-aligned"): ("choice", 0.25),
            ("transformation-reintegration", "great-way-friction"): ("ingest_catalyst", 0.1),
            ("great-way-aligned", "choice-polarizing"): ("choice", 0.3),
            ("choice-polarizing", "choice-locked"): ("choice", 0.4),
            ("choice-locked", "significator-forming"): ("transform", 0.5),
        }
        return greater_events.get((from_phase, to_phase))


# ── Init helper (called by scaffold) ─────────────────────────────────────────

def init_state_history(holon_path: Path) -> None:
    """Create _State_History/ with default _current.yaml if not already present."""
    sd = _state._state_dir(holon_path)
    sd.mkdir(exist_ok=True)
    current_file = sd / "_current.yaml"
    if not current_file.exists():
        _write_current(holon_path, {
            "lesser_phase": "dormant",
            "greater_phase": "significator-forming",
            "created_at": utc_now_iso(),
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
