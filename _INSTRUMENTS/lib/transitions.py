"""Metadata state transition engine.

Handles atomic, safe transitions of co-dependent fields in ``_meta.yaml``
to prevent Drive-Shadow coupling deadlocks.  Returns ``(updated_dict, logs)``
tuples without writing to disk — the caller is responsible for persistence.
"""

import copy
from typing import Any, Dict, List, Tuple

from . import meta_compat as mc
from .utils import is_undetermined, read_reservoir_fill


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


def _transition_distortion_mode(
    updated: Dict[str, Any],
    value: str,
    logs: List[str],
) -> None:
    """Handle ``contact_boundary.distortion_mode`` transitions.

    Includes reservoir dynamics: distortion changes affect M/P fill levels
    per Doc 06 Section 10 coupling rules.
    """
    old_value = mc.distortion_mode(updated)
    mc.set_distortion_mode(updated, value)
    logs.append(f"contact_boundary.distortion_mode: {old_value!r} → {value!r}")

    if value == "isolation":
        _apply_stagnation_correction(updated, logs)
        _apply_reservoir_correction(updated, "isolation", logs)
    elif value == "confluence":
        _apply_dissolution_correction(updated, logs)
        _apply_reservoir_correction(updated, "confluence", logs)
    elif value == "retroflection":
        _apply_reservoir_correction(updated, "retroflection", logs)
    elif value == "projection":
        _apply_reservoir_correction(updated, "projection", logs)


def _apply_stagnation_correction(
    updated: Dict[str, Any],
    logs: List[str],
) -> None:
    """Stagnation rule: isolation → momentum=stagnant, inertia=extreme."""
    if mc.momentum(updated) != "stagnant":
        mc.set_momentum(updated, "stagnant")
        logs.append(
            "Auto-corrected drives.momentum → 'stagnant' "
            "(Stagnation Rule: boundary isolation)."
        )

    if mc.inertia(updated) != "extreme":
        mc.set_inertia(updated, "extreme")
        logs.append(
            "Auto-corrected drives.inertia → 'extreme' "
            "(Stagnation Rule: boundary isolation)."
        )


def _apply_dissolution_correction(
    updated: Dict[str, Any],
    logs: List[str],
) -> None:
    """Dissolution rule: confluence → primary_vector=erratic."""
    if mc.primary_vector(updated) != "erratic":
        mc.set_primary_vector(updated, "erratic")
        logs.append(
            "Auto-corrected drives.primary_vector → 'erratic' "
            "(Dissolution Rule: boundary confluence)."
        )


def _transition_submergent_structural_fractures(
    updated: Dict[str, Any],
    value: Any,
    logs: List[str],
) -> None:
    old_value = mc.dark_fractures(updated)
    mc.set_dark_fractures(updated, value)
    logs.append(f"shadows.dark_fractures: {old_value!r} → {value!r}")
    if isinstance(value, list) and len(value) > 0:
        _apply_drainage_correction(updated, logs)


def _transition_emergent_potential_horizon(
    updated: Dict[str, Any],
    value: Any,
    logs: List[str],
) -> None:
    old_value = mc.golden_horizon(updated)
    mc.set_golden_horizon(updated, value)
    logs.append(f"shadows.golden_horizon: {old_value!r} → {value!r}")
    if isinstance(value, list):
        active_mechanisms = {"rationalization", "isolation", "desacralizing", "substitution"}
        has_active_resistance = any(
            isinstance(item, dict) and item.get("resistance_mechanism") in active_mechanisms
            for item in value
        )
        if has_active_resistance:
            _apply_stalling_correction(updated, logs)


def _apply_drainage_correction(updated: Dict[str, Any], logs: List[str]) -> None:
    if mc.momentum(updated) not in ("low", "stagnant"):
        mc.set_momentum(updated, "low")
        logs.append(
            "Auto-corrected drives.momentum → 'low' "
            "(Drainage Rule: submergent fractures present)."
        )


def _apply_stalling_correction(updated: Dict[str, Any], logs: List[str]) -> None:
    if mc.eros_agape_balance(updated) == "ascending_dominant":
        mc.set_eros_agape_balance(updated, "balanced")
        logs.append(
            "Auto-corrected drives.eros_agape_balance → 'balanced' "
            "(Stalling Rule: active emergent resistance)."
        )
    if mc.primary_vector(updated) == "eros":
        mc.set_primary_vector(updated, "balanced")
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
    old_value = mc.veil_status(updated)
    mc.set_veil_status(updated, value)
    logs.append(f"veil_status: {old_value!r} → {value!r}")

    if value == "lifted":
        horizon = mc.golden_horizon(updated)
        if horizon:
            cleared = [
                {**item, "status": "accessible"} if isinstance(item, dict) else item
                for item in horizon
            ]
            mc.set_golden_horizon(updated, cleared)
            logs.append(
                "Auto-updated golden_horizon items → status='accessible' "
                "(Veil lifted: emergent potentials unblocked)."
            )


