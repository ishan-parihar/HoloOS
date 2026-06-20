#!/usr/bin/env python3
"""Scaffold the COMPLETE _CREATION knowledge base from scratch.

Builds the full octave directory tree with archetype state files at every
holon position.

Structure:
  CO/ SO/ GO/  → 7 densities × 7 sub-densities × 4 quadrants = 196 holons each
  XO/           → structural holons (causal-realm, primary-logos, etc.)

Each holon directory gets:
  _meta.yaml, _kb.yaml, 8 archetype state files, quadrants/ (UL/UR/LL/LR.yaml)

Holon ID format:  H.{scale_code}.{type_code}.{slug}

Usage:
    python3 _INSTRUMENTS/scaffold_full_kb.py
    python3 _INSTRUMENTS/scaffold_full_kb.py --dry-run
"""

import argparse
import copy
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

# ─── YAML handling (standalone-safe) ─────────────────────────────
try:
    import yaml
except ImportError:
    print("ERROR: PyYAML required. Install: pip install pyyaml")
    sys.exit(1)

# ─── Try importing existing modules; fall back to inline impls ───
_REPO_ROOT = Path(__file__).resolve().parent.parent
_VAULT = _REPO_ROOT / "_CREATION"

# Quadrant names
QUADRANT_NAMES = ["UL", "UR", "LL", "LR"]

# ─── Octave definitions ──────────────────────────────────────────
OCTAVES = {
    "CO": {
        "label": "Cosmic Octave",
        "slug_prefix": "cosmic",
    },
    "SO": {
        "label": "Subtle Octave",
        "slug_prefix": "subtle",
    },
    "GO": {
        "label": "Gross Octave",
        "slug_prefix": "gross",
    },
}

DENSITIES = {
    1: {
        "label": "D1",
        "name": "Primordial Awareness",
        "drive_scale": 0.15,   # low drives — elemental / mineral
        "matrix_default": "conditioned",
        "potentiator_default": "blocked",
        "experience_default": "latent",
        "consciousness_level": "elemental",
    },
    2: {
        "label": "D2",
        "name": "Proto-Quality",
        "drive_scale": 0.25,
        "matrix_default": "conditioned",
        "potentiator_default": "blocked",
        "experience_default": "emergent",
        "consciousness_level": "proto-life",
    },
    3: {
        "label": "D3",
        "name": "Qualitative Emergence",
        "drive_scale": 0.35,
        "matrix_default": "conditioned",
        "potentiator_default": "partial",
        "experience_default": "active",
        "consciousness_level": "sentient",
    },
    4: {
        "label": "D4",
        "name": "Relational Coherence",
        "drive_scale": 0.45,
        "matrix_default": "clarified",
        "potentiator_default": "partial",
        "experience_default": "integrated",
        "consciousness_level": "choice",
    },
    5: {
        "label": "D5",
        "name": "Reflective Consciousness",
        "drive_scale": 0.55,
        "matrix_default": "clarified",
        "potentiator_default": "partial",
        "experience_default": "reflective",
        "consciousness_level": "self-aware",
    },
    6: {
        "label": "D6",
        "name": "Transpersonal Integration",
        "drive_scale": 0.70,
        "matrix_default": "clarified",
        "potentiator_default": "open",
        "experience_default": "transpersonal",
        "consciousness_level": "transpersonal",
    },
    7: {
        "label": "D7",
        "name": "Unity Consciousness",
        "drive_scale": 0.85,
        "matrix_default": "dissolved",
        "potentiator_default": "open",
        "experience_default": "unitive",
        "consciousness_level": "unity",
    },
}

SUB_DENSITY_NAMES = {
    1: "Genesis", 2: "Differentiation", 3: "Integration",
    4: "Harmonization", 5: "Crystallization", 6: "Synthesis", 7: "Bridge",
}

# Quadrant info for _meta
QUADRANT_INFO = {
    "UL": {"label": "Interior-Individual", "dimension": "Interior"},
    "UR": {"label": "Exterior-Individual", "dimension": "Exterior"},
    "LL": {"label": "Interior-Collective", "dimension": "Interior"},
    "LR": {"label": "Exterior-Collective", "dimension": "Exterior"},
}

