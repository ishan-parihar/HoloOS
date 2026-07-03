"""Infer-State Engine — infer undetermined fields in holon _meta.yaml from context.

Provides:
  - infer_holon_state(): Infer fields for a single holon
  - infer_all_holons():  Infer fields for all holons
"""

from pathlib import Path
from typing import Optional
import re as _re
import math as _math

from .holon import Holon, discover_holons, find_holon_by_id, load_meta, write_meta


def _dict_get(meta: dict, dotted_path: str) -> object:
    """Traverse nested dict by dotted path, returning the value or None."""
    keys = dotted_path.split(".")
    current = meta
    for key in keys:
        if not isinstance(current, dict):
            return None
        current = current.get(key)
    return current


def _dict_set(meta: dict, dotted_path: str, value: object) -> None:
    """Set a value at a dotted path in a nested dict (creates intermediate dicts)."""
    keys = dotted_path.split(".")
    current = meta
    for key in keys[:-1]:
        if key not in current or not isinstance(current[key], dict):
            current[key] = {}
        current = current[key]
    current[keys[-1]] = value


def _is_undetermined(val: object) -> bool:
    """Check if a value is effectively 'undetermined' (string or missing)."""
    if val is None:
        return True
    if isinstance(val, str) and val.strip() in ("undetermined", "", "—"):
        return True
    return False


def infer_holon_state(holon: Holon, dry_run: bool = False) -> dict:
    """Analyze a holon's _meta.yaml and infer undetermined fields from context.

    Args:
        holon: Holon object with loaded meta.
        dry_run: If True, only report what would change without writing.

    Returns:
        Dict of {field_path: (old_value, inferred_value)} for changes made.
    """
    meta = holon.meta
    changes: dict[str, tuple] = {}

    if not meta:
        return changes

    # ── Helper to apply inference ──────────────────────────────
    def _infer(field_path: str, new_value: object) -> None:
        old_val = _dict_get(meta, field_path)
        if not _is_undetermined(old_val):
            return
        changes[field_path] = (old_val, new_value)
        if not dry_run:
            _dict_set(meta, field_path, new_value)

    # ── Read useful context values ─────────────────────────────
    transition_state = _dict_get(meta, "evolutionary_dynamics.structural_frame_change_status.transition_state")
    distortion_mode = _dict_get(meta, "metabolic_dynamics.contact_boundary.distortion_mode")
    cog_stage = holon.cog_stage
    eros_agape = _dict_get(meta, "drives_and_shadows.drives.eros_agape_balance")

    # ── Rule 1: conscious_will_matrix ─────────────────────────
    if transition_state == "stable":
        _infer("metabolic_dynamics.conscious_will_matrix", "awake")
    elif transition_state in ("unstable", "disintegrating"):
        _infer("metabolic_dynamics.conscious_will_matrix", "searching")

    # ── Rule 2: latent_emergent_potential ─────────────────────
    if distortion_mode == "confluence":
        _infer("metabolic_dynamics.latent_emergent_potential", "ignited")
    elif distortion_mode == "isolation":
        _infer("metabolic_dynamics.latent_emergent_potential", "dormant")
    elif distortion_mode == "retroflection":
        _infer("metabolic_dynamics.latent_emergent_potential", "building")
    elif distortion_mode and _is_undetermined(_dict_get(meta, "metabolic_dynamics.latent_emergent_potential")):
        _infer("metabolic_dynamics.latent_emergent_potential", "contained")

    # ── Rule 3: crystallization_degree ────────────────────────
    if cog_stage:
        cog = cog_stage.strip()
        if cog in ("L1", "L2") or cog == "":
            _infer("evolutionary_dynamics.persistent_self_pattern.crystallization_degree", "low")
        elif cog in ("L3", "L4") or cog.startswith(("L3", "L4")):
            _infer("evolutionary_dynamics.persistent_self_pattern.crystallization_degree", "moderate")
        elif cog.startswith("L") and cog[1:].isdigit() and int(cog[1:]) >= 5:
            _infer("evolutionary_dynamics.persistent_self_pattern.crystallization_degree", "high")

    # ── Rule 4: teleological_polarity.dominant_orientation ─────
    if eros_agape and not _is_undetermined(eros_agape):
        # Expect format like "eros_dominant" or "agape_dominant" or numbers
        eros_agape_str = str(eros_agape).lower()
        if "eros" in eros_agape_str and "agape" not in eros_agape_str:
            _infer("evolutionary_dynamics.teleological_polarity.dominant_orientation", "STS")
        elif "agape" in eros_agape_str and "eros" not in eros_agape_str:
            _infer("evolutionary_dynamics.teleological_polarity.dominant_orientation", "STO")
        elif "ascending" in eros_agape_str or (isinstance(eros_agape, (int, float)) and eros_agape > 0.5):
            _infer("evolutionary_dynamics.teleological_polarity.dominant_orientation", "STS")
        elif "descending" in eros_agape_str or (isinstance(eros_agape, (int, float)) and eros_agape < 0.5):
            _infer("evolutionary_dynamics.teleological_polarity.dominant_orientation", "STO")

    # ── Rule 5: drives.momentum ───────────────────────────────
    if distortion_mode == "isolation":
        _infer("drives_and_shadows.drives.momentum", "stagnant")
    elif distortion_mode == "confluence":
        _infer("drives_and_shadows.drives.momentum", "erratic")
    elif distortion_mode == "retroflection":
        _infer("drives_and_shadows.drives.momentum", "low")
    elif distortion_mode and distortion_mode not in ("undetermined", ""):
        _infer("drives_and_shadows.drives.momentum", "stable")

    # ── Rule 6: quantum_isomorphism fields (v4.0+) ──────────────
    scale_code = holon.scale_code
    _infer_qim_boundary_depth(meta, scale_code, _infer)
    _infer_qim_symmetry(meta, _infer)
    _infer("quantum_isomorphism.relational_alignment_ml", 0)
    # polarity_ms remains "undetermined" — no automatic inference

    # ── Rule 7: goldilocks_zone fields (v4.0+) ──────────────────
    _infer("goldilocks_zone.contact_boundary_coupling_cc", 0.5)
    _infer("goldilocks_zone.environmental_catalyst_delta_phi", 0.5)
    _infer("goldilocks_zone.resonance_intensity_i_res", 0.5)
    _infer("goldilocks_zone.gamma_scaling_constant", 1.0)
    _infer("goldilocks_zone.coupling_threshold_min", 0.2)
    _infer("goldilocks_zone.coupling_threshold_max", 0.8)
    _infer_goldilocks_pathology(meta, _infer)
    _infer_goldilocks_transition(meta, _infer)

    # Write changes if not dry-run and any changes were made
    if not dry_run and changes:
        write_meta(holon.path, meta)

    return changes


