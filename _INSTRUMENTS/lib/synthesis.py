"""
synthesis.py — Content readiness, output path resolution, synthesis state tracking.
All synthesis logic lives here; cli/holos.py calls these functions.
"""

from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone, timedelta
from typing import Optional
import yaml

from .paths import find_repo_root, QUADRANT_NAMES
from .holon import Holon, discover_holons, find_holon_by_id, write_meta
from .taxonomy import scale_codes, canonical_stage_order, density_label as tax_density_label
from .timeline import read_timeline


def resolve_dimension(q: Optional[str]) -> Optional[str]:
    """Identity — quadrant names are already UL/UR/LL/LR (no dimension conversion)."""
    return q



# ─── Scale ordering for holarchic distance —─────────────────────

def _build_scale_order() -> list:
    codes = scale_codes()
    org_keys = sorted([k for k in codes.keys() if k.startswith("S")],
                      key=lambda x: (int(x[1:3]) if x[1:3].isdigit() else 99, x))
    return org_keys


# Module-level constant for callers (tests, CLI) that need the canonical
# ordered list of scale codes without re-invoking the builder.
SCALE_ORDER: list = _build_scale_order()


def calculate_holarchic_distance(h1: Holon, h2: Holon) -> int:
    """Return the ordinal distance between two holons by scale code index.
    Returns 99 if either scale code is unknown."""
    order = _build_scale_order()
    try:
        idx1 = order.index(h1.scale_code)
        idx2 = order.index(h2.scale_code)
        return abs(idx1 - idx2)
    except (ValueError, AttributeError):
        return 99


# ─── Stub detection ───────────────────────────────────────────

STUB_MARKERS = {"*stub*", "stub — to be developed", "stub", "(not yet written)",
                "(all stages are stubs", "(aspect overviews are stubs", "(no content yet)"}

def is_stub(path: Path) -> bool:
    """Return True if file is empty or contains only stub markers."""
    if not path.exists():
        return True
    text = path.read_text(encoding="utf-8").strip().lower()
    if not text:
        return True
    # Strip frontmatter
    if text.startswith("---"):
        parts = text.split("---", 2)
        text = parts[2].strip() if len(parts) >= 3 else text
    # Check if remaining content is just a title + stub marker
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.startswith("#")]
    return not lines or all(any(m in l for m in STUB_MARKERS) for l in lines)

def content_density(path: Path) -> int:
    """Count non-stub, non-header lines in a file."""
    if not path.exists() or is_stub(path):
        return 0
    text = path.read_text(encoding="utf-8")
    if text.startswith("---"):
        parts = text.split("---", 2)
        text = parts[2] if len(parts) >= 3 else text
    return sum(1 for l in text.splitlines()
               if l.strip() and not l.startswith("#") and not l.startswith("*stub"))


# ─── Readiness computation ────────────────────────────────────

def compute_readiness(holon: Holon) -> dict:
    """
    Compute synthesis readiness at every layer for a holon.
    Returns a structured dict with per-layer readiness scores.
    """
    hp = holon.path
    result = {
        "holon_id": holon.holon_id,
        "name": holon.name,
        "layers": {},
        "overall": "not_ready",
    }

    # ── Stage layer: count non-stub stage files per aspect per quadrant ──
    stage_data = {}
    for q in QUADRANT_NAMES:
        aspects_path = hp / "_focal" / q / "_Aspects"
        if not aspects_path.exists():
            continue
        for aspect_dir in sorted(aspects_path.iterdir()):
            if not aspect_dir.is_dir() or aspect_dir.name.startswith("_"):
                continue
            bystage = aspect_dir / "01_Diagnosis" / "by_Stage"
            if not bystage.exists():
                continue
            stage_dirs = [d for d in bystage.iterdir() if d.is_dir()]
            populated = sum(1 for d in stage_dirs if not is_stub(d / "_SYNTHESIS.md"))
            total = len(stage_dirs)
            key = f"{q}/{aspect_dir.name}"
            stage_data[key] = {"populated": populated, "total": total,
                                "pct": round(100 * populated / total) if total else 0}

    total_stage = sum(v["total"] for v in stage_data.values())
    populated_stage = sum(v["populated"] for v in stage_data.values())
    result["layers"]["stage"] = {
        "populated": populated_stage,
        "total": total_stage,
        "pct": round(100 * populated_stage / total_stage) if total_stage else 0,
        "by_aspect": stage_data,
        "ready": populated_stage > 0,
    }

    # ── Aspect layer: count non-stub aspect _OVERVIEW.md ──
    aspect_data = {}
    for q in QUADRANT_NAMES:
        aspects_path = hp / "_focal" / q / "_Aspects"
        if not aspects_path.exists():
            continue
        for aspect_dir in sorted(aspects_path.iterdir()):
            if not aspect_dir.is_dir() or aspect_dir.name.startswith("_"):
                continue
            ov = aspect_dir / "_OVERVIEW.md"
            synthesized = ov.exists() and not is_stub(ov)
            key = f"{q}/{aspect_dir.name}"
            aspect_data[key] = {
                "has_overview": synthesized,
                "density": content_density(ov),
            }

    total_aspects = len(aspect_data)
    synthesized_aspects = sum(1 for v in aspect_data.values() if v["has_overview"])
    result["layers"]["aspect"] = {
        "synthesized": synthesized_aspects,
        "total": total_aspects,
        "pct": round(100 * synthesized_aspects / total_aspects) if total_aspects else 0,
        "by_aspect": aspect_data,
        "ready": synthesized_aspects > 0,
    }

    # ── Quadrant layer: count non-stub _focal/{q}/_OVERVIEW.md ──
    quadrant_data = {}
    for q in QUADRANT_NAMES:
        ov = hp / "_focal" / q / "_OVERVIEW.md"
        synthesized = ov.exists() and not is_stub(ov)
        quadrant_data[q] = {
            "has_overview": synthesized,
            "density": content_density(ov),
        }
    synthesized_q = sum(1 for v in quadrant_data.values() if v["has_overview"])
    total_q = len(QUADRANT_NAMES)
    result["layers"]["quadrant"] = {
        "synthesized": synthesized_q,
        "total": total_q,
        "pct": round(100 * synthesized_q / total_q) if total_q else 0,
        "by_quadrant": quadrant_data,
        "ready": synthesized_q > 0,
    }

    # ── Holon layer: _Synthesis/_INTEGRAL_COHERENCE.md ──
    ic = hp / "_Synthesis" / "_INTEGRAL_COHERENCE.md"
    sa = hp / "_Synthesis" / "_SHADOW_ANALYSIS.md"
    result["layers"]["holon"] = {
        "integral_coherence": not is_stub(ic),
        "shadow_analysis": not is_stub(sa),
        "ready": not is_stub(ic),
        "requires": f"dimension layer ({synthesized_q}/2 dimensions synthesized)",
    }

    # ── Root layer: _PROFILE.md, _NARRATIVE.md ──
    profile = hp / "_PROFILE.md"
    narrative = hp / "_NARRATIVE.md"
    result["layers"]["root"] = {
        "profile_synthesized": not is_stub(profile),
        "narrative_synthesized": not is_stub(narrative),
        "ready": not is_stub(ic),  # requires holon layer
        "requires": "holon layer (integral coherence)",
    }

    # Helper to check aspect overviews
    def _has_aspect_overview(q: str, asp: str) -> bool:
        ov = hp / "_focal" / q / "_Aspects" / asp / "_OVERVIEW.md"
        return ov.exists() and not is_stub(ov)

    # ── Catalyst layer ──
    cat_cb = _has_aspect_overview("UL", "Contact_Boundary_Configuration")
    cat_ip = _has_aspect_overview("UL", "Catalyst_Ingestion_Patterns")
    result["layers"]["catalyst"] = {
        "contact_boundary": cat_cb,
        "ingestion_patterns": cat_ip,
        "ready": cat_cb and cat_ip,
        "requires": "UL aspects (Contact_Boundary_Configuration and Catalyst_Ingestion_Patterns)",
    }

    # ── Shadow layer ──
    cat_proc = hp / "_Synthesis" / "_CATALYST_PROCESSING.md"
    sh_knot = _has_aspect_overview("UL", "Submergent_Knot_Inventory")
    sh_horiz = _has_aspect_overview("UL", "Emergent_Unconscious_Horizon")
    sh_emb = _has_aspect_overview("UL", "Embedded_Unconscious_Map")
    result["layers"]["shadow"] = {
        "catalyst_processing_populated": not is_stub(cat_proc),
        "submergent_knot_inventory": sh_knot,
        "emergent_unconscious_horizon": sh_horiz,
        "embedded_unconscious_map": sh_emb,
        "ready": (not is_stub(cat_proc)) and sh_knot and sh_horiz and sh_emb,
        "requires": "Catalyst Processing (_CATALYST_PROCESSING.md) and UL aspects (Submergent_Knot_Inventory, Emergent_Unconscious_Horizon, Embedded_Unconscious_Map)",
    }

    # ── Drives layer ──
    sh_anal = hp / "_Synthesis" / "_SHADOW_ANALYSIS.md"
    dr_arch = _has_aspect_overview("UR", "Drive_Architecture")
    result["layers"]["drives"] = {
        "shadow_analysis_populated": not is_stub(sh_anal),
        "drive_architecture": dr_arch,
        "ready": (not is_stub(sh_anal)) and dr_arch,
        "requires": "Shadow Analysis (_SHADOW_ANALYSIS.md) and UR aspect (Drive_Architecture)",
    }

    # ── Great Way layer ──
    dr_integ = hp / "_Synthesis" / "_DRIVES_INTEGRATION.md"
    parent_ready = True
    parent_id = holon.canonical_parent
    parent_details = "None (root)"
    if parent_id:
        p_holon = find_holon_by_id(parent_id)
        if p_holon:
            p_ll = p_holon.path / "_focal" / "LL" / "_OVERVIEW.md"
            p_lr = p_holon.path / "_focal" / "LR" / "_OVERVIEW.md"
            has_ll = p_ll.exists() and not is_stub(p_ll)
            has_lr = p_lr.exists() and not is_stub(p_lr)
            parent_ready = has_ll and has_lr
            parent_details = f"Parent {parent_id}: LL={has_ll}, LR={has_lr}"
        else:
            parent_ready = False
            parent_details = f"Parent {parent_id} not found"
            
    result["layers"]["great-way"] = {
        "drives_integration_populated": not is_stub(dr_integ),
        "parent_ready": parent_ready,
        "parent_details": parent_details,
        "ready": (not is_stub(dr_integ)) and parent_ready,
        "requires": "Drives Integration (_DRIVES_INTEGRATION.md) and Parent LL/LR overviews",
    }

    # ── Transformation layer ──
    great_way_doc = hp / "_Synthesis" / "_GREAT_WAY.md"
    tr_readiness = _has_aspect_overview("UL", "Transformation_Readiness")
    result["layers"]["transformation"] = {
        "great_way_populated": not is_stub(great_way_doc),
        "transformation_readiness": tr_readiness,
        "ready": (not is_stub(great_way_doc)) and tr_readiness,
        "requires": "Great Way (_GREAT_WAY.md) and UL aspect (Transformation_Readiness)",
    }

    # ── Polarity layer ──
    tr_events = hp / "_Synthesis" / "_TRANSFORMATION_EVENTS.md"
    result["layers"]["polarity"] = {
        "transformation_events_populated": not is_stub(tr_events),
        "ready": not is_stub(tr_events),
        "requires": "Transformation Events (_TRANSFORMATION_EVENTS.md)",
    }

    # ── Overall score ──
    scores = [
        result["layers"]["stage"]["pct"],
        result["layers"]["aspect"]["pct"],
        result["layers"]["quadrant"]["pct"],
        100 if result["layers"]["holon"]["integral_coherence"] else 0,
        100 if result["layers"]["root"]["profile_synthesized"] else 0,
        100 if result["layers"]["catalyst"]["ready"] else 0,
        100 if result["layers"]["shadow"]["ready"] else 0,
        100 if result["layers"]["drives"]["ready"] else 0,
        100 if result["layers"]["great-way"]["ready"] else 0,
        100 if result["layers"]["transformation"]["ready"] else 0,
        100 if result["layers"]["polarity"]["ready"] else 0,
    ]
    overall_pct = sum(scores) // len(scores)
    if overall_pct == 0:
        result["overall"] = "stub"
    elif overall_pct < 20:
        result["overall"] = "minimal"
    elif overall_pct < 50:
        result["overall"] = "partial"
    elif overall_pct < 80:
        result["overall"] = "substantial"
    else:
        result["overall"] = "complete"
    result["overall_pct"] = overall_pct

    return result