# XO structural holons
XO_HOLONS = [
    {"slug": "causal-realm", "name": "Causal Realm",
     "description": "First Distinction — the ground of pre-physical ontology.",
     "octave": "XO", "scale_code": "S01", "type_code": "T00"},
    {"slug": "primary-logos", "name": "Primary Logos",
     "description": "Galactic-scale logos; all 22 archetypes fully differentiated.",
     "octave": "XO", "scale_code": "S02", "type_code": "T00"},
    {"slug": "sub-logos", "name": "Sub-Logos",
     "description": "Solar-system-scale logos; archetypal domains polarize.",
     "octave": "XO", "scale_code": "S03", "type_code": "T00"},
    {"slug": "sub-sub-logos", "name": "Sub-Sub-Logos",
     "description": "Individual entity holographic blueprints imprinted.",
     "octave": "XO", "scale_code": "S04", "type_code": "T00"},
    {"slug": "dimensional-emergence", "name": "Dimensional Emergence",
     "description": "Transition from formless causal to structured dimensional expression.",
     "octave": "XO", "scale_code": "S05", "type_code": "T00"},
    {"slug": "logos", "name": "The Logos",
     "description": "Infinite Intelligence organizing the Creation.",
     "octave": "XO", "scale_code": "S00", "type_code": "T00"},
    {"slug": "subtle-realm", "name": "Subtle Realm",
     "description": "Archetypal, imaginal, energetic — bridge between causal and gross.",
     "octave": "XO", "scale_code": "S03", "type_code": "T01"},
    {"slug": "gross-realm", "name": "Gross Realm",
     "description": "Physical, material, manifest — the veil of forgetfulness.",
     "octave": "XO", "scale_code": "S19", "type_code": "T01"},
]

XO_MOTIFS = [
    "attractor-basin",
    "autocatalytic-loop",
    "complementarity-pair",
    "dialectical-synthesis",
    "edge-of-chaos-emergence",
    "emptiness-as-generative-ground",
    "figure-ground-dynamics",
    "fractal-recursion",
    "heros-journey",
    "transcend-and-include",
    "veil-and-revelation",
]


# ═══════════════════════════════════════════════════════════════════
# YAML writers
# ═══════════════════════════════════════════════════════════════════

def _ts() -> str:
    ist = timezone(timedelta(hours=5, minutes=30))
    return datetime.now(ist).strftime("%Y-%m-%dT%H:%M:%S%z")


def _yaml_write(path: Path, data: dict, dry_run=False):
    """Write dict as YAML (idempotent — skips if file exists)."""
    if path.exists():
        return
    if dry_run:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    content = yaml.dump(data, sort_keys=False, default_flow_style=False,
                        allow_unicode=True, width=120)
    path.write_text(content, encoding="utf-8")


def _dir(path: Path, dry_run=False):
    if not dry_run:
        path.mkdir(parents=True, exist_ok=True)


# ═══════════════════════════════════════════════════════════════════
# Archetype state defaults (scaled by density)
# ═══════════════════════════════════════════════════════════════════

