#!/usr/bin/env python3
"""
generate_batch_synthesis.py — Generate synthesis markdown files for all holons.

For each holon with populated _meta.yaml, reads drives/shadows/metabolic/
evolutionary/QIM/Goldilocks fields and generates synthesis markdown files
for the 6 integration layers:
  - _CATALYST_PROCESSING.md   (lesser cycle / catalyst processing)
  - _INTEGRAL_COHERENCE.md    (holon-level AQAL integration)
  - _SHADOW_ANALYSIS.md       (shadow architecture)
  - _DRIVES_INTEGRATION.md    (drive configuration & balance)
  - _GREAT_WAY.md             (greater cycle / evolutionary arc)
  - _TRANSFORMATION_EVENTS.md (frame-change & transformation)

Uses existing library modules: transmutation_cycle, protocol_engine, dimension_scaling.

Usage:
  python _INSTRUMENTS/generate_batch_synthesis.py --dry-run --holon-id H.S11.T01.india
  python _INSTRUMENTS/generate_batch_synthesis.py
  python _INSTRUMENTS/generate_batch_synthesis.py --holon-id H.S11.T01.india
"""

import argparse
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
import yaml

# Path setup — find repo root
_script_dir = Path(__file__).resolve().parent
_repo_root = _script_dir.parent  # _INSTRUMENTS/../ = repo root
sys.path.insert(0, str(_repo_root))

# Holon discovery helpers
from _INSTRUMENTS.lib.holon import Holon, discover_holons
from _INSTRUMENTS.lib.dimension_scaling import (
    compute_dimension_value,
    get_quadrant_scaling,
    get_full_profile,
    get_flow_ratio,
    get_ray_for_level,
    validate_dimension_balance,
)

# ── Helper: extract meta fields with defaults ────────────────────────────────

def _get(meta: dict, *keys: str, default: Any = "undetermined") -> Any:
    """Safely traverse nested dict."""
    d = meta
    for k in keys:
        if not isinstance(d, dict):
            return default
        d = d.get(k, default)
        if d is None:
            return default
    return d

def _list_get(meta: dict, *keys: str, default: Any = None) -> list:
    val = _get(meta, *keys, default=default)
    if val is None:
        return []
    if isinstance(val, list):
        return val
    return [str(val)]

def _str(val: Any) -> str:
    if val is None:
        return "undetermined"
    return str(val)

def _count(meta: dict, *keys: str) -> int:
    val = _get(meta, *keys, default=0)
    if isinstance(val, (int, float)):
        return int(val)
    return 0

# ── Frontmatter helper ─────────────────────────────────────────────────────

def _frontmatter(holon_id: str, template_name: str) -> str:
    return (
        "---\n"
        f"synthesis_status: ai-draft\n"
        f"generated_by: generate_batch_synthesis.py\n"
        f"generated_at: {datetime.now(tz=timezone.utc).isoformat()}\n"
        f"holon_id: {holon_id}\n"
        f"template: {template_name}\n"
        "---\n"
    )


# ═══════════════════════════════════════════════════════════════════════════
# Section 1: _CATALYST_PROCESSING.md
# ═══════════════════════════════════════════════════════════════════════════