# ─── Output path resolution ───────────────────────────────────

def resolve_output_paths(holon: Holon, layer: str,
                         quadrant: str = None, aspect: str = None,
                         stage: str = None) -> list[dict]:
    """
    Return list of {path, description} dicts for what a synthesis layer should write.
    These are injected into the prompt as ## Output Targets.
    """
    hp = holon.path
    repo = find_repo_root()

    def rel(p): return str(p.relative_to(repo))

    if layer == "stage":
        stage_path = hp / "_focal" / quadrant / "_Aspects" / aspect / "01_Diagnosis" / "by_Stage"
        stage_dir = next((d for d in stage_path.iterdir()
                         if d.is_dir() and d.name.startswith(stage)), None) if stage_path.exists() else None
        if not stage_dir:
            return []
        return [
            {"path": rel(stage_dir / "_SYNTHESIS.md"),
             "description": f"Stage synthesis — what {stage} looks like in {aspect}"},
            {"path": rel(stage_dir / "_PATHOLOGY.md"),
             "description": f"Pathological expression of {stage} in {aspect}"},
            {"path": rel(stage_dir / "_HEALTH.md"),
             "description": f"Healthy expression of {stage} in {aspect}"},
        ]

    elif layer == "aspect":
        aspect_path = hp / "_focal" / quadrant / "_Aspects" / aspect
        return [
            {"path": rel(aspect_path / "_OVERVIEW.md"),
             "description": f"Aspect overview — developmental profile of {aspect} in {quadrant}"},
            {"path": rel(aspect_path / "01_Diagnosis" / "_SYNTHESIS.md"),
             "description": f"Diagnosis synthesis — cross-stage diagnostic summary for {aspect}"},
        ]

    elif layer == "quadrant":
        return [
            {"path": rel(hp / "_focal" / quadrant / "_OVERVIEW.md"),
             "description": f"Quadrant focal overview — cross-aspect synthesis for {quadrant}"},
            {"path": rel(hp / "_focal" / quadrant / "_STAGE_HEATMAP.md"),
             "description": f"Stage heatmap — which stages are active across {quadrant} aspects (auto-gen table)"},
        ]

    elif layer == "holon":
        return [
            {"path": rel(hp / "_Synthesis" / "_INTEGRAL_COHERENCE.md"),
             "description": "Integral coherence — cross-dimension synthesis, tetra-mesh analysis"},
            {"path": rel(hp / "_Synthesis" / "_SHADOW_ANALYSIS.md"),
             "description": "Shadow analysis — collective denial, projected enemies, structural violence"},
        ]

    elif layer == "root":
        return [
            {"path": rel(hp / "_PROFILE.md"),
             "description": "Root profile — developmental identity card, AQAL snapshot, key pathologies"},
            {"path": rel(hp / "_NARRATIVE.md"),
             "description": "Narrative arc — developmental story, trajectory scenarios, leverage points"},
        ]

    elif layer == "compare":
        return [
            {"path": rel(hp / "_Synthesis" / "Comparisons_Outbound" /
                         f"vs_{aspect}_{quadrant or 'all'}.md"),
             "description": f"Comparative synthesis vs {aspect}"},
        ]

    elif layer == "aggregate":
        if holon.meta.get("holon_class") == "general":
            return [
                {"path": rel(hp / "_Synthesis" / "_AGGREGATE_SYNTHESIS.md"),
                 "description": f"Aggregate synthesis — patterns across all specific instances of general holon {holon.name}"},
            ]
        return [
            {"path": rel(hp / "_sub" / (quadrant or "LR") / "_Aggregation_Synthesis.md"),
             "description": f"Aggregation synthesis — patterns across all sub-holons in {quadrant or 'LR'}"},
        ]

    elif layer == "theater":
        return [
            {"path": rel(hp / "_Synthesis" / "_THEATER_SYNTHESIS.md"),
             "description": "Theater synthesis — cross-manifestation pattern analysis"},
        ]

    elif layer == "stage-slice":
        return [
            {"path": str(find_repo_root() / "_RESEARCH" / "stage_slices" /
                        f"{stage}_{holon.holon_type}_synthesis.md"),
             "description": f"Stage-slice synthesis — {stage} across all {holon.holon_type} holons"},
        ]

    elif layer == "catalyst":
        return [
            {"path": rel(hp / "_Synthesis" / "_CATALYST_PROCESSING.md"),
             "description": f"Catalyst processing analysis for {holon.name}"}
        ]

    elif layer == "shadow":
        return [
            {"path": rel(hp / "_Synthesis" / "_SHADOW_ANALYSIS.md"),
             "description": f"Shadow analysis for {holon.name}"}
        ]

    elif layer == "drives":
        return [
            {"path": rel(hp / "_Synthesis" / "_DRIVES_INTEGRATION.md"),
             "description": f"Drives integration analysis for {holon.name}"}
        ]

    elif layer == "great-way":
        return [
            {"path": rel(hp / "_Synthesis" / "_GREAT_WAY.md"),
             "description": f"Great Way container analysis for {holon.name}"}
        ]

    elif layer == "transformation":
        return [
            {"path": rel(hp / "_Synthesis" / "_TRANSFORMATION_EVENTS.md"),
             "description": f"Transformation and frame-change analysis for {holon.name}"}
        ]

    elif layer == "polarity":
        return [
            {"path": rel(find_repo_root() / "_RESEARCH" / "investigations" / f"polarity_{holon.slug}_branch.md"),
             "description": f"Polarity branch aggregation for {holon.name}"}
        ]

    elif layer == "unified-understanding":
        return [
            {"path": rel(hp / "_Synthesis" / "_INTEGRATIVE_UNIFIED_UNDERSTANDING.md"),
             "description": "Layer 16: Integrative Unified Understanding — tetra-quadrantic scale-coupling summary"}
        ]

    elif layer == "cross-domain":
        # Layer 17 — trans-domain motif synthesis (Pillar 4)
        return [
            {"path": rel(hp / "_Synthesis" / "_CROSS_DOMAIN_MOTIFS.md"),
             "description": "Layer 17: Cross-Domain Motifs — identify trans-domain archetypal patterns this holon instantiates"}
        ]

    elif layer == "state-transition":
        # Layer 18 — analyze lesser/greater cycle history (Pillar 2)
        return [
            {"path": rel(hp / "_Synthesis" / "_CYCLE_DYNAMICS.md"),
             "description": "Layer 18: Cycle Dynamics — analyze lesser/greater cycle phase history and predict next transitions"}
        ]

    elif layer == "archetypal-coherence":
        # Layer 19 — how all 8 archetypes align/misalign (Pillar 1)
        return [
            {"path": rel(hp / "_Synthesis" / "_ARCHETYPAL_COHERENCE.md"),
             "description": "Layer 19: Archetypal Coherence — unified report on alignment/misalignment of all 8 archetypal-mind structures"}
        ]

    elif layer == "distillation":
        # Layer 20 — Holonic-Distillation: substrate→focal upward synthesis
        # Per 08.8.6: consolidated into _DISTILLATION.md (inward synthesis common file)
        return [
            {"path": rel(hp / "_Synthesis" / "_DISTILLATION.md"),
             "description": "Layer 20: Holonic-Distillation — write/replace the '## Layer 20: Holonic-Distillation' section in _DISTILLATION.md. Distill sub-holon understandings upward INTO the focal holon, completing its comprehensive understanding from its substrate. PRESERVE all other sections in this file."}
        ]

    elif layer == "superstrate-aspiration":
        # Layer 21 — Superstrate-Aspiration: focal→parent Catalyst submission
        # Per 08.8.6: consolidated into _ASPIRATION.md (outward synthesis common file)
        return [
            {"path": rel(hp / "_Synthesis" / "_ASPIRATION.md"),
             "description": "Layer 21: Superstrate-Aspiration — write/replace the '## Layer 21: Superstrate-Aspiration' section in _ASPIRATION.md. Push the focal's synthesis upward to its parent as Catalyst input. PRESERVE all other sections in this file."}
        ]

    elif layer == "lateral-resonance":
        # Layer 22 — Lateral-Resonance: peer-group resonance synthesis
        # Per 08.8.6: consolidated into _DISTILLATION.md (inward — peers flow into focal)
        return [
            {"path": rel(hp / "_Synthesis" / "_DISTILLATION.md"),
             "description": "Layer 22: Lateral-Resonance — write/replace the '## Layer 22: Lateral-Resonance' section in _DISTILLATION.md. Synthesize across peer holons using attractor.resonance() to produce a peer-resonance map. PRESERVE all other sections in this file."}
        ]

    elif layer == "cross-octave":
        # Layer 23 — Cross-Octave Synthesis: across prior-octave substrate-layers
        # Per 08.8.6: consolidated into _DISTILLATION.md (inward — prior octaves flow into focal)
        return [
            {"path": rel(hp / "_Synthesis" / "_DISTILLATION.md"),
             "description": "Layer 23: Cross-Octave — write/replace the '## Layer 23: Cross-Octave' section in _DISTILLATION.md. Distill insights from the three prior-octave substrate-layers (Free-Will/Love/Light realms). PRESERVE all other sections in this file."}
        ]

    elif layer == "realm-specific":
        # Layer 24 — Realm-Specific Synthesis: within each realm
        # Per 08.8.6: consolidated into _DISTILLATION.md (inward — realm access flows into focal)
        realm = (aspect or "all").lower()
        return [
            {"path": rel(hp / "_Synthesis" / "_DISTILLATION.md"),
             "description": f"Layer 24: Realm-Specific ({realm}) — write/replace the '## Layer 24: Realm-Specific — {realm}' section in _DISTILLATION.md. The focal's expression within the {realm} realm. PRESERVE all other sections in this file."}
        ]

    elif layer == "temporal":
        # Layer 25 — Temporal Distillation: past→current
        # Per 08.8.6: consolidated into _DISTILLATION.md (inward — past flows into current)
        return [
            {"path": rel(hp / "_Synthesis" / "_DISTILLATION.md"),
             "description": "Layer 25: Temporal Distillation — write/replace the '## Layer 25: Temporal Distillation' section in _DISTILLATION.md. Distill past states into the current focal understanding. PRESERVE all other sections in this file."}
        ]

    elif layer == "true-integral":
        # Layer 26 — True Integral Synthesis: all directions
        # Per 08.8.6: consolidated into _ASPIRATION.md (outward — the focal's complete expression)
        return [
            {"path": rel(hp / "_Synthesis" / "_ASPIRATION.md"),
             "description": "Layer 26: True Integral — write/replace the '## Layer 26: True Integral' section in _ASPIRATION.md. Synthesize across ALL directions into a coherent whole. PRESERVE all other sections in this file."}
        ]

    return []