def _archetype_states(density_num: int, sub_density_num: int, quadrant: str) -> dict:
    """Return the 8 archetype state dicts with position-appropriate values."""
    d = DENSITIES[density_num]
    base_drive = d["drive_scale"]
    # Sub-density adds slight variation (+0 to +0.08)
    drive = min(base_drive + (sub_density_num - 1) * 0.01, 0.95)

    def _drives():
        return {"eros": round(drive, 2), "agape": round(drive, 2),
                "agency": round(drive, 2), "communion": round(drive, 2)}

    states = {
        "matrix": {
            "role": "M", "polarity": "positive", "dimension": "Interior",
            "state": d["matrix_default"],
            "drives": _drives(),
            "shadows": {"submergent_fractures": [], "emergent_horizon": []},
            "currencies": {"inflow": [], "outflow": []},
            "boundaries": {"horizontal": 1.0, "vertical": 1.0,
                           "permeability": "undetermined"},
        },
        "potentiator": {
            "role": "P", "polarity": "negative", "dimension": "Interior",
            "state": d["potentiator_default"],
            "drives": _drives(),
            "shadows": {"submergent_fractures": [], "emergent_horizon": []},
            "currencies": {"inflow": [], "outflow": []},
            "boundaries": {"horizontal": 1.0, "vertical": 1.0,
                           "permeability": "undetermined"},
        },
        "catalyst": {
            "role": "C", "polarity": "positive", "dimension": "Exterior",
            "state": "undetermined",
            "drives": _drives(),
            "shadows": {"submergent_fractures": [], "emergent_horizon": []},
            "currencies": {"inflow": [], "outflow": []},
            "boundaries": {"horizontal": 1.0, "vertical": 1.0,
                           "permeability": "undetermined"},
        },
        "experience": {
            "role": "E", "polarity": "negative", "dimension": "Exterior",
            "state": d["experience_default"],
            "drives": _drives(),
            "shadows": {"submergent_fractures": [], "emergent_horizon": []},
            "currencies": {"inflow": [], "outflow": []},
            "boundaries": {"horizontal": 1.0, "vertical": 1.0,
                           "permeability": "undetermined"},
        },
        "significator": {
            "role": "S", "polarity": "positive", "dimension": "Interior",
            "state": "undetermined",
            "drives": _drives(),
            "shadows": {"submergent_fractures": [], "emergent_horizon": []},
            "currencies": {"inflow": [], "outflow": []},
            "boundaries": {"horizontal": 1.0, "vertical": 1.0,
                           "permeability": "undetermined"},
        },
        "transformation": {
            "role": "T", "polarity": "negative", "dimension": "Interior",
            "state": "undetermined",
            "drives": _drives(),
            "shadows": {"submergent_fractures": [], "emergent_horizon": []},
            "currencies": {"inflow": [], "outflow": []},
            "boundaries": {"horizontal": 1.0, "vertical": 1.0,
                           "permeability": "undetermined"},
        },
        "great_way": {
            "role": "G", "polarity": "positive", "dimension": "Exterior",
            "state": "undetermined",
            "drives": _drives(),
            "shadows": {"submergent_fractures": [], "emergent_horizon": []},
            "currencies": {"inflow": [], "outflow": []},
            "boundaries": {"horizontal": 1.0, "vertical": 1.0,
                           "permeability": "undetermined"},
        },
        "choice": {
            "role": "Ch", "polarity": "negative", "dimension": "Exterior",
            "state": "undetermined",
            "drives": _drives(),
            "shadows": {"submergent_fractures": [], "emergent_horizon": []},
            "currencies": {"inflow": [], "outflow": []},
            "boundaries": {"horizontal": 1.0, "vertical": 1.0,
                           "permeability": "undetermined"},
        },
    }

    # Quadrant-specific state adjustments
    if quadrant == "UL":
        states["matrix"]["state"] = d["matrix_default"]
        states["potentiator"]["state"] = d["potentiator_default"]
    elif quadrant == "UR":
        states["catalyst"]["state"] = "active"
        states["experience"]["state"] = d["experience_default"]
    elif quadrant == "LL":
        states["matrix"]["state"] = d["matrix_default"]
        states["significator"]["state"] = "emergent" if drive > 0.3 else "latent"
    elif quadrant == "LR":
        states["great_way"]["state"] = "active" if drive > 0.4 else "latent"
        states["choice"]["state"] = "active" if drive > 0.5 else "latent"

    return states


def _quadrant_yaml(density_num: int, sub_density_num: int, quadrant: str,
                    octave: str, holon_name: str) -> dict:
    """Return the quadrant YAML content (UL.yaml, UR.yaml, etc.)."""
    info = QUADRANT_INFO[quadrant]
    d = DENSITIES[density_num]
    drive = d["drive_scale"]
    return {
        "quadrant": quadrant,
        "label": info["label"],
        "dimension": info["dimension"],
        "octave": octave,
        "density": d["label"],
        "sub_density": sub_density_num,
        "holon_name": holon_name,
        "state": "undetermined",
        "analysis": {
            "primary_question": f"What does {holon_name} look like from the {info['label']} perspective?",
            "aspect_inventory": [],
            "diagnosis": "stub",
            "synthesis": "stub",
        },
        "drive_vector": {
            "eros": round(drive, 2),
            "agape": round(drive, 2),
            "agency": round(drive, 2),
            "communion": round(drive, 2),
        },
    }


# ═══════════════════════════════════════════════════════════════════
# Holon scaffold
# ═══════════════════════════════════════════════════════════════════