def generate_catalyst_processing(holon_id: str, name: str, meta: dict) -> str:
    """Generate catalyst processing (lesser cycle) analysis."""
    md = meta.get("metabolic_dynamics", {}) or {}
    cb = md.get("contact_boundary", {}) or {}
    env = md.get("environmental_inputs", {}) or {}
    ds = meta.get("drives_and_shadows", {}) or {}
    sh = ds.get("shadows", {}) or {}
    gz = meta.get("goldilocks_zone", {}) or {}
    qim = meta.get("quantum_isomorphism", {}) or {}
    ed = meta.get("evolutionary_dynamics", {}) or {}

    matrix = _str(md.get("conscious_will_matrix", "undetermined"))
    potentiator = _str(md.get("latent_emergent_potential", "undetermined"))
    permeability = _str(cb.get("permeability_state", "undetermined"))
    distortion = _str(cb.get("distortion_mode", "undetermined"))
    unfinished = _str(cb.get("dominant_unfinished_business", "undetermined"))
    ingestion = _str(env.get("catalyst_ingestion_rate", "undetermined"))
    quality = _str(env.get("processing_quality", "undetermined"))
    trajectory = _str(env.get("integration_trajectory", "undetermined"))
    cc = gz.get("contact_boundary_coupling_cc", 0.5)
    pathology = _str(gz.get("pathology_state", "undetermined"))
    transition = _str(gz.get("scale_transition_status", "stable"))
    fractures = _list_get(sh, "submergent_structural_fractures", default=[])
    horizon = _list_get(sh, "emergent_potential_horizon", default=[])
    projection = _get(sh, "projection_ecology", default={})

    # Determine dominant direction
    direction_note = "primarily interior-focused (Matrix processing)"
    if distortion in ("isolation", "projection"):
        direction_note = f"boundary in '{distortion}' mode — catalyst mainly from unresolved internal material"
    elif distortion == "confluence":
        direction_note = "boundary in 'confluence' — excessive environmental inflow"
    elif distortion == "retroflection":
        direction_note = "boundary in 'retroflection' — self-directed processing"

    # Fracture analysis
    fracture_lines = "\n".join(
        f"  - {f.get('repressed_content', f.get('id', str(f)))} "
        f"(origin: {f.get('originating_stage', 'unknown')})"
        for f in fractures[:5]
    ) or "  - (none identified)"
    horizon_lines = "\n".join(
        f"  - {h.get('potential_capacity', h.get('id', str(h)))} "
        f"(target: {h.get('target_stage', 'unknown')})"
        for h in horizon[:5]
    ) or "  - (none identified)"

    # Cc zone analysis
    cc_min = float(gz.get("coupling_threshold_min", 0.2))
    cc_max = float(gz.get("coupling_threshold_max", 0.8))
    try:
        cc_f = float(cc)
    except (TypeError, ValueError):
        cc_f = 0.5
    if cc_f < cc_min:
        cc_note = f"ISOLATION (Cc={cc_f:.2f} < Cmin={cc_min}) — boundary too rigid; catalyst cannot enter"
    elif cc_f > cc_max:
        cc_note = f"CONFLUENCE (Cc={cc_f:.2f} > Cmax={cc_max}) — boundary too permeable; identity at risk of dissolution"
    else:
        cc_note = f"HEALTHY (Cc={cc_f:.2f} within [{cc_min}, {cc_max}]) — Goldilocks Zone maintained"

    # Dark target analysis
    dark_targets = _list_get(projection, "dark_targets")
    golden_targets = _list_get(projection, "golden_targets")
    dark_str = "\n".join(f"  - {t}" for t in dark_targets[:5]) or "  - (none identified)"
    golden_str = "\n".join(f"  - {t}" for t in golden_targets[:5]) or "  - (none identified)"

    lines = [
        _frontmatter(holon_id, "catalyst_processing"),
        f"# {name} — Catalyst Processing (Lesser Cycle)",
        "",
        "> *The lesser cycle maps how this holon processes environmental catalyst across all four quadrants.*",
        "> *Matrix = conscious will. Potentiator = emergent unconscious. Catalyst = raw stimulus. Experience = fully metabolized catalyst.*",
        "",
        "## Matrix State (UL)",
        f"**Current assessment:** {matrix}",
        f"The conscious will is '{matrix}', indicating "
        f"{'the holon is actively processing' if matrix == 'clarified' else 'the holon\'s agency is captured by submergent patterns' if matrix == 'hijacked' else 'a latent state awaiting activation'}.",
        "",
        "## Potentiator Access (UL)",
        f"**Current assessment:** {potentiator}",
        f"The emergent unconscious is '{potentiator}', suggesting "
        f"{'the holon has ready access to trans-rational insight' if potentiator == 'open' else 'the Potentiator is partially occluded by submergent material' if potentiator == 'partial' else 'the Potentiator is largely inaccessible to the Matrix'}.",
        "",
        "## Contact Boundary State (UR)",
        f"**Configuration:** {distortion}",
        f"**Permeability:** {permeability}",
        f"**Coupling Coefficient:** Cc = {cc_f:.2f}",
        f"**Zone Assessment:** {cc_note}",
        "",
        f"**Direction:** {direction_note}",
        "",
        f"**Dominant Unfinished Business:** {unfinished}",
        "",
        "## Catalyst Ingestion & Metabolism (UR)",
        f"**Ingestion Rate:** {ingestion}",
        f"**Processing Quality:** {quality}",
        f"**Integration Trajectory:** {trajectory}",
        "",
        "## Submergent Shadow Material (LL)",
        "**Structural Fractures:**",
        fracture_lines,
        "",
        "**Emergent Potential Horizon:**",
        horizon_lines,
        "",
        "## Projection Ecology (LL→LR)",
        "**Dark Targets (submergent material projected outward):**",
        dark_str,
        "",
        "**Golden Targets (blocked higher capacities projected outward):**",
        golden_str,
        "",
        "## Goldilocks Zone Analysis",
        f"- Cc = {cc_f:.2f} {cc_note}",
        f"- Pathology State: {pathology}",
        f"- Scale Transition: {transition}",
        f"- Delta-Phi (catalyst friction): {gz.get('environmental_catalyst_delta_phi', 'undetermined')}",
        f"- I_res (resonance intensity): {gz.get('resonance_intensity_i_res', 'undetermined')}",
        "",
        "## Drive Configuration & Cycle Readiness",
    ]
    drives = ds.get("drives", {}) or {}
    for dk, dl in [("momentum", "Momentum"), ("inertia", "Inertia"),
                    ("primary_vector", "Primary Vector"),
                    ("eros_agape_balance", "Eros/Agape Balance"),
                    ("agency_communion_balance", "Agency/Communion Balance")]:
        lines.append(f"- **{dl}:** {_str(drives.get(dk, 'undetermined'))}")

    # Transmutation cycle status
    lines.extend([
        "",
        "## Transmutation Cycle Status",
        "The transmutation cycle (7-step catalyst pipeline) is **not yet active** for automated step tracking.",
        "To initiate: `holos transmutation begin <holon-id> --catalyst-desc \"...\"`",
        "",
        "## Summary",
        f"{name} operates with a '{distortion}' contact boundary configuration, "
        f"{'within' if cc_min <= cc_f <= cc_max else 'outside'} the Goldilocks Zone. "
        f"The Matrix is '{matrix}', the Potentiator is '{potentiator}', "
        f"with '{ingestion}' catalyst ingestion and '{quality}' processing quality. "
        f"Integration trajectory is '{trajectory}'.",
    ])
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════
# Section 2: _INTEGRAL_COHERENCE.md
# ═══════════════════════════════════════════════════════════════════════════