def _transition_crystallization_ratio(
    updated: Dict[str, Any],
    value: float,
    logs: List[str],
) -> None:
    """Crystallization-ratio rule: ratio ↔ polarity lock coupling."""
    cp = mc.choice_polarity(updated)
    old_value = cp.get("crystallization_ratio", 0.0)
    mc.set_crystallization_ratio(updated, value)
    logs.append(f"crystallization_ratio: {old_value} → {value}")

    lock_status = cp.get("polarity_lock_status", "open")
    if value >= 0.7 and lock_status not in ("polarizing", "locked"):
        mc.set_polarity_lock_status(updated, "polarizing")
        logs.append(
            "Auto-corrected polarity_lock_status → 'polarizing' "
            "(crystallization_ratio ≥ 0.7)."
        )
    elif value < 0.3 and lock_status != "open":
        mc.set_polarity_lock_status(updated, "open")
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
    cp = mc.choice_polarity(updated)
    old_value = cp.get("dominant_orientation")
    mc.set_dominant_orientation(updated, value)
    logs.append(f"dominant_orientation: {old_value!r} → {value!r}")

    if value == "cooperative_integration":
        if mc.drives(updated).get("agency_communion_balance") != "communion_dominant":
            mc.set_agency_communion_balance(updated, "communion_dominant")
            logs.append(
                "Auto-corrected drives.agency_communion_balance → 'communion_dominant' "
                "(Polarity: cooperative_integration orientation)."
            )
    elif value == "extractive_separation":
        if mc.drives(updated).get("agency_communion_balance") != "agency_dominant":
            mc.set_agency_communion_balance(updated, "agency_dominant")
            logs.append(
                "Auto-corrected drives.agency_communion_balance → 'agency_dominant' "
                "(Polarity: extractive_separation orientation)."
            )


# ─── Reservoir dynamics (Doc 06/07 coupling rules) ───────────

def _apply_reservoir_correction(
    updated: Dict[str, Any],
    distortion: str,
    logs: List[str],
) -> None:
    """Update reservoir fill levels based on contact-boundary distortion.

    Per Doc 06 Section 10:
    - isolation: Matrix accumulates (M rises), Potentiator starves (P drops)
    - confluence: Matrix drains (M drops), Potentiator floods (P rises)
    - retroflection: Boundary turns inward → M increases, C increases
    - projection: Boundary expels → E increases, M decreases
    """
    if "archetypal_mind" not in updated:
        return

    lc = updated["archetypal_mind"].setdefault("lesser_cycle", {})
    matrix = lc.setdefault("matrix", {})
    potentiator = lc.setdefault("potentiator", {})
    catalyst = lc.setdefault("catalyst", {})
    experience = lc.setdefault("experience", {})

    # Read current fill levels
    M = read_reservoir_fill(matrix)
    P = read_reservoir_fill(potentiator)
    C = read_reservoir_fill(catalyst, "ingestion_rate")
    E = read_reservoir_fill(experience, "processing_quality")

    delta = 0.15  # distortion-driven fill shift

    if distortion == "isolation":
        M = min(1.0, M + delta)
        P = max(0.0, P - delta)
        C = max(0.0, C - delta * 0.5)
        logs.append(
            f"Reservoir correction (isolation): M {M-delta:.2f}→{M:.2f}, "
            f"P {P+delta:.2f}→{P:.2f}"
        )
    elif distortion == "confluence":
        M = max(0.0, M - delta)
        P = min(1.0, P + delta)
        E = min(1.0, E + delta * 0.5)
        logs.append(
            f"Reservoir correction (confluence): M {M+delta:.2f}→{M:.2f}, "
            f"P {P-delta:.2f}→{P:.2f}"
        )
    elif distortion == "retroflection":
        M = min(1.0, M + delta * 0.8)
        C = min(1.0, C + delta * 0.5)
        logs.append(
            f"Reservoir correction (retroflection): M {M-delta*0.8:.2f}→{M:.2f}, "
            f"C {C-delta*0.5:.2f}→{C:.2f}"
        )
    elif distortion == "projection":
        E = min(1.0, E + delta)
        M = max(0.0, M - delta * 0.8)
        logs.append(
            f"Reservoir correction (projection): E {E-delta:.2f}→{E:.2f}, "
            f"M {M+delta*0.8:.2f}→{M:.2f}"
        )

    matrix["fill_level"] = round(M, 4)
    potentiator["fill_level"] = round(P, 4)
    catalyst["ingestion_rate"] = round(C, 4)
    experience["processing_quality"] = round(E, 4)


def _apply_shadow_reservoir_effects(
    updated: Dict[str, Any],
    logs: List[str],
) -> None:
    """Apply reservoir effects from active shadows (Doc 06 Section 4).

    Dark-Addiction: excess C in Matrix → M rises
    Dark-Allergy: deficient C in Matrix → M drops
    Golden-Addiction: excess E in Potentiator → P rises
    Golden-Allergy: deficient E in Potentiator → P drops
    """
    if "archetypal_mind" not in updated:
        return

    fractures = mc.dark_fractures(updated)
    horizon = mc.golden_horizon(updated)

    if not fractures and not horizon:
        return

    lc = updated["archetypal_mind"].setdefault("lesser_cycle", {})
    matrix = lc.setdefault("matrix", {})
    potentiator = lc.setdefault("potentiator", {})

    M = read_reservoir_fill(matrix)
    P = read_reservoir_fill(potentiator)
    changed = False

    # Dark-Addiction: fractures accumulate Catalyst in Matrix
    if fractures:
        shift = min(0.1, len(fractures) * 0.03)
        M = min(1.0, M + shift)
        changed = True
        logs.append(f"Shadow effect (dark fractures ×{len(fractures)}): M +{shift:.2f}")

    # Golden-Allergy: active resistance blocks Experience in Potentiator
    active_resistance = {"rationalization", "isolation", "desacralizing", "substitution"}
    block_count = sum(
        1 for item in (horizon or [])
        if isinstance(item, dict) and item.get("resistance_mechanism") in active_resistance
    )
    if block_count:
        shift = min(0.1, block_count * 0.03)
        P = max(0.0, P - shift)
        changed = True
        logs.append(f"Shadow effect (golden resistance ×{block_count}): P -{shift:.2f}")

    if changed:
        matrix["fill_level"] = round(M, 4)
        potentiator["fill_level"] = round(P, 4)