# ─── Timeline context (Phase 3) ──────────────────────────────

def _collect_timeline_context(holon_path: Path) -> dict:
    """Build timeline context dict for synthesis prompts using v2 enriched data.

    Tries read_timeline_v2() first for enriched frontmatter + events,
    falls back to v1 read_timeline() for backward compatibility.

    Returns dict with:
      - timeline_available: bool
      - event_count: total number of events
      - eras: list of distinct era labels
      - significant_events: up to 5 highest-significance events
      - last_event_date: ISO date of the most recent event
      - sub_holon_sources: list of merged sub-holon IDs (v2)
      - compilation_depth: depth of recursive compilation (v2)
      - analytics: analytics dict (event_density, coverage_years, crisis_periods,
                   transformation_events, era_distribution)
      - state_machine_last_sync: ISO timestamp of last state machine sync
      - all_events: full list of event dicts (not just top 5)

    Returns minimal dict with timeline_available=False if no timeline file exists.
    """
    try:
        from .timeline import read_timeline_v2, read_timeline, compute_frontmatter_analytics
    except ImportError:
        return {"timeline_available": False, "error": "timeline module not available"}

    # Try v2 format first — returns (frontmatter_dict, events_list_of_dicts)
    frontmatter, events_dicts = read_timeline_v2(holon_path)

    if events_dicts:
        eras = sorted({e.get("era", "") for e in events_dicts if e.get("era")})
        by_sig = sorted(events_dicts,
                        key=lambda e: e.get("significance", 0), reverse=True)
        last_date = max((e.get("date", "") for e in events_dicts if e.get("date")),
                        default=None)

        # Use stored analytics or compute fresh
        analytics = frontmatter.get("analytics", {}) or {}
        if not analytics or all(
            v in (None, [], 0, 0.0) for v in analytics.values()
        ):
            analytics = compute_frontmatter_analytics(events_dicts)

        state_machine = frontmatter.get("state_machine_bridge", {}) or {}

        return {
            "timeline_available": True,
            "event_count": frontmatter.get("event_count", len(events_dicts)),
            "eras": eras,
            "significant_events": [
                {"date": e.get("date", ""), "title": e.get("title", ""),
                 "era": e.get("era", ""), "significance": e.get("significance", 0)}
                for e in by_sig[:5]
            ],
            "last_event_date": last_date,
            "sub_holon_sources": frontmatter.get("sub_holon_sources", []),
            "compilation_depth": frontmatter.get("compilation_depth", 0),
            "analytics": analytics,
            "state_machine_last_sync": state_machine.get("last_sync_at"),
            "all_events": events_dicts,
        }

    # Fall back to v1 read_timeline() (returns list[TimelineEvent])
    events = read_timeline(holon_path)
    if not events:
        return {"timeline_available": False}

    eras = sorted({e.era for e in events if e.era})
    sig_map = {"low": 1, "medium": 2, "high": 3, "transformative": 4}
    by_sig = sorted(events, key=lambda e: sig_map.get(e.significance, 0), reverse=True)
    last_date = max((e.date for e in events if e.date), default=None)

    return {
        "timeline_available": True,
        "event_count": len(events),
        "eras": eras,
        "significant_events": [
            {"date": e.date, "title": e.title, "era": e.era, "significance": e.significance}
            for e in by_sig[:5]
        ],
        "last_event_date": last_date,
        "sub_holon_sources": [],
        "compilation_depth": 0,
        "analytics": compute_frontmatter_analytics(events),
        "state_machine_last_sync": None,
        "all_events": [
            {"date": e.date, "title": e.title, "era": e.era,
             "significance": e.significance, "event_type": e.event_type,
             "description": e.description}
            for e in events
        ],
    }


# ─── DEPRECATED (per 08.8.24 §2): QIM, Goldilocks Zone, and Bonding Context ─
# These functions reference the excised QIM. Retained for backward compat.
# Do NOT use for new holons.

def collect_qim_context(meta: dict) -> dict:
    """Extract QIM, Goldilocks Zone, and bonding context from holon meta. DEPRECATED.

    Quantum Isomorphism Model (QIM) parameters map holon identity to
    quantum-like state variables (n, l, ml, ms):
      - boundary_depth_n (1-19): scale / principal quantum number
      - symmetry_geometry_l (s/p/d/f): subshell archetype
      - relational_alignment_ml (int): alignment orientation
      - polarity_ms (STO/STS): teleological spin
      - holonic_charge_z (int): net bonding charge (like atomic number)
      - valence (int, 0-8): available bonding slots
      - bonding_type (str): primary bonding strategy
      - active_bonds (list): current bonding relationships

    Goldilocks Zone parameters model contact-boundary health:
      - contact_boundary_coupling_cc (0.0-1.0): coupling coefficient
      - pathology_state: current boundary pathology
      - scale_transition_status: transition phase
      - coupling thresholds, catalyst delta, resonance, gamma

    Returns dict with all parsed values, defaulting to "undetermined"
    or sensible defaults when fields are missing.
    """
    qim = meta.get("quantum_isomorphism", {}) or {}
    gz = meta.get("goldilocks_zone", {}) or {}

    return {
        # QIM primary quantum numbers
        "boundary_depth_n": qim.get("boundary_depth_n", "undetermined"),
        "symmetry_geometry_l": qim.get("symmetry_geometry_l", "undetermined"),
        "relational_alignment_ml": qim.get("relational_alignment_ml", "undetermined"),
        "polarity_ms": qim.get("polarity_ms", "undetermined"),
        # QIM charge / valence / bonding
        "holonic_charge_z": qim.get("holonic_charge_z", 0),
        "valence": qim.get("valence", 0),
        "bonding_type": qim.get("bonding_type", "undetermined"),
        "active_bonds": qim.get("active_bonds", []),
        # Goldilocks Zone parameters
        "cc_coefficient": gz.get("contact_boundary_coupling_cc", 0.5),
        "pathology_state": gz.get("pathology_state", "undetermined"),
        "scale_transition_status": gz.get("scale_transition_status", "stable"),
        "environmental_catalyst_delta_phi": gz.get("environmental_catalyst_delta_phi", "undetermined"),
        "resonance_intensity_i_res": gz.get("resonance_intensity_i_res", "undetermined"),
        "gamma_scaling_constant": gz.get("gamma_scaling_constant", "undetermined"),
        "coupling_threshold_min": gz.get("coupling_threshold_min", "undetermined"),
        "coupling_threshold_max": gz.get("coupling_threshold_max", "undetermined"),
    }


def _build_qim_context_block(qim_ctx: dict) -> str:
    """Build formatted Goldilocks Zone + QIM context block for synthesis prompts.

    Returns a markdown string with section headers and analysis notes.
    Suitable for injecting into ``collect_content()`` output under a key
    like ``v4_qim_context``.
    """
    n = qim_ctx["boundary_depth_n"]
    l_val = qim_ctx["symmetry_geometry_l"]
    ml = qim_ctx["relational_alignment_ml"]
    ms = qim_ctx["polarity_ms"]
    z = qim_ctx["holonic_charge_z"]
    valence = qim_ctx["valence"]
    bonding_type = qim_ctx["bonding_type"]
    bonds = qim_ctx["active_bonds"]
    cc = qim_ctx["cc_coefficient"]
    pathology = qim_ctx["pathology_state"]
    transition = qim_ctx["scale_transition_status"]

    lines = [
        "## V4.0+ Goldilocks Zone & QIM Context",
        "",
        "### Goldilocks Zone Analysis",
        "",
        f"**Contact Boundary Coupling (Cc):** {cc}",
    ]

    # Cc health assessment based on thresholds
    c_min = qim_ctx["coupling_threshold_min"]
    c_max = qim_ctx["coupling_threshold_max"]
    if isinstance(cc, (int, float)) and isinstance(c_min, (int, float)) and isinstance(c_max, (int, float)):
        if cc < c_min:
            lines.append("- Cc below minimum threshold — isolation risk: the holon may be under-connected, rejecting catalyst.")
        elif cc > c_max:
            lines.append("- Cc above maximum threshold — confluence risk: the holon may be over-merged, losing boundary integrity.")
        else:
            lines.append("- Cc within Goldilocks Zone — healthy coupling balance: catalyst exchange is optimal.")
    else:
        lines.append("- Cc thresholds not determined — cannot assess coupling health.")

    lines.append("")
    lines.append(f"**Pathology State:** {pathology}")
    if pathology not in ("undetermined", "none"):
        lines.append(f"- Active pathology detected: {pathology}. This affects how the holon processes catalyst at its contact boundary.")
    else:
        lines.append("- No active pathology detected.")

    lines.append("")
    lines.append(f"**Scale Transition Status:** {transition}")
    transition_descriptions = {
        "stable": "Holon is in a stable configuration — no active scale transition.",
        "valence_sharing": "Holon is sharing valence capacity with neighbouring holons — incipient bonding.",
        "orbital_hybridization": "Holon is reconfiguring its relational alignment — active structural change.",
        "shell_promotion": "Holon is preparing to transition to a higher boundary depth — imminent scale shift.",
    }
    desc = transition_descriptions.get(transition, "")
    if desc:
        lines.append(f"- {desc}")

    lines.append("")
    lines.append("### QIM Configuration & Subshell Archetype")
    lines.append("")
    lines.append(f"**n (boundary depth):** {n}")
    lines.append(f"**l (symmetry geometry):** {l_val}")
    lines.append(f"**ml (relational alignment):** {ml}")
    lines.append(f"**ms (polarity):** {ms}")

    # Look up subshell archetype from taxonomy if n is an integer
    subshell_archetype = ""
    if isinstance(n, int) and n >= 1 and n <= 19:
        try:
            from .taxonomy import get_subshell_for_depth
            subshell_info = get_subshell_for_depth(n)
            if subshell_info:
                subshell_archetype = (
                    f"- Subshell archetype: **{subshell_info.get('subshell', '?')}** "
                    f"({subshell_info.get('name', '')}) — {subshell_info.get('description', '')} "
                    f"in Shell {subshell_info.get('shell', '?')}. "
                    f"Bonding capacity: {subshell_info.get('bonding_capacity', '?')}."
                )
        except Exception:
            subshell_archetype = "- (subshell archetype lookup unavailable)"
    else:
        subshell_archetype = "- (boundary depth not yet determined — subshell archetype cannot be resolved)"

    if subshell_archetype:
        lines.append(subshell_archetype)

    lines.append("")
    lines.append("### Charge, Valence & Bonding Configuration")
    lines.append("")
    lines.append(f"**Holonic Charge Z:** {z}")
    lines.append(f"**Valence:** {valence}")
    lines.append(f"**Bonding Type:** {bonding_type}")

    # Bonding type description from taxonomy
    if bonding_type != "undetermined":
        bonding_descriptions = {
            "ionic": "Ionic bonding — electrostatic attraction between opposing-polarity holons (STO↔STS pairing). High stability when Cc is in range.",
            "covalent": "Covalent bonding — shared relational dynamics between similar-depth holons. Moderate to high stability.",
            "coordinate": "Coordinate bonding — donor-acceptor relationship between different-depth holons. Stability is context-dependent.",
            "metallic": "Metallic bonding — delocalized collective bonding across many holons. High stability when resonance is maintained.",
        }
        bd = bonding_descriptions.get(bonding_type, "")
        if bd:
            lines.append(f"- {bd}")

    lines.append("")
    if isinstance(bonds, list) and bonds:
        lines.append(f"**Active Bonds ({len(bonds)}):**")
        for bond in bonds:
            target = bond.get("target_holon_id", "unknown")
            btype = bond.get("bond_type", "undetermined")
            strength = bond.get("strength", "?")
            lines.append(f"  - **{target}** ({btype}, strength={strength})")
    else:
        lines.append("**Active Bonds:** (none)")

    return "\n".join(lines)