def generate_integral_coherence(holon_id: str, name: str, meta: dict) -> str:
    """Generate AQAL integral coherence synthesis."""
    ds = meta.get("drives_and_shadows", {}) or {}
    md = meta.get("metabolic_dynamics", {}) or {}
    ed = meta.get("evolutionary_dynamics", {}) or {}
    gz = meta.get("goldilocks_zone", {}) or {}
    qim = meta.get("quantum_isomorphism", {}) or {}
    stage = meta.get("stage", {}) or {}
    cog = _list_get(stage, "center_of_gravity", default=[])
    edges = meta.get("edges", {}) or {}

    drives = ds.get("drives", {}) or {}
    sh = ds.get("shadows", {}) or {}
    cob = md.get("contact_boundary", {}) or {}
    env = md.get("environmental_inputs", {}) or {}

    # Compute tetra-axes scaling profile
    n_val = qim.get("boundary_depth_n", 1)
    try:
        n_int = int(n_val) if n_val not in ("undetermined", None) else 1
    except (TypeError, ValueError):
        n_int = 1
    # Clamp to 1-19
    n_int = max(1, min(19, n_int))

    # Goldilocks values for summary
    cc_min = float(gz.get("coupling_threshold_min", 0.2))
    cc_max = float(gz.get("coupling_threshold_max", 0.8))
    try:
        cc_f = float(gz.get("contact_boundary_coupling_cc", 0.5))
    except (TypeError, ValueError):
        cc_f = 0.5

    # Dimension scaling for this level
    ul_val = compute_dimension_value(f"UL{n_int:02d}", "interior") * compute_dimension_value(f"UL{n_int:02d}", "individual") / 100.0 if n_int <= 19 else 0
    ur_val = compute_dimension_value(f"UR{n_int:02d}", "exterior") * compute_dimension_value(f"UR{n_int:02d}", "individual") / 100.0 if n_int <= 19 else 0
    ll_val = compute_dimension_value(f"LL{n_int:02d}", "interior") * compute_dimension_value(f"LL{n_int:02d}", "collective") / 100.0 if n_int <= 19 else 0
    lr_val = compute_dimension_value(f"LR{n_int:02d}", "exterior") * compute_dimension_value(f"LR{n_int:02d}", "collective") / 100.0 if n_int <= 19 else 0

    flow = get_flow_ratio(f"UL{n_int:02d}") if n_int <= 19 else {"autonomous_pct": 50, "channeled_pct": 50}
    ray = get_ray_for_level(n_int) if 1 <= n_int <= 19 else "unknown"
    profile = get_full_profile(ray) if ray != "unknown" else {"dimensions": {}, "quadrants": {}}

    # Edge counts
    children_interior = len(_list_get(edges, "children", "interior", default=[]))
    children_exterior = len(_list_get(edges, "children", "exterior", default=[]))
    related = len(_list_get(edges, "semantic", "related", default=[]))
    total_children = children_interior + children_exterior

    lines = [
        _frontmatter(holon_id, "integral_coherence"),
        f"# {name} — Integral Coherence",
        "",
        "> *AQAL mapping: all-quadrant, all-level, all-line, all-state, all-type integration.*",
        "> *Generated from populated _meta.yaml fields at v4.0+ schema.*",
        "",
        "## 1. AQAL Quadrant Summary",
        f"- **UL (Interior-Individual):** Matrix = {_str(md.get('conscious_will_matrix', 'undetermined'))}, "
        f"Potentiator = {_str(md.get('latent_emergent_potential', 'undetermined'))}",
        f"- **UR (Exterior-Individual):** Contact Boundary = {_str(cob.get('distortion_mode', 'undetermined'))}, "
        f"Cc = {gz.get('contact_boundary_coupling_cc', 0.5)}",
        f"- **LL (Interior-Collective):** Fractures = {len(_list_get(sh, 'submergent_structural_fractures', default=[]))}, "
        f"Horizons = {len(_list_get(sh, 'emergent_potential_horizon', default=[]))}",
        f"- **LR (Exterior-Collective):** Substrates = {total_children}, "
        f"Related = {related}",
        "",
        "## 2. Stage Profile",
        f"- **Center of Gravity:** {', '.join(cog[:5]) or 'undetermined'}{' ...' if len(cog) > 5 else ''}",
        f"- **Primary Axis:** {_str(meta.get('primary_axis', 'undetermined'))}",
        f"- **CC Index:** {_get(meta, 'cumulative_consciousness_index', default='undetermined')}",
        "",
        "## 3. QIM Profile (v4.0+)",
        f"- **Boundary Depth (n):** {n_int} (ray: {ray})",
        f"- **Symmetry Geometry (l):** {_str(qim.get('symmetry_geometry_l', 'undetermined'))}",
        f"- **Relational Alignment (ml):** {qim.get('relational_alignment_ml', 'undetermined')}",
        f"- **Polarity (ms):** {_str(qim.get('polarity_ms', 'undetermined'))}",
        f"- **Holonic Charge Z:** {qim.get('holonic_charge_z', 0)}",
        f"- **Valence:** {qim.get('valence', 0)}",
        f"- **Bonding Type:** {_str(qim.get('bonding_type', 'undetermined'))}",
        "",
        "### Tetra-Axes Dimension Scaling",
    ]
    for k, v in profile.get("dimensions", {}).items():
        lines.append(f"- **{k.capitalize()}:** {v:.1f}%")
    lines.extend([
        "",
        "### Quadrant Scaling Intensities",
    ])
    for q, v in profile.get("quadrants", {}).items():
        lines.append(f"- **{q}:** {v:.2f}")
    lines.extend([
        "",
        "### Flow Ratio",
        f"- Autonomous: {flow.get('autonomous_pct', '?')}%",
        f"- Channeled: {flow.get('channeled_pct', '?')}%",
        f"- *{flow.get('description', '')}*",
        "",
        "## 4. Drive Configuration",
    ])
    for dk, dl in [("primary_vector", "Primary Vector"), ("momentum", "Momentum"),
                    ("inertia", "Inertia"), ("eros_agape_balance", "Eros/Agape"),
                    ("agency_communion_balance", "Agency/Communion")]:
        lines.append(f"- **{dl}:** {_str(drives.get(dk, 'undetermined'))}")
    lines.extend([
        "",
        "## 5. Goldilocks Zone Analysis",
        f"- **Cc:** {gz.get('contact_boundary_coupling_cc', 0.5)} "
        f"(healthy range: [{gz.get('coupling_threshold_min', 0.2)}, {gz.get('coupling_threshold_max', 0.8)}])",
        f"- **Pathology:** {_str(gz.get('pathology_state', 'undetermined'))}",
        f"- **Scale Transition:** {_str(gz.get('scale_transition_status', 'stable'))}",
        f"- **ΔΦ (Catalyst Friction):** {gz.get('environmental_catalyst_delta_phi', 'undetermined')}",
        f"- **I_res (Resonance):** {gz.get('resonance_intensity_i_res', 'undetermined')}",
        "",
        "## 6. Metabolic Dynamics",
        f"- Matrix: {_str(md.get('conscious_will_matrix', 'undetermined'))}",
        f"- Potentiator: {_str(md.get('latent_emergent_potential', 'undetermined'))}",
        f"- Ingestion: {_str(env.get('catalyst_ingestion_rate', 'undetermined'))}",
        f"- Processing: {_str(env.get('processing_quality', 'undetermined'))}",
        f"- Trajectory: {_str(env.get('integration_trajectory', 'undetermined'))}",
        f"- Distortion: {_str(cob.get('distortion_mode', 'undetermined'))}",
        "",
        "## 7. Evolutionary Dynamics",
        f"- Self-Pattern: {_str(ed.get('persistent_self_pattern', {}).get('description', 'undetermined'))}",
        f"- Crystallization: {_str(ed.get('persistent_self_pattern', {}).get('crystallization_degree', 'undetermined'))}",
        f"- Transition: {_str(ed.get('structural_frame_change_status', {}).get('transition_state', 'undetermined'))}",
        f"- Crucible: {_str(ed.get('structural_frame_change_status', {}).get('crucible_intensity', 'undetermined'))}",
        f"- Polarity: {_str(ed.get('teleological_polarity', {}).get('dominant_orientation', 'undetermined'))} "
        f"(ratio: {ed.get('teleological_polarity', {}).get('crystallization_ratio', 0.0)})",
        f"- Veil: {_str(ed.get('epistemological_veil_status', 'undetermined'))}",
        "",
        "## 8. Synthesis Summary",
        f"{name} presents as a {_str(meta.get('holon_type', 'holon'))} at boundary depth n={n_int} "
        f"(ray: {ray}) with {_str(qim.get('symmetry_geometry_l', 'undetermined'))}-subshell symmetry. "
        f"The contact boundary is '{_str(cob.get('distortion_mode', 'undetermined'))}' with Cc={gz.get('contact_boundary_coupling_cc', 0.5)}, "
        f"{'within' if cc_min <= cc_f <= cc_max else 'outside'} Goldilocks parameters. "
        f"Drive vector is '{_str(drives.get('primary_vector', 'undetermined'))}' with "
        f"{_str(drives.get('momentum', 'undetermined'))} momentum. "
        f"Scale transition status: '{_str(gz.get('scale_transition_status', 'stable'))}'.",
    ])
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════
# Section 3: _SHADOW_ANALYSIS.md
# ═══════════════════════════════════════════════════════════════════════════