def scaffold_holon(holon_path: Path, meta: dict, archetype_states: dict,
                   quadrant_data: dict, dry_run: bool = False) -> int:
    """Create a complete holon directory with all required files.

    Returns the number of files created.
    """
    if dry_run:
        return 0

    count = 0
    _dir(holon_path)

    # _meta.yaml
    _yaml_write(holon_path / "_meta.yaml", meta)
    count += 1

    # _kb.yaml
    kb = {
        "schema_version": "4.0",
        "created": meta.get("kb", {}).get("created", _ts()),
        "last_modified": _ts(),
        "language": "en",
        "sensitivity": "public",
        "verification_status": "ai-synthesized",
        "trajectory_vector": "undetermined",
    }
    _yaml_write(holon_path / "_kb.yaml", kb)
    count += 1

    # 8 archetype state files
    for role_name, state_data in archetype_states.items():
        _yaml_write(holon_path / f"{role_name}_state.yaml", state_data)
        count += 1

    # quadrants/ directory with 4 YAML files
    q_dir = holon_path / "quadrants"
    _dir(q_dir)
    for q_name, q_data in quadrant_data.items():
        _yaml_write(q_dir / f"{q_name}.yaml", q_data)
        count += 1

    return count


def build_octave_meta(octave: str, density_num: int, sub_density_num: int,
                       quadrant: str, scale_code: str, type_code: str,
                       slug: str, name: str, parent_id: str) -> dict:
    """Build a complete _meta.yaml dict for an octave holon."""
    d = DENSITIES[density_num]
    drive = d["drive_scale"]
    info = QUADRANT_INFO[quadrant]

    return {
        "holon_id": f"H.{scale_code}.{type_code}.{slug}",
        "slug": slug,
        "name": name,
        "holon_type": "concept",
        "type_code": type_code,
        "holon_class": "specific",
        "stage_of_complexity": scale_code,
        "framework_plugins": ["integral", "primordial"],
        "octave": octave,
        "density": d["label"],
        "sub_density": sub_density_num,
        "quadrant": quadrant,
        "tetra_coordinates": {q: str(sub_density_num) for q in QUADRANT_NAMES},
        "cumulative_consciousness_index": round(drive, 3),
        "holonic_integrity": 0.5,
        "balance_multiplier": 0.5,
        "aliases": [],
        "relations": {
            "vertical": {
                "superstrate": parent_id,
                "general_parent": None,
                "substrates": {"interior": [], "exterior": []},
            }
        },
        "metabolic_dynamics": {
            "conscious_will_matrix": d["matrix_default"],
            "latent_emergent_potential": d["potentiator_default"],
            "environmental_inputs": {
                "catalyst_ingestion_rate": "undetermined",
                "processing_quality": "undetermined",
                "integration_trajectory": "undetermined",
            },
            "contact_boundary": {
                "permeability_state": "undetermined",
                "distortion_mode": "undetermined",
                "dominant_unfinished_business": "undetermined",
            },
        },
        "evolutionary_dynamics": {
            "persistent_self_pattern": {
                "description": "undetermined",
                "crystallization_degree": "undetermined",
            },
            "structural_frame_change_status": {
                "transition_state": "undetermined",
                "crucible_intensity": "undetermined",
            },
            "macro_environmental_container": {
                "parent_holon_id": parent_id,
                "pestle_alignment": {
                    "political": "undetermined", "economic": "undetermined",
                    "social": "undetermined", "technological": "undetermined",
                    "legal": "undetermined", "environmental": "undetermined",
                },
            },
            "teleological_polarity": {
                "dominant_orientation": "undetermined",
                "crystallization_ratio": 0.0,
            },
            "epistemological_veil_status": "heavy",
        },
        "drives_and_shadows": {
            "drives": {
                "primary_vector": "undetermined",
                "momentum": "undetermined",
                "inertia": "undetermined",
                "eros_agape_balance": "undetermined",
                "agency_communion_balance": "undetermined",
                "distortion_factors": [],
            },
            "shadows": {
                "submergent_structural_fractures": [],
                "emergent_potential_horizon": [],
                "substitute_transcendence_mechanisms": [],
                "actualization_resistance": [],
                "projection_ecology": {
                    "dark_targets": [], "golden_targets": [],
                },
                "quadrant_expressions": {
                    "UL": "undetermined", "UR": "undetermined",
                    "LL": "undetermined", "LR": "undetermined",
                },
            },
        },
        "quantum_isomorphism": {
            "boundary_depth_n": sub_density_num,
            "symmetry_geometry_l": "s",
            "relational_alignment_ml": 0,
            "polarity_ms": "undetermined",
            "holonic_charge_z": 0,
            "valence": min(2 * sub_density_num * sub_density_num, 8),
            "bonding_type": "undetermined",
            "active_bonds": [],
        },
        "goldilocks_zone": {
            "contact_boundary_coupling_cc": 0.5,
            "environmental_catalyst_delta_phi": 0.5,
            "resonance_intensity_i_res": 0.5,
            "gamma_scaling_constant": 1.0,
            "coupling_threshold_min": 0.2,
            "coupling_threshold_max": 0.8,
            "pathology_state": "undetermined",
            "scale_transition_status": "stable",
        },
        "kb": {
            "schema_version": "4.0",
            "created": _ts(),
            "last_modified": _ts(),
            "language": "en",
            "sensitivity": "public",
            "verification_status": "ai-synthesized",
            "trajectory_vector": "undetermined",
        },
    }