def _build_shadow_qim_integration_block(qim_ctx: dict) -> str:
    """Build formatted Shadow-QIM Integration context block for shadow synthesis prompts.

    Cross-references shadow dynamics (drives, projection ecology) with
    QIM parameters (polarity ms, charge Z, valence) to reveal how the
    holon's quantum configuration relates to its shadow architecture.
    """
    ms = qim_ctx["polarity_ms"]
    z = qim_ctx["holonic_charge_z"]
    valence = qim_ctx["valence"]
    l_val = qim_ctx["symmetry_geometry_l"]
    n = qim_ctx["boundary_depth_n"]
    bonding_type = qim_ctx["bonding_type"]
    pathology = qim_ctx["pathology_state"]

    lines = [
        "## V4.0+ Shadow-QIM Integration",
        "",
        "Cross-reference the holon's Quantum Isomorphism parameters with its shadow architecture:",
        "",
        "### Polarity Alignment & Shadow Projection Ecology",
        "",
        f"**Spin Polarity ms:** {ms}",
    ]

    if ms == "STO":
        lines.append("- STO polarity suggests service-to-others orientation — projections may manifest as over-giving, self-sacrifice,")
        lines.append("  or failure to hold healthy boundaries. Golden shadow likely involves blocked self-assertion.")
    elif ms == "STS":
        lines.append("- STS polarity suggests service-to-self orientation — projections may manifest as exploitation, control-seeking,")
        lines.append("  or paranoia about others' intentions. Dark shadow likely involves unacknowledged power drives.")
    else:
        lines.append("- Polarity not yet determined — analyse available shadow data to infer teleological orientation.")

    lines.append("")
    lines.append("### Charge Dynamics & Drive Balance")
    lines.append("")
    lines.append(f"**Holonic Charge Z:** {z}")
    lines.append(f"**Valence:** {valence}")

    if isinstance(z, int) and isinstance(valence, int) and valence > 0:
        utilization = z / valence if valence else 0
        if utilization < 0.3:
            lines.append("- Low charge-to-valence ratio — the holon has significant untapped bonding capacity.")
            lines.append("  Drives may be under-utilized, manifesting as stagnation or unrealized potential.")
        elif utilization < 0.7:
            lines.append("- Moderate charge-to-valence ratio — reasonable utilization of bonding capacity.")
            lines.append("  Drive dynamics likely balanced but with room for additional engagement.")
        else:
            lines.append("- High charge-to-valence ratio — bonding capacity is nearly saturated.")
            lines.append("  Drives may be over-extended, manifesting as inertia or burnout risk.")

    lines.append("")
    lines.append("### Boundary Configuration & Pathology Shadow Link")
    lines.append("")

    if pathology not in ("undetermined", "none", "balanced"):
        lines.append(f"- Current pathology ({pathology}) creates a systemic distortion in how the holon")
        lines.append("  encounters and processes catalyst. This pathology directly feeds the shadow projection")
        lines.append("  ecology — what is refused at the boundary is projected outward.")
    else:
        lines.append("- No active boundary pathology. Shadow dynamics arise from drives and historical fractures,")
        lines.append("  not from contact boundary distortion.")

    lines.append("")
    if bonding_type != "undetermined":
        lines.append(f"### Bonding Strategy: {bonding_type}")
        lines.append("")
        lines.append(f"- The holon's primary bonding strategy ({bonding_type}) shapes how it relates to others and")
        lines.append("  how shadow content is distributed across its relational field. This bonding pattern")
        lines.append("  should be considered when mapping projection targets.")

    return "\n".join(lines)


def _build_bonding_analysis_block(qim_ctx: dict) -> str:
    """Build formatted Bonding Analysis context for root/profile synthesis prompts.

    Returns markdown describing active bonds between this holon and others.
    """
    bonds = qim_ctx["active_bonds"]
    valence = qim_ctx["valence"]
    bonding_type = qim_ctx["bonding_type"]

    lines = [
        "## V4.0+ Active Bonds (Relational Bonding Analysis)",
        "",
    ]

    if bonding_type != "undetermined":
        lines.append(f"**Primary Bonding Strategy:** {bonding_type}")
        lines.append("")

    if isinstance(valence, int):
        lines.append(f"**Bonding Capacity (Valence):** {valence}")
        lines.append("")

    if isinstance(bonds, list) and bonds:
        lines.append(f"**Active Bonds ({len(bonds)}):**")
        lines.append("")
        for bond in bonds:
            target = bond.get("target_holon_id", "unknown")
            btype = bond.get("bond_type", "undetermined")
            strength = bond.get("strength", 0.5)
            lines.append(f"### {target}")
            lines.append(f"")
            lines.append(f"- **Type:** {btype}")
            lines.append(f"- **Strength:** {strength}")
            lines.append(f"- **Description:** Active bond between this holon and {target}.")
            lines.append("  Bonding pattern reflects the relational topology of the holon's developmental niche.")
            lines.append("")

        # Warn if bonds exceed valence
        if isinstance(valence, int) and valence > 0 and len(bonds) > valence:
            lines.append(f"> ⚠️ **Note:** Active bonds ({len(bonds)}) exceed valence capacity ({valence}).")
            lines.append("> The holon has more relational commitments than its current bonding capacity supports.")
            lines.append("> This may indicate over-extension or an impending reconfiguration.")
    else:
        lines.append("No active bonds recorded. The holon may be in an isolated configuration")
        lines.append("or bonds have not yet been mapped.")

    return "\n".join(lines)


# ─── Content collectors (upgraded from cli helpers) ───────────

