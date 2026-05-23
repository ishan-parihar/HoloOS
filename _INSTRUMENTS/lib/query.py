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
    shadow = holon.meta.get("stage", {}).get("shadow", {})
    if kind in ("dark_addictions", "dark_allergies"):
        return stage in (shadow.get("submergent", {}).get(kind) or [])
    if kind in ("golden_addictions", "golden_allergies"):
        return stage in (shadow.get("emergent", {}).get(kind) or [])
    return False


def _matches_holon_type(holon: Holon, ht: str) -> bool:
    return holon.holon_type == ht


def query(scale: str = None,
          type_code: str = None,
          holon_type: str = None,
          stage_cog: str = None,
          dark_addiction: str = None,
          dark_allergy: str = None,
          golden_addiction: str = None,
          golden_allergy: str = None,
          parent: str = None,
          tier: str = None) -> list:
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
        results.append(holon)
    return results
