#!/usr/bin/env python3
"""Scaffold the COMPLETE _CREATION knowledge base from scratch.

Builds the full octave directory tree with archetype state files at every
holon position. Schema version 6.0 with enriched archetype states, quadrant
files, and structural directories.

Structure:
  CO/ SO/ GO/  → 7 densities × 7 sub-densities × 4 quadrants = 196 holons each
  XO/           → structural holons (causal-realm, primary-logos, etc.)

Each holon directory gets:
  _meta.yaml, _kb.yaml, 8 archetype state files, quadrants/ (UL/UR/LL/LR.yaml)
  evidence/, synthesis/, open_questions/

Holon ID format:  H.{scale_code}.{type_code}.{slug}
Usage:
    python3 _INSTRUMENTS/scaffold_full_kb.py
    python3 _INSTRUMENTS/scaffold_full_kb.py --dry-run
"""

import argparse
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
        "drive_scale": 0.15,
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
    "UL": {"label": "Interior-Individual", "dimension": "Interior",
           "primary_archetypes": ["matrix", "potentiator", "significator"],
           "dimension_desc": "Consciousness / Subtle Energy"},
    "UR": {"label": "Exterior-Individual", "dimension": "Exterior",
           "primary_archetypes": ["matrix", "catalyst", "great_way"],
           "dimension_desc": "Body / Infrastructure / Behavior"},
    "LL": {"label": "Interior-Collective", "dimension": "Interior",
           "primary_archetypes": ["potentiator", "significator", "experience"],
           "dimension_desc": "Shared Meaning / Cultural Field"},
    "LR": {"label": "Exterior-Collective", "dimension": "Exterior",
           "primary_archetypes": ["great_way", "transformation", "choice"],
           "dimension_desc": "Systems / Institutions / Shared Structures"},
}

# Archetype ontology definitions
ARCHETYPE_ONTOLOGY = {
    "matrix":       {"layer": 1, "reservoir_type": "current",      "cycle_membership": "lesser"},
    "potentiator":  {"layer": 1, "reservoir_type": "latent",       "cycle_membership": "lesser"},
    "catalyst":     {"layer": 2, "currency_type": "catalyst",      "cycle_membership": "lesser"},
    "experience":   {"layer": 2, "currency_type": "experience",    "cycle_membership": "lesser"},
    "significator": {"layer": 1, "reservoir_type": "identity",     "cycle_membership": "greater"},
    "transformation": {"layer": 2, "currency_type": "transformation", "cycle_membership": "greater"},
    "great_way":    {"layer": 1, "reservoir_type": "environment",  "cycle_membership": "greater"},
    "choice":       {"layer": 2, "currency_type": "choice",        "cycle_membership": "greater"},
}

# Archetype role labels
ARCHETYPE_ROLE_LABELS = {
    "matrix": "Matrix", "potentiator": "Potentiator", "catalyst": "Catalyst",
    "experience": "Experience", "significator": "Significator",
    "transformation": "Transformation", "great_way": "Great Way", "choice": "Choice",
}