def collect_content(holon: Holon, layer: str,
                    quadrant: str = None, aspect: str = None,
                    stage: str = None) -> dict:
    """
    Collect all relevant content for a synthesis layer.
    Returns dict of context variables for template substitution.
    Skips stubs — only includes files with real content.
    """
    hp = holon.path
    ctx = {
        "holon_name": holon.name,
        "holon_id": holon.holon_id,
        "holon_type": holon.holon_type,
        "stage_cog": str(holon.meta.get("stage", {}).get("center_of_gravity", []) or []),
    }

    # V4.0+ QIM context — hoisted here so layer blocks can reference it
    qim_ctx = collect_qim_context(holon.meta)

    if layer == "stage":
        if not quadrant or not aspect:
            raise ValueError("--quadrant and --aspect are required for stage synthesis")
        ctx["quadrant"] = quadrant
        ctx["aspect"] = aspect
        ctx["stage_code"] = stage
        stage_path = hp / "_focal" / quadrant / "_Aspects" / aspect / "01_Diagnosis" / "by_Stage"
        stage_dir = next((d for d in stage_path.iterdir()
                         if d.is_dir() and d.name.startswith(stage)), None) if stage_path.exists() else None
        ctx["stage_name"] = stage_dir.name if stage_dir else stage
        ctx["evidence_files"] = _collect_evidence_content(hp, quadrant, aspect)

    elif layer == "aspect":
        if not quadrant or not aspect:
            raise ValueError("--quadrant and --aspect are required for aspect synthesis")
        ctx["quadrant"] = quadrant
        ctx["aspect"] = aspect
        aspect_path = hp / "_focal" / quadrant / "_Aspects" / aspect
        ctx["stage_syntheses"] = _collect_stage_syntheses(aspect_path)

    elif layer == "quadrant":
        if not quadrant:
            raise ValueError("--quadrant is required for quadrant synthesis")
        from .taxonomy import quadrants as get_quadrants
        q_info = get_quadrants().get(quadrant, {})
        ctx["quadrant"] = quadrant
        ctx["quadrant_focus"] = q_info.get("focus", "")
        ctx["aspect_overviews"] = _collect_aspect_overviews(hp / "_focal" / quadrant / "_Aspects")

    elif layer == "holon":
        def _read_q(q: str, label: str) -> str:
            p = hp / "_focal" / q / "_OVERVIEW.md"
            return p.read_text(encoding="utf-8") if p.exists() and not is_stub(p) else f"({q} {label} not yet synthesized)"
        ctx["ul_overview"] = _read_q("UL", "overview")
        ctx["ur_overview"] = _read_q("UR", "overview")
        ctx["ll_overview"] = _read_q("LL", "overview")
        ctx["lr_overview"] = _read_q("LR", "overview")
        ctx["v4_qim_context"] = _build_qim_context_block(qim_ctx)

    elif layer == "root":
        ic = hp / "_Synthesis" / "_INTEGRAL_COHERENCE.md"
        sa = hp / "_Synthesis" / "_SHADOW_ANALYSIS.md"
        ts_dir = hp / "_Synthesis" / "Trajectory_Scenarios"
        ctx["integral_coherence"] = (
            ic.read_text(encoding="utf-8") if ic.exists() and not is_stub(ic)
            else "(integral coherence not yet synthesized — run: holos synthesize --layer holon)"
        )
        ctx["shadow_analysis"] = (
            sa.read_text(encoding="utf-8") if sa.exists() and not is_stub(sa)
            else "(shadow analysis not yet synthesized)"
        )
        ctx["trajectory_scenarios"] = _collect_dir_texts(ts_dir)
        ctx["v4_bonding_analysis"] = _build_bonding_analysis_block(qim_ctx)

    # Timeline context — inject for all synthesis layers
    tl = _collect_timeline_context(hp)
    if tl:
        ctx.update(tl)

    # V4.0+ QIM, Goldilocks Zone & Bonding context — inject for all synthesis layers
    ctx["qim_boundary_depth_n"] = qim_ctx["boundary_depth_n"]
    ctx["qim_symmetry_geometry_l"] = qim_ctx["symmetry_geometry_l"]
    ctx["qim_relational_alignment_ml"] = qim_ctx["relational_alignment_ml"]
    ctx["qim_polarity_ms"] = qim_ctx["polarity_ms"]
    ctx["qim_holonic_charge_z"] = qim_ctx["holonic_charge_z"]
    ctx["qim_valence"] = qim_ctx["valence"]
    ctx["qim_bonding_type"] = qim_ctx["bonding_type"]
    ctx["qim_active_bonds"] = str(qim_ctx["active_bonds"])
    ctx["gz_contact_boundary_coupling_cc"] = qim_ctx["cc_coefficient"]
    ctx["gz_environmental_catalyst_delta_phi"] = qim_ctx["environmental_catalyst_delta_phi"]
    ctx["gz_resonance_intensity_i_res"] = qim_ctx["resonance_intensity_i_res"]
    ctx["gz_gamma_scaling_constant"] = qim_ctx["gamma_scaling_constant"]
    ctx["gz_coupling_threshold_min"] = qim_ctx["coupling_threshold_min"]
    ctx["gz_coupling_threshold_max"] = qim_ctx["coupling_threshold_max"]
    ctx["gz_pathology_state"] = qim_ctx["pathology_state"]
    ctx["gz_scale_transition_status"] = qim_ctx["scale_transition_status"]

    if layer == "catalyst":
        metabolic = holon.meta.get("metabolic_dynamics", {}) or {}
        boundary = metabolic.get("contact_boundary", {}) or {}
        env_inputs = metabolic.get("environmental_inputs", {}) or {}
        ctx["conscious_will_matrix"] = metabolic.get("conscious_will_matrix", "undetermined")
        ctx["latent_emergent_potential"] = metabolic.get("latent_emergent_potential", "undetermined")
        ctx["contact_boundary_permeability"] = boundary.get("permeability_state", "undetermined")
        ctx["contact_boundary_distortion"] = boundary.get("distortion_mode", "undetermined")
        ctx["dominant_unfinished_business"] = boundary.get("dominant_unfinished_business", "undetermined")
        ctx["catalyst_ingestion_rate"] = env_inputs.get("catalyst_ingestion_rate", "undetermined")
        ctx["processing_quality"] = env_inputs.get("processing_quality", "undetermined")
        ctx["integration_trajectory"] = env_inputs.get("integration_trajectory", "undetermined")

    elif layer == "shadow":
        ds = holon.meta.get("drives_and_shadows", {}) or {}
        shadows = ds.get("shadows", {}) or {}
        drives = ds.get("drives", {}) or {}
        ctx["submergent_structural_fractures"] = str(shadows.get("submergent_structural_fractures", []))
        ctx["emergent_potential_horizon"] = str(shadows.get("emergent_potential_horizon", []))
        ctx["substitute_transcendence_mechanisms"] = str(shadows.get("substitute_transcendence_mechanisms", []))
        ctx["actualization_resistance"] = str(shadows.get("actualization_resistance", []))
        ctx["projection_ecology"] = str(shadows.get("projection_ecology", {}))
        ctx["quadrant_expressions"] = str(shadows.get("quadrant_expressions", {}))
        ctx["drives_momentum"] = drives.get("momentum", "undetermined")
        ctx["drives_inertia"] = drives.get("inertia", "undetermined")
        ctx["drives_primary_vector"] = drives.get("primary_vector", "undetermined")
        ctx["v4_shadow_qim_integration"] = _build_shadow_qim_integration_block(qim_ctx)

    elif layer == "drives":
        ds = holon.meta.get("drives_and_shadows", {}) or {}
        ctx["drives"] = str(ds.get("drives", {}))
        ctx["metabolic_dynamics"] = str(holon.meta.get("metabolic_dynamics", {}))

    elif layer == "great-way":
        parent_id = holon.canonical_parent
        parent_ll = "(parent LL quadrant overview not yet synthesized)"
        parent_lr = "(parent LR quadrant overview not yet synthesized)"
        if parent_id:
            p_holon = find_holon_by_id(parent_id)
            if p_holon:
                ll_path = p_holon.path / "_focal" / "LL" / "_OVERVIEW.md"
                lr_path = p_holon.path / "_focal" / "LR" / "_OVERVIEW.md"
                if ll_path.exists() and not is_stub(ll_path):
                    parent_ll = ll_path.read_text(encoding="utf-8")
                if lr_path.exists() and not is_stub(lr_path):
                    parent_lr = lr_path.read_text(encoding="utf-8")
        ctx["parent_ll_overview"] = parent_ll
        ctx["parent_lr_overview"] = parent_lr

    elif layer == "transformation":
        ev_dyn = holon.meta.get("evolutionary_dynamics", {}) or {}
        ctx["persistent_self_pattern"] = str(ev_dyn.get("persistent_self_pattern", {}))
        ctx["structural_frame_change_status"] = str(ev_dyn.get("structural_frame_change_status", {}))
        ctx["teleological_polarity"] = str(ev_dyn.get("teleological_polarity", {}))
        ctx["epistemological_veil_status"] = ev_dyn.get("epistemological_veil_status", "undetermined")

    elif layer == "polarity":
        lines = []
        for h in discover_holons():
            if h.path == holon.path or h.path.is_relative_to(holon.path):
                h_ev = h.meta.get("evolutionary_dynamics", {}) or {}
                h_pol = h_ev.get("teleological_polarity", {}) or {}
                orientation = h_pol.get("dominant_orientation", "undetermined")
                ratio = h_pol.get("crystallization_ratio", 0.0)
                cog = str(h.meta.get("stage", {}).get("center_of_gravity", []))
                lines.append(f"- {h.name} ({h.holon_id}): COG={cog}, Polarity={orientation} (ratio: {ratio})")
        ctx["branch_polarity_states"] = "\n".join(lines) if lines else "(no holons found in branch)"

    elif layer == "unified-understanding":
        coupled = collect_scale_coupled_context(holon)
        ctx["parent_context"] = coupled.get("parent_context", "(not resolved)")
        ctx["constituent_context"] = coupled.get("constituent_context", "(not resolved)")
        ctx["meta_yaml"] = str(holon.meta)
        # Collect meta overviews
        for doc_name in ["_PROFILE.md", "_NARRATIVE.md"]:
            dp = holon.path / doc_name
            ctx[doc_name.replace(".", "_").lower()] = (
                dp.read_text(encoding="utf-8") if dp.exists() and not is_stub(dp)
                else f"({doc_name} not yet populated)"
            )
        # Collect quadrant overviews
        def _read_q(q: str, label: str) -> str:
            p = holon.path / "_focal" / q / "_OVERVIEW.md"
            return p.read_text(encoding="utf-8") if p.exists() and not is_stub(p) else f"({q} {label} not yet synthesized)"
        ctx["ul_overview"] = _read_q("UL", "overview")
        ctx["ur_overview"] = _read_q("UR", "overview")
        ctx["ll_overview"] = _read_q("LL", "overview")
        ctx["lr_overview"] = _read_q("LR", "overview")

    elif layer == "cross-domain":
        from . import bridges as br
        # Existing bridges and motif instances
        existing = holon.meta.get("relations", {}).get("semantic", {}).get("bridges", []) or []
        ctx["existing_bridges"] = "\n".join(
            f"- {b.get('target')} via {b.get('type')} (conf={b.get('confidence')})"
            for b in existing
        ) or "(no existing bridges)"
        motifs = br.discover_motifs()
        ctx["available_motifs"] = "\n".join(
            f"- {m.holon_id}: {m.name} — {m.meta.get('description', '')}"
            for m in motifs
        ) or "(no motifs scaffolded; run holos motif seed)"
        ctx["holon_summary"] = str(holon.meta.get("description", "")) or holon.name

    elif layer == "state-transition":
        from . import state_machine as sm
        try:
            current = sm.get_current_state(holon.path)
            lesser_hist = list(sm.read_history(holon.path, "lesser"))
            greater_hist = list(sm.read_history(holon.path, "greater"))
            ctx["current_lesser_phase"] = current.get("lesser_phase", "unknown")
            ctx["current_greater_phase"] = current.get("greater_phase", "unknown")
            ctx["lesser_history_count"] = len(lesser_hist)
            ctx["greater_history_count"] = len(greater_hist)
            ctx["lesser_history"] = "\n".join(
                f"- {e.get('ts')}: {e.get('from')} → {e.get('to')} ({e.get('reason', '')})"
                for e in lesser_hist[-10:]
            ) or "(no lesser-cycle transitions logged)"
            ctx["greater_history"] = "\n".join(
                f"- {e.get('ts')}: {e.get('from')} → {e.get('to')} ({e.get('reason', '')})"
                for e in greater_hist[-10:]
            ) or "(no greater-cycle transitions logged)"
        except Exception as exc:
            ctx["state_machine_error"] = str(exc)
            ctx["current_lesser_phase"] = "unknown"
            ctx["current_greater_phase"] = "unknown"
            ctx["lesser_history"] = ctx["greater_history"] = "(state machine not initialized)"

    elif layer == "archetypal-coherence":
        from . import meta_compat as mc
        m = holon.meta
        ctx["matrix_state"] = mc.matrix_state(m) or "(undetermined)"
        ctx["potentiator_access"] = mc.potentiator_access(m) or "(undetermined)"
        ctx["distortion_mode"] = mc.distortion_mode(m) or "(undetermined)"
        ctx["dark_fractures"] = str(mc.dark_fractures(m)) or "(none)"
        ctx["golden_horizon"] = str(mc.golden_horizon(m)) or "(none)"
        ctx["atman_project"] = mc.atman_project(m) or "(undetermined)"
        ctx["drives"] = str(mc.drives(m)) or "(undetermined)"
        ctx["momentum"] = mc.momentum(m) or "(undetermined)"
        ctx["primary_vector"] = mc.primary_vector(m) or "(undetermined)"
        ctx["significator"] = str(mc.significator(m)) or "(undetermined)"
        ctx["transformation"] = str(mc.transformation(m)) or "(undetermined)"
        ctx["choice_polarity"] = str(mc.choice_polarity(m)) or "(undetermined)"
        ctx["eros_agape"] = mc.eros_agape_balance(m) or "(undetermined)"

    elif layer == "distillation":
        # Layer 20 — Holonic-Distillation: substrate→focal upward synthesis
        digest = collect_substrate_digest(holon)
        ctx.update(digest)
        # Also pull the focal's existing layer 1-5 synthesis outputs for augmentation
        ctx["focal_profile"] = _read_or_stub(hp / "_PROFILE.md")
        ctx["focal_narrative"] = _read_or_stub(hp / "_NARRATIVE.md")
        ctx["focal_integral_coherence"] = _read_or_stub(hp / "_Synthesis" / "_INTEGRAL_COHERENCE.md")
        ctx["focal_shadow_analysis"] = _read_or_stub(hp / "_Synthesis" / "_SHADOW_ANALYSIS.md")

    elif layer == "superstrate-aspiration":
        # Layer 21 — Superstrate-Aspiration: focal→parent Catalyst submission
        parent_id = holon.canonical_parent
        ctx["parent_id"] = parent_id or "(no parent — this is a root holon)"
        if parent_id:
            p_holon = find_holon_by_id(parent_id)
            if p_holon:
                ctx["parent_name"] = p_holon.name
                ctx["parent_profile"] = _read_or_stub(p_holon.path / "_PROFILE.md")
                ctx["parent_catalyst_processing"] = _read_or_stub(p_holon.path / "_Synthesis" / "_CATALYST_PROCESSING.md")
            else:
                ctx["parent_name"] = "(parent not found)"
                ctx["parent_profile"] = "(parent not found)"
                ctx["parent_catalyst_processing"] = "(parent not found)"
        # The focal's own synthesis that will be "submitted upward"
        ctx["focal_profile"] = _read_or_stub(hp / "_PROFILE.md")
        ctx["focal_narrative"] = _read_or_stub(hp / "_NARRATIVE.md")
        ctx["focal_integral_coherence"] = _read_or_stub(hp / "_Synthesis" / "_INTEGRAL_COHERENCE.md")
        ctx["focal_significator"] = str(holon.meta.get("archetypal_mind", {}).get("significator", {})) or "(undetermined)"

    elif layer == "lateral-resonance":
        # Layer 22 — Lateral-Resonance: peer-group resonance synthesis
        from .attractor import resonance, AttractorField
        try:
            my_field = AttractorField.read_from_meta(holon) or AttractorField.compute(holon)
        except Exception:
            my_field = None
        peers = []
        for other in discover_holons():
            if other.holon_id == holon.holon_id:
                continue
            if other.scale_code != holon.scale_code:
                continue  # only same-scale peers
            try:
                other_field = AttractorField.read_from_meta(other) or AttractorField.compute(other)
                r = resonance(my_field, other_field) if my_field else 0.0
            except Exception:
                r = 0.0
            peers.append({"holon_id": other.holon_id, "name": other.name, "resonance": round(r, 4)})
        peers.sort(key=lambda x: x["resonance"], reverse=True)
        ctx["peers"] = peers[:20]  # top 20
        ctx["peer_count"] = len(peers)
        ctx["top_resonances"] = "\n".join(
            f"- {p['name']} ({p['holon_id']}): R={p['resonance']}"
            for p in peers[:10]
        ) or "(no peers found)"
        ctx["anti_resonances"] = "\n".join(
            f"- {p['name']} ({p['holon_id']}): R={p['resonance']}"
            for p in peers[-5:] if p["resonance"] < 0.3
        ) or "(no anti-resonant peers)"

    elif layer == "cross-octave":
        # Layer 23 — Cross-Octave Synthesis: across prior-octave substrate-layers
        from .realms import REALM_DATA, get_accessible_realms, format_realm_with_vedic
        density = holon.meta.get("stage", {}).get("center_of_gravity", [None])[0] if isinstance(holon.meta.get("stage", {}).get("center_of_gravity"), list) else None
        # Try to get density from coordinate block
        coord = holon.meta.get("coordinate", {})
        density = coord.get("density", density or 3)
        accessible = get_accessible_realms(int(density) if density else 3)
        ctx["density"] = density
        ctx["accessible_realms"] = accessible
        ctx["realm_details"] = "\n\n".join(
            f"### {r} (Vedic: {REALM_DATA[r]['vedic_annotation']})\n"
            f"- Prior octave: {REALM_DATA[r]['prior_octave']} ({REALM_DATA[r]['prior_octave_role']})\n"
            f"- Substrate-layer: {REALM_DATA[r]['substrate_layer']} ({REALM_DATA[r]['substrate_layer_depth']})\n"
            f"- Primal distortion: {REALM_DATA[r]['primal_distortion']}\n"
            f"- Phenomenology: {REALM_DATA[r]['phenomenology']}"
            for r in accessible
        ) or "(no accessible realms)"
        # The focal's own octave-level synthesis
        ctx["focal_profile"] = _read_or_stub(hp / "_PROFILE.md")
        ctx["focal_narrative"] = _read_or_stub(hp / "_NARRATIVE.md")

    elif layer == "realm-specific":
        # Layer 24 — Realm-Specific Synthesis: within each realm
        from .realms import REALM_DATA, format_realm_with_vedic
        realm = (aspect or "all").lower()
        realm_map = {"free-will": "Free-Will", "love": "Love", "light": "Light",
                     "free_will": "Free-Will", "all": "all"}
        canonical_realm = realm_map.get(realm, realm.capitalize())
        if canonical_realm in REALM_DATA:
            data = REALM_DATA[canonical_realm]
            ctx["realm"] = canonical_realm
            ctx["realm_vedic"] = data["vedic_annotation"]
            ctx["realm_prior_octave"] = data["prior_octave"]
            ctx["realm_distortion"] = data["primal_distortion"]
            ctx["realm_phenomenology"] = data["phenomenology"]
            ctx["realm_min_access_density"] = data["min_access_density"]
        else:
            ctx["realm"] = realm
            ctx["realm_vedic"] = "(unknown)"
            ctx["realm_prior_octave"] = "(unknown)"
        # The focal's own synthesis for this realm
        ctx["focal_profile"] = _read_or_stub(hp / "_PROFILE.md")

    elif layer == "temporal":
        # Layer 25 — Temporal Distillation: past→current
        from . import state_machine as sm
        from .timeline import read_timeline
        try:
            current = sm.get_current_state(holon.path)
            ctx["current_lesser_phase"] = current.get("lesser_phase", "unknown")
            ctx["current_greater_phase"] = current.get("greater_phase", "unknown")
            lesser_hist = list(sm.read_history(holon.path, "lesser"))
            greater_hist = list(sm.read_history(holon.path, "greater"))
            ctx["lesser_transition_count"] = len(lesser_hist)
            ctx["greater_transition_count"] = len(greater_hist)
            ctx["lesser_history"] = "\n".join(
                f"- {e.get('ts')}: {e.get('from')} → {e.get('to')} ({e.get('reason', '')})"
                for e in lesser_hist[-20:]
            ) or "(no lesser-cycle history)"
            ctx["greater_history"] = "\n".join(
                f"- {e.get('ts')}: {e.get('from')} → {e.get('to')} ({e.get('reason', '')})"
                for e in greater_hist[-20:]
            ) or "(no greater-cycle history)"
        except Exception as exc:
            ctx["state_machine_error"] = str(exc)
            ctx["current_lesser_phase"] = "unknown"
            ctx["current_greater_phase"] = "unknown"
            ctx["lesser_history"] = ctx["greater_history"] = "(state machine not initialized)"
        # Timeline events
        try:
            tl = read_timeline(hp)
            ctx["timeline_events"] = "\n".join(
                f"- {e.get('date', '?')}: {e.get('event', '?')} ({e.get('description', '')})"
                for e in (tl if isinstance(tl, list) else tl.get("events", []))[-20:]
            ) or "(no timeline events)"
        except Exception:
            ctx["timeline_events"] = "(timeline not available)"
        # Current focal synthesis to be enriched
        ctx["focal_profile"] = _read_or_stub(hp / "_PROFILE.md")
        ctx["focal_narrative"] = _read_or_stub(hp / "_NARRATIVE.md")

    elif layer == "true-integral":
        # Layer 26 — True Integral Synthesis: all directions
        # Pull from ALL existing synthesis artifacts
        ctx["focal_profile"] = _read_or_stub(hp / "_PROFILE.md")
        ctx["focal_narrative"] = _read_or_stub(hp / "_NARRATIVE.md")
        ctx["focal_integral_coherence"] = _read_or_stub(hp / "_Synthesis" / "_INTEGRAL_COHERENCE.md")
        ctx["focal_shadow"] = _read_or_stub(hp / "_Synthesis" / "_SHADOW_ANALYSIS.md")
        ctx["focal_drives"] = _read_or_stub(hp / "_Synthesis" / "_DRIVES_INTEGRATION.md")
        ctx["focal_great_way"] = _read_or_stub(hp / "_Synthesis" / "_GREAT_WAY.md")
        ctx["focal_distillation"] = _read_or_stub(hp / "_Synthesis" / "_DISTILLATION.md")
        ctx["focal_aspiration"] = _read_or_stub(hp / "_Synthesis" / "_ASPIRATION.md")
        ctx["focal_peer_resonance"] = _read_or_stub(hp / "_Synthesis" / "_PEER_RESONANCE.md")
        ctx["focal_cross_octave"] = _read_or_stub(hp / "_Synthesis" / "_CROSS_OCTAVE.md")
        ctx["focal_temporal"] = _read_or_stub(hp / "_Synthesis" / "_TEMPORAL_DISTILLATION.md")
        ctx["focal_archetypal"] = _read_or_stub(hp / "_Synthesis" / "_ARCHETYPAL_COHERENCE.md")
        ctx["focal_unified"] = _read_or_stub(hp / "_Synthesis" / "_INTEGRATIVE_UNIFIED_UNDERSTANDING.md")

    return ctx


