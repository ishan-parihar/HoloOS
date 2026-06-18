"""Backward-compatible meta accessors.

Reads from archetypal_mind (v5) first, falls back to old v4 flat blocks.
All code that needs metabolic/evolutionary/drives data should use these
functions rather than accessing meta dicts directly.
"""

from typing import Any, Optional


# ── Ground / Veil ─────────────────────────────────────────────────────────────

def veil_status(meta: dict) -> str:
    am = meta.get("archetypal_mind") or {}
    if am:
        return am.get("ground", {}).get("veil_status", "undetermined")
    return (meta.get("evolutionary_dynamics") or {}).get("epistemological_veil_status", "undetermined")


# ── Lesser cycle ──────────────────────────────────────────────────────────────

def matrix_state(meta: dict) -> str:
    am = meta.get("archetypal_mind") or {}
    if am:
        return am.get("lesser_cycle", {}).get("matrix", {}).get("state", "undetermined")
    return (meta.get("metabolic_dynamics") or {}).get("conscious_will_matrix", "undetermined")


def potentiator_access(meta: dict) -> str:
    am = meta.get("archetypal_mind") or {}
    if am:
        return am.get("lesser_cycle", {}).get("potentiator", {}).get("access_level", "undetermined")
    return (meta.get("metabolic_dynamics") or {}).get("latent_emergent_potential", "undetermined")


def catalyst_ingestion_rate(meta: dict) -> str:
    am = meta.get("archetypal_mind") or {}
    if am:
        return am.get("lesser_cycle", {}).get("catalyst", {}).get("ingestion_rate", "undetermined")
    env = ((meta.get("metabolic_dynamics") or {}).get("environmental_inputs") or {})
    return env.get("catalyst_ingestion_rate", "undetermined")


def experience_processing(meta: dict) -> str:
    am = meta.get("archetypal_mind") or {}
    if am:
        return am.get("lesser_cycle", {}).get("experience", {}).get("processing_quality", "undetermined")
    env = ((meta.get("metabolic_dynamics") or {}).get("environmental_inputs") or {})
    return env.get("processing_quality", "undetermined")


def integration_trajectory(meta: dict) -> str:
    am = meta.get("archetypal_mind") or {}
    if am:
        return am.get("lesser_cycle", {}).get("experience", {}).get("integration_trajectory", "undetermined")
    env = ((meta.get("metabolic_dynamics") or {}).get("environmental_inputs") or {})
    return env.get("integration_trajectory", "undetermined")


def contact_boundary(meta: dict) -> dict:
    am = meta.get("archetypal_mind") or {}
    if am:
        return am.get("lesser_cycle", {}).get("contact_boundary") or {}
    return (meta.get("metabolic_dynamics") or {}).get("contact_boundary") or {}


def distortion_mode(meta: dict) -> str:
    return contact_boundary(meta).get("distortion_mode", "undetermined")


# ── Shadows ───────────────────────────────────────────────────────────────────

def dark_fractures(meta: dict) -> list:
    am = meta.get("archetypal_mind") or {}
    if am:
        return am.get("lesser_cycle", {}).get("shadows", {}).get("dark", {}).get("structural_fractures", [])
    return ((meta.get("drives_and_shadows") or {}).get("shadows") or {}).get("submergent_structural_fractures", [])


def golden_horizon(meta: dict) -> list:
    am = meta.get("archetypal_mind") or {}
    if am:
        return am.get("lesser_cycle", {}).get("shadows", {}).get("golden", {}).get("potential_horizon", [])
    return ((meta.get("drives_and_shadows") or {}).get("shadows") or {}).get("emergent_potential_horizon", [])


def atman_project(meta: dict) -> dict:
    am = meta.get("archetypal_mind") or {}
    if am:
        return am.get("lesser_cycle", {}).get("shadows", {}).get("atman_project") or {}
    return {}


# ── Drives ────────────────────────────────────────────────────────────────────

def drives(meta: dict) -> dict:
    am = meta.get("archetypal_mind") or {}
    if am:
        return am.get("drives") or {}
    return (meta.get("drives_and_shadows") or {}).get("drives") or {}


def momentum(meta: dict) -> str:
    return drives(meta).get("momentum", "undetermined")


def inertia(meta: dict) -> str:
    return drives(meta).get("inertia", "undetermined")


def primary_vector(meta: dict) -> str:
    return drives(meta).get("primary_vector", "undetermined")


def eros_agape_balance(meta: dict) -> str:
    return drives(meta).get("eros_agape_balance", "undetermined")


# ── Greater cycle ─────────────────────────────────────────────────────────────

def significator(meta: dict) -> dict:
    am = meta.get("archetypal_mind") or {}
    if am:
        return am.get("greater_cycle", {}).get("significator") or {}
    psp = (meta.get("evolutionary_dynamics") or {}).get("persistent_self_pattern") or {}
    return {
        "description": psp.get("description", ""),
        "crystallization_degree": psp.get("crystallization_degree", "undetermined"),
    }


def transformation(meta: dict) -> dict:
    am = meta.get("archetypal_mind") or {}
    if am:
        return am.get("greater_cycle", {}).get("transformation") or {}
    sfc = (meta.get("evolutionary_dynamics") or {}).get("structural_frame_change_status") or {}
    return {
        "current_phase": sfc.get("transition_state", "undetermined"),
        "crucible_intensity": sfc.get("crucible_intensity", "undetermined"),
    }