def build_xo_meta(holon_info: dict) -> dict:
    """Build _meta.yaml for an XO structural holon."""
    return {
        "holon_id": f"H.{holon_info['scale_code']}.{holon_info['type_code']}.{holon_info['slug']}",
        "slug": holon_info["slug"],
        "name": holon_info["name"],
        "holon_type": "concept",
        "type_code": holon_info["type_code"],
        "holon_class": "specific",
        "stage_of_complexity": holon_info["scale_code"],
        "framework_plugins": ["integral", "primordial"],
        "octave": "XO",
        "ontological_role": "structural",
        "ontological_description": holon_info.get("description", ""),
        "tetra_coordinates": {"UL": "-01", "UR": "-01", "LL": "-01", "LR": "-01"},
        "cumulative_consciousness_index": 0.5,
        "holonic_integrity": 0.5,
        "balance_multiplier": 0.5,
        "aliases": [],
        "relations": {
            "vertical": {
                "superstrate": None,
                "general_parent": None,
                "substrates": {"interior": [], "exterior": []},
            }
        },
        "metabolic_dynamics": {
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
            },
        },
        "evolutionary_dynamics": {
            "persistent_self_pattern": {
                "description": "undetermined",
                "crystallization_degree": "undetermined",
            },
            "structural_frame_change_status": {
                "transition_state": "undetermined",
                "crucible_intensity": "undetermined",
            },
            "macro_environmental_container": {
                "parent_holon_id": None,
                "pestle_alignment": {
                    "political": "undetermined", "economic": "undetermined",
                    "social": "undetermined", "technological": "undetermined",
                    "legal": "undetermined", "environmental": "undetermined",
                },
            },
            "teleological_polarity": {
                "dominant_orientation": "undetermined",
                "crystallization_ratio": 0.0,
            },
            "epistemological_veil_status": "heavy",
        },
        "drives_and_shadows": {
            "drives": {
                "primary_vector": "undetermined",
                "momentum": "undetermined",
                "inertia": "undetermined",
                "eros_agape_balance": "undetermined",
                "agency_communion_balance": "undetermined",
                "distortion_factors": [],
            },
            "shadows": {
                "submergent_structural_fractures": [],
                "emergent_potential_horizon": [],
                "substitute_transcendence_mechanisms": [],
                "actualization_resistance": [],
                "projection_ecology": {
                    "dark_targets": [], "golden_targets": [],
                },
                "quadrant_expressions": {
                    "UL": "undetermined", "UR": "undetermined",
                    "LL": "undetermined", "LR": "undetermined",
                },
            },
        },
        "quantum_isomorphism": {
            "boundary_depth_n": 1,
            "symmetry_geometry_l": "s",
            "relational_alignment_ml": 0,
            "polarity_ms": "undetermined",
            "holonic_charge_z": 0,
            "valence": 2,
            "bonding_type": "undetermined",
            "active_bonds": [],
        },
        "goldilocks_zone": {
            "contact_boundary_coupling_cc": 0.5,
            "environmental_catalyst_delta_phi": 0.5,
            "resonance_intensity_i_res": 0.5,
            "gamma_scaling_constant": 1.0,
            "coupling_threshold_min": 0.2,
            "coupling_threshold_max": 0.8,
            "pathology_state": "undetermined",
            "scale_transition_status": "stable",
        },
        "kb": {
            "schema_version": "4.0",
            "created": _ts(),
            "last_modified": _ts(),
            "language": "en",
            "sensitivity": "public",
            "verification_status": "ai-synthesized",
            "trajectory_vector": "undetermined",
        },
    }