def _read_or_stub(path: Path) -> str:
    """Read a file if it exists and is not a stub; otherwise return a stub marker."""
    if not path.exists() or is_stub(path):
        return f"*(stub or missing: {path.name})*"
    return path.read_text(encoding="utf-8")


def collect_substrate_digest(holon: Holon, *, max_depth: int = 1) -> dict:
    """Collect and distill sub-holon syntheses into a substrate digest.

    Per Doc 02.2 §1.4 (fractal coupling) and Doc 04.2 §3 (sub-holon integration):
    sub-holon Experience → focal's Catalyst at higher order.

    This is the core collector for Layer 20 (Holonic-Distillation).
    """
    digest = {
        "sub_holon_count": 0,
        "sub_holons": [],
        "substrate_profiles": "(no sub-holons found)",
        "substrate_developmental_distribution": "(undetermined)",
        "substrate_attractor_aggregate": "(undetermined)",
        "substrate_health_aggregate": "(undetermined)",
        "substrate_polarity_aggregate": "(undetermined)",
        "substrate_emergent_patterns": "(undetermined)",
        "substrate_outliers": "(undetermined)",
        "substrate_significator_mass": "(undetermined)",
    }

    # Discover sub-holons (immediate children via canonical_parent)
    sub_holons = []
    for h in discover_holons():
        if h.canonical_parent == holon.holon_id:
            sub_holons.append(h)

    digest["sub_holon_count"] = len(sub_holons)

    if not sub_holons:
        digest["substrate_profiles"] = "(no sub-holons — this holon has no substrate to distill from)"
        return digest

    # Collect each sub-holon's synthesis artifacts
    profiles = []
    cogs = []
    type_classes = []
    polarities = []
    healths = []
    for s in sub_holons:
        entry = {
            "holon_id": s.holon_id,
            "name": s.name,
            "profile": _read_or_stub(s.path / "_PROFILE.md"),
        }
        profiles.append(f"### {s.name} ({s.holon_id})\n{entry['profile']}")

        # Collect COG
        cog = s.meta.get("stage", {}).get("center_of_gravity", [])
        if isinstance(cog, list) and cog:
            cogs.extend(cog)

        # Collect type-class
        af = s.meta.get("attractor_field", {}) or {}
        tc = af.get("type_class", "")
        if tc:
            type_classes.append(tc)
        pol = af.get("polarity", "")
        if pol:
            polarities.append(pol)

        # Collect health
        health = s.meta.get("health", {}) or {}
        if health:
            healths.append(health)

        digest["sub_holons"].append({"holon_id": s.holon_id, "name": s.name})

    digest["substrate_profiles"] = "\n\n".join(profiles)

    # Developmental distribution
    if cogs:
        from collections import Counter
        cog_counts = Counter(cogs)
        dominant = cog_counts.most_common(1)[0] if cog_counts else ("?", 0)
        digest["substrate_developmental_distribution"] = (
            f"COGs: {dict(cog_counts)}\nDominant: {dominant[0]} ({dominant[1]}/{len(cogs)})"
        )

    # Attractor aggregate
    if type_classes:
        from collections import Counter
        tc_counts = Counter(type_classes)
        dominant_tc = tc_counts.most_common(1)[0] if tc_counts else ("?", 0)
        digest["substrate_attractor_aggregate"] = (
            f"Type-classes: {dict(tc_counts)}\nDominant: {dominant_tc[0]} ({dominant_tc[1]}/{len(type_classes)})"
        )

    # Health aggregate
    if healths:
        gz_values = [h.get("G_z", 0) for h in healths if isinstance(h.get("G_z"), (int, float))]
        pz_values = [h.get("P_z", 0) for h in healths if isinstance(h.get("P_z"), (int, float))]
        if gz_values:
            gz_mean = sum(gz_values) / len(gz_values)
            digest["substrate_health_aggregate"] = (
                f"G_z: mean={gz_mean:.3f}, n={len(gz_values)}\n"
                f"P_z: mean={sum(pz_values)/len(pz_values):.3f}, n={len(pz_values)}" if pz_values else
                f"G_z: mean={gz_mean:.3f}, n={len(gz_values)}"
            )

    # Polarity aggregate
    if polarities:
        from collections import Counter
        pol_counts = Counter(polarities)
        digest["substrate_polarity_aggregate"] = f"Polarities: {dict(pol_counts)}"

    return digest