def generate_shadow_analysis(holon_id: str, name: str, meta: dict) -> str:
    """Generate shadow architecture analysis."""
    ds = meta.get("drives_and_shadows", {}) or {}
    sh = ds.get("shadows", {}) or {}
    drives = ds.get("drives", {}) or {}
    md = meta.get("metabolic_dynamics", {}) or {}
    gz = meta.get("goldilocks_zone", {}) or {}

    fractures = sh.get("submergent_structural_fractures", []) or []
    horizon = sh.get("emergent_potential_horizon", []) or []
    substitute = sh.get("substitute_transcendence_mechanisms", []) or []
    resistance = sh.get("actualization_resistance", []) or []
    projection = sh.get("projection_ecology", {}) or {}
    qe = sh.get("quadrant_expressions", {}) or {}

    # Structure fracture items
    def _fmt_list(items: list, label_key: str = "repressed_content") -> str:
        if not items:
            return "  - (none identified)"
        parts = []
        for item in items[:8]:
            if isinstance(item, str):
                parts.append(f"  - {item}")
            elif isinstance(item, dict):
                parts.append(f"  - {item.get(label_key, item.get('id', str(item)))} "
                             f"(origin: {item.get('originating_stage', item.get('target_stage', 'unknown'))})")
            else:
                parts.append(f"  - {str(item)}")
        return "\n".join(parts)

    lines = [
        _frontmatter(holon_id, "shadow_analysis"),
        f"# {name} — Shadow Architecture Analysis",
        "",
        "> *The shadow reveals what a holon cannot see about itself — the submergent patterns that drive behavior from outside conscious awareness.*",
        "",
        "## 1. Submergent Structural Fractures (Dark Shadow)",
        "Historical wounds and repressed drives that drain energy and distort perception:",
        "",
        _fmt_list(fractures, "repressed_content"),
        "",
        "## 2. Emergent Potential Horizon (Golden Shadow)",
        "Blocked higher capacities that the holon has not yet integrated:",
        "",
        _fmt_list(horizon, "potential_capacity"),
        "",
        "## 3. Substitute Transcendence Mechanisms",
        "Strategies the holon uses to avoid genuine transformation:",
    ]
    for s in substitute[:5]:
        lines.append(f"  - {_str(s)}")
    if not substitute:
        lines.append("  - (none identified)")
    lines.extend([
        "",
        "## 4. Actualization Resistance",
        "Specific resistances to emerging into the next developmental stage:",
    ])
    for r in resistance[:5]:
        lines.append(f"  - {_str(r)}")
    if not resistance:
        lines.append("  - (none identified)")
    lines.extend([
        "",
        "## 5. Projection Ecology",
        f"**Dark targets:** {_str(projection.get('dark_targets', []))}",
        f"**Golden targets:** {_str(projection.get('golden_targets', []))}",
        "",
        "## 6. Quadrant Expressions of Shadow",
    ])
    for q in ["UL", "UR", "LL", "LR"]:
        expr = qe.get(q, "undetermined")
        lines.append(f"- **{q}:** {_str(expr)}")
    lines.extend([
        "",
        "## 7. Drive-Shadow Coupling",
        f"- Primary Vector: {_str(drives.get('primary_vector', 'undetermined'))}",
        f"- Momentum: {_str(drives.get('momentum', 'undetermined'))} — "
        f"{'shadow drainage may be depleting momentum' if drives.get('momentum') in ('low', 'stagnant') else 'momentum sufficient to work through shadow material'}",
        f"- Eros/Agape: {_str(drives.get('eros_agape_balance', 'undetermined'))}",
        f"- Agency/Communion: {_str(drives.get('agency_communion_balance', 'undetermined'))}",
        "",
        "## 8. Goldilocks Shadow Interaction",
        f"Cc = {gz.get('contact_boundary_coupling_cc', 0.5)} — "
        f"pathology state: {_str(gz.get('pathology_state', 'undetermined'))}. "
        f"Boundary '{_str(md.get('contact_boundary', {}).get('distortion_mode', 'undetermined'))}' distortion mode "
        f"reflects the dominant shadow expression at the contact boundary.",
        "",
        "## 9. Healing Pathway",
        "Based on the shadow profile, recommended healing vectors:",
    ])
    if fractures:
        lines.append(f"- **Acknowledge & Integrate** — work through {len(fractures)} identified submergent fractures")
    if horizon:
        lines.append(f"- **Cultivate Emergence** — create conditions for {len(horizon)} golden shadow capacities")
    if substitute:
        lines.append("- **Unmask Substitutes** — deconstruct substitute transcendence patterns")
    lines.append("- **Balance Strengthen Heal Evolve** — apply the 4-fold healing protocol from 19_Universal_Evolutionary_Protocol.md")
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════
# Section 4: _DRIVES_INTEGRATION.md
# ═══════════════════════════════════════════════════════════════════════════