def build_xo_archetype_states() -> dict:
    """Default archetype states for XO holons (neutral / structural)."""
    def _drives():
        return {"eros": 0.5, "agape": 0.5, "agency": 0.5, "communion": 0.5}

    _shadows = {"submergent_fractures": [], "emergent_horizon": []}
    _currencies = {"inflow": [], "outflow": []}
    _boundaries = {"horizontal": 1.0, "vertical": 1.0, "permeability": "undetermined"}

    return {
        "matrix": {"role": "M", "polarity": "positive", "dimension": "Interior",
                    "state": "undetermined", "drives": _drives(),
                    "shadows": _shadows, "currencies": _currencies,
                    "boundaries": _boundaries},
        "potentiator": {"role": "P", "polarity": "negative", "dimension": "Interior",
                         "state": "undetermined", "drives": _drives(),
                         "shadows": _shadows, "currencies": _currencies,
                         "boundaries": _boundaries},
        "catalyst": {"role": "C", "polarity": "positive", "dimension": "Exterior",
                      "state": "undetermined", "drives": _drives(),
                      "shadows": _shadows, "currencies": _currencies,
                      "boundaries": _boundaries},
        "experience": {"role": "E", "polarity": "negative", "dimension": "Exterior",
                        "state": "undetermined", "drives": _drives(),
                        "shadows": _shadows, "currencies": _currencies,
                        "boundaries": _boundaries},
        "significator": {"role": "S", "polarity": "positive", "dimension": "Interior",
                          "state": "undetermined", "drives": _drives(),
                          "shadows": _shadows, "currencies": _currencies,
                          "boundaries": _boundaries},
        "transformation": {"role": "T", "polarity": "negative", "dimension": "Interior",
                            "state": "undetermined", "drives": _drives(),
                            "shadows": _shadows, "currencies": _currencies,
                            "boundaries": _boundaries},
        "great_way": {"role": "G", "polarity": "positive", "dimension": "Exterior",
                       "state": "undetermined", "drives": _drives(),
                       "shadows": _shadows, "currencies": _currencies,
                       "boundaries": _boundaries},
        "choice": {"role": "Ch", "polarity": "negative", "dimension": "Exterior",
                    "state": "undetermined", "drives": _drives(),
                    "shadows": _shadows, "currencies": _currencies,
                    "boundaries": _boundaries},
    }


# ═══════════════════════════════════════════════════════════════════
# Octave scaffold
# ═══════════════════════════════════════════════════════════════════

def scaffold_octave(octave: str, dry_run: bool = False) -> int:
    """Scaffold one octave (CO, SO, or GO): 7×7×4 = 196 holons.

    Returns total files created.
    """
    info = OCTAVES[octave]
    prefix = info["slug_prefix"]
    total_files = 0
    holon_count = 0

    for d_num in range(1, 8):
        d_info = DENSITIES[d_num]
        for s_num in range(1, 8):
            s_name = SUB_DENSITY_NAMES[s_num]
            for q in QUADRANT_NAMES:
                # Scale code: D{d}S{s} → S{d}{s} (e.g. S11, S12, ... S77)
                scale_code = f"S{d_num}{s_num}"
                # Type code for quadrant: UL→T01, UR→T02, LL→T03, LR→T04
                q_idx = QUADRANT_NAMES.index(q) + 1
                type_code = f"T{q_idx:02d}"

                slug = f"{prefix}-d{d_num}-s{s_num}-{q.lower()}"
                name = f"{d_info['name']} / SD{s_num} {s_name} / {q}"

                holon_path = _VAULT / octave / f"D{d_num}" / f"S{s_num}" / q

                meta = build_octave_meta(
                    octave=octave, density_num=d_num, sub_density_num=s_num,
                    quadrant=q, scale_code=scale_code, type_code=type_code,
                    slug=slug, name=name,
                    parent_id=f"H.S{d_num}0.T00.{prefix}-realm",
                )
                archetype_states = _archetype_states(d_num, s_num, q)
                quadrant_data = {qn: _quadrant_yaml(d_num, s_num, qn, octave, name)
                                 for qn in QUADRANT_NAMES}

                count = scaffold_holon(holon_path, meta, archetype_states,
                                       quadrant_data, dry_run=dry_run)
                total_files += count
                holon_count += 1

    return total_files