def _collect_evidence_content(holon_path: Path, quadrant: str, aspect: str) -> str:
    ev_dir = holon_path / "_Evidence"
    pointer_file = holon_path / "_focal" / quadrant / "_Aspects" / aspect / "_evidence_pointers.md"
    files = []
    if ev_dir.exists():
        for sub in ev_dir.iterdir():
            if sub.is_dir():
                files.extend(f"[{sub.name}] {f.name}" for f in sub.iterdir() if f.is_file())
    if pointer_file.exists() and not is_stub(pointer_file):
        files.append(f"\n[Evidence Pointers]\n{pointer_file.read_text(encoding='utf-8')}")
    return "\n".join(f"- {f}" for f in files) if files else "(no evidence files ingested yet)"


def _collect_stage_syntheses(aspect_path: Path) -> str:
    bystage = aspect_path / "01_Diagnosis" / "by_Stage"
    if not bystage.exists():
        return "(no stage analyses yet)"
    parts = []
    for stage_dir in sorted(bystage.iterdir()):
        if not stage_dir.is_dir():
            continue
        syn = stage_dir / "_SYNTHESIS.md"
        if not is_stub(syn):
            parts.append(f"### {stage_dir.name}\n{syn.read_text(encoding='utf-8')}")
    return "\n\n".join(parts) if parts else "(all stage analyses are stubs — populate stage layer first)"


def _collect_aspect_overviews(aspects_path: Path) -> str:
    if not aspects_path.exists():
        return "(no aspects found)"
    parts = []
    for aspect_dir in sorted(aspects_path.iterdir()):
        if not aspect_dir.is_dir() or aspect_dir.name.startswith("_"):
            continue
        ov = aspect_dir / "_OVERVIEW.md"
        if not is_stub(ov):
            parts.append(f"### {aspect_dir.name}\n{ov.read_text(encoding='utf-8')}")
        else:
            parts.append(f"### {aspect_dir.name}\n*(stub — aspect not yet synthesized)*")
    return "\n\n".join(parts) if parts else "(all aspect overviews are stubs)"


def _collect_dir_texts(directory: Path) -> str:
    if not directory.exists():
        return "(directory not found)"
    parts = []
    for f in sorted(directory.glob("*.md")):
        if not is_stub(f):
            parts.append(f"### {f.stem}\n{f.read_text(encoding='utf-8')}")
    return "\n\n".join(parts) if parts else "(no synthesized content yet)"


# ─── Scale-coupling context collectors ────────────────────────

def collect_scale_coupled_context(holon: Holon) -> dict:
    """Collect parent (LL/LR) context for vertical INHERITANCE
    and child (UL/UR) profiles for vertical AGGREGATION."""
    ctx = {
        "holon_id": holon.holon_id,
        "holon_name": holon.name,
        "parent_context": "(No parent context resolved)",
        "constituent_context": "(No child constituent context resolved)",
    }

    # ── Vertical INHERITANCE: parent LL/LR ambient context ──
    parent_id = holon.canonical_parent
    if parent_id:
        p_holon = find_holon_by_id(parent_id)
        if p_holon:
            p_ll = p_holon.path / "_focal" / "LL" / "_OVERVIEW.md"
            p_lr = p_holon.path / "_focal" / "LR" / "_OVERVIEW.md"
            parent_parts = []
            if p_ll.exists() and not is_stub(p_ll):
                parent_parts.append(f"[Super-Holon LL — {p_holon.name}]\n{p_ll.read_text(encoding='utf-8')}")
            if p_lr.exists() and not is_stub(p_lr):
                parent_parts.append(f"[Super-Holon LR — {p_holon.name}]\n{p_lr.read_text(encoding='utf-8')}")
            ctx["parent_context"] = "\n\n".join(parent_parts) if parent_parts else (
                f"(Super-holon {p_holon.name} LL/LR overviews not yet synthesized)"
            )

    # ── Vertical AGGREGATION: child UL/UR profiles ──
    constituents = []
    # Children are discovered via the filesystem (children reference parent via canonical_parent)
    for h in discover_holons():
        if h.canonical_parent == holon.holon_id:
            c_profile = h.path / "_PROFILE.md"
            c_meta = str(h.meta.get("stage", {}).get("center_of_gravity", []))
            if c_profile.exists() and not is_stub(c_profile):
                constituents.append(
                    f"### {h.name} ({h.holon_id}) — COG: {c_meta}\n{c_profile.read_text(encoding='utf-8')}"
                )
            else:
                constituents.append(
                    f"### {h.name} ({h.holon_id}) — COG: {c_meta}\n*(profile stub — populate root layer first)*"
                )

    if constituents:
        ctx["constituent_context"] = "\n\n".join(constituents)
    return ctx


# ─── Cross-holon content collectors ──────────────────────────

def collect_compare_content(h1: Holon, h2: Holon,
                             quadrant: str = None, aspect: str = None) -> dict:
    """Collect content for a comparative synthesis between two holons."""
    from .taxonomy import load_taxonomy
    tax = load_taxonomy()

    def get_quadrant_overview(h, q):
        fp = h.path / "_focal" / q / "_OVERVIEW.md"
        return fp.read_text(encoding="utf-8") if fp.exists() and not is_stub(fp) else f"({q} not synthesized)"

    def get_aspect_overview(h, q, a):
        fp = h.path / "_focal" / q / "_Aspects" / a / "_OVERVIEW.md"
        return fp.read_text(encoding="utf-8") if fp.exists() and not is_stub(fp) else f"({a} not synthesized)"

    ctx = {
        "holon1_name": h1.name, "holon1_id": h1.holon_id,
        "holon1_type": h1.holon_type,
        "holon1_stage_cog": str(h1.meta.get("stage", {}).get("center_of_gravity", [])),
        "holon2_name": h2.name, "holon2_id": h2.holon_id,
        "holon2_type": h2.holon_type,
        "holon2_stage_cog": str(h2.meta.get("stage", {}).get("center_of_gravity", [])),
    }

    # Timeline context for primary comparison holon
    tl = _collect_timeline_context(h1.path)
    if tl:
        ctx["h1_timeline_context"] = str(tl)

    if aspect and quadrant:
        ctx["comparison_scope"] = f"{quadrant}/{aspect}"
        ctx["holon1_content"] = get_aspect_overview(h1, quadrant, aspect)
        ctx["holon2_content"] = get_aspect_overview(h2, quadrant, aspect)
    elif quadrant:
        ctx["comparison_scope"] = quadrant
        ctx["holon1_content"] = get_quadrant_overview(h1, quadrant)
        ctx["holon2_content"] = get_quadrant_overview(h2, quadrant)
    else:
        ctx["comparison_scope"] = "integral"
        ic1 = h1.path / "_Synthesis" / "_INTEGRAL_COHERENCE.md"
        ic2 = h2.path / "_Synthesis" / "_INTEGRAL_COHERENCE.md"
        ctx["holon1_content"] = ic1.read_text(encoding="utf-8") if ic1.exists() and not is_stub(ic1) else "(not synthesized)"
        ctx["holon2_content"] = ic2.read_text(encoding="utf-8") if ic2.exists() and not is_stub(ic2) else "(not synthesized)"

    return ctx