# Shadow definitions per archetype
SHADOW_TEMPLATES = {
    "matrix": {
        "dark_addiction": {"type": "dark", "intensity": 0.0,
                           "manifestation": "Excess Catalyst ingestion — hoarding patterns"},
        "dark_allergy":   {"type": "dark", "intensity": 0.0,
                           "manifestation": "Blocked Catalyst — rigid filtering, refusal of input"},
        "golden_addiction": {"type": "golden", "intensity": 0.0,
                             "manifestation": "Over-identification with organized pattern"},
        "golden_allergy":  {"type": "golden", "intensity": 0.0,
                            "manifestation": "Refusal to consolidate — perpetual dissolution"},
    },
    "potentiator": {
        "dark_addiction": {"type": "dark", "intensity": 0.0,
                           "manifestation": "Excess Experience — flooding with unprocessed content"},
        "dark_allergy":   {"type": "dark", "intensity": 0.0,
                           "manifestation": "Blocked Experience — psychic numbing, dissociation"},
        "golden_addiction": {"type": "golden", "intensity": 0.0,
                             "manifestation": "Over-attachment to latent potential"},
        "golden_allergy":  {"type": "golden", "intensity": 0.0,
                            "manifestation": "Premature Actualization — forcing emergence"},
    },
    "catalyst": {
        "dark_addiction": {"type": "dark", "intensity": 0.0,
                           "manifestation": "Overstimulation — flooding with unstructured perturbation"},
        "dark_allergy":   {"type": "dark", "intensity": 0.0,
                           "manifestation": "Starvation — deprivation of environmental input"},
        "golden_addiction": {"type": "golden", "intensity": 0.0,
                             "manifestation": "Seeking novelty compulsively"},
        "golden_allergy":  {"type": "golden", "intensity": 0.0,
                            "manifestation": "Avoidance of all perturbation"},
    },
    "experience": {
        "dark_addiction": {"type": "dark", "intensity": 0.0,
                           "manifestation": "Overflow — unintegrated output accumulation"},
        "dark_allergy":   {"type": "dark", "intensity": 0.0,
                           "manifestation": "Drought — no experiential output generated"},
        "golden_addiction": {"type": "golden", "intensity": 0.0,
                             "manifestation": "Over-identification with experiential states"},
        "golden_allergy":  {"type": "golden", "intensity": 0.0,
                            "manifestation": "Rejection of felt experience"},
    },
    "significator": {
        "dark_addiction": {"type": "transformation", "intensity": 0.0,
                           "manifestation": "Identity Churn — perpetual reorganization"},
        "dark_allergy":   {"type": "transformation", "intensity": 0.0,
                           "manifestation": "Identity Ossification — rigid lock"},
        "golden_addiction": {"type": "transformation", "intensity": 0.0,
                             "manifestation": "Over-attachment to identity pattern"},
        "golden_allergy":  {"type": "transformation", "intensity": 0.0,
                            "manifestation": "Identity dissolution — loss of coherent self"},
    },
    "transformation": {
        "dark_addiction": {"type": "transformation", "intensity": 0.0,
                           "manifestation": "Crisis Addiction — constant crisis-seeking"},
        "dark_allergy":   {"type": "transformation", "intensity": 0.0,
                           "manifestation": "Crisis Avoidance — never transitions"},
        "golden_addiction": {"type": "transformation", "intensity": 0.0,
                             "manifestation": "Over-attachment to transformative events"},
        "golden_allergy":  {"type": "transformation", "intensity": 0.0,
                            "manifestation": "Resistance to all structural change"},
    },
    "great_way": {
        "dark_addiction": {"type": "choice", "intensity": 0.0,
                           "manifestation": "Premature Order — premature crystallization"},
        "dark_allergy":   {"type": "choice", "intensity": 0.0,
                           "manifestation": "Sinkhole of Indifference — depolarization"},
        "golden_addiction": {"type": "choice", "intensity": 0.0,
                             "manifestation": "Over-attachment to environmental container"},
        "golden_allergy":  {"type": "choice", "intensity": 0.0,
                            "manifestation": "Rejection of environmental support"},
    },
    "choice": {
        "dark_addiction": {"type": "choice", "intensity": 0.0,
                           "manifestation": "Compulsive Commitment — reflexive polarity lock"},
        "dark_allergy":   {"type": "choice", "intensity": 0.0,
                           "manifestation": "Indecision Paralysis — cannot commit"},
        "golden_addiction": {"type": "choice", "intensity": 0.0,
                             "manifestation": "Over-identification with polarity choice"},
        "golden_allergy":  {"type": "choice", "intensity": 0.0,
                            "manifestation": "Refusal to commit direction"},
    },
}

# Boundary pairing per archetype
BOUNDARY_PAIRS = {
    "matrix":       {"pair": "potentiator",     "boundary": "lesser",   "flow": "C→M, M→E"},
    "potentiator":  {"pair": "matrix",          "boundary": "lesser",   "flow": "C→M, M→E"},
    "catalyst":     {"pair": "experience",      "boundary": "lesser",   "flow": "C→M, M→E"},
    "experience":   {"pair": "catalyst",        "boundary": "lesser",   "flow": "C→M, M→E"},
    "significator": {"pair": "great_way",       "boundary": "greater",  "flow": "T→S, S→Ch"},
    "transformation": {"pair": "choice",        "boundary": "greater",  "flow": "T→S, S→Ch"},
    "great_way":    {"pair": "significator",    "boundary": "greater",  "flow": "T→S, S→Ch"},
    "choice":       {"pair": "transformation",  "boundary": "greater",  "flow": "T→S, S→Ch"},
}