def generate_drives_integration(holon_id: str, name: str, meta: dict) -> str:
    """Generate drives integration analysis."""
    ds = meta.get("drives_and_shadows", {}) or {}
    drives = ds.get("drives", {}) or {}
    sh = ds.get("shadows", {}) or {}
    md = meta.get("metabolic_dynamics", {}) or {}
    gz = meta.get("goldilocks_zone", {}) or {}

    pv = _str(drives.get("primary_vector", "undetermined"))
    mom = _str(drives.get("momentum", "undetermined"))
    inert = _str(drives.get("inertia", "undetermined"))
    ea = _str(drives.get("eros_agape_balance", "undetermined"))
    ac = _str(drives.get("agency_communion_balance", "undetermined"))
    dist = _list_get(drives, "distortion_factors", default=[])

    # Drive vector interpretation
    pv_meaning = {
        "eros": "Ascending drive — the holon reaches toward greater complexity, meaning, and integration",
        "agape": "Descending drive — the holon grounds, embodies, and serves the whole",
        "agency": "Self-assertive drive — the holon acts upon its environment to secure its position",
        "communion": "Participatory drive — the holon seeks belonging, relationship, and harmony",
        "undetermined": "Drive vector not yet crystallized — the holon may be in a pre-differentiated state",
    }

    lines = [
        _frontmatter(holon_id, "drives_integration"),
        f"# {name} — Drives Integration Analysis",
        "",
        "> *The tetra-holonic drives (Agency, Communion, Eros, Agape) animate every holon.*",
        "> *Balance among them determines the holon's trajectory and metabolic health.*",
        "",
        "## 1. Drive Configuration",
        f"- **Primary Vector:** {pv}",
        f"  - *{pv_meaning.get(pv, '')}*" if pv in pv_meaning else "",
        f"- **Momentum:** {mom}",
        f"- **Inertia:** {inert}",
        f"- **Eros/Agape Balance:** {ea}",
        f"- **Agency/Communion Balance:** {ac}",
        "",
        "## 2. Distortion Factors",
    ]
    for d in dist:
        lines.append(f"- {_str(d)}")
    if not dist:
        lines.append("- (none identified)")
    lines.extend([
        "",
        "## 3. Shadow-Drive Coupling",
        f"The '{pv}' primary vector is coupled to "
        f"{len(_list_get(sh, 'submergent_structural_fractures', default=[]))} submergent fractures and "
        f"{len(_list_get(sh, 'emergent_potential_horizon', default=[]))} emergent potentials. "
        f"Momentum is '{mom}' with inertia '{inert}' — "
        f"{'indicating significant shadow drainage' if mom in ('low', 'stagnant') and inert in ('high', 'extreme') else 'suggesting moderate drive health' if mom == 'moderate' else 'showing active developmental pressure'}.",
        "",
        "## 4. Tetra-Holonic Drive Balance",
    ])
    # Health assessment
    if ea == ac and ea != "undetermined":
        balance_note = "Eros/Agape and Agency/Communion are symmetrically balanced — a rare configuration indicating integrated drive dynamics."
    elif ea == "undetermined" and ac == "undetermined":
        balance_note = "Drive balances not yet determined — the holon's motivational structure is not fully mapped."
    else:
        balance_note = (f"Eros/Agape is '{ea}' while Agency/Communion is '{ac}' — "
                       f"{'the holon is pulled between ascending and descending impulses' if ea != ac else 'the holon shows differentiated drive expression'}")
    lines.append(f"- {balance_note}")
    lines.extend([
        "",
        "## 5. Integration Trajectory",
        f"Metabolic integration trajectory: {_str(md.get('environmental_inputs', {}).get('integration_trajectory', 'undetermined'))}",
        f"Catalyst processing: {_str(md.get('environmental_inputs', {}).get('processing_quality', 'undetermined'))}",
        "",
        "## 6. Goldilocks Drive Context",
        f"Cc = {gz.get('contact_boundary_coupling_cc', 0.5)} with "
        f"pathology '{_str(gz.get('pathology_state', 'undetermined'))}'. "
        f"The drives operate {_str(gz.get('scale_transition_status', 'stable'))} within the scale transition framework.",
        "",
        "## 7. Recommended Balance Protocol",
        "Based on the Universal Evolutionary Protocol's 4-fold healing framework:",
    ])
    if mom in ("low", "stagnant"):
        lines.append("- **Strengthen Agency** — build momentum through focused action")
    if inert in ("high", "extreme"):
        lines.append("- **Balance Communion** — address inertia through relational engagement")
    if ea == "undetermined":
        lines.append("- **Clarify Eros/Agape** — discern whether ascending or descending drive is primary")
    lines.append("- **Monitor Goldilocks Zone** — ensure Cc remains within healthy thresholds through balanced drive expression")
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════
# Section 5: _GREAT_WAY.md
# ═══════════════════════════════════════════════════════════════════════════