def collect_aggregate_content(parent: Holon, quadrant: str) -> dict:
    """Collect sub-holon content for aggregation synthesis."""
    if parent.meta.get("holon_class") == "general":
        # Collect specific holon instances nested under the general holon path
        sub_holons = []
        for holon_dir in parent.path.iterdir():
            if not holon_dir.is_dir() or holon_dir.name.startswith("_"):
                continue
            meta_path = holon_dir / "_meta.yaml"
            if not meta_path.exists():
                continue
            try:
                with open(meta_path) as f:
                    cmeta = yaml.safe_load(f)
            except Exception:
                continue
            if cmeta and cmeta.get("holon_class") == "specific":
                profile = holon_dir / "_PROFILE.md"
                content = ""
                if profile.exists() and not is_stub(profile):
                    content = profile.read_text(encoding="utf-8")
                if content:
                    sub_holons.append(f"### {holon_dir.name}\n{content}")
        ctx = {
            "holon_name": parent.name,
            "holon_id": parent.holon_id,
            "holon_type": parent.holon_type,
            "quadrant": "instances",
            "sub_holon_count": len(sub_holons),
            "sub_holon_content": "\n\n".join(sub_holons) if sub_holons else "(no instances found with profile content)",
        }
        # Timeline context
        tl = _collect_timeline_context(parent.path)
        if tl:
            ctx.update(tl)
        return ctx

    sub_dir = parent.path / "_sub" / quadrant
    sub_holons = []
    if sub_dir.exists():
        for type_dir in sub_dir.iterdir():
            if not type_dir.is_dir() or type_dir.name.startswith("_"):
                continue
            for holon_dir in type_dir.iterdir():
                if not holon_dir.is_dir():
                    continue
                meta_path = holon_dir / "_meta.yaml"
                if not meta_path.exists():
                    continue
                ov = holon_dir / "_focal" / quadrant / "_OVERVIEW.md"
                profile = holon_dir / "_PROFILE.md"
                content = ""
                if not is_stub(ov):
                    content = ov.read_text(encoding="utf-8")
                elif not is_stub(profile):
                    content = profile.read_text(encoding="utf-8")
                if content:
                    sub_holons.append(f"### {holon_dir.name}\n{content}")

    ctx = {
        "holon_name": parent.name,
        "holon_id": parent.holon_id,
        "holon_type": parent.holon_type,
        "quadrant": quadrant,
        "sub_holon_count": len(sub_holons),
        "sub_holon_content": "\n\n".join(sub_holons) if sub_holons else "(no sub-holons synthesized yet)",
    }
    # Timeline context
    tl = _collect_timeline_context(parent.path)
    if tl:
        ctx.update(tl)
    return ctx


def collect_theater_content(canonical: Holon) -> dict:
    """Collect all manifestation holons for a theater synthesis."""
    manifestations = []
    for h in discover_holons():
        mani = h.meta.get("relations", {}).get("manifestation", {})
        if mani.get("is_manifestation_of") == canonical.holon_id:
            profile = h.path / "_PROFILE.md"
            content = profile.read_text(encoding="utf-8") if not is_stub(profile) else "(stub)"
            manifestations.append({
                "holon_id": h.holon_id,
                "name": h.name,
                "parent": h.canonical_parent,
                "content": content,
            })

    ctx = {
        "theater_name": canonical.name,
        "theater_id": canonical.holon_id,
        "canonical_profile": (canonical.path / "_PROFILE.md").read_text(encoding="utf-8")
            if not is_stub(canonical.path / "_PROFILE.md") else "(canonical theater not yet profiled)",
        "manifestation_count": len(manifestations),
        "manifestations": "\n\n".join(
            f"### {m['name']} ({m['holon_id']})\n{m['content']}"
            for m in manifestations
        ) if manifestations else "(no manifestations linked yet — use: holos theater-link)",
    }
    # Timeline context
    tl = _collect_timeline_context(canonical.path)
    if tl:
        ctx.update(tl)
    return ctx


def collect_stage_slice_content(stage: str, holon_type: str) -> dict:
    """Collect all holons of a type and their stage-specific content."""
    from .taxonomy import stage_codes as get_stage_codes
    sc = get_stage_codes()
    stage_name = sc.get(stage, {}).get("name", stage)

    holons_data = []
    for h in discover_holons():
        if h.holon_type != holon_type:
            continue
        # Collect any stage-specific content across all dimensions
        stage_content = []
        for q in QUADRANT_NAMES:
            aspects_path = h.path / "_focal" / q / "_Aspects"
            if not aspects_path.exists():
                continue
            for aspect_dir in aspects_path.iterdir():
                if not aspect_dir.is_dir() or aspect_dir.name.startswith("_"):
                    continue
                bystage = aspect_dir / "01_Diagnosis" / "by_Stage"
                if not bystage.exists():
                    continue
                stage_dir = next((d for d in bystage.iterdir()
                                 if d.is_dir() and d.name.startswith(stage)), None)
                if stage_dir:
                    syn = stage_dir / "_SYNTHESIS.md"
                    if not is_stub(syn):
                        stage_content.append(f"**{q}/{aspect_dir.name}**: {syn.read_text(encoding='utf-8')[:500]}...")
        if stage_content:
            holons_data.append(f"### {h.name} ({h.holon_id})\n" + "\n".join(stage_content))

    return {
        "stage_code": stage,
        "stage_name": stage_name,
        "holon_type": holon_type,
        "holon_count": len(holons_data),
        "holon_content": "\n\n".join(holons_data) if holons_data else f"(no {holon_type} holons have {stage} content yet)",
    }


# ─── Progressive contraction sweeps ──────────────────────────

def run_progressive_contraction_sweeps(target_id: str, loops: int = 3) -> list[dict]:
    """Execute progressive branchial contraction sweeps.
    
    Each sweep collects files from holons at decreasing holarchic distance
    thresholds (N±10 → N±5 → N±2), applying the Holographic Lens to
    filter which files to include at each resolution.
    
    Args:
        target_id: The holon_id of the target holon.
        loops: 3 = full macro/meso/micro, 2 = macro/micro only.
    
    Returns:
        List of sweep dicts, each with resolution, collected_files, etc.
    """
    target_holon = find_holon_by_id(target_id)
    if not target_holon:
        return []

    if loops == 3:
        thresholds = [10, 5, 2]
        resolutions = ["macro", "meso", "micro"]
    else:
        thresholds = [10, 2]
        resolutions = ["macro", "micro"]

    sweeps = []
    for i, threshold in enumerate(thresholds):
        sweep_data = {
            "resolution": resolutions[i],
            "resolution_label": f"N±{threshold} ({resolutions[i]})",
            "target_id": target_id,
            "total_holons_in_scope": 0,
            "collected_files": [],
        }
        for h in discover_holons():
            dist = calculate_holarchic_distance(target_holon, h)
            if dist > threshold:
                continue
            sweep_data["total_holons_in_scope"] += 1
            # Holographic Lens: different file depth per resolution
            sweep_data["collected_files"].append({
                "path": str(h.path / "_PROFILE.md"),
                "reason": f"{resolutions[i]}_profile",
            })
            if resolutions[i] in ("meso", "micro"):
                for q in QUADRANT_NAMES:
                    sweep_data["collected_files"].append({
                        "path": str(h.path / "_focal" / q / "_OVERVIEW.md"),
                        "reason": f"{resolutions[i]}_{q}_overview",
                    })
            if resolutions[i] == "micro":
                for q in QUADRANT_NAMES:
                    aspects_dir = h.path / "_focal" / q / "_Aspects"
                    if aspects_dir.exists():
                        for ad in sorted(aspects_dir.iterdir()):
                            if ad.is_dir() and not ad.name.startswith("_"):
                                sweep_data["collected_files"].append({
                                    "path": str(ad / "_OVERVIEW.md"),
                                    "reason": f"micro_{q}_{ad.name}_aspect",
                                })
        sweep_data["total_files"] = len(sweep_data["collected_files"])
        sweeps.append(sweep_data)

    return sweeps


# ─── Synthesis state tracking ─────────────────────────────────

def _now_ist() -> str:
    ist = timezone(timedelta(hours=5, minutes=30))
    return datetime.now(ist).strftime("%Y-%m-%dT%H:%M:%S%z")


def update_synthesis_state(holon: Holon, layer: str,
                           confidence: str = "ai-draft") -> None:
    """Update _meta.yaml synthesis tracking after a synthesis runs."""
    m = dict(holon.meta)
    syn = m.setdefault("synthesis", {})
    last = syn.setdefault("last_synthesized", {})
    last[layer] = _now_ist()
    conf = syn.setdefault("synthesis_confidence", {})
    conf[layer] = confidence
    write_meta(holon.path, m)


def get_synthesis_state(holon: Holon) -> dict:
    """Return synthesis state from _meta.yaml."""
    return holon.meta.get("synthesis", {
        "last_synthesized": {},
        "synthesis_confidence": {},
    })


def update_stage_heatmaps(holon: Holon) -> None:
    """Regenerate _STAGE_HEATMAP.md for all dimensions of a holon based on content density."""
    hp = holon.path
    stages = canonical_stage_order(sub_stages=False)
    
    for q in QUADRANT_NAMES:
        focal_dir = hp / "_focal" / q
        if not focal_dir.exists():
            continue
            
        heatmap_path = focal_dir / "_STAGE_HEATMAP.md"
        
        lines = [
            f"# {holon.name} — {q} Stage Heatmap\n",
            "*Auto-generated by `holos refresh`. Do not edit manually.*\n",
            "| Stage | Aspects Covered | Density |",
            "|---|---|---|"
        ]
        
        aspects_dir = focal_dir / "_Aspects"
        aspect_list = []
        if aspects_dir.exists():
            aspect_list = [d for d in aspects_dir.iterdir() if d.is_dir() and not d.name.startswith("_")]
            
        for stage in stages:
            covered = []
            total_lines = 0
            for ad in aspect_list:
                by_stage_dir = ad / "01_Diagnosis" / "by_Stage"
                if not by_stage_dir.exists():
                    continue
                match_dir = None
                for d in by_stage_dir.iterdir():
                    if d.is_dir() and (d.name == stage or d.name.startswith(stage + "_")):
                        match_dir = d
                        break
                if match_dir:
                    syn_file = match_dir / "_SYNTHESIS.md"
                    if syn_file.exists() and not is_stub(syn_file):
                        covered.append(ad.name)
                        total_lines += content_density(syn_file)
            
            density = tax_density_label(total_lines)
                
            aspects_str = ", ".join(covered) if covered else "—"
            lines.append(f"| {stage} | {aspects_str} | {density} |")
            
        heatmap_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
