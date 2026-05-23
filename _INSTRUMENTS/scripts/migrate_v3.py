#!/usr/bin/env python3
import sys
from pathlib import Path
import yaml

def find_repo_root() -> Path:
    return Path("/home/ishanp/Documents/CivilizationOS")

def migrate_meta_file(file_path: Path):
    print(f"Migrating {file_path}")
    with open(file_path, "r", encoding="utf-8") as f:
        try:
            meta = yaml.safe_load(f)
        except Exception as e:
            print(f"Error parsing YAML in {file_path}: {e}")
            return False

    if not meta:
        print(f"Empty YAML in {file_path}")
        return False

    # Extract info needed
    slug = meta.get("slug", file_path.parent.name.lower().replace("_", "-"))
    stage = meta.get("stage", {})
    relations = meta.get("relations", {})
    vertical = relations.get("vertical", {})
    parent_id = vertical.get("canonical_parent")

    # 1. stage.veil_status -> epistemological_veil_status
    veil_status = stage.get("veil_status", "undetermined")
    valid_veils = {"heavy", "thinning", "translucent", "lifted", "undetermined"}
    if veil_status not in valid_veils:
        veil_status = "undetermined"

    # 2. stage.archetypal_mind.choice_polarity -> teleological_polarity.dominant_orientation
    archetypal_mind = stage.get("archetypal_mind", {})
    choice_polarity = archetypal_mind.get("choice_polarity", "undetermined")
    
    # Map orientation
    dominant_orientation = "undetermined"
    if choice_polarity in ("sto", "service-to-others", "cooperative_integration"):
        dominant_orientation = "cooperative_integration"
    elif choice_polarity in ("sts", "service-to-self", "extractive_separation"):
        dominant_orientation = "extractive_separation"
    elif choice_polarity in ("balanced", "balanced"):
        dominant_orientation = "balanced"

    # 3. stage.archetypal_mind.significator -> persistent_self_pattern.description
    significator = archetypal_mind.get("significator", "undetermined")

    # 4. stage.archetypal_mind.transformation_phase -> structural_frame_change_status.transition_state
    trans_phase = archetypal_mind.get("transformation_phase", "undetermined")
    valid_trans = {"stable", "disequilibrium", "phase_transition", "reintegration", "undetermined"}
    if trans_phase not in valid_trans:
        trans_phase = "undetermined"

    # 5. Extract legacy shadow
    legacy_shadow = stage.get("shadow", {})
    submergent = legacy_shadow.get("submergent", {})
    dark_addictions = submergent.get("dark_addictions", [])
    dark_allergies = submergent.get("dark_allergies", [])
    
    emergent = legacy_shadow.get("emergent", {})
    golden_addictions = emergent.get("golden_addictions", [])
    golden_allergies = emergent.get("golden_allergies", [])

    submergent_fractures = []
    # Map dark additions
    if isinstance(dark_addictions, list):
        for s in dark_addictions:
            submergent_fractures.append({
                "id": f"{slug}_submergent_{s}_addiction",
                "originating_stage": s,
                "distortion_type": "addiction",
                "repressed_content": "undetermined"
            })
    # Map dark allergies
    if isinstance(dark_allergies, list):
        for s in dark_allergies:
            submergent_fractures.append({
                "id": f"{slug}_submergent_{s}_allergy",
                "originating_stage": s,
                "distortion_type": "allergy",
                "repressed_content": "undetermined"
            })

    potential_horizons = []
    # Map golden additions
    if isinstance(golden_addictions, list):
        for s in golden_addictions:
            potential_horizons.append({
                "id": f"{slug}_emergent_{s}_addiction",
                "target_stage": s,
                "resistance_mechanism": "undetermined",
                "potential_capacity": "undetermined"
            })
    # Map golden allergies
    if isinstance(golden_allergies, list):
        for s in golden_allergies:
            potential_horizons.append({
                "id": f"{slug}_emergent_{s}_allergy",
                "target_stage": s,
                "resistance_mechanism": "undetermined",
                "potential_capacity": "undetermined"
            })

    # Clean up stage: remove v2.1 keys
    new_stage = {
        "center_of_gravity": stage.get("center_of_gravity", []),
        "ascending": stage.get("ascending", []),
        "descending": stage.get("descending", []),
        "quadrant_stages": stage.get("quadrant_stages", {"UL": [], "UR": [], "LL": [], "LR": []})
    }

    # Build metabolic_dynamics
    metabolic_dynamics = {
        "conscious_will_matrix": "undetermined",
        "latent_emergent_potential": "undetermined",
        "environmental_inputs": {
            "catalyst_ingestion_rate": "undetermined",
            "processing_quality": "undetermined",
            "integration_trajectory": "undetermined",
        },
        "contact_boundary": {
            "permeability_state": "undetermined",
            "distortion_mode": "undetermined",
            "dominant_unfinished_business": "undetermined",
        }
    }

    # Build evolutionary_dynamics
    evolutionary_dynamics = {
        "persistent_self_pattern": {
            "description": significator,
            "crystallization_degree": "undetermined",
        },
        "structural_frame_change_status": {
            "transition_state": trans_phase,
            "crucible_intensity": "undetermined",
        },
        "macro_environmental_container": {
            "parent_holon_id": parent_id,
            "pestle_alignment": {
                "political": "undetermined",
                "economic": "undetermined",
                "social": "undetermined",
                "technological": "undetermined",
                "legal": "undetermined",
                "environmental": "undetermined",
            }
        },
        "teleological_polarity": {
            "dominant_orientation": dominant_orientation,
            "crystallization_ratio": 0.0,
        },
        "epistemological_veil_status": veil_status,
    }

    # Build drives_and_shadows
    drives_and_shadows = {
        "drives": {
            "primary_vector": "undetermined",
            "momentum": "undetermined",
            "inertia": "undetermined",
            "eros_agape_balance": "undetermined",
            "agency_communion_balance": "undetermined",
            "distortion_factors": [],
        },
        "shadows": {
            "submergent_structural_fractures": submergent_fractures,
            "emergent_potential_horizon": potential_horizons,
            "substitute_transcendence_mechanisms": [],
            "actualization_resistance": [],
            "projection_ecology": {
                "dark_targets": [],
                "golden_targets": [],
            },
            "quadrant_expressions": {
                "UL": "undetermined",
                "UR": "undetermined",
                "LL": "undetermined",
                "LR": "undetermined",
            }
        }
    }

    # Let's perform diagnostics adjustment:
    # Rule 3: Drainage: if submergent_structural_fractures present, drives.momentum must be "low" or "stagnant"
    if len(submergent_fractures) > 0:
        drives_and_shadows["drives"]["momentum"] = "low"

    # Construct the migrated meta dict in correct order
    migrated_meta = {}
    
    # Copy root fields
    for field_name in ["holon_id", "slug", "name", "aliases", "holon_type", "scale_code", "type_code", "relations"]:
        if field_name in meta:
            migrated_meta[field_name] = meta[field_name]
            
    # Add new/modified fields
    migrated_meta["stage"] = new_stage
    if "lines" in meta:
        migrated_meta["lines"] = meta["lines"]
    migrated_meta["metabolic_dynamics"] = metabolic_dynamics
    migrated_meta["evolutionary_dynamics"] = evolutionary_dynamics
    migrated_meta["drives_and_shadows"] = drives_and_shadows
    
    if "assessment" in meta:
        assessment = meta["assessment"]
        assessment["audit_version"] = "3.0"
        migrated_meta["assessment"] = assessment
        
    if "kb" in meta:
        kb = meta["kb"]
        kb["schema_version"] = "3.0"
        migrated_meta["kb"] = kb

    # Write it back
    with open(file_path, "w", encoding="utf-8") as f:
        yaml.dump(migrated_meta, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
    return True

def main():
    root = find_repo_root() / "_UNIVERSE"
    meta_files = list(root.rglob("_meta.yaml"))
    print(f"Found {len(meta_files)} _meta.yaml files to migrate.")
    
    success_count = 0
    for meta_file in meta_files:
        if migrate_meta_file(meta_file):
            success_count += 1
            
    print(f"Migration complete: {success_count}/{len(meta_files)} files migrated successfully.")

if __name__ == "__main__":
    main()