def generate_great_way(holon_id: str, name: str, meta: dict) -> str:
    """Generate greater cycle (evolutionary arc) analysis."""
    ed = meta.get("evolutionary_dynamics", {}) or {}
    ds = meta.get("drives_and_shadows", {}) or {}
    md = meta.get("metabolic_dynamics", {}) or {}
    gz = meta.get("goldilocks_zone", {}) or {}
    arch = meta.get("archetypal_mind", {}) or {}
    stage = meta.get("stage", {}) or {}
    cog = _list_get(stage, "center_of_gravity", default=[])

    sp = ed.get("persistent_self_pattern", {}) or {}
    sc = ed.get("structural_frame_change_status", {}) or {}
    tel = ed.get("teleological_polarity", {}) or {}
    pestle = ed.get("macro_environmental_container", {}).get("pestle_alignment", {}) or {}

    lines = [
        _frontmatter(holon_id, "great_way"),
        f"# {name} — The Great Way (Greater Cycle)",
        "",
        "> *The greater cycle maps inter-holarchic progression — how this holon participates in the evolutionary arc of its entire lineage.*",
        "",
        "## 1. Persistent Self-Pattern",
        f"- **Description:** {_str(sp.get('description', 'undetermined'))}",
        f"- **Crystallization Degree:** {_str(sp.get('crystallization_degree', 'undetermined'))}",
        "",
        "## 2. Structural Frame-Change Status",
        f"- **Transition State:** {_str(sc.get('transition_state', 'undetermined'))}",
        f"- **Crucible Intensity:** {_str(sc.get('crucible_intensity', 'undetermined'))}",
        "",
        "## 3. Macro-Environmental Container (PESTLE)",
    ]
    for pk in ["political", "economic", "social", "technological", "legal", "environmental"]:
        val = _str(pestle.get(pk, 'undetermined'))
        lines.append(f"- **{pk.capitalize()}:** {val}")
    lines.extend([
        "",
        "## 4. Teleological Polarity",
        f"- **Dominant Orientation:** {_str(tel.get('dominant_orientation', 'undetermined'))}",
        f"- **Crystallization Ratio:** {tel.get('crystallization_ratio', 0.0)}",
        "",
        "## 5. Epistemological Veil",
        f"- **Status:** {_str(ed.get('epistemological_veil_status', 'undetermined'))}",
        "",
        "## 6. Archetypal Mind Configuration",
        f"- **Significator:** {_str(arch.get('significator', 'undetermined'))}",
        f"- **Transformation Phase:** {_str(arch.get('transformation_phase', 'undetermined'))}",
        f"- **Great Way:** {_str(arch.get('great_way', 'undetermined'))}",
        f"- **Choice Polarity:** {_str(arch.get('choice_polarity', 'undetermined'))}",
        "",
        "## 7. Stage Context",
        f"- **Center of Gravity:** {', '.join(cog[:5]) or 'undetermined'}",
        f"- **Veil Status:** {_str(stage.get('veil_status', 'undetermined'))}",
        "",
        "## 8. Goldilocks Zone & Greater Cycle",
        f"- **Cc:** {gz.get('contact_boundary_coupling_cc', 0.5)}",
        f"- **Scale Transition:** {_str(gz.get('scale_transition_status', 'stable'))}",
        f"- **Pathology:** {_str(gz.get('pathology_state', 'undetermined'))}",
        "",
        "## 9. Drive Context for Greater Cycle",
    ])
    dr = ds.get("drives", {}) or {}
    for dk, dl in [("primary_vector", "Primary Vector"), ("momentum", "Momentum"),
                    ("eros_agape_balance", "Eros/Agape"), ("agency_communion_balance", "Agency/Communion")]:
        lines.append(f"- **{dl}:** {_str(dr.get(dk, 'undetermined'))}")
    lines.extend([
        "",
        "## 10. Great Way Summary",
        f"{name}'s persistent self-pattern is '{_str(sp.get('description', 'undetermined'))}' "
        f"with '{_str(sp.get('crystallization_degree', 'undetermined'))}' crystallization. "
        f"The structural frame is in '{_str(sc.get('transition_state', 'undetermined'))}' transition "
        f"with '{_str(sc.get('crucible_intensity', 'undetermined'))}' crucible intensity. "
        f"Epistemological veil is '{_str(ed.get('epistemological_veil_status', 'undetermined'))}', "
        f"indicating {'' if ed.get('epistemological_veil_status') == 'heavy' else 'not '}fully occluded access to deeper reality.",
    ])
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════
# Section 6: _TRANSFORMATION_EVENTS.md
# ═══════════════════════════════════════════════════════════════════════════