def choice_polarity(meta: dict) -> dict:
    am = meta.get("archetypal_mind") or {}
    if am:
        return am.get("greater_cycle", {}).get("choice") or {}
    tp = (meta.get("evolutionary_dynamics") or {}).get("teleological_polarity") or {}
    return {
        "dominant_orientation": tp.get("dominant_orientation", "undetermined"),
        "crystallization_ratio": tp.get("crystallization_ratio", 0.0),
        "polarity_lock_status": tp.get("polarity_lock_status", "undetermined"),
    }


# ── Write accessors (set values with v5/v4 routing) ──────────────────────────

def _ensure_v5(meta: dict) -> dict:
    """Ensure archetypal_mind structure exists, creating if needed."""
    return meta.setdefault("archetypal_mind", {})


def set_veil_status(meta: dict, value: str) -> None:
    """Set veil status in v5 or v4 format."""
    am = _ensure_v5(meta)
    if am:
        am.setdefault("ground", {})["veil_status"] = value
    else:
        meta.setdefault("evolutionary_dynamics", {})["epistemological_veil_status"] = value


def set_distortion_mode(meta: dict, value: str) -> None:
    """Set contact boundary distortion mode."""
    am = _ensure_v5(meta)
    if am:
        am.setdefault("lesser_cycle", {}).setdefault("contact_boundary", {})["distortion_mode"] = value
    else:
        meta.setdefault("metabolic_dynamics", {}).setdefault("contact_boundary", {})["distortion_mode"] = value


def set_momentum(meta: dict, value: str) -> None:
    """Set drives momentum."""
    am = _ensure_v5(meta)
    if am:
        am.setdefault("drives", {})["momentum"] = value
    else:
        meta.setdefault("drives_and_shadows", {}).setdefault("drives", {})["momentum"] = value


def set_inertia(meta: dict, value: str) -> None:
    """Set drives inertia."""
    am = _ensure_v5(meta)
    if am:
        am.setdefault("drives", {})["inertia"] = value
    else:
        meta.setdefault("drives_and_shadows", {}).setdefault("drives", {})["inertia"] = value


def set_primary_vector(meta: dict, value: str) -> None:
    """Set drives primary vector."""
    am = _ensure_v5(meta)
    if am:
        am.setdefault("drives", {})["primary_vector"] = value
    else:
        meta.setdefault("drives_and_shadows", {}).setdefault("drives", {})["primary_vector"] = value


def set_eros_agape_balance(meta: dict, value: str) -> None:
    """Set drives eros/agape balance."""
    am = _ensure_v5(meta)
    if am:
        am.setdefault("drives", {})["eros_agape_balance"] = value
    else:
        meta.setdefault("drives_and_shadows", {}).setdefault("drives", {})["eros_agape_balance"] = value


def set_dark_fractures(meta: dict, value: list) -> None:
    """Set dark structural fractures."""
    am = _ensure_v5(meta)
    if am:
        am.setdefault("lesser_cycle", {}).setdefault("shadows", {}).setdefault("dark", {})["structural_fractures"] = value
    else:
        meta.setdefault("drives_and_shadows", {}).setdefault("shadows", {})["submergent_structural_fractures"] = value


def set_golden_horizon(meta: dict, value: list) -> None:
    """Set golden potential horizon."""
    am = _ensure_v5(meta)
    if am:
        am.setdefault("lesser_cycle", {}).setdefault("shadows", {}).setdefault("golden", {})["potential_horizon"] = value
    else:
        meta.setdefault("drives_and_shadows", {}).setdefault("shadows", {})["emergent_potential_horizon"] = value


def set_crystallization_ratio(meta: dict, value: float) -> None:
    """Set crystallization ratio."""
    am = _ensure_v5(meta)
    if am:
        am.setdefault("greater_cycle", {}).setdefault("choice", {})["crystallization_ratio"] = value
    else:
        meta.setdefault("evolutionary_dynamics", {}).setdefault("teleological_polarity", {})["crystallization_ratio"] = value


def set_polarity_lock_status(meta: dict, value: str) -> None:
    """Set polarity lock status."""
    am = _ensure_v5(meta)
    if am:
        am.setdefault("greater_cycle", {}).setdefault("choice", {})["polarity_lock_status"] = value
    else:
        meta.setdefault("evolutionary_dynamics", {}).setdefault("teleological_polarity", {})["polarity_lock_status"] = value


def set_dominant_orientation(meta: dict, value: str) -> None:
    """Set dominant orientation."""
    am = _ensure_v5(meta)
    if am:
        am.setdefault("greater_cycle", {}).setdefault("choice", {})["dominant_orientation"] = value
    else:
        meta.setdefault("evolutionary_dynamics", {}).setdefault("teleological_polarity", {})["dominant_orientation"] = value


def set_agency_communion_balance(meta: dict, value: str) -> None:
    """Set agency/communion balance."""
    am = _ensure_v5(meta)
    if am:
        am.setdefault("drives", {})["agency_communion_balance"] = value
    else:
        meta.setdefault("drives_and_shadows", {}).setdefault("drives", {})["agency_communion_balance"] = value