def scaffold_xo(dry_run: bool = False) -> int:
    """Scaffold the XO (Causal/Extra-Octave) structural holons.

    Returns total files created.
    """
    total_files = 0

    for holon_info in XO_HOLONS:
        holon_path = _VAULT / "XO" / holon_info["slug"]
        meta = build_xo_meta(holon_info)
        archetype_states = build_xo_archetype_states()

        # XO holons get their quadrant data too
        quadrant_data = {qn: {
            "quadrant": qn,
            "label": QUADRANT_INFO[qn]["label"],
            "dimension": QUADRANT_INFO[qn]["dimension"],
            "octave": "XO",
            "holon_name": holon_info["name"],
            "state": "undetermined",
            "analysis": {
                "primary_question": f"What does {holon_info['name']} look like from the {QUADRANT_INFO[qn]['label']} perspective?",
                "aspect_inventory": [],
                "diagnosis": "stub",
                "synthesis": "stub",
            },
            "drive_vector": {"eros": 0.5, "agape": 0.5, "agency": 0.5, "communion": 0.5},
        } for qn in QUADRANT_NAMES}

        count = scaffold_holon(holon_path, meta, archetype_states,
                               quadrant_data, dry_run=dry_run)
        total_files += count

    # Motifs directory
    for motif_slug in XO_MOTIFS:
        motif_path = _VAULT / "XO" / "motifs" / motif_slug
        label = motif_slug.replace("-", " ").title()
        meta = {
            "holon_id": f"H.S70.T36.{motif_slug}",
            "slug": motif_slug,
            "name": label,
            "holon_type": "cross_domain_pattern",
            "type_code": "T36",
            "holon_class": "specific",
            "stage_of_complexity": "S70",
            "framework_plugins": ["integral", "primordial"],
            "octave": "XO",
            "ontological_role": "motif",
            "ontological_description": f"Trans-domain archetypal pattern: {label}",
            "tetra_coordinates": {"UL": "00", "UR": "00", "LL": "00", "LR": "00"},
            "cumulative_consciousness_index": 0.5,
            "holonic_integrity": 0.5,
            "balance_multiplier": 0.5,
            "aliases": [],
            "relations": {
                "vertical": {
                    "superstrate": "H.S00.T00.logos",
                    "general_parent": None,
                    "substrates": {"interior": [], "exterior": []},
                }
            },
            "metabolic_dynamics": {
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
                },
            },
            "evolutionary_dynamics": {
                "persistent_self_pattern": {
                    "description": "undetermined",
                    "crystallization_degree": "undetermined",
                },
                "structural_frame_change_status": {
                    "transition_state": "undetermined",
                    "crucible_intensity": "undetermined",
                },
                "macro_environmental_container": {
                    "parent_holon_id": "H.S00.T00.logos",
                    "pestle_alignment": {
                        "political": "undetermined", "economic": "undetermined",
                        "social": "undetermined", "technological": "undetermined",
                        "legal": "undetermined", "environmental": "undetermined",
                    },
                },
                "teleological_polarity": {
                    "dominant_orientation": "undetermined",
                    "crystallization_ratio": 0.0,
                },
                "epistemological_veil_status": "heavy",
            },
            "drives_and_shadows": {
                "drives": {
                    "primary_vector": "undetermined",
                    "momentum": "undetermined",
                    "inertia": "undetermined",
                    "eros_agape_balance": "undetermined",
                    "agency_communion_balance": "undetermined",
                    "distortion_factors": [],
                },
                "shadows": {
                    "submergent_structural_fractures": [],
                    "emergent_potential_horizon": [],
                    "substitute_transcendence_mechanisms": [],
                    "actualization_resistance": [],
                    "projection_ecology": {
                        "dark_targets": [], "golden_targets": [],
                    },
                    "quadrant_expressions": {
                        "UL": "undetermined", "UR": "undetermined",
                        "LL": "undetermined", "LR": "undetermined",
                    },
                },
            },
            "quantum_isomorphism": {
                "boundary_depth_n": 1,
                "symmetry_geometry_l": "s",
                "relational_alignment_ml": 0,
                "polarity_ms": "undetermined",
                "holonic_charge_z": 0,
                "valence": 2,
                "bonding_type": "undetermined",
                "active_bonds": [],
            },
            "goldilocks_zone": {
                "contact_boundary_coupling_cc": 0.5,
                "environmental_catalyst_delta_phi": 0.5,
                "resonance_intensity_i_res": 0.5,
                "gamma_scaling_constant": 1.0,
                "coupling_threshold_min": 0.2,
                "coupling_threshold_max": 0.8,
                "pathology_state": "undetermined",
                "scale_transition_status": "stable",
            },
            "kb": {
                "schema_version": "4.0",
                "created": _ts(),
                "last_modified": _ts(),
                "language": "en",
                "sensitivity": "public",
                "verification_status": "ai-synthesized",
                "trajectory_vector": "undetermined",
            },
        }
        archetype_states = build_xo_archetype_states()
        quadrant_data = {qn: {
            "quadrant": qn,
            "label": QUADRANT_INFO[qn]["label"],
            "dimension": QUADRANT_INFO[qn]["dimension"],
            "octave": "XO",
            "holon_name": label,
            "state": "undetermined",
            "analysis": {
                "primary_question": f"What does {label} look like from the {QUADRANT_INFO[qn]['label']} perspective?",
                "aspect_inventory": [],
                "diagnosis": "stub",
                "synthesis": "stub",
            },
            "drive_vector": {"eros": 0.5, "agape": 0.5, "agency": 0.5, "communion": 0.5},
        } for qn in QUADRANT_NAMES}

        count = scaffold_holon(motif_path, meta, archetype_states,
                               quadrant_data, dry_run=dry_run)
        total_files += count

    return total_files


