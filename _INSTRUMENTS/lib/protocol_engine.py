"""Protocol engine — 8-step transmutation cycle state machine.

Manages the lifecycle of transmutation cycles across the holarchical tree,
following the Universal Evolutionary Protocol (docs/06.3_Universal_Evolutionary_Protocol.md).

Each step validates preconditions before state changes, writes structured logs
to ``_Protocol_History/``, and enforces the Phase Coupling Rule — only one
active transmutation cycle per holon at a time.

Storage per holon:
  _Protocol_History/
    _current.yaml          latest protocol state snapshot
    protocol_cycle.jsonl   append-only log of step transitions

Phases
--------
1. **Initialization** — lifecycle setup; capacity assessment, resource allocation
2. **Titration_Measuring** — three measures taken: capacity, dosage, schedule
3. **Penetration** — contact boundary opens; catalyst begins to enter
4. **The_Great_Work** — four sub-stages: Fermentation → Disaggregation →
   Configural-Scanning → Synthesis; the core transformation work
5. **Metabolization** — assimilating the new structure; integrating fragments
6. **Metamorphosis** — structural frame change; holon reconfigures
7. **Re-Emergence** — novel behavior / insight expressed in context
8. **Completion** — stabilization of new state or graceful termination

Phase Coupling Rule
-------------------
Only ONE holon in a lineage may be in an active transmutation cycle at a time.
This prevents cascade deadlocks across the holarchical tree.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import yaml


# ── Protocol phases ────────────────────────────────────────────────────────

PROTOCOL_PHASES = [
    "initialization",
    "titration_measuring",
    "penetration",
    "the_great_work",
    "metabolization",
    "metamorphosis",
    "re_emergence",
    "completion",
]

# Sub-stages within The Great Work (tracked as a sub-state)
GREAT_WORK_SUB_STAGES = [
    "fermentation",
    "disaggregation",
    "configural_scanning",
    "synthesis",
]

# Valid forward transitions; None = dynamically allowed
PROTOCOL_TRANSITIONS: dict[str, list[str]] = {
    "initialization":           ["titration_measuring", "completion"],
    "titration_measuring":      ["penetration", "initialization"],
    "penetration":              ["the_great_work", "initialization"],
    "the_great_work":           ["metabolization", "penetration"],
    "metabolization":           ["metamorphosis", "penetration"],
    "metamorphosis":            ["re_emergence", "metabolization"],
    "re_emergence":             ["completion", "metamorphosis"],
    "completion":               [],  # terminal state
}


# ── Precondition checks ────────────────────────────────────────────────────

def _check_preconditions(
    holon_meta: dict,
    to_phase: str,
    previous_phase: Optional[str] = None,
) -> list[str]:
    """Return list of unmet precondition strings (empty = ok to proceed)."""
    errors = []

    dd = holon_meta.get("drives_and_shadows", {})
    md = holon_meta.get("metabolic_dynamics", {})
    gz = holon_meta.get("goldilocks_zone", {}) or {}

    if to_phase == "initialization":
        # Must have at least the drives_and_shadows block present
        if not dd:
            errors.append("Cannot initialize: drives_and_shadows block is missing")

    if to_phase == "titration_measuring":
        # Need some minimal metabolic configuration
        cb = md.get("contact_boundary", {})
        if cb.get("permeability_state", "undetermined") == "undetermined":
            errors.append(
                "Cannot enter titration_measuring: contact_boundary.permeability_state "
                "must be determined"
            )

    if to_phase == "penetration":
        # Cc should not be in extreme isolation/confluence
        cc = gz.get("contact_boundary_coupling_cc")
        if cc is not None:
            try:
                cc = float(cc)
            except (TypeError, ValueError):
                cc = None
            if cc is not None:
                cc_min = float(gz.get("coupling_threshold_min", 0.2))
                cc_max = float(gz.get("coupling_threshold_max", 0.8))
                if cc < cc_min:
                    errors.append(
                        f"Cannot enter penetration: coupling too low ({cc:.3f} < {cc_min}), "
                        f"holon is in isolation"
                    )
                elif cc > cc_max:
                    errors.append(
                        f"Cannot enter penetration: coupling too high ({cc:.3f} > {cc_max}), "
                        f"holon is in confluence"
                    )

    if to_phase == "metamorphosis":
        # Must have processed through The Great Work
        from . import meta_compat as mc
        t = mc.transformation(holon_meta)
        intensity = t.get("crucible_intensity", "undetermined")
        if intensity not in ("moderate", "acute"):
            errors.append(
                f"Cannot enter metamorphosis: crucible_intensity must be "
                f"'moderate' or 'acute' (got '{intensity}')"
            )

    if to_phase == "re_emergence":
        # Transformation readiness — epistemological veil must be lifting
        ed = holon_meta.get("evolutionary_dynamics", {})
        veil = ed.get("epistemological_veil_status", "undetermined")
        if veil == "heavy":
            errors.append(
                "Cannot enter re_emergence: epistemological_veil_status is 'heavy', "
                "indicating the holon has not yet integrated the transformation"
            )

    return errors


# ── Storage helpers ────────────────────────────────────────────────────────

def _protocol_dir(holon_path: Path) -> Path:
    return holon_path / "_Protocol_History"


def get_current_protocol_state(holon_path: Path) -> dict:
    """Read _current.yaml from _Protocol_History/. Returns defaults if absent."""
    current_file = _protocol_dir(holon_path) / "_current.yaml"
    if current_file.exists():
        try:
            data = yaml.safe_load(current_file.read_text(encoding="utf-8")) or {}
            return data
        except Exception:
            pass
    return {
        "protocol_phase": "initialization",
        "sub_stage": None,
        "cycle_count": 0,
    }


def _write_current(holon_path: Path, state: dict) -> None:
    sd = _protocol_dir(holon_path)
    sd.mkdir(exist_ok=True)
    current_file = sd / "_current.yaml"
    tmp = current_file.with_suffix(".yaml.tmp")
    tmp.write_text(yaml.dump(state, default_flow_style=False, allow_unicode=True), encoding="utf-8")
    tmp.replace(current_file)


def _append_event(holon_path: Path, event: dict) -> None:
    sd = _protocol_dir(holon_path)
    sd.mkdir(exist_ok=True)
    log_file = sd / "protocol_cycle.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(event, default=str) + "\n")


def read_protocol_history(holon_path: Path) -> list[dict]:
    """Read all protocol cycle events from a holon's log."""
    log_file = _protocol_dir(holon_path) / "protocol_cycle.jsonl"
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


