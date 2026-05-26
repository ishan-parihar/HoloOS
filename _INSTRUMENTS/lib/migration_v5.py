"""v4 → v5 schema migration: flatten metabolic/evolutionary/drives into archetypal_mind block.

Field mapping:
  metabolic_dynamics.conscious_will_matrix          → archetypal_mind.lesser_cycle.matrix.state
  metabolic_dynamics.latent_emergent_potential      → archetypal_mind.lesser_cycle.potentiator.access_level
  metabolic_dynamics.environmental_inputs.*         → archetypal_mind.lesser_cycle.catalyst/experience.*
  metabolic_dynamics.contact_boundary               → archetypal_mind.lesser_cycle.contact_boundary
  evolutionary_dynamics.persistent_self_pattern     → archetypal_mind.greater_cycle.significator
  evolutionary_dynamics.structural_frame_change_*   → archetypal_mind.greater_cycle.transformation
  evolutionary_dynamics.macro_environmental_*       → archetypal_mind.greater_cycle.great_way
  evolutionary_dynamics.teleological_polarity       → archetypal_mind.greater_cycle.choice
  evolutionary_dynamics.epistemological_veil_status → archetypal_mind.ground.veil_status
  drives_and_shadows.drives                         → archetypal_mind.drives
  drives_and_shadows.shadows.submergent_*           → archetypal_mind.lesser_cycle.shadows.dark.structural_fractures
  drives_and_shadows.shadows.emergent_*             → archetypal_mind.lesser_cycle.shadows.golden.potential_horizon
  drives_and_shadows.shadows.projection_ecology     → archetypal_mind.lesser_cycle.shadows.projection_ecology
"""

import copy
from pathlib import Path
from typing import Optional

import yaml


def _load_meta(path: Path) -> dict:
    try:
        with open(path) as f:
            return yaml.safe_load(f) or {}
    except Exception:
        return {}