# ═══════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="Scaffold the complete _CREATION knowledge base."
    )
    parser.add_argument("--dry-run", action="store_true",
                        help="Report what would be created without writing files.")
    args = parser.parse_args()

    dry_run = args.dry_run

    if dry_run:
        print("=== DRY RUN — no files will be written ===\n")

    print(f"Vault directory: {_VAULT}")
    print(f"Timestamp: {_ts()}")
    print()

    grand_total = 0

    # ── CO, SO, GO: 7×7×4 = 196 holons each ────────────────────
    for octave in ["CO", "SO", "GO"]:
        print(f"--- {octave} ({OCTAVES[octave]['label']}) ---")
        _dir(_VAULT / octave)
        files = scaffold_octave(octave, dry_run=dry_run)
        holons = 7 * 7 * 4
        print(f"  {holons} holons × ~14 files = {files} files created")
        grand_total += files
        print()

    # ── XO: structural holons + motifs ───────────────────────────
    print(f"--- XO (Causal/Extra-Octave) ---")
    _dir(_VAULT / "XO")
    files = scaffold_xo(dry_run=dry_run)
    xo_holons = len(XO_HOLONS) + len(XO_MOTIFS)
    print(f"  {xo_holons} structural holons × ~14 files = {files} files created")
    grand_total += files
    print()

    # ── Summary ──────────────────────────────────────────────────
    total_holons = 7 * 7 * 4 * 3 + len(XO_HOLONS) + len(XO_MOTIFS)
    print("=" * 60)
    print(f"DONE. Total holons: {total_holons}")
    print(f"  CO/SO/GO: {7*7*4*3} holons (7 densities × 7 sub-densities × 4 quadrants × 3 octaves)")
    print(f"  XO: {len(XO_HOLONS)} structural + {len(XO_MOTIFS)} motifs = {xo_holons} holons")
    print(f"  Total files: {grand_total}")
    print("=" * 60)


if __name__ == "__main__":
    main()