def _scale_to_boundary_depth(scale_code: str) -> int:
    """Map holon scale code (S00-S80) to QIM boundary depth n (1-19)."""
    m = _re.search(r'\d+', str(scale_code))
    if m:
        n = int(m.group())
        if n == 0:
            return 1
        return min(n, 19)
    return 1


def _boundary_depth_to_subshell(n: int) -> str:
    """Map boundary depth n to subshell geometry l (s/p/d/f)."""
    if 1 <= n <= 3:
        return "s"
    elif 4 <= n <= 6:
        return "p"
    elif 7 <= n <= 11:
        return "d"
    elif 12 <= n <= 19:
        return "f"
    return "s"


def _infer_qim_boundary_depth(meta: dict, scale_code: str, infer_fn) -> None:
    """Infer quantum_isomorphism.boundary_depth_n from scale code."""
    if not scale_code or scale_code in ("undetermined", ""):
        return
    n = _scale_to_boundary_depth(scale_code)
    infer_fn("quantum_isomorphism.boundary_depth_n", n)


def _infer_qim_symmetry(meta: dict, infer_fn) -> None:
    """Infer quantum_isomorphism.symmetry_geometry_l from boundary_depth_n."""
    n_val = _dict_get(meta, "quantum_isomorphism.boundary_depth_n")
    if n_val is None or n_val == "undetermined":
        return
    try:
        n = int(n_val)
    except (TypeError, ValueError):
        return
    l_val = _boundary_depth_to_subshell(n)
    infer_fn("quantum_isomorphism.symmetry_geometry_l", l_val)


def _infer_goldilocks_pathology(meta: dict, infer_fn) -> None:
    """Infer goldilocks_zone.pathology_state from contact_boundary_coupling_cc.

    - Cc < Cmin → isolation
    - Cc > Cmax → confluence
    - otherwise → balanced
    """
    cc_val = _dict_get(meta, "goldilocks_zone.contact_boundary_coupling_cc")
    c_min = _dict_get(meta, "goldilocks_zone.coupling_threshold_min")
    c_max = _dict_get(meta, "goldilocks_zone.coupling_threshold_max")

    try:
        cc = float(cc_val) if cc_val not in (None, "undetermined") else 0.5
        cmin = float(c_min) if c_min not in (None, "undetermined") else 0.2
        cmax = float(c_max) if c_max not in (None, "undetermined") else 0.8
    except (TypeError, ValueError):
        return

    if cc < cmin:
        infer_fn("goldilocks_zone.pathology_state", "isolation")
    elif cc > cmax:
        infer_fn("goldilocks_zone.pathology_state", "confluence")
    else:
        infer_fn("goldilocks_zone.pathology_state", "balanced")


def _infer_goldilocks_transition(meta: dict, infer_fn) -> None:
    """Infer goldilocks_zone.scale_transition_status from Cc proximity to thresholds.

    - Within 0.05 of either threshold → approaching
    - Otherwise → stable
    """
    cc_val = _dict_get(meta, "goldilocks_zone.contact_boundary_coupling_cc")
    c_min = _dict_get(meta, "goldilocks_zone.coupling_threshold_min")
    c_max = _dict_get(meta, "goldilocks_zone.coupling_threshold_max")

    try:
        cc = float(cc_val) if cc_val not in (None, "undetermined") else 0.5
        cmin = float(c_min) if c_min not in (None, "undetermined") else 0.2
        cmax = float(c_max) if c_max not in (None, "undetermined") else 0.8
    except (TypeError, ValueError):
        return

    proximity = 0.05
    if abs(cc - cmin) < proximity or abs(cc - cmax) < proximity:
        infer_fn("goldilocks_zone.scale_transition_status", "approaching")
    else:
        infer_fn("goldilocks_zone.scale_transition_status", "stable")


def infer_all_holons(dry_run: bool = False) -> dict:
    """Infer state for all holons.

    Args:
        dry_run: If True, preview changes without writing.

    Returns:
        Dict of {holon_id: {field_path: (old_value, inferred_value)}}.
    """
    results: dict[str, dict] = {}
    for holon in discover_holons():
        hid = holon.holon_id
        if not hid:
            continue
        changes = infer_holon_state(holon, dry_run=dry_run)
        if changes:
            results[hid] = changes
    return results