def generate_transformation_events(holon_id: str, name: str, meta: dict) -> str:
    """Generate transformation events analysis."""
    ed = meta.get("evolutionary_dynamics", {}) or {}
    ds = meta.get("drives_and_shadows", {}) or {}
    md = meta.get("metabolic_dynamics", {}) or {}
    gz = meta.get("goldilocks_zone", {}) or {}
    stage = meta.get("stage", {}) or {}
    arch = meta.get("archetypal_mind", {}) or {}

    sc = ed.get("structural_frame_change_status", {}) or {}
    sp = ed.get("persistent_self_pattern", {}) or {}
    tel = ed.get("teleological_polarity", {}) or {}

    transition_state = _str(sc.get("transition_state", "undetermined"))
    crucible = _str(sc.get("crucible_intensity", "undetermined"))
    cc = gz.get("contact_boundary_coupling_cc", 0.5)
    transition_status = _str(gz.get("scale_transition_status", "stable"))
    pathology = _str(gz.get("pathology_state", "undetermined"))

    # Transformation readiness analysis
    is_phase_transition = transition_state in ("phase_transition", "bifurcation_point")
    is_acute = crucible in ("acute", "extreme")
    is_gz_stable = transition_status in ("stable", "undetermined")

    if is_phase_transition:
        readiness = "ACTIVE TRANSFORMATION — the holon is in a structural frame change"
        if is_acute:
            readiness += " with acute crucible intensity"
    elif is_gz_stable:
        readiness = "STABLE — no active frame-change detected"
    else:
        readiness = "TRANSITIONING — scale transition in progress"

    lines = [
        _frontmatter(holon_id, "transformation_events"),
        f"# {name} — Transformation Events Analysis",
        "",
        "> *Transformation events mark the holon's structural frame-changes — the moments when the holon reorganizes at a new level of complexity.*",
        "",
        "## 1. Transformation Readiness",
        f"**Status:** {readiness}",
        "",
        "## 2. Structural Frame Change",
        f"- **Current transition state:** {transition_state}",
        f"- **Crucible intensity:** {crucible}",
        f"- **Self-pattern crystallization:** {_str(sp.get('crystallization_degree', 'undetermined'))}",
        f"- **Polarity orientation:** {_str(tel.get('dominant_orientation', 'undetermined'))} "
        f"(crystallization ratio: {tel.get('crystallization_ratio', 0.0)})",
        "",
        "## 3. Goldilocks Transformation Context",
        f"- **Cc:** {cc}",
        f"- **Pathology state:** {pathology}",
        f"- **Scale transition:** {transition_status}",
    ]
    try:
        cc_f = float(cc) if cc not in ("undetermined", None) else 0.5
    except (TypeError, ValueError):
        cc_f = 0.5
    if cc_f < 0.2:
        lines.append("- **Isolation risk** — Cc below threshold; transformation may be blocked by boundary rigidity")
    elif cc_f > 0.8:
        lines.append("- **Confluence risk** — Cc above threshold; transformation may dissolve boundary integrity")
    else:
        lines.append("- **Goldilocks Zone maintained** — Cc within healthy range for transformation")
    lines.extend([
        "",
        "## 4. Drive Configuration for Transformation",
    ])
    dr = ds.get("drives", {}) or {}
    for dk, dl in [("primary_vector", "Primary Vector"), ("momentum", "Momentum"),
                    ("inertia", "Inertia"), ("eros_agape_balance", "Eros/Agape"),
                    ("agency_communion_balance", "Agency/Communion")]:
        lines.append(f"- **{dl}:** {_str(dr.get(dk, 'undetermined'))}")
    lines.extend([
        "",
        "## 5. Catalyst Processing for Transformation",
    ])
    mde = md.get("environmental_inputs", {}) or {}
    lines.extend([
        f"- **Ingestion rate:** {_str(mde.get('catalyst_ingestion_rate', 'undetermined'))}",
        f"- **Processing quality:** {_str(mde.get('processing_quality', 'undetermined'))}",
        f"- **Integration trajectory:** {_str(mde.get('integration_trajectory', 'undetermined'))}",
        "",
        "## 6. Archetypal Transformation Context",
        f"- **Significator:** {_str(arch.get('significator', 'undetermined'))}",
        f"- **Transformation Phase:** {_str(arch.get('transformation_phase', 'undetermined'))}",
        f"- **Great Way:** {_str(arch.get('great_way', 'undetermined'))}",
        "",
        "## 7. Stage Transition Indicators",
    ])
    cog = _list_get(stage, "center_of_gravity", default=[])
    ascending = _list_get(stage, "ascending", default=[])
    lines.extend([
        f"- **Center of gravity stages:** {', '.join(cog[:5]) or 'undetermined'}",
        f"- **Ascending stages:** {', '.join(ascending[:3]) if ascending else '(none)'}",
        f"- **Veil status:** {_str(stage.get('veil_status', 'undetermined'))}",
    ])
    # Stage-based transformation note
    if ascending:
        lines.append(f"- **Developmental pressure** toward {', '.join(ascending[:3])}")
    lines.extend([
        "",
        "## 8. Transformation Pathway Summary",
        f"{name} is currently in '{transition_state}' with "
        f"'{crucible}' crucible intensity. "
        f"{'The holon is actively undergoing structural frame change and requires careful Goldilocks monitoring.' if is_phase_transition else 'The holon is in a stable configuration with no active frame-change. Transformation readiness will increase as catalyst accumulates.'} "
        f"Momentum is '{_str(dr.get('momentum', 'undetermined'))}' — "
        f"{'sufficient momentum exists to support transformation' if dr.get('momentum') in ('moderate', 'high', 'very_high') else 'momentum must be built before transformation can proceed'}.",
    ])
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════
# Main: discover holons, check readiness, generate files
# ═══════════════════════════════════════════════════════════════════════════

