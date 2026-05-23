# Spec: HoloOS v3.0 Systems-Theoretic Refactor Design

This document details the transition of the HoloOS metadata schema, taxonomies, synthesis templates, and command-line interfaces from esoteric and scale-specific terminology (Law of One tarot archetypes, chakras, etc.) to standard, holon-agnostic systems-theoretic, psychodynamic, and cognitive-developmental concepts.

---

## 1. Terminology & Schema Translation Mapping

All properties and aspect files in the HoloOS environment will be updated according to the following mapping:

| Old Esoteric Term (v2.0) | New Systems-Theoretic Term (v3.0) | Enums / Schema Type | Description |
| :--- | :--- | :--- | :--- |
| `matrix_state` (Matrix) | `conscious_will_matrix` | `"conditioned"`, `"hijacked"`, `"clarified"`, `"undetermined"` | State of conscious system will / unfed mind. |
| `potentiator_access` (Potentiator) | `latent_emergent_potential` | `"blocked"`, `"partial"`, `"open"`, `"undetermined"` | Accessibility of emergent unconscious. |
| `significator` (Significator) | `persistent_self_pattern` | Object (description, crystallization_degree) | The persistent structural self-pattern. |
| `transformation_phase` (Transformation) | `structural_frame_change_status` | Object (transition_state, crucible_intensity) | Frame-change / phase transition status. |
| `great_way` (Great Way) | `macro_environmental_container` | Object (parent_holon_id, pestle_alignment) | Parent system LL/LR acting as child context. |
| `choice_polarity` (The Choice) | `teleological_polarity` | Object (dominant_orientation, crystallization_ratio) | Teleological orientation vector. |
| `veil_status` (Veil of Forgetting) | `epistemological_veil_status` | `"heavy"`, `"thinning"`, `"translucent"`, `"lifted"` | Restrictive informational partition. |
| `atman_project` | `substitute_transcendence_mechanisms` | Array of strings (rationalization, isolation, etc.) | Defenses against transcendence. |
| `jonah_complex` | `actualization_resistance` | Array of strings (avoidance of emergent potentials) | Jonah Complex expression. |
| `submergent_knots` (Dark Shadow) | `submergent_structural_fractures` | Array of Objects (repressed trauma nodes) | Historical fractures, past-stage fixations. |
| `emergent_unconscious` (Golden Shadow) | `emergent_potential_horizon` | Array of Objects (unmanifested capacities) | Blocked higher potentials. |
| `catalyst` | `environmental_inputs` | Object (ingestion_rate, quality, trajectory) | Raw environmental inputs (Empress). |

---

## 2. Updated `_meta.yaml` Schema Design