# Default currencies per archetype
CURRENCY_DEFAULTS = {
    "matrix": {
        "ingested": [{"name": "C", "source": "catalyst", "rate": 0.5, "quality": "absent"}],
        "generated": [{"name": "E", "target": "experience", "rate": 0.5, "quality": "absent"}],
    },
    "potentiator": {
        "ingested": [{"name": "E", "source": "experience", "rate": 0.5, "quality": "absent"}],
        "generated": [{"name": "C", "target": "catalyst", "rate": 0.5, "quality": "absent"}],
    },
    "catalyst": {
        "ingested": [{"name": "C", "source": "environment", "rate": 0.5, "quality": "absent"}],
        "generated": [{"name": "C", "target": "matrix", "rate": 0.5, "quality": "absent"}],
    },
    "experience": {
        "ingested": [{"name": "E", "source": "matrix", "rate": 0.5, "quality": "absent"}],
        "generated": [{"name": "E", "target": "potentiator", "rate": 0.5, "quality": "absent"}],
    },
    "significator": {
        "ingested": [{"name": "E", "source": "experience", "rate": 0.5, "quality": "absent"}],
        "generated": [{"name": "Ch", "target": "choice", "rate": 0.5, "quality": "absent"}],
    },
    "transformation": {
        "ingested": [{"name": "T", "source": "great_way", "rate": 0.5, "quality": "absent"}],
        "generated": [{"name": "T", "target": "significator", "rate": 0.5, "quality": "absent"}],
    },
    "great_way": {
        "ingested": [{"name": "Ch", "source": "choice", "rate": 0.5, "quality": "absent"}],
        "generated": [{"name": "T", "target": "transformation", "rate": 0.5, "quality": "absent"}],
    },
    "choice": {
        "ingested": [{"name": "Ch", "source": "significator", "rate": 0.5, "quality": "absent"}],
        "generated": [{"name": "Ch", "target": "great_way", "rate": 0.5, "quality": "absent"}],
    },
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
# Independent drive value generation (varies by archetype + position)
# ═══════════════════════════════════════════════════════════════════

def _independent_drives(base_drive: float, sub_density_num: int,
                        archetype_name: str, role_label: str) -> dict:
    """Generate drive values that vary INDEPENDENTLY per archetype.

    Uses a deterministic hash-like offset scheme based on archetype name
    and sub-density position so drives are never identical across archetypes.
    """
    # Sub-density adds slight variation (+0 to +0.08)
    drive = min(base_drive + (sub_density_num - 1) * 0.01, 0.95)

    # Each archetype gets a unique offset per drive based on its position
    # in the cycle. This ensures drives vary independently.
    offsets = {
        "matrix":       {"agency": -0.08, "communion":  0.05, "eros":  0.03, "agape": -0.02},
        "potentiator":  {"agency": -0.03, "communion":  0.08, "eros":  0.06, "agape": -0.05},
        "catalyst":     {"agency":  0.04, "communion": -0.06, "eros":  0.02, "agape": -0.08},
        "experience":   {"agency": -0.05, "communion":  0.03, "eros": -0.04, "agape":  0.07},
        "significator": {"agency":  0.06, "communion": -0.04, "eros": -0.03, "agape":  0.05},
        "transformation": {"agency": 0.02, "communion": -0.08, "eros": 0.08, "agape": -0.04},
        "great_way":    {"agency": -0.04, "communion":  0.06, "eros": -0.05, "agape":  0.03},
        "choice":       {"agency":  0.07, "communion": -0.03, "eros": -0.06, "agape":  0.08},
    }
    off = offsets.get(archetype_name, {"agency": 0, "communion": 0, "eros": 0, "agape": 0})

    def _clamp(v):
        return round(max(0.05, min(0.95, drive + v)), 2)

    return {
        "agency": _clamp(off["agency"]),
        "communion": _clamp(off["communion"]),
        "eros": _clamp(off["eros"]),
        "agape": _clamp(off["agape"]),
    }


def _drive_function(archetype_name: str, role_label: str) -> dict:
    """Return drive functions descriptions for this archetype."""
    return {
        "agency": f"Preserves {role_label} boundary integrity",
        "communion": f"Opens {role_label} boundary for exchange",
        "eros": f"Directs {role_label} output toward higher potential",
        "agape": f"Grounds {role_label} input into stable organization",
    }


# ═══════════════════════════════════════════════════════════════════
# Archetype state defaults (scaled by density) — Schema 6.0
# ═══════════════════════════════════════════════════════════════════

def _archetype_states(density_num: int, sub_density_num: int, quadrant: str) -> dict:
    """Return the 8 archetype state dicts with enriched schema 6.0 structure."""
    d = DENSITIES[density_num]
    base_drive = d["drive_scale"]

    def _make_archetype(arch_name: str) -> dict:
        role_label = ARCHETYPE_ROLE_LABELS[arch_name]
        onto = ARCHETYPE_ONTOLOGY[arch_name]
        shadows = SHADOW_TEMPLATES[arch_name]
        currencies = CURRENCY_DEFAULTS[arch_name]
        boundary_info = BOUNDARY_PAIRS[arch_name]
        drives = _independent_drives(base_drive, sub_density_num, arch_name, role_label)
        drive_fns = _drive_function(arch_name, role_label)

        # Archetype-specific state block
        state_block = _archetype_specific_state(arch_name, base_drive, sub_density_num, quadrant)

        return {
            "role": arch_name,
            "label": role_label,
            "polarity": _polarity_for_role(arch_name),
            "dimension": _dimension_for_role(arch_name),
            "ontology": {
                "layer": onto["layer"],
                **({k: v for k, v in onto.items() if k != "layer"}),
            },
            "state": state_block,
            "drives": {
                drive_name: {
                    "value": drives[drive_name],
                    "function": drive_fns[drive_name],
                    "metric": "derived",
                }
                for drive_name in ["agency", "communion", "eros", "agape"]
            },
            "shadows": {
                "dark_addiction": shadows["dark_addiction"],
                "dark_allergy": shadows["dark_allergy"],
                "golden_addiction": shadows["golden_addiction"],
                "golden_allergy": shadows["golden_allergy"],
                "boundary_distortion": {
                    "mode": "none",
                    "severity": 0.0,
                },
            },
            "currencies": {
                "ingested": currencies["ingested"],
                "generated": currencies["generated"],
            },
            "boundaries": {
                "permeability": 0.5,
                "distortion_mode": "none",
                "contact_boundary_state": "undetermined",
                "paired_archetype": boundary_info["pair"],
                "boundary_type": boundary_info["boundary"],
                "flow_direction": boundary_info["flow"],
            },
        }

    states = {}
    for arch_name in ARCHETYPE_ONTOLOGY:
        states[arch_name] = _make_archetype(arch_name)

    return states


def _polarity_for_role(arch_name: str) -> str:
    """Return polarity for archetype role."""
    return {
        "matrix": "positive", "potentiator": "negative",
        "catalyst": "positive", "experience": "negative",
        "significator": "positive", "transformation": "negative",
        "great_way": "positive", "choice": "negative",
    }.get(arch_name, "positive")


def _dimension_for_role(arch_name: str) -> str:
    """Return primary dimension for archetype role."""
    return {
        "matrix": "Interior", "potentiator": "Interior",
        "catalyst": "Exterior", "experience": "Exterior",
        "significator": "Interior", "transformation": "Interior",
        "great_way": "Exterior", "choice": "Exterior",
    }.get(arch_name, "Interior")


def _archetype_specific_state(arch_name: str, base_drive: float,
                               sub_density_num: int, quadrant: str) -> dict:
    """Return archetype-specific state block with position-appropriate values."""
    drive = min(base_drive + (sub_density_num - 1) * 0.01, 0.95)

    if arch_name == "matrix":
        d = DENSITIES[sub_density_num] if sub_density_num in DENSITIES else DENSITIES[1]
        return {
            "state_label": d["matrix_default"],
            "consolidation_efficiency": round(0.3 + drive * 0.5, 2),
            "active_configuration": {
                "description": "Initial configuration",
                "stability": "low" if drive < 0.3 else "medium" if drive < 0.6 else "high",
                "adaptability": "high" if drive < 0.3 else "medium",
            },
            "ingestion_capacity": {
                "current_load": round(drive * 0.5, 2),
                "max_capacity": 0.9,
            },
            "experience_accumulation": {
                "total_integrated": 0,
                "recent_quality": 0.0,
            },
        }
    elif arch_name == "potentiator":
        d = DENSITIES[sub_density_num] if sub_density_num in DENSITIES else DENSITIES[1]
        return {
            "state_label": d["potentiator_default"],
            "conductance_efficiency": round(0.3 + drive * 0.5, 2),
            "possibility_space": {
                "description": "Latent evolutionary attractors",
                "openness": "high" if drive > 0.5 else "medium",
                "diversity": round(drive * 0.8, 2),
            },
            "catalyst_generation": {
                "current_output": round(drive * 0.5, 2),
                "precision": round(0.3 + drive * 0.4, 2),
            },
            "blocked_horizons": [],
        }
    elif arch_name == "catalyst":
        return {
            "state_label": "undetermined",
            "ingestion_rate": round(drive * 0.7, 2),
            "structuredness": round(0.3 + drive * 0.4, 2),
            "environmental_pressure": {
                "intensity": round(drive * 0.6, 2),
                "alignment": round(0.3 + drive * 0.4, 2),
            },
            "active_catalysts": [],
            "unfinished_business_count": 0,
        }
    elif arch_name == "experience":
        d = DENSITIES[sub_density_num] if sub_density_num in DENSITIES else DENSITIES[1]
        return {
            "state_label": d["experience_default"],
            "generation_rate": round(drive * 0.5, 2),
            "integration_coherence": round(0.3 + drive * 0.4, 2),
            "accumulation": {
                "total_generated": 0,
                "pending_integration": 0,
                "rejected_count": 0,
            },
            "deviation_events": [],
        }
    elif arch_name == "significator":
        return {
            "state_label": "undetermined",
            "crystallization_degree": round(drive * 0.6, 2),
            "plasticity": round(0.7 - drive * 0.3, 2),
            "developmental_charge": {
                "total": 0,
                "recent_trend": "stable",
            },
            "polarity_commitment": {
                "direction": "uncommitted",
                "magnitude": 0.0,
                "lock_status": "open",
            },
            "persistent_pattern_history": [],
        }
    elif arch_name == "transformation":
        return {
            "state_label": "undetermined",
            "current_phase": "between",
            "crucible_intensity": round(drive * 0.4, 2),
            "threshold_proximity": round(drive * 0.3, 2),
            "great_way_push": round(drive * 0.5, 2),
            "potentiator_pull": round(drive * 0.4, 2),
            "transformation_history": [],
        }
    elif arch_name == "great_way":
        return {
            "state_label": "undetermined",
            "container_quality": round(0.3 + drive * 0.4, 2),
            "environmental_cohesion": round(0.3 + drive * 0.35, 2),
            "pestle_alignment": {
                "political": "neutral", "economic": "neutral",
                "social": "neutral", "technological": "neutral",
                "legal": "neutral", "environmental": "neutral",
            },
            "choices_ingested": {
                "count": 0,
                "average_magnitude": 0.0,
                "dominant_polarity": "mixed",
            },
            "co_creation_partners": [],
        }
    elif arch_name == "choice":
        return {
            "state_label": "undetermined",
            "polarity_direction": "uncommitted",
            "commitment_magnitude": 0.0,
            "lock_status": "open",
            "choice_history": [],
            "evolutionary_trajectory": {
                "target_density": "undetermined",
                "target_stage": "undetermined",
                "trajectory_description": "undetermined",
            },
            "rewrite_impact": {
                "matrix_rewrite": 0.0,
                "potentiator_rewrite": 0.0,
            },
        }
    else:
        return {}


# ═══════════════════════════════════════════════════════════════════
# Quadrant YAML — Schema 6.0 with real content blocks
# ═══════════════════════════════════════════════════════════════════

def _quadrant_yaml(density_num: int, sub_density_num: int, quadrant: str,
                    octave: str, holon_name: str) -> dict:
    """Return the quadrant YAML content with manifestation, active_states, dynamics, metrics."""
    info = QUADRANT_INFO[quadrant]
    d = DENSITIES[density_num]
    drive = d["drive_scale"]
    primary_archs = info["primary_archetypes"]

    # Build active_states from primary archetypes
    active_states = {}
    for arch in primary_archs:
        role_label = ARCHETYPE_ROLE_LABELS[arch]
        if arch in ("matrix", "potentiator", "significator"):
            active_states[arch] = {
                "state_summary": f"Initial {role_label.lower()} state at density {density_num}",
                **({"efficiency": round(0.3 + drive * 0.5, 2)} if arch == "matrix" else {}),
                **({"openness": round(0.3 + drive * 0.5, 2)} if arch == "potentiator" else {}),
                **({"resonance": round(0.3 + drive * 0.5, 2)} if arch == "significator" else {}),
            }
        elif arch in ("catalyst",):
            active_states[arch] = {
                "state_summary": f"Initial {role_label.lower()} state at density {density_num}",
                "rate": round(drive * 0.7, 2),
            }
        elif arch in ("great_way",):
            active_states[arch] = {
                "state_summary": f"Initial {role_label.lower()} state at density {density_num}",
                "container_quality": round(0.3 + drive * 0.4, 2),
            }
        elif arch in ("transformation",):
            active_states[arch] = {
                "state_summary": f"Initial {role_label.lower()} state at density {density_num}",
                "crucible_intensity": round(drive * 0.4, 2),
            }
        elif arch in ("choice",):
            active_states[arch] = {
                "state_summary": f"Initial {role_label.lower()} state at density {density_num}",
                "magnitude": 0.0,
            }
        elif arch in ("experience",):
            active_states[arch] = {
                "state_summary": f"Initial {role_label.lower()} state at density {density_num}",
                "integration_coherence": round(0.3 + drive * 0.4, 2),
            }

    # Build quadrant-specific dynamics
    dynamics = _quadrant_dynamics(quadrant, drive, sub_density_num)

    # Build quadrant-specific metrics
    metrics = _quadrant_metrics(quadrant, drive, sub_density_num)

    return {
        "quadrant": quadrant,
        "name": info["label"],
        "dimension": info["dimension_desc"],
        "octave": octave,
        "density": d["label"],
        "sub_density": sub_density_num,
        "holon_name": holon_name,
        "state": "undetermined",
        "manifestation": {
            "description": f"How this holon's {info['dimension_desc'].split('/')[0].strip().lower()} expresses",
            "primary_archetypes": primary_archs,
            "ontological_level": sub_density_num,
            "expression_quality": "undetermined",
        },
        "active_states": active_states,
        "dynamics": dynamics,
        "metrics": metrics,
        "analysis": {
            "primary_question": f"What does {holon_name} look like from the {info['label']} perspective?",
            "aspect_inventory": [],
            "diagnosis": "stub",
            "synthesis": "stub",
        },
    }


def _quadrant_dynamics(quadrant: str, drive: float, sub_density_num: int) -> dict:
    """Return quadrant-specific dynamics block."""
    base = round(0.3 + drive * 0.4, 2)

    if quadrant == "UL":
        return {
            "consciousness_quality": {
                "depth": base,
                "clarity": round(base * 0.95, 2),
                "coherence": round(base * 0.9, 2),
            },
            "shadow_expression": {
                "dark": "undetermined",
                "golden": "undetermined",
            },
        }
    elif quadrant == "UR":
        return {
            "body_quality": {
                "structural_integrity": base,
                "functional_capacity": round(base * 0.95, 2),
                "adaptability": round(base * 0.85, 2),
            },
            "shadow_expression": {
                "dark": "undetermined",
                "golden": "undetermined",
            },
        }
    elif quadrant == "LL":
        return {
            "collective_field_quality": {
                "cultural_coherence": round(base * 0.8, 2),
                "shared_meaning_depth": round(base * 0.85, 2),
                "field_resonance": round(base * 0.75, 2),
            },
            "shadow_expression": {
                "dark": "undetermined",
                "golden": "undetermined",
            },
        }
    elif quadrant == "LR":
        return {
            "systemic_quality": {
                "institutional_integration": round(base * 0.9, 2),
                "systemic_influence": round(base * 0.7, 2),
                "collective_output": round(base * 0.8, 2),
            },
            "shadow_expression": {
                "dark": "undetermined",
                "golden": "undetermined",
            },
        }
    return {}


def _quadrant_metrics(quadrant: str, drive: float, sub_density_num: int) -> dict:
    """Return quadrant-specific metrics block."""
    base = round(0.3 + drive * 0.4, 2)

    if quadrant == "UL":
        return {
            "experience_quality": base,
            "integration_depth": round(base * 0.85, 2),
            "self_model_accuracy": round(base * 0.9, 2),
        }
    elif quadrant == "UR":
        return {
            "behavioral_coherence": round(base * 0.9, 2),
            "structural_health": base,
            "resource_throughput": round(base * 0.85, 2),
        }
    elif quadrant == "LL":
        return {
            "collective_resonance": round(base * 0.8, 2),
            "cultural_integration": round(base * 0.7, 2),
            "field_clarity": round(base * 0.75, 2),
        }
    elif quadrant == "LR":
        return {
            "systemic_health": round(base * 0.9, 2),
            "collective_influence": round(base * 0.7, 2),
            "institutional_alignment": round(base * 0.85, 2),
        }
    return {}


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
        "schema_version": "6.0",
        "created": meta.get("kb", {}).get("created", _ts()),
        "last_modified": _ts(),
        "language": "en",
        "sensitivity": "public",
        "verification_status": "ai-synthesized",
        "evidence_coverage": {
            "primary": 0,
            "secondary": 0,
            "datasets": 0,
            "ai_generated": 1,
        },
        "synthesis_state": {
            "last_synthesized": {
                "lesser_cycle": _ts(),
                "greater_cycle": _ts(),
            },
            "pending_layers": [],
        },
        "research_questions_open": 0,
        "research_questions_resolved": 0,
        "trajectory_vector": "undetermined",
        "provenance_events": [{
            "timestamp": _ts(),
            "action": "created",
            "agent": "ai-synthesis",
            "description": "Initial archetype state population",
        }],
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

    # evidence/ directory (empty, ready for R&D)
    _dir(holon_path / "evidence")

    # synthesis/ directory (empty, ready for R&D)
    _dir(holon_path / "synthesis")

    # open_questions/ directory (empty, ready for R&D)
    _dir(holon_path / "open_questions")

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
        "canonical_path": f"_CREATION/{octave}/D{density_num}/S{sub_density_num}/{quadrant}",
        "edges": {
            "parent": parent_id,
            "children": {
                "interior": [],
                "exterior": [],
            },
        },
        "provenance_events": [{
            "timestamp": _ts(),
            "action": "created",
            "agent": "ai-synthesis",
            "description": "Holon scaffolded by scaffold_full_kb.py",
        }],
        "evidence_coverage": {
            "primary": 0,
            "secondary": 0,
            "datasets": 0,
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
            "schema_version": "6.0",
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
        "canonical_path": f"_CREATION/XO/{holon_info['slug']}",
        "edges": {
            "parent": None,
            "children": {
                "interior": [],
                "exterior": [],
            },
        },
        "provenance_events": [{
            "timestamp": _ts(),
            "action": "created",
            "agent": "ai-synthesis",
            "description": "XO structural holon scaffolded",
        }],
        "evidence_coverage": {
            "primary": 0,
            "secondary": 0,
            "datasets": 0,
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
            "schema_version": "6.0",
            "created": _ts(),
            "last_modified": _ts(),
            "language": "en",
            "sensitivity": "public",
            "verification_status": "ai-synthesized",
            "trajectory_vector": "undetermined",
        },
    }


def build_xo_archetype_states() -> dict:
    """Enriched archetype states for XO holons (neutral / structural, schema 6.0)."""
    def _drives(arch_name: str) -> dict:
        role_label = ARCHETYPE_ROLE_LABELS[arch_name]
        offsets = {
            "matrix":       {"agency": -0.05, "communion":  0.03, "eros":  0.02, "agape": -0.01},
            "potentiator":  {"agency": -0.02, "communion":  0.05, "eros":  0.04, "agape": -0.03},
            "catalyst":     {"agency":  0.03, "communion": -0.04, "eros":  0.01, "agape": -0.05},
            "experience":   {"agency": -0.03, "communion":  0.02, "eros": -0.02, "agape":  0.04},
            "significator": {"agency":  0.04, "communion": -0.02, "eros": -0.01, "agape":  0.03},
            "transformation": {"agency": 0.01, "communion": -0.05, "eros": 0.05, "agape": -0.02},
            "great_way":    {"agency": -0.02, "communion":  0.04, "eros": -0.03, "agape":  0.02},
            "choice":       {"agency":  0.05, "communion": -0.01, "eros": -0.04, "agape":  0.05},
        }
        off = offsets.get(arch_name, {"agency": 0, "communion": 0, "eros": 0, "agape": 0})
        def _clamp(v):
            return round(max(0.05, min(0.95, 0.5 + v)), 2)
        return {
            "agency": _clamp(off["agency"]), "communion": _clamp(off["communion"]),
            "eros": _clamp(off["eros"]), "agape": _clamp(off["agape"]),
        }

    def _make(arch_name: str) -> dict:
        role_label = ARCHETYPE_ROLE_LABELS[arch_name]
        onto = ARCHETYPE_ONTOLOGY[arch_name]
        shadows = SHADOW_TEMPLATES[arch_name]
        currencies = CURRENCY_DEFAULTS[arch_name]
        boundary_info = BOUNDARY_PAIRS[arch_name]
        drives = _drives(arch_name)
        drive_fns = _drive_function(arch_name, role_label)

        return {
            "role": arch_name,
            "label": role_label,
            "polarity": _polarity_for_role(arch_name),
            "dimension": _dimension_for_role(arch_name),
            "ontology": {
                "layer": onto["layer"],
                **({k: v for k, v in onto.items() if k != "layer"}),
            },
            "state": "undetermined",
            "drives": {
                drive_name: {
                    "value": drives[drive_name],
                    "function": drive_fns[drive_name],
                    "metric": "derived",
                }
                for drive_name in ["agency", "communion", "eros", "agape"]
            },
            "shadows": {
                "dark_addiction": shadows["dark_addiction"],
                "dark_allergy": shadows["dark_allergy"],
                "golden_addiction": shadows["golden_addiction"],
                "golden_allergy": shadows["golden_allergy"],
                "boundary_distortion": {"mode": "none", "severity": 0.0},
            },
            "currencies": {
                "ingested": currencies["ingested"],
                "generated": currencies["generated"],
            },
            "boundaries": {
                "permeability": 0.5,
                "distortion_mode": "none",
                "contact_boundary_state": "undetermined",
                "paired_archetype": boundary_info["pair"],
                "boundary_type": boundary_info["boundary"],
                "flow_direction": boundary_info["flow"],
            },
        }

    return {arch: _make(arch) for arch in ARCHETYPE_ONTOLOGY}


def _xo_quadrant_data(holon_name: str) -> dict:
    """Build enriched quadrant data for XO holons."""
    result = {}
    for qn in QUADRANT_NAMES:
        info = QUADRANT_INFO[qn]
        result[qn] = {
            "quadrant": qn,
            "name": info["label"],
            "dimension": info["dimension_desc"],
            "octave": "XO",
            "holon_name": holon_name,
            "state": "undetermined",
            "manifestation": {
                "description": f"How {holon_name} expresses in {info['label']}",
                "primary_archetypes": info["primary_archetypes"],
                "ontological_level": 0,
                "expression_quality": "undetermined",
            },
            "active_states": {
                arch: {
                    "state_summary": f"XO structural — {ARCHETYPE_ROLE_LABELS[arch]}",
                    **({"efficiency": 0.5} if arch == "matrix" else {}),
                    **({"openness": 0.5} if arch == "potentiator" else {}),
                    **({"resonance": 0.5} if arch == "significator" else {}),
                    **({"rate": 0.5} if arch in ("catalyst",) else {}),
                    **({"container_quality": 0.5} if arch in ("great_way",) else {}),
                    **({"crucible_intensity": 0.5} if arch in ("transformation",) else {}),
                    **({"magnitude": 0.5} if arch in ("choice",) else {}),
                    **({"integration_coherence": 0.5} if arch in ("experience",) else {}),
                }
                for arch in info["primary_archetypes"]
            },
            "dynamics": _quadrant_dynamics(qn, 0.5, 4),
            "metrics": _quadrant_metrics(qn, 0.5, 4),
            "analysis": {
                "primary_question": f"What does {holon_name} look like from the {info['label']} perspective?",
                "aspect_inventory": [],
                "diagnosis": "stub",
                "synthesis": "stub",
            },
        }
    return result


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
        quadrant_data = _xo_quadrant_data(holon_info["name"])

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
            "canonical_path": f"_CREATION/XO/motifs/{motif_slug}",
            "edges": {
                "parent": "H.S00.T00.logos",
                "children": {"interior": [], "exterior": []},
            },
            "provenance_events": [{
                "timestamp": _ts(),
                "action": "created",
                "agent": "ai-synthesis",
                "description": "XO motif scaffolded",
            }],
            "evidence_coverage": {"primary": 0, "secondary": 0, "datasets": 0},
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
                "schema_version": "6.0",
                "created": _ts(),
                "last_modified": _ts(),
                "language": "en",
                "sensitivity": "public",
                "verification_status": "ai-synthesized",
                "trajectory_vector": "undetermined",
            },
        }
        archetype_states = build_xo_archetype_states()
        quadrant_data = _xo_quadrant_data(label)

        count = scaffold_holon(motif_path, meta, archetype_states,
                               quadrant_data, dry_run=dry_run)
        total_files += count

    return total_files


