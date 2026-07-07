"""Query: filter holons by scale, type, stage, shadow, etc."""

from typing import Iterator, Callable

from .holon import discover_holons, Holon


def _matches_scale(holon: Holon, scale: str) -> bool:
    return holon.scale_code == scale


def _matches_type(holon: Holon, typ: str) -> bool:
    return holon.type_code == typ


def _matches_stage_cog(holon: Holon, stage: str) -> bool:
    return stage in (holon.meta.get("stage", {}).get("center_of_gravity") or [])


def _matches_shadow(holon: Holon, kind: str, stage: str) -> bool:
    """kind = 'dark_addictions' | 'dark_allergies' | 'golden_addictions' | 'golden_allergies'"""
    ds = holon.meta.get("drives_and_shadows", {}) or {}
    shadows = ds.get("shadows", {}) or {}
    
    if kind == "dark_addictions":
        fractures = shadows.get("submergent_structural_fractures", []) or []
        return any(
            isinstance(f, dict) and f.get("originating_stage") == stage and f.get("distortion_type") == "addiction"
            for f in fractures
        )
    elif kind == "dark_allergies":
        fractures = shadows.get("submergent_structural_fractures", []) or []
        return any(
            isinstance(f, dict) and f.get("originating_stage") == stage and f.get("distortion_type") == "allergy"
            for f in fractures
        )
    elif kind == "golden_addictions":
        horizon = shadows.get("emergent_potential_horizon", []) or []
        return any(
            isinstance(h, dict) and h.get("target_stage") == stage and
            h.get("resistance_mechanism") == "substitution"
            for h in horizon
        )
    elif kind == "golden_allergies":
        horizon = shadows.get("emergent_potential_horizon", []) or []
        return any(
            isinstance(h, dict) and h.get("target_stage") == stage and
            h.get("resistance_mechanism") in ("isolation", "desacralizing", "rationalization")
            for h in horizon
        )
    return False


def _matches_holon_type(holon: Holon, ht: str) -> bool:
    return holon.holon_type == ht


def _matches_qim_s(holon: Holon, val: str) -> bool:
    qim = holon.meta.get("quantum_isomorphism", {}) or {}
    return qim.get("symmetry_geometry_l") == val


def _matches_pathology(holon: Holon, val: str) -> bool:
    gz = holon.meta.get("goldilocks_zone", {}) or {}
    return gz.get("pathology_state") == val


def _matches_scale_transition(holon: Holon, val: str) -> bool:
    gz = holon.meta.get("goldilocks_zone", {}) or {}
    return gz.get("scale_transition_status") == val


def query(scale: str = None,
          type_code: str = None,
          holon_type: str = None,
          stage_cog: str = None,
          dark_addiction: str = None,
          dark_allergy: str = None,
          golden_addiction: str = None,
          golden_allergy: str = None,
          parent: str = None,
          tier: str = None,
          conscious_will: str = None,
          distortion_mode: str = None,
          transition_state: str = None,
          teleological_polarity: str = None,
          drives_momentum: str = None,
          qim_s: str = None,
          pathology: str = None,
          scale_transition: str = None) -> list:
    """Filter holons by criteria. Returns list of matching Holon objects."""
    results = []
    for holon in discover_holons():
        if scale and not _matches_scale(holon, scale):
            continue
        if type_code and not _matches_type(holon, type_code):
            continue
        if holon_type and not _matches_holon_type(holon, holon_type):
            continue
        if stage_cog and not _matches_stage_cog(holon, stage_cog):
            continue
        if dark_addiction and not _matches_shadow(holon, "dark_addictions", dark_addiction):
            continue
        if dark_allergy and not _matches_shadow(holon, "dark_allergies", dark_allergy):
            continue
        if golden_addiction and not _matches_shadow(holon, "golden_addictions", golden_addiction):
            continue
        if golden_allergy and not _matches_shadow(holon, "golden_allergies", golden_allergy):
            continue
        if parent and holon.canonical_parent != parent:
            continue
        if tier and holon.meta.get("stage", {}).get("tier") != tier:
            continue
        if conscious_will and holon.meta.get("metabolic_dynamics", {}).get("conscious_will_matrix") != conscious_will:
            continue
        if distortion_mode and holon.meta.get("metabolic_dynamics", {}).get("contact_boundary", {}).get("distortion_mode") != distortion_mode:
            continue
        if transition_state and holon.meta.get("evolutionary_dynamics", {}).get("structural_frame_change_status", {}).get("transition_state") != transition_state:
            continue
        if teleological_polarity and holon.meta.get("evolutionary_dynamics", {}).get("teleological_polarity", {}).get("dominant_orientation") != teleological_polarity:
            continue
        if drives_momentum and holon.meta.get("drives_and_shadows", {}).get("drives", {}).get("momentum") != drives_momentum:
            continue
        if qim_s and not _matches_qim_s(holon, qim_s):
            continue
        if pathology and not _matches_pathology(holon, pathology):
            continue
        if scale_transition and not _matches_scale_transition(holon, scale_transition):
            continue
        results.append(holon)
    return results
