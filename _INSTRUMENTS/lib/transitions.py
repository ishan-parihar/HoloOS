"""Metadata state transition engine.

Handles atomic, safe transitions of co-dependent fields in ``_meta.yaml``
to prevent Drive-Shadow coupling deadlocks.  Returns ``(updated_dict, logs)``
tuples without writing to disk — the caller is responsible for persistence.
"""

import copy
from typing import Any, Dict, List, Tuple


# ─── Known dotted keys that the engine can handle ──────────────
TRANSITIONABLE_KEYS = frozenset([
    "contact_boundary.distortion_mode",
])


def execute_state_transition(
    meta: dict,
    key: str,
    value: str,
) -> Tuple[Dict[str, Any], List[str]]:
    """Transition a metadata field and cascade co-dependent corrections.

    Parameters
    ----------
    meta:
        The raw metadata dict (e.g. the content of ``_meta.yaml``).  It is
        **not** modified in place – a deep copy is always returned.
    key:
        Dotted path to the field being transitioned (e.g.
        ``"contact_boundary.distortion_mode"``).
    value:
        The new value for the field.

    Returns
    -------
    ``(updated_dict, log_messages)``
        The caller is responsible for persisting ``updated_dict`` to disk.
        ``log_messages`` is a list of human-readable strings describing every
        change made (both the primary transition and any auto-corrections).

    Coupling rules enforced
    -----------------------
    - **Stagnation rule** (``distortion_mode → isolation``):
      ``drives.momentum → "stagnant"``, ``drives.inertia → "extreme"``.
    - **Dissolution rule** (``distortion_mode → confluence``):
      ``drives.primary_vector → "erratic"``.

    Raises
    ------
    ValueError
        If ``key`` is not a recognised transitionable key.
    KeyError
        If the path implied by ``key`` cannot be created in the metadata
        (should not happen for the standard shape but guarded nonetheless).
    """
    if key not in TRANSITIONABLE_KEYS:
        raise ValueError(
            f"Unknown transition key {key!r}. "
            f"Supported keys: {sorted(TRANSITIONABLE_KEYS)}"
        )

    updated: Dict[str, Any] = copy.deepcopy(meta)
    logs: List[str] = []

    if key == "contact_boundary.distortion_mode":
        _transition_distortion_mode(updated, value, logs)

    return updated, logs


# ─── Internal helpers ──────────────────────────────────────────


def _transition_distortion_mode(
    updated: Dict[str, Any],
    value: str,
    logs: List[str],
) -> None:
    """Handle ``contact_boundary.distortion_mode`` transitions."""
    metabolic = updated.setdefault("metabolic_dynamics", {})
    boundary = metabolic.setdefault("contact_boundary", {})

    old_value = boundary.get("distortion_mode", None)
    boundary["distortion_mode"] = value
    logs.append(
        f"contact_boundary.distortion_mode: {old_value!r} → {value!r}"
    )

    if value == "isolation":
        _apply_stagnation_correction(updated, logs)
    elif value == "confluence":
        _apply_dissolution_correction(updated, logs)
    # Other values (incl. retroflection / projection) left as-is


def _apply_stagnation_correction(
    updated: Dict[str, Any],
    logs: List[str],
) -> None:
    """Stagnation rule: isolation → momentum=stagnant, inertia=extreme."""
    drives = updated.setdefault("drives_and_shadows", {}).setdefault(
        "drives", {}
    )

    if drives.get("momentum") != "stagnant":
        drives["momentum"] = "stagnant"
        logs.append(
            "Auto-corrected drives.momentum → 'stagnant' "
            "(Stagnation Rule: boundary isolation)."
        )

    if drives.get("inertia") != "extreme":
        drives["inertia"] = "extreme"
        logs.append(
            "Auto-corrected drives.inertia → 'extreme' "
            "(Stagnation Rule: boundary isolation)."
        )


def _apply_dissolution_correction(
    updated: Dict[str, Any],
    logs: List[str],
) -> None:
    """Dissolution rule: confluence → primary_vector=erratic."""
    drives = updated.setdefault("drives_and_shadows", {}).setdefault(
        "drives", {}
    )

    if drives.get("primary_vector") != "erratic":
        drives["primary_vector"] = "erratic"
        logs.append(
            "Auto-corrected drives.primary_vector → 'erratic' "
            "(Dissolution Rule: boundary confluence)."
        )