The `holon_meta_v3.schema.json` schema structures metadata into three clean, universal, holon-agnostic sections:

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "$id": "https://civilizationos.local/schemas/holon-meta-v3.json",
  "title": "Holon Meta Schema v3",
  "description": "Systems-Theoretic, Holon-Agnostic Meta Schema for HoloOS v3.0",
  "type": "object",
  "required": [
    "holon_id",
    "slug",
    "name",
    "holon_type",
    "scale_code",
    "type_code",
    "relations",
    "stage",
    "lines",
    "metabolic_dynamics",
    "evolutionary_dynamics",
    "drives_and_shadows"
  ],
  "properties": {
    "holon_id": { "type": "string", "pattern": "^H\\.S[0-9]{2}\\.T[0-9]{2}\\.[a-z0-9-]+$" },
    "slug": { "type": "string" },
    "name": { "type": "string" },
    "aliases": { "type": "array", "items": { "type": "string" } },
    "holon_type": { "type": "string" },
    "scale_code": { "type": "string", "pattern": "^S[0-9]{2}$" },
    "type_code": { "type": "string", "pattern": "^T[0-9]{2}$" },
    "relations": {
      "type": "object",
      "required": ["vertical", "manifestation", "semantic", "membership"],
      "properties": {
        "vertical": {
          "type": "object",
          "required": ["canonical_parent", "canonical_path", "children"],
          "properties": {
            "canonical_parent": { "type": ["string", "null"] },
            "canonical_path": { "type": "string" },
            "slot_in_parent": { "type": ["string", "null"] },
            "secondary_parents": { "type": "array" },
            "children": { "type": "object" }
          }
        },
        "manifestation": {
          "type": "object",
          "properties": {
            "is_manifestation_of": { "type": ["string", "null"] },
            "manifests": { "type": "array" },
            "pattern_strength": { "type": "string", "enum": ["low", "medium", "high", "universal"] }
          }
        },
        "semantic": {
          "type": "object",
          "properties": {
            "related": { "type": "array" },
            "influences": { "type": "array" },
            "influenced_by": { "type": "array" }
          }
        },
        "membership": {
          "type": "object",
          "properties": {
            "member_of": { "type": "array" },
            "affiliations": { "type": "array" }
          }
        }
      }
    },
    "stage": {
      "type": "object",
      "required": ["center_of_gravity", "ascending", "descending", "quadrant_stages"],
      "properties": {
        "center_of_gravity": { "type": "array", "items": { "type": "string", "pattern": "^L[1-8][ab]?$" } },
        "ascending": { "type": "array", "items": { "type": "string" } },
        "descending": { "type": "array", "items": { "type": "string" } },
        "quadrant_stages": { "type": "object" }
      }
    },
    "lines": { "type": "object" },
    "metabolic_dynamics": {
      "type": "object",
      "required": ["conscious_will_matrix", "latent_emergent_potential", "environmental_inputs", "contact_boundary"],
      "properties": {
        "conscious_will_matrix": { "type": "string", "enum": ["conditioned", "hijacked", "clarified", "undetermined"] },
        "latent_emergent_potential": { "type": "string", "enum": ["blocked", "partial", "open", "undetermined"] },
        "environmental_inputs": {
          "type": "object",
          "required": ["catalyst_ingestion_rate", "processing_quality", "integration_trajectory"],
          "properties": {
            "catalyst_ingestion_rate": { "type": "string", "enum": ["stagnant", "low", "optimal", "excessive", "undetermined"] },
            "processing_quality": { "type": "string", "enum": ["skewed", "partial", "integrated", "undetermined"] },
            "integration_trajectory": { "type": "string", "enum": ["heal_evolve", "evolve_heal", "arrested", "regressing", "undetermined"] }
          }
        },
        "contact_boundary": {
          "type": "object",
          "required": ["permeability_state", "distortion_mode", "dominant_unfinished_business"],
          "properties": {
            "permeability_state": { "type": "string", "enum": ["permeable", "rigid", "collapsed", "distorted", "healthy", "undetermined"] },
            "distortion_mode": { "type": "string", "enum": ["confluence", "isolation", "retroflection", "projection", "none", "undetermined"] },
            "dominant_unfinished_business": { "type": "string" }
          }
        }
      }
    },
    "evolutionary_dynamics": {
      "type": "object",
      "required": ["persistent_self_pattern", "structural_frame_change_status", "macro_environmental_container", "teleological_polarity", "epistemological_veil_status"],
      "properties": {
        "persistent_self_pattern": {
          "type": "object",
          "required": ["description", "crystallization_degree"],
          "properties": {
            "description": { "type": "string" },
            "crystallization_degree": { "type": "string", "enum": ["low", "medium", "high", "undetermined"] }
          }
        },
        "structural_frame_change_status": {
          "type": "object",
          "required": ["transition_state", "crucible_intensity"],
          "properties": {
            "transition_state": { "type": "string", "enum": ["stable", "disequilibrium", "phase_transition", "reintegration", "undetermined"] },
            "crucible_intensity": { "type": "string", "enum": ["low", "moderate", "acute", "undetermined"] }
          }
        },
        "macro_environmental_container": {
          "type": "object",
          "required": ["parent_holon_id", "pestle_alignment"],
          "properties": {
            "parent_holon_id": { "type": ["string", "null"] },
            "pestle_alignment": {
              "type": "object",
              "properties": {
                "political": { "type": "string" },
                "economic": { "type": "string" },
                "social": { "type": "string" },
                "technological": { "type": "string" },
                "legal": { "type": "string" },
                "environmental": { "type": "string" }
              }
            }
          }
        },
        "teleological_polarity": {
          "type": "object",
          "required": ["dominant_orientation", "crystallization_ratio"],
          "properties": {
            "dominant_orientation": { "type": "string", "enum": ["cooperative_integration", "extractive_separation", "balanced", "undetermined"] },
            "crystallization_ratio": { "type": "number", "minimum": 0, "maximum": 1.0 }
          }
        },
        "epistemological_veil_status": { "type": "string", "enum": ["heavy", "thinning", "translucent", "lifted", "undetermined"] }
      }
    },
    "drives_and_shadows": {
      "type": "object",
      "required": ["drives", "shadows"],
      "properties": {
        "drives": {
          "type": "object",
          "required": ["primary_vector", "momentum", "inertia", "eros_agape_balance", "agency_communion_balance", "distortion_factors"],
          "properties": {
            "primary_vector": { "type": "string", "enum": ["eros", "agape", "agency", "communion", "balanced", "undetermined"] },
            "momentum": { "type": "string", "enum": ["stagnant", "low", "moderate", "high", "undetermined"] },
            "inertia": { "type": "string", "enum": ["low", "moderate", "high", "extreme", "undetermined"] },
            "eros_agape_balance": { "type": "string", "enum": ["ascending_dominant", "descending_dominant", "balanced", "undetermined"] },
            "agency_communion_balance": { "type": "string", "enum": ["agency_dominant", "communion_dominant", "balanced", "undetermined"] },
            "distortion_factors": { "type": "array", "items": { "type": "string" } }
          }
        },
        "shadows": {
          "type": "object",
          "required": [
            "submergent_structural_fractures",
            "emergent_potential_horizon",
            "substitute_transcendence_mechanisms",
            "actualization_resistance",
            "projection_ecology",
            "quadrant_expressions"
          ],
          "properties": {
            "submergent_structural_fractures": {
              "type": "array",
              "items": {
                "type": "object",
                "required": ["id", "originating_stage", "distortion_type", "repressed_content"],
                "properties": {
                  "id": { "type": "string" },
                  "originating_stage": { "type": "string", "pattern": "^L[1-8][ab]?$" },
                  "distortion_type": { "type": "string", "enum": ["addiction", "allergy", "undetermined"] },
                  "repressed_content": { "type": "string" }
                }
              }
            },
            "emergent_potential_horizon": {
              "type": "array",
              "items": {
                "type": "object",
                "required": ["id", "target_stage", "resistance_mechanism", "potential_capacity"],
                "properties": {
                  "id": { "type": "string" },
                  "target_stage": { "type": "string", "pattern": "^L[1-8][ab]?$" },
                  "resistance_mechanism": { "type": "string", "enum": ["rationalization", "isolation", "desacralizing", "substitution", "none", "undetermined"] },
                  "potential_capacity": { "type": "string" }
                }
              }
            },
            "substitute_transcendence_mechanisms": { "type": "array", "items": { "type": "string" } },
            "actualization_resistance": { "type": "array", "items": { "type": "string" } },
            "projection_ecology": {
              "type": "object",
              "required": ["dark_targets", "golden_targets"],
              "properties": {
                "dark_targets": { "type": "array", "items": { "type": "string" } },
                "golden_targets": { "type": "array", "items": { "type": "string" } }
              }
            },
            "quadrant_expressions": {
              "type": "object",
              "required": ["UL", "UR", "LL", "LR"],
              "properties": {
                "UL": { "type": "string" },
                "UR": { "type": "string" },
                "LL": { "type": "string" },
                "LR": { "type": "string" }
              }
            }
          }
        }
      }
    },
    "assessment": { "type": "object" },
    "kb": { "type": "object" }
  }
}
```

---

## 3. Taxonomy Aspect Updates (`taxonomy.yaml`)

Aspect arrays in `taxonomy.yaml` will be renamed:
1. `Matrix_State` $\rightarrow$ `Conscious_Will_Matrix`
2. `Potentiator_Access` $\rightarrow$ `Latent_Emergent_Potential`
3. `Catalyst_Ingestion_Patterns` $\rightarrow$ `Environmental_Input_Patterns`
4. `Contact_Boundary_Configuration` $\rightarrow$ `Contact_Boundary_Configuration`
5. `Matrix_Potentiator_Integration` $\rightarrow$ `Conscious_Will_Emergent_Integration`
6. `Atman_Project_Signature` or `Atman_Project` $\rightarrow$ `Substitute_Transcendence_Mechanisms`
7. `Jonah_Complex_Expression` $\rightarrow$ `Actualization_Resistance`
8. `Submergent_Knot_Inventory` or `Submergent_Knot_Map` $\rightarrow$ `Submergent_Structural_Fractures`
9. `Emergent_Unconscious_Horizon` $\rightarrow$ `Emergent_Potential_Horizon`
10. `Significator_Configuration` $\rightarrow$ `Persistent_Self_Pattern`
11. `Polarity_Crystallization_Status` $\rightarrow$ `Teleological_Polarity_Crystallization`

---

## 4. Drive-Shadow Coupling Framework (Diagnostic Logic)

The CLI validation rules and synthesis prompts will enforce the following logical couplings:

1. **Stagnation (Boundary Isolation):**
   - If `contact_boundary.distortion_mode == "isolation"`, then `drives.momentum` decays to `stagnant` and `drives.inertia` escalates to `extreme`.
2. **Dissolution (Boundary Confluence):**
   - If `contact_boundary.distortion_mode == "confluence"`, then `drives.primary_vector` fluctuates erratically, losing directional coherence.
3. **Drainage (Submergent Trauma):**
   - If `len(submergent_structural_fractures) > 0`, then `drives.momentum` is capped at `low` or `stagnant`.
4. **Stalling (Emergent Resistance):**
   - If a resistance mechanism is active in `emergent_potential_horizon`, the vertical ascending drive is stalled, forcing horizontal bypass behaviors.

---

## 5. Migration Strategy (`migrate-v3` Script)

A Python migration script `_INSTRUMENTS/scripts/migrate_v3.py` (which can also be run via `./holos migrate-v3`) will execute the following steps on every `_meta.yaml` file:
1. Load current YAML structure.
2. Construct new `metabolic_dynamics` block mapping conscious will, latent potential, contact boundary, and environmental inputs.
3. Construct new `evolutionary_dynamics` block mapping persistent self-pattern, structural frame change, macro-environmental container, teleological polarity, and epistemological veil.
4. Construct new `drives_and_shadows` block mapping Wilberian drives, submergent structural fractures (with addiction/allergy categorization), emergent potential horizon (with resistance mechanisms), and projection ecology.
5. Write the upgraded structure back to the `_meta.yaml` file.

---

## 6. Verification Plan

1. **Schema Check**:
   Validate newly created and migrated files using the new `holon_meta_v3.schema.json` validator.
2. **CLI Check**:
   Verify `./holos check` executes without warnings/errors after the migration.
3. **Synthesis Check**:
   Validate that `./holos synthesize` operates correctly with the updated templates.