# ── Great Work sub-stage management ────────────────────────────────────────

def _next_great_work_sub_stage(current: Optional[str]) -> Optional[str]:
    """Advance to the next Great Work sub-stage, or None if complete."""
    if current is None:
        return GREAT_WORK_SUB_STAGES[0]
    try:
        idx = GREAT_WORK_SUB_STAGES.index(current)
    except ValueError:
        return None
    if idx + 1 < len(GREAT_WORK_SUB_STAGES):
        return GREAT_WORK_SUB_STAGES[idx + 1]
    return None  # all sub-stages complete


# ── Core transition ────────────────────────────────────────────────────────

def advance_protocol(
    holon_path: Path,
    holon_meta: dict,
    to_phase: Optional[str] = None,
    reason: str = "",
    agent: str = "holos-cli",
    advance_sub_stage: bool = False,
    dry_run: bool = False,
) -> tuple[bool, list[str]]:
    """Advance the protocol phase for a holon.

    Parameters
    ----------
    holon_path:
        Path to the holon directory.
    holon_meta:
        Metadata dict (content of ``_meta.yaml``).
    to_phase:
        Target phase to transition to. If omitted, defaults to the next phase
        in the defined phase list order. For ``the_great_work``, use
        ``advance_sub_stage`` to iterate sub-stages.
    reason:
        Human-readable reason for the transition.
    agent:
        Identifier for the agent making the transition.
    advance_sub_stage:
        If True and current phase is ``the_great_work``, advance the sub-stage
        instead of transitioning to a new phase.
    dry_run:
        If True, validate and return messages without writing.

    Returns
    -------
    (success, log_messages)
    """
    logs = []
    current = get_current_protocol_state(holon_path)
    from_phase = current.get("protocol_phase", "initialization")
    sub_stage = current.get("sub_stage")

    # Handle sub-stage advancement within The Great Work
    if advance_sub_stage:
        if from_phase != "the_great_work":
            return False, [
                f"Cannot advance sub-stage: current phase is '{from_phase}', "
                f"not 'the_great_work'"
            ]
        next_sub = _next_great_work_sub_stage(sub_stage)
        if next_sub is None:
            return False, [
                f"No more sub-stages to advance (current: '{sub_stage}'). "
                f"Transition to 'metabolization' instead."
            ]

        event = {
            "ts": datetime.now(tz=timezone.utc).isoformat(),
            "type": "sub_stage_advance",
            "phase": from_phase,
            "from_sub_stage": sub_stage,
            "to_sub_stage": next_sub,
            "reason": reason,
            "agent": agent,
        }
        logs.append(f"Great Work sub-stage: {sub_stage} → {next_sub}")
        if reason:
            logs.append(f"  Reason: {reason}")

        if not dry_run:
            current["sub_stage"] = next_sub
            current["updated_at"] = event["ts"]
            _write_current(holon_path, current)
            _append_event(holon_path, event)

        return True, logs

    # Resolve target phase
    if to_phase is None:
        try:
            idx = PROTOCOL_PHASES.index(from_phase)
            to_phase = PROTOCOL_PHASES[idx + 1] if idx + 1 < len(PROTOCOL_PHASES) else None
        except ValueError:
            return False, [f"Unknown current phase '{from_phase}'"]

    if to_phase is None:
        return False, ["Already at terminal phase 'completion'"]

    # Validate phase exists
    if to_phase not in PROTOCOL_PHASES:
        return False, [
            f"Unknown protocol phase '{to_phase}'. "
            f"Valid phases: {PROTOCOL_PHASES}"
        ]

    # Validate transition is allowed
    allowed = PROTOCOL_TRANSITIONS.get(from_phase, [])
    if to_phase not in allowed:
        return False, [
            f"Invalid transition: {from_phase} → {to_phase}. "
            f"Allowed next states: {allowed}"
        ]

    # Check preconditions
    errors = _check_preconditions(holon_meta, to_phase, from_phase)
    if errors:
        return False, errors

    # Reset sub-stage when entering/exiting The Great Work
    new_sub_stage = current.get("sub_stage")
    if to_phase == "the_great_work":
        new_sub_stage = GREAT_WORK_SUB_STAGES[0]
    elif from_phase == "the_great_work":
        new_sub_stage = None

    # Increment cycle count when entering completion
    cycle_count = current.get("cycle_count", 0)
    if to_phase == "completion":
        cycle_count += 1

    event = {
        "ts": datetime.now(tz=timezone.utc).isoformat(),
        "type": "phase_transition",
        "from": from_phase,
        "to": to_phase,
        "from_sub_stage": sub_stage,
        "to_sub_stage": new_sub_stage,
        "cycle_count": cycle_count,
        "reason": reason,
        "agent": agent,
    }
    logs.append(f"Protocol: {from_phase} → {to_phase}")
    if sub_stage:
        logs.append(f"  Sub-stage: {sub_stage}")
    if reason:
        logs.append(f"  Reason: {reason}")

    if not dry_run:
        current["protocol_phase"] = to_phase
        current["sub_stage"] = new_sub_stage
        current["cycle_count"] = cycle_count
        current["updated_at"] = event["ts"]
        _write_current(holon_path, current)
        _append_event(holon_path, event)

    return True, logs