# ═══════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="Scaffold the complete _CREATION knowledge base (schema 6.0)."
    )
    parser.add_argument("--dry-run", action="store_true",
                        help="Report what would be created without writing files.")
    args = parser.parse_args()

    dry_run = args.dry_run

    if dry_run:
        print("=== DRY RUN — no files will be written ===\n")

    print(f"Vault directory: {_VAULT}")
    print(f"Schema version: 6.0")
    print(f"Timestamp: {_ts()}")
    print()

    grand_total = 0

    # ── CO, SO, GO: 7×7×4 = 196 holons each ────────────────────
    for octave in ["CO", "SO", "GO"]:
        print(f"--- {octave} ({OCTAVES[octave]['label']}) ---")
        _dir(_VAULT / octave)
        files = scaffold_octave(octave, dry_run=dry_run)
        holons = 7 * 7 * 4
        print(f"  {holons} holons × ~15 files = {files} files created")
        grand_total += files
        print()

    # ── XO: structural holons + motifs ───────────────────────────
    print(f"--- XO (Causal/Extra-Octave) ---")
    _dir(_VAULT / "XO")
    files = scaffold_xo(dry_run=dry_run)
    xo_holons = len(XO_HOLONS) + len(XO_MOTIFS)
    print(f"  {xo_holons} structural holons × ~15 files = {files} files created")
    grand_total += files
    print()

    # ── Summary ──────────────────────────────────────────────────
    total_holons = 7 * 7 * 4 * 3 + len(XO_HOLONS) + len(XO_MOTIFS)
    print("=" * 60)
    print(f"DONE. Total holons: {total_holons}")
    print(f"  CO/SO/GO: {7*7*4*3} holons (7 densities × 7 sub-densities × 4 quadrants × 3 octaves)")
    print(f"  XO: {len(XO_HOLONS)} structural + {len(XO_MOTIFS)} motifs = {xo_holons} holons")
    print(f"  Total files: {grand_total}")
    print(f"  Schema version: 6.0")
    print("=" * 60)


if __name__ == "__main__":
    main()
