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
    "shadows.submergent_structural_fractures",
    "shadows.emergent_potential_horizon",
    "evolutionary_dynamics.epistemological_veil_status",
    "evolutionary_dynamics.teleological_polarity.crystallization_ratio",
    "evolutionary_dynamics.teleological_polarity.dominant_orientation",
])


def execute_state_transition(
    meta: dict,
    key: str,
    value: Any,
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
    elif key == "shadows.submergent_structural_fractures":
        _transition_submergent_structural_fractures(updated, value, logs)
    elif key == "shadows.emergent_potential_horizon":
        _transition_emergent_potential_horizon(updated, value, logs)
    elif key == "evolutionary_dynamics.epistemological_veil_status":
        _transition_veil_status(updated, value, logs)
    elif key == "evolutionary_dynamics.teleological_polarity.crystallization_ratio":
        _transition_crystallization_ratio(updated, value, logs)
    elif key == "evolutionary_dynamics.teleological_polarity.dominant_orientation":
        _transition_polarity_orientation(updated, value, logs)

    return updated, logs


# ─── Internal helpers ──────────────────────────────────────────


def _is_v5(updated: Dict[str, Any]) -> bool:
    return "archetypal_mind" in updated


def _get_contact_boundary(updated: Dict[str, Any]) -> Dict[str, Any]:
    if _is_v5(updated):
        lc = updated["archetypal_mind"].setdefault("lesser_cycle", {})
        return lc.setdefault("contact_boundary", {})
    return updated.setdefault("metabolic_dynamics", {}).setdefault("contact_boundary", {})


def _get_drives(updated: Dict[str, Any]) -> Dict[str, Any]:
    if _is_v5(updated):
        return updated["archetypal_mind"].setdefault("drives", {})
    return updated.setdefault("drives_and_shadows", {}).setdefault("drives", {})


def _get_shadows(updated: Dict[str, Any]) -> Dict[str, Any]:
    """Return the shadows container dict (v5: lesser_cycle.shadows, v4: drives_and_shadows.shadows)."""
    if _is_v5(updated):
        lc = updated["archetypal_mind"].setdefault("lesser_cycle", {})
        return lc.setdefault("shadows", {})
    return updated.setdefault("drives_and_shadows", {}).setdefault("shadows", {})


def _get_dark_fractures(updated: Dict[str, Any]) -> list:
    if _is_v5(updated):
        return _get_shadows(updated).setdefault("dark", {}).setdefault("structural_fractures", [])
    return _get_shadows(updated).setdefault("submergent_structural_fractures", [])


def _get_golden_horizon(updated: Dict[str, Any]) -> list:
    if _is_v5(updated):
        return _get_shadows(updated).setdefault("golden", {}).setdefault("potential_horizon", [])
    return _get_shadows(updated).setdefault("emergent_potential_horizon", [])


def _get_evol_dynamics(updated: Dict[str, Any]) -> Dict[str, Any]:
    if _is_v5(updated):
        return updated["archetypal_mind"].setdefault("greater_cycle", {})
    return updated.setdefault("evolutionary_dynamics", {})


def _transition_distortion_mode(
    updated: Dict[str, Any],
    value: str,
    logs: List[str],
) -> None:
    """Handle ``contact_boundary.distortion_mode`` transitions."""
    boundary = _get_contact_boundary(updated)
    old_value = boundary.get("distortion_mode", None)
    boundary["distortion_mode"] = value
    logs.append(f"contact_boundary.distortion_mode: {old_value!r} → {value!r}")

    if value == "isolation":
        _apply_stagnation_correction(updated, logs)
    elif value == "confluence":
        _apply_dissolution_correction(updated, logs)


def _apply_stagnation_correction(
    updated: Dict[str, Any],
    logs: List[str],
) -> None:
    """Stagnation rule: isolation → momentum=stagnant, inertia=extreme."""
    drives = _get_drives(updated)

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
    drives = _get_drives(updated)

    if drives.get("primary_vector") != "erratic":
        drives["primary_vector"] = "erratic"
        logs.append(
            "Auto-corrected drives.primary_vector → 'erratic' "
            "(Dissolution Rule: boundary confluence)."
        )


def _transition_submergent_structural_fractures(
    updated: Dict[str, Any],
    value: Any,
    logs: List[str],
) -> None:
    if _is_v5(updated):
        dark = _get_shadows(updated).setdefault("dark", {})
        old_value = dark.get("structural_fractures", [])
        dark["structural_fractures"] = value
        logs.append(f"shadows.dark.structural_fractures: {old_value!r} → {value!r}")
    else:
        shadows = _get_shadows(updated)
        old_value = shadows.get("submergent_structural_fractures", [])
        shadows["submergent_structural_fractures"] = value
        logs.append(f"shadows.submergent_structural_fractures: {old_value!r} → {value!r}")
    if isinstance(value, list) and len(value) > 0:
        _apply_drainage_correction(updated, logs)


def _transition_emergent_potential_horizon(
    updated: Dict[str, Any],
    value: Any,
    logs: List[str],
) -> None:
    if _is_v5(updated):
        golden = _get_shadows(updated).setdefault("golden", {})
        old_value = golden.get("potential_horizon", [])
        golden["potential_horizon"] = value
        logs.append(f"shadows.golden.potential_horizon: {old_value!r} → {value!r}")
    else:
        shadows = _get_shadows(updated)
        old_value = shadows.get("emergent_potential_horizon", [])
        shadows["emergent_potential_horizon"] = value
        logs.append(f"shadows.emergent_potential_horizon: {old_value!r} → {value!r}")
    if isinstance(value, list):
        active_mechanisms = {"rationalization", "isolation", "desacralizing", "substitution"}
        has_active_resistance = any(
            isinstance(item, dict) and item.get("resistance_mechanism") in active_mechanisms
            for item in value
        )
        if has_active_resistance:
            _apply_stalling_correction(updated, logs)


def _apply_drainage_correction(updated: Dict[str, Any], logs: List[str]) -> None:
    drives = _get_drives(updated)
    if drives.get("momentum") not in ("low", "stagnant"):
        drives["momentum"] = "low"
        logs.append(
            "Auto-corrected drives.momentum → 'low' "
            "(Drainage Rule: submergent fractures present)."
        )


def _apply_stalling_correction(updated: Dict[str, Any], logs: List[str]) -> None:
    drives = _get_drives(updated)
    if drives.get("eros_agape_balance") == "ascending_dominant":
        drives["eros_agape_balance"] = "balanced"
        logs.append(
            "Auto-corrected drives.eros_agape_balance → 'balanced' "
            "(Stalling Rule: active emergent resistance)."
        )
    if drives.get("primary_vector") == "eros":
        drives["primary_vector"] = "balanced"
        logs.append(
            "Auto-corrected drives.primary_vector → 'balanced' "
            "(Stalling Rule: active emergent resistance)."
        )


def _transition_veil_status(
    updated: Dict[str, Any],
    value: str,
    logs: List[str],
) -> None:
    """Veil-density rule: veil_status ↔ shadow density coupling."""
    if _is_v5(updated):
        ground = updated["archetypal_mind"].setdefault("ground", {})
        old_value = ground.get("veil_status")
        ground["veil_status"] = value
        logs.append(f"archetypal_mind.ground.veil_status: {old_value!r} → {value!r}")
    else:
        evol = updated.setdefault("evolutionary_dynamics", {})
        old_value = evol.get("epistemological_veil_status")
        evol["epistemological_veil_status"] = value
        logs.append(f"evolutionary_dynamics.epistemological_veil_status: {old_value!r} → {value!r}")

    if value == "lifted":
        if _is_v5(updated):
            golden = _get_shadows(updated).setdefault("golden", {})
            horizon = golden.get("potential_horizon", [])
            key = "potential_horizon"
        else:
            shadows = _get_shadows(updated)
            horizon = shadows.get("emergent_potential_horizon", [])
            key = "emergent_potential_horizon"
        if horizon:
            cleared = [
                {**item, "status": "accessible"} if isinstance(item, dict) else item
                for item in horizon
            ]
            if _is_v5(updated):
                _get_shadows(updated).setdefault("golden", {})[key] = cleared
            else:
                _get_shadows(updated)[key] = cleared
            logs.append(
                f"Auto-updated {key} items → status='accessible' "
                "(Veil lifted: emergent potentials unblocked)."
            )


def _transition_crystallization_ratio(
    updated: Dict[str, Any],
    value: float,
    logs: List[str],
) -> None:
    """Crystallization-ratio rule: ratio ↔ polarity lock coupling."""
    if _is_v5(updated):
        choice = updated["archetypal_mind"].setdefault("greater_cycle", {}).setdefault("choice", {})
        old_value = choice.get("crystallization_ratio", 0.0)
        choice["crystallization_ratio"] = value
        logs.append(f"archetypal_mind.greater_cycle.choice.crystallization_ratio: {old_value} → {value}")
        tp = choice
    else:
        evol = updated.setdefault("evolutionary_dynamics", {})
        tp = evol.setdefault("teleological_polarity", {})
        old_value = tp.get("crystallization_ratio", 0.0)
        tp["crystallization_ratio"] = value
        logs.append(f"evolutionary_dynamics.teleological_polarity.crystallization_ratio: {old_value} → {value}")

    lock_status = tp.get("polarity_lock_status", "open")
    if value >= 0.7 and lock_status not in ("polarizing", "locked"):
        tp["polarity_lock_status"] = "polarizing"
        logs.append(
            "Auto-corrected polarity_lock_status → 'polarizing' "
            "(crystallization_ratio ≥ 0.7)."
        )
    elif value < 0.3 and lock_status != "open":
        tp["polarity_lock_status"] = "open"
        logs.append(
            "Auto-corrected polarity_lock_status → 'open' "
            "(crystallization_ratio < 0.3 — undetermined)."
        )


def _transition_polarity_orientation(
    updated: Dict[str, Any],
    value: str,
    logs: List[str],
) -> None:
    """Polarity orientation ↔ drives communion/agency coupling."""
    if _is_v5(updated):
        choice = updated["archetypal_mind"].setdefault("greater_cycle", {}).setdefault("choice", {})
        old_value = choice.get("dominant_orientation")
        choice["dominant_orientation"] = value
        logs.append(f"archetypal_mind.greater_cycle.choice.dominant_orientation: {old_value!r} → {value!r}")
    else:
        evol = updated.setdefault("evolutionary_dynamics", {})
        tp = evol.setdefault("teleological_polarity", {})
        old_value = tp.get("dominant_orientation")
        tp["dominant_orientation"] = value
        logs.append(
            f"evolutionary_dynamics.teleological_polarity.dominant_orientation: {old_value!r} → {value!r}"
        )

    drives = _get_drives(updated)
    if value == "cooperative_integration":
        if drives.get("agency_communion_balance") != "communion_dominant":
            drives["agency_communion_balance"] = "communion_dominant"
            logs.append(
                "Auto-corrected drives.agency_communion_balance → 'communion_dominant' "
                "(Polarity: cooperative_integration orientation)."
            )
    elif value == "extractive_separation":
        if drives.get("agency_communion_balance") != "agency_dominant":
            drives["agency_communion_balance"] = "agency_dominant"
            logs.append(
                "Auto-corrected drives.agency_communion_balance → 'agency_dominant' "
                "(Polarity: extractive_separation orientation)."
            )