# ── Init helper ─────────────────────────────────────────────────────────────

def init_protocol_history(holon_path: Path) -> None:
    """Create _Protocol_History/ with default state if not already present."""
    sd = _protocol_dir(holon_path)
    sd.mkdir(exist_ok=True)
    current_file = sd / "_current.yaml"
    if not current_file.exists():
        _write_current(holon_path, {
            "protocol_phase": "initialization",
            "sub_stage": None,
            "cycle_count": 0,
            "created_at": datetime.now(tz=timezone.utc).isoformat(),
        })


# ── Query helpers ───────────────────────────────────────────────────────────

def find_by_protocol_phase(holons, phase: str) -> list:
    """Filter holons to those currently in the given protocol phase."""
    from .holon import Holon
    result = []
    for h in holons:
        state = get_current_protocol_state(h.path)
        if state.get("protocol_phase") == phase:
            result.append(h)
    return result


def get_active_cycles(holons) -> list[dict]:
    """Return list of holons currently in an active (non-terminal) cycle."""
    terminal = {"completion", "initialization"}
    active = []
    for h in holons:
        state = get_current_protocol_state(h.path)
        phase = state.get("protocol_phase", "initialization")
        if phase not in terminal:
            active.append({
                "holon_id": h.holon_id,
                "phase": phase,
                "sub_stage": state.get("sub_stage"),
                "cycle_count": state.get("cycle_count", 0),
            })
    return active