def _save_meta(path: Path, meta: dict) -> None:
    tmp = path.with_suffix(".yaml.tmp")
    with open(tmp, "w") as f:
        yaml.safe_dump(meta, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
    tmp.replace(path)


def build_archetypal_mind(meta: dict) -> dict:
    """Construct archetypal_mind block from old-location fields. Non-destructive — original dict unchanged."""
    md = meta.get("metabolic_dynamics") or {}
    ed = meta.get("evolutionary_dynamics") or {}
    ds = meta.get("drives_and_shadows") or {}
    drives_old = ds.get("drives") or {}
    shadows_old = ds.get("shadows") or {}
    env = md.get("environmental_inputs") or {}
    mac = ed.get("macro_environmental_container") or {}
    tp = ed.get("teleological_polarity") or {}
    psp = ed.get("persistent_self_pattern") or {}
    sfc = ed.get("structural_frame_change_status") or {}
    pestle_old = mac.get("pestle_alignment") or {}

    # Expand flat pestle strings into {alignment, catalyst_intensity} objects
    pestle_new = {}
    for dim in ("political", "economic", "social", "technological", "legal", "environmental"):
        old_val = pestle_old.get(dim, "")
        pestle_new[dim] = {"alignment": old_val, "catalyst_intensity": 0.0}

    am: dict = {
        "ground": {
            "veil_status": ed.get("epistemological_veil_status", "undetermined"),
            "veil_penetration_events": [],
            "intelligent_infinity_orientation": {
                "description": "",
                "access_quality": "undetermined",
            },
        },
        "lesser_cycle": {
            "matrix": {
                "state": md.get("conscious_will_matrix", "undetermined"),
                "dominant_knot_active": None,
                "clarification_history": [],
            },
            "potentiator": {
                "access_level": md.get("latent_emergent_potential", "undetermined"),
                "blocked_horizons": [],
                "gateway_events": [],
            },
            "catalyst": {
                "active_catalysts": [],
                "ingestion_rate": env.get("catalyst_ingestion_rate", "undetermined"),
                "dominant_unfinished_business": md.get("contact_boundary", {}).get("dominant_unfinished_business", ""),
                "catalyst_log_ref": "_Synthesis/_CATALYST_LOG.jsonl",
            },
            "experience": {
                "processing_quality": env.get("processing_quality", "undetermined"),
                "deviation_events": [],
                "integration_trajectory": env.get("integration_trajectory", "undetermined"),
                "experience_log_ref": "_Synthesis/_EXPERIENCE_LOG.jsonl",
            },
            "contact_boundary": {
                "permeability_state": (md.get("contact_boundary") or {}).get("permeability_state", "undetermined"),
                "distortion_mode": (md.get("contact_boundary") or {}).get("distortion_mode", "undetermined"),
                "dominant_unfinished_business": (md.get("contact_boundary") or {}).get("dominant_unfinished_business", ""),
            },
            "shadows": {
                "dark": {
                    "structural_fractures": copy.deepcopy(shadows_old.get("submergent_structural_fractures", [])),
                    "addiction_concentrations": {},
                    "allergy_concentrations": {},
                },
                "golden": {
                    "potential_horizon": copy.deepcopy(shadows_old.get("emergent_potential_horizon", [])),
                    "addiction_concentrations": {},
                    "allergy_concentrations": {},
                },
                "projection_ecology": copy.deepcopy(shadows_old.get("projection_ecology", {"dark_targets": [], "golden_targets": []})),
                "atman_project": {
                    "rationalization": {"active": False, "intensity": 0.0, "signature": ""},
                    "isolation": {"active": False, "intensity": 0.0, "signature": ""},
                    "desacralizing": {"active": False, "intensity": 0.0, "signature": ""},
                    "substitution": {"active": False, "intensity": 0.0, "signature": ""},
                },
                "jonah_complex": {
                    "active": False,
                    "specific_greatness_refused": "",
                },
            },
        },
        "greater_cycle": {
            "significator": {
                "description": psp.get("description", ""),
                "crystallization_degree": psp.get("crystallization_degree", "undetermined"),
                "hierophant_phase": "undetermined",
                "persistent_pattern_history": [],
                "covenant_with_spirit": "",
            },
            "transformation": {
                "current_phase": sfc.get("transition_state", "undetermined"),
                "crucible_intensity": sfc.get("crucible_intensity", "undetermined"),
                "transformation_history": [],
                "active_crucible_ref": None,
            },
            "great_way": {
                "container_id": mac.get("parent_holon_id"),
                "ambient_container_id": mac.get("ambient_container_id"),
                "pestle": pestle_new,
                "co_creation_partners": [],
                "chariot_orientation": "undetermined",
            },
            "choice": {
                "dominant_orientation": tp.get("dominant_orientation", "undetermined"),
                "crystallization_ratio": tp.get("crystallization_ratio", 0.0),
                "micro_choice_log_ref": "_Synthesis/_CHOICE_LEDGER.jsonl",
                "polarity_lock_status": tp.get("polarity_lock_status", "undetermined"),
            },
        },
        "drives": copy.deepcopy(drives_old) if drives_old else {
            "primary_vector": "undetermined",
            "momentum": "undetermined",
            "inertia": "undetermined",
            "eros_agape_balance": "undetermined",
            "agency_communion_balance": "undetermined",
            "distortion_factors": [],
        },
    }
    return am


def migrate_holon_meta_v4_to_v5(
    holon_path: Path,
    dry_run: bool = False,
    remove_old_blocks: bool = False,
) -> list[str]:
    """Migrate one holon's _meta.yaml from v4 flat blocks to v5 archetypal_mind.

    Returns log messages. Set remove_old_blocks=True only when sure everything
    reads from the new location.
    """
    meta_path = holon_path / "_meta.yaml"
    if not meta_path.exists():
        return []

    meta = _load_meta(meta_path)
    if meta.get("holon_class") not in ("specific",):
        return []

    # Already migrated?
    if "archetypal_mind" in meta:
        return [f"  SKIP (already v5): {holon_path.name}"]

    # Need at least one of the old blocks to have something to migrate
    has_old = any(k in meta for k in ("metabolic_dynamics", "evolutionary_dynamics", "drives_and_shadows"))
    if not has_old:
        return [f"  SKIP (no v4 blocks): {holon_path.name}"]

    am = build_archetypal_mind(meta)
    logs = [f"  MIGRATE: {holon_path.name} → archetypal_mind block built"]

    if not dry_run:
        updated = copy.deepcopy(meta)
        updated["archetypal_mind"] = am
        if remove_old_blocks:
            for old in ("metabolic_dynamics", "evolutionary_dynamics", "drives_and_shadows"):
                updated.pop(old, None)
            logs.append("    Removed old flat blocks.")
        _save_meta(meta_path, updated)

    return logs


def run_migration_v4_to_v5(
    universe_root: Path,
    dry_run: bool = False,
    remove_old_blocks: bool = False,
) -> dict:
    """Migrate all specific holons under universe_root.

    Returns {holon_rel_path: [log_messages]}.
    """
    results = {}
    meta_files = sorted(
        universe_root.rglob("_meta.yaml"),
        key=lambda p: len(p.parts),
        reverse=True,
    )
    for meta_file in meta_files:
        hpath = meta_file.parent
        logs = migrate_holon_meta_v4_to_v5(hpath, dry_run=dry_run, remove_old_blocks=remove_old_blocks)
        if logs:
            results[str(hpath)] = logs
    return results


def has_old_blocks(meta: dict) -> bool:
    return any(k in meta for k in ("metabolic_dynamics", "evolutionary_dynamics", "drives_and_shadows"))