GENERATORS = {
    "_CATALYST_PROCESSING.md": generate_catalyst_processing,
    "_INTEGRAL_COHERENCE.md": generate_integral_coherence,
    "_SHADOW_ANALYSIS.md": generate_shadow_analysis,
    "_DRIVES_INTEGRATION.md": generate_drives_integration,
    "_GREAT_WAY.md": generate_great_way,
    "_TRANSFORMATION_EVENTS.md": generate_transformation_events,
}


def has_substantive_meta(meta: dict) -> bool:
    """Check if meta has enough populated data to generate synthesis."""
    ds = meta.get("drives_and_shadows", {}) or {}
    drives = ds.get("drives", {}) or {}
    # Require at least one non-undetermined drive field
    non_und = sum(1 for v in drives.values() if v not in ("undetermined", None, []))
    return non_und > 0


def generate_for_holon(holon: Holon, dry_run: bool = False, verbose: bool = False) -> int:
    """Generate all synthesis files for a single holon. Returns file count."""
    meta = holon.meta
    if not has_substantive_meta(meta):
        return 0

    hp = holon.path
    syn_dir = hp / "_Synthesis"
    count = 0

    for filename, generator in GENERATORS.items():
        out_path = syn_dir / filename
        if out_path.exists():
            if verbose:
                print(f"  [SKIP] {filename} exists")
            continue

        content = generator(holon.holon_id, holon.name, meta)
        if dry_run:
            print(f"  [DRY-RUN] Would write {out_path} ({len(content)} chars)")
            count += 1
        else:
            syn_dir.mkdir(exist_ok=True)
            out_path.write_text(content, encoding="utf-8")
            print(f"  [WRITE] {filename} ({len(content)} chars)")
            count += 1

    return count


def main():
    parser = argparse.ArgumentParser(description="Generate batch synthesis files for all holons")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing")
    parser.add_argument("--holon-id", type=str, help="Generate only for a specific holon (by ID)")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    args = parser.parse_args()

    # Discover holons
    all_holons = list(discover_holons())
    print(f"Discovered {len(all_holons)} holons total")

    if args.holon_id:
        target = [h for h in all_holons if h.holon_id == args.holon_id]
        if not target:
            print(f"Holon '{args.holon_id}' not found")
            return 1
        holons = target
    else:
        holons = all_holons

    # Filter to holons with substantive meta
    substantive = [h for h in holons if has_substantive_meta(h.meta)]
    print(f"Holons with substantive meta: {len(substantive)}")

    total_files = 0
    total_holons = 0
    skipped_existing = 0

    for holon in substantive:
        if args.verbose:
            print(f"\nProcessing: {holon.holon_id} ({holon.name})")
        # Check existing files
        hp = holon.path
        syn_dir = hp / "_Synthesis"
        existing = [f.name for f in syn_dir.glob("_*.md") if f.name in GENERATORS] if syn_dir.exists() else []
        if len(existing) == len(GENERATORS):
            skipped_existing += 1
            if args.verbose:
                print(f"  [SKIP] all 6 files already exist")
            continue

        files = generate_for_holon(holon, dry_run=args.dry_run, verbose=args.verbose)
        if files > 0:
            total_files += files
            total_holons += 1

    mode = "DRY-RUN" if args.dry_run else "WRITE"
    print(f"\n=== {mode} Complete ===")
    print(f"Holons processed: {total_holons}")
    print(f"Files generated: {total_files}")
    print(f"Skipped (all existing): {skipped_existing}")
    if skipped_existing + total_holons < len(substantive):
        print(f"Skipped (insufficient meta): {len(substantive) - skipped_existing - total_holons}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
