#!/usr/bin/env python3
"""mcp_server.py — HoloOS MCP (Model Context Protocol) server.

Exposes HoloOS as a tool surface for MCP-aware AI agents (Claude Desktop, Cursor,
custom agents). Any MCP-aware client connecting to this server gets 28 HoloOS tools
that wrap the lib/agent_api.py façade + the new universal-navigation tools (lineage,
law, quantum, veil, lens).

Usage:
    python3 _INSTRUMENTS/mcp_server.py              # stdio transport (Claude Desktop)
    python3 _INSTRUMENTS/mcp_server.py --http PORT  # HTTP transport (remote agents)

The server imports lib/agent_api.py and registers each method as an MCP tool.
Read-only tools are auto-approved; write tools (submit_synthesis, elevate) are
marked as requiring explicit user confirmation in the MCP client.

Each tool description embeds epistemological constraints so the LLM sees them
inline (e.g. "Returns A(H). NOTE: type_class is canonical-hypothesis; treat as
hypothesis-graded").
"""

from __future__ import annotations

import sys
import json
import argparse
from pathlib import Path

# Ensure lib/ is importable
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent, CallToolResult
import mcp.server.stdio

from lib.agent_api import HoloOS
from lib.attractor import AttractorField
from lib.holon import find_holon_by_id


# ─── Tool definitions (16 tools per Plan §3.5) ────────────────────────────

TOOLS = [
    Tool(
        name="holos_get",
        description="Get a holon's identity (holon_id, name, type, scale, type_class, synthesis_status). Returns null if not found.",
        inputSchema={
            "type": "object",
            "properties": {"holon_id": {"type": "string", "description": "The holon ID (e.g. H.S11.T01.india)"}},
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_find",
        description="Find holons by attributes. Returns list of holon references. Use to discover holons at a scale, type, or type_class.",
        inputSchema={
            "type": "object",
            "properties": {
                "scale": {"type": "string", "description": "Scale code (e.g. S11)"},
                "type_code": {"type": "string", "description": "Type code (e.g. T01)"},
                "type_class": {"type": "string", "description": "Attractor type_class (e.g. strong-donor-sto). NOTE: canonical-hypothesis (Doc 20 J1-J7 unvalidated)."},
                "stage": {"type": "string", "description": "Developmental stage"},
                "limit": {"type": "integer", "default": 100},
            },
        },
    ),
    Tool(
        name="holos_fetch_context",
        description="Fetch a ContextPack — single-call intra/inter/extra-holonic context for LLM synthesis. THE WORKHORSE: replaces 6+ CLI calls with 1. Returns identity + intra (attractor, health, archetypal loads) + inter (bonds, bridges, resonances) + extra (parent chain, sub-holons, great way) + analogues + provenance. Every claim tagged with synthesis_status.",
        inputSchema={
            "type": "object",
            "properties": {
                "holon_id": {"type": "string"},
                "scope": {"type": "string", "default": "intra+inter+extra", "description": "intra | inter | extra | intra+inter | intra+inter+extra | analogues"},
                "depth": {"type": "integer", "default": 2, "description": "0=identity, 1=+intra, 2=+inter+extra, 3=+analogues+provenance, 4=+evidence"},
            },
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_aggregate",
        description="Aggregate holons matching criteria, grouped by domain. Use to find cross-domain sets (e.g. all 'strong-donor-sto' holons across atoms/cells/civilizations).",
        inputSchema={
            "type": "object",
            "properties": {
                "type_class": {"type": "string"},
                "scale": {"type": "string"},
                "stage": {"type": "string"},
            },
        },
    ),
    Tool(
        name="holos_attractor",
        description="Get the attractor field A(H) = ⟨A_M, A_P, A_G, Γ⟩ for a holon (Doc 20). NOTE: type_class is canonical-hypothesis (Doc 20 J1-J7 unvalidated); treat as hypothesis-graded.",
        inputSchema={
            "type": "object",
            "properties": {"holon_id": {"type": "string"}},
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_health",
        description="Get the health metrics (G_z, P_z) for a holon (Doc 06/07 §6). G_z = integrative efficiency, P_z = transcendental tension. NOTE: canonical-hypothesis (formula joints unvalidated).",
        inputSchema={
            "type": "object",
            "properties": {"holon_id": {"type": "string"}},
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_resonance",
        description="Compute resonance R(H1, H2) ∈ [0,1] between two holons (Doc 20 §11, J2 hypothesis). >0.7 = strong bonding, 0.3-0.7 = moderate, <0.3 = weak.",
        inputSchema={
            "type": "object",
            "properties": {"h1": {"type": "string"}, "h2": {"type": "string"}},
            "required": ["h1", "h2"],
        },
    ),
    Tool(
        name="holos_basin",
        description="Get all holon_ids in a given attractor type-basin (e.g. 'strong-donor-sto', 'noble-graduated').",
        inputSchema={
            "type": "object",
            "properties": {"type_class": {"type": "string"}},
            "required": ["type_class"],
        },
    ),
    Tool(
        name="holos_neighbors",
        description="Get the relationship subgraph within N hops of a holon. Use to map relationship topology before constructing cross-domain analogies.",
        inputSchema={
            "type": "object",
            "properties": {
                "holon_id": {"type": "string"},
                "hops": {"type": "integer", "default": 2},
                "edge_type": {"type": "string", "description": "parent | child | bridge | semantic | motif"},
                "canonical_only": {"type": "boolean", "default": False},
            },
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_tree",
        description="Get the holarchy tree from a root holon, up to depth levels.",
        inputSchema={
            "type": "object",
            "properties": {
                "root": {"type": "string", "description": "Root holon_id (omit for full forest)"},
                "depth": {"type": "integer", "default": 2},
            },
        },
    ),
    Tool(
        name="holos_parents",
        description="Get the ancestor chain (parent → grandparent → ... → root) for a holon.",
        inputSchema={
            "type": "object",
            "properties": {
                "holon_id": {"type": "string"},
                "depth": {"type": "integer", "default": 5},
            },
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_children",
        description="Get immediate children (or recursive descendants) of a holon.",
        inputSchema={
            "type": "object",
            "properties": {
                "holon_id": {"type": "string"},
                "depth": {"type": "integer", "default": 1},
            },
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_provenance",
        description="Get the provenance event log for a holon (who did what when).",
        inputSchema={
            "type": "object",
            "properties": {
                "holon_id": {"type": "string"},
                "since": {"type": "string", "description": "ISO date to filter from"},
            },
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_submit_synthesis",
        description="⚠️ WRITE OPERATION (requires user confirmation). Submit an agent synthesis for validation. Writes to _Synthesis/_Agent_Drafts/ with synthesis_status: ai-draft ALWAYS. Runs 5-gate validation automatically. Elevation above ai-draft is human-only.",
        inputSchema={
            "type": "object",
            "properties": {
                "synthesis_id": {"type": "string"},
                "content": {"type": "string", "description": "The synthesis markdown content"},
                "provenance": {"type": "object", "description": "The _provenance block (anchor, witnesses, derivation, agent)"},
            },
            "required": ["synthesis_id", "content", "provenance"],
        },
    ),
    Tool(
        name="holos_validate",
        description="Re-run the 5-gate validation on an existing synthesis. Returns the validation report.",
        inputSchema={
            "type": "object",
            "properties": {"synthesis_id": {"type": "string"}},
            "required": ["synthesis_id"],
        },
    ),
    Tool(
        name="holos_elevate",
        description="⚠️ WRITE OPERATION (requires user confirmation). Check if a synthesis can be elevated to a higher status. NOTE: All elevations require human authorization; this tool only checks structural validity.",
        inputSchema={
            "type": "object",
            "properties": {
                "synthesis_id": {"type": "string"},
                "to_status": {"type": "string", "enum": ["canonical-hypothesis", "canonical", "superseded"]},
                "current_status": {"type": "string", "default": "ai-draft"},
            },
            "required": ["synthesis_id", "to_status"],
        },
    ),
    Tool(
        name="holos_specialize",
        description="Compute the 5-step specialization cycle for a holon (Doc 09e — the central research question: the general holonic template). Steps: catalytic interference → membrane formation → sub-holonic lesser-cycles → parent greater-cycle integration → spirit coherence. NOTE: ai-draft (Doc 09e is ai-draft).",
        inputSchema={
            "type": "object",
            "properties": {"holon_id": {"type": "string"}},
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_explore",
        description="THE PRIMARY RESEARCH TOOL. Explore the holographic neighborhood of a focal holon. Reveals intra-holonic (lower densities, substrate) and extra-holonic (higher densities, Great Way) relationships with fine-tunable output density. Default output: TOON format (Tree-Oriented Object Notation, ~40% fewer tokens than JSON). Includes ALL ontological projections: attractor field, health (G_z/P_z), archetypal loads, shadow config, ray center, specialization, substrate composition, involution ground, and choice/dominant-modal.",
        inputSchema={
            "type": "object",
            "properties": {
                "holon_id": {"type": "string", "description": "The focal holon ID"},
                "intra_depth": {"type": "integer", "default": 1, "description": "Depth to explore BELOW (substrate, lower densities, sub-holons)"},
                "extra_depth": {"type": "integer", "default": 1, "description": "Depth to explore ABOVE (parent, Great Way, higher densities)"},
                "density": {"type": "string", "enum": ["auto", "names", "headings", "full"], "default": "auto", "description": "Output density: auto (scales by aggregate size), names (IDs only for 100+), headings (key metrics for 10-25), full (complete for <10)"},
                "format": {"type": "string", "enum": ["toon", "json"], "default": "toon"},
                "include": {"type": "array", "items": {"type": "string"}, "description": "Items to include: attractor,health,archetype,shadow,ray,specialize,substrate,involution,choice,great_way"},
                "token_budget": {"type": "integer", "default": 4000},
            },
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_shadow",
        description="Show the dark/golden shadow configuration and A_M/A_P sign mapping for a holon (Doc 08.5 §2). The shadow sign IS the valence sign — dark addiction→A_M=+1(donor), dark allergy→A_M=−1(acceptor), golden addiction→A_P=+1, golden allergy→A_P=−1.",
        inputSchema={
            "type": "object",
            "properties": {"holon_id": {"type": "string"}},
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_ray",
        description="Show the ray-center (vibrational frequency), crystallization level, and 6-phase transmutation position for a holon (Doc 08.2). Determines which density (D1-D7, VIBGYOR) the holon operates at and whether it's approaching transmutation.",
        inputSchema={
            "type": "object",
            "properties": {"holon_id": {"type": "string"}},
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_project",
        description="Project a holon's vibrational-frequency coordinate to a different octave, density, sub-density, or composition. Enables PREDICTIVE DISCOVERY — predict what an entity looks like at a different octave (unknown substrate, predictable metabolic state) or at a different density (emergent prediction). THE DISCOVERY ENGINE of HoloOS.",
        inputSchema={
            "type": "object",
            "properties": {
                "holon_id": {"type": "string"},
                "to_octave": {"type": "string", "description": "Target octave (e.g. N-1, N+1)"},
                "to_density": {"type": "integer", "description": "Target density (1-7)"},
                "to_sub_density": {"type": "integer", "description": "Target sub-density (1-7)"},
                "to_composition": {"type": "integer", "description": "Target composition level (1-20)"},
            },
            "required": ["holon_id"],
        },
    ),
    # ── New tools (per 08.8.20 Gap 11 — MCP parity with CLI) ──
    Tool(
        name="holos_lineage",
        description="Trace a holon's cross-octave ancestry (N-infinity to N) and descent (N to N+infinity). Shows the Primal Distortion each prior octave established (Free Will, Love, Light). THE UNIVERSAL LINEAGE NAVIGATOR (per 08.8.13). Optional: --big-bang shows the Big Bang as the N-1 to N transition.",
        inputSchema={
            "type": "object",
            "properties": {
                "holon_id": {"type": "string"},
                "ancestry": {"type": "integer", "description": "Number of octaves to trace backward (default: 4)"},
                "descent": {"type": "integer", "description": "Number of octaves to trace forward (default: 0)"},
                "law": {"type": "boolean", "description": "Show which Law each octave established"},
                "weight": {"type": "boolean", "description": "Show the weight each prior octave contributes"},
                "big_bang": {"type": "boolean", "description": "Show the Big Bang as the N-1 to N transition"},
            },
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_law",
        description="Query which Primal Distortion (Free Will, Love, Light) a holon's substrate-layer carries. Shows the substrate-layer to Law correspondence (D1 to Free Will, D2 to Love, D3 to Light) per the Primal Distortion Genesis Theorem (08.8.7). Universal-navigation output-mode for any holon at any octave.",
        inputSchema={
            "type": "object",
            "properties": {
                "holon_id": {"type": "string"},
            },
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_quantum",
        description="Show how the three Primal Distortions manifest at the Quantum-Realm (Gross.D1) for a holon. Maps quantum phenomena (superposition, entanglement, wave-particle duality, wave-function collapse) to the three Laws (Free Will, Love, Light, Choice). Per the Quantum-Realm Backtrace (08.8.8).",
        inputSchema={
            "type": "object",
            "properties": {
                "holon_id": {"type": "string"},
            },
            "required": ["holon_id"],
        },
    ),
    Tool(
        name="holos_veil",
        description="Show the Veil status at a holon's current density and what it gates. Distinguishes the Veil (cross-octave involution membrane) from the Realm-Gate (within-octave consciousness-state gate). Per 08.8.3 section 3.3.",
        inputSchema={
            "type": "object",
            "properties": {
                "holon_id": {"type": "string"},
            },
            "required": ["holon_id"],
        },
    ),
    # ── New tool: the R&D lens (per 08.8.27) ──
    Tool(
        name="holos_lens",
        description="The universal R&D lens — map and place a holon in the V/C/R/N coordinate map of reality. Shows the full coordinate (Verticality, Collectivity, Realm-Placement, Nesting) and optionally the 8 archetypal roles' state. THE COORDINATE MAP OF REALITY VIEWER (per 08.8.27).",
        inputSchema={
            "type": "object",
            "properties": {
                "holon_id": {"type": "string"},
                "view": {"type": "string", "enum": ["coordinate-map", "archetypes", "axis"],
                         "description": "Which view to show: coordinate-map (default), archetypes, or a specific axis"},
                "axis": {"type": "string", "enum": ["V", "C", "R", "N"],
                         "description": "Which axis to show (only if view=axis): V=Verticality, C=Collectivity, R=Realm-Placement, N=Nesting"},
            },
            "required": ["holon_id"],
        },
    ),
    # ── New tool: ontology docs (per 08.8.28) ──
    Tool(
        name="holos_docs",
        description="Ontology doc navigation + semantic ingestion. THE ONTOLOGY-AS-TOOL. Provides: --lens (the Framework Lens — 8 Level-1 docs' summaries + NOT-our-framework list, ~200 tokens, for epistemology injection), --list (all docs), --headings (H1/H2/H3 from a doc), --read (full doc text), --resolution (H1/H1H2/H1H2H3/summary/lens ingestion). Per 08.8.28.",
        inputSchema={
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["lens", "list", "headings", "read", "resolution"],
                           "description": "Which action: lens (Framework Lens), list (all docs), headings (extract headings), read (full doc), resolution (multi-resolution ingestion)"},
                "doc_id": {"type": "string", "description": "Doc ID for headings/read (e.g., '00', '02.1', '08.8.7')"},
                "resolution": {"type": "string", "enum": ["H1", "H1H2", "H1H2H3", "summary", "lens"],
                               "description": "Resolution level for ingestion (only if action=resolution)"},
            },
        },
    ),
    # ── New tool: full _THEORY/ navigation (per 08.8.29) ──
    Tool(
        name="holos_theory",
        description="Full _THEORY/ directory navigation — exposes ALL theoretical foundations (epistemology, ontology, derivative applications, collective interior, stage theory, system architecture, thermodynamic framework) as navigable tools. Provides --read <path> so AI agents can update/refactor any theoretical doc. Per 08.8.29.",
        inputSchema={
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["list", "read", "headings", "navigate"],
                           "description": "Which action: list (all subdirs), read (full file), headings (extract headings), navigate (list docs in a subdir)"},
                "path": {"type": "string", "description": "Relative path for read/headings (e.g., '01_Epistemology/5_Active_Refactor_Methodology.md')"},
                "subdir": {"type": "string", "enum": ["01_Epistemology", "02_Ontology", "03_Derivative_Applications", "05_Collective_Interior", "06_Stage_Theory", "08_System_Architecture", "09_Thermodynamic_Framework"],
                           "description": "Which subdirectory to navigate (only if action=navigate)"},
            },
        },
    ),
    # ── Open-Joints Kanban (per 08.8.33 §4.3) ──
    Tool(
        name="holos_joints",
        description="Open-Joints Kanban — track R&D open joints with status, tags, linked holons, priority. The kanban is the R&D-process management tool: use it to find open work, tag joints by topic, link joints to specific holons in the KB, and mark joints as resolved. Per 08.8.33 §4.3.",
        inputSchema={
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["list", "show", "stats", "tag", "untag", "link", "unlink", "same_as", "by_tag", "by_holon", "board"],
                           "description": "Which action: list (filter joints), show (one joint in detail), stats (summary), tag/untag (add/remove a tag), link/unlink (link/unlink a holon), same_as (mark two joints as duplicates), by_tag/by_holon (group views), board (kanban board)"},
                "joint_id": {"type": "string", "description": "Joint ID (e.g., J-STRAT-3) — for show/tag/untag/link/unlink/same_as"},
                "tag": {"type": "string", "description": "Tag name — for tag/untag"},
                "holon_id": {"type": "string", "description": "Holon ID in the KB — for link/unlink"},
                "other_id": {"type": "string", "description": "Other joint ID — for same_as"},
                "status": {"type": "string", "enum": ["OPEN", "IN PROGRESS", "PARTIALLY RESOLVED", "RESOLVED", "SUPERSEDED"],
                           "description": "Filter by status — for list"},
                "series": {"type": "string", "description": "Filter by series (e.g., J-STRAT, J-WIT) — for list"},
                "priority": {"type": "string", "enum": ["HIGH", "MEDIUM", "LOW"], "description": "Filter by priority — for list"},
            },
            "required": ["action"],
        },
    ),
    # ── Stratified Influences (per 08.8.33 §4.1 — J-STRAT-6) ──
    Tool(
        name="holos_stratified_influences",
        description="Generate or read the _Stratified_Influences.md document for a holon — the 3×2 corrected stratification map (constitutive-ground / strate-proper / developmental-attractor × embedded / emergent). Per 08.8.33 §4.1 (J-STRAT-6 implemented).",
        inputSchema={
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["read", "render"],
                           "description": "read (fetch an existing _Stratified_Influences.md) or render (generate from a holon's _meta.yaml coordinate)"},
                "holon_id": {"type": "string", "description": "Holon ID — for read"},
                "coordinate": {"type": "object", "description": "Coordinate for render — {octave, density, sub_density, collectivity, realm, slug, name}",
                               "properties": {
                                   "octave": {"type": "string"},
                                   "density": {"type": "integer"},
                                   "sub_density": {"type": "integer"},
                                   "collectivity": {"type": "number"},
                                   "realm": {"type": "string"},
                                   "slug": {"type": "string"},
                                   "name": {"type": "string"},
                               }},
            },
            "required": ["action"],
        },
    ),
    # ── _THEORY Doc Management (per the _THEORY doc schema pass, 2026-07-04) ──
    Tool(
        name="holos_theory_docs",
        description="_THEORY/ doc management — the canonical AI-agent interface for managing all _THEORY/ docs (epistemology, ontology, witnesses, applications, instrumentation, archive) WITHOUT native read/write tools. List, show, validate (against theory_doc.schema.json), lint, and auto-fix doc frontmatter. Per the _THEORY doc schema pass (2026-07-04).",
        inputSchema={
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["list", "show", "validate", "lint", "fix", "stats"],
                           "description": "Which action: list (filter docs), show (one doc in detail), validate (against schema), lint (structural issues), fix (auto-fix common frontmatter issues), stats (summary statistics)"},
                "path": {"type": "string", "description": "Relative path for show/validate/lint/fix (e.g., '02_Ontology/00.md'). Omit for validate/lint/fix to act on ALL docs."},
                "realm": {"type": "string", "description": "Filter by realm — for list. One of: epistemology, ontological_architecture, witness, applications, instrumentation, archive"},
                "subdir": {"type": "string", "description": "Filter by subdir — for list. E.g., '02_Ontology'"},
                "status": {"type": "string", "description": "Filter by synthesis_status — for list"},
                "tag": {"type": "string", "description": "Filter by tag — for list"},
                "dry_run": {"type": "boolean", "description": "For fix — preview fixes without writing"},
            },
            "required": ["action"],
        },
    ),
    # ── Archetypes Navigator (per 08.8.41) ──
    Tool(
        name="holos_archetypes",
        description="The 22-archetype navigator — interactive 7×3 grid (7 roles × 3 complexes) + the Choice. Show individual archetypes, vertical relationships (same role across Mind/Body/Spirit), complex cycles (all 7 in one complex), protocol-archetype correspondence (which archetypes each of the 5 protocol phases activates), and bidirectional couplings (Mind↔Body↔Spirit edges). Per 08.8.40 + 08.8.41.",
        inputSchema={
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["show", "vertical", "complex", "grid", "protocol", "couplings", "list"],
                           "description": "Which action: show (one archetype in detail), vertical (3 variants for a role), complex (7 archetypes in a complex), grid (the full 7×3 + Choice), protocol (5-phase → archetype mapping), couplings (bidirectional edges), list (all 22 brief)"},
                "number": {"type": "integer", "description": "Archetype number (1-22) — for show"},
                "role": {"type": "string", "enum": ["M", "P", "C", "E", "S", "T", "G", "Ch"], "description": "Functional role — for vertical"},
                "complex": {"type": "string", "enum": ["mind", "body", "spirit"], "description": "Complex name — for complex"},
            },
            "required": ["action"],
        },
    ),
    # ── Catalyst Tracker (per 08.8.39 — J-RND-1) ──
    Tool(
        name="holos_catalyst",
        description="Record and track incoming catalysts through the 5-phase R&D protocol. Intake a new catalyst, list all catalysts, show one in detail, or resolve one with an experience note. Per 08.8.39.",
        inputSchema={
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["intake", "list", "show", "resolve"],
                           "description": "intake (record new catalyst), list (all catalysts), show (one in detail), resolve (mark resolved with experience)"},
                "description": {"type": "string", "description": "The catalyst description — for intake"},
                "source": {"type": "string", "description": "The catalyst source (default: user)"},
                "type": {"type": "string", "description": "Catalyst type: user-prompt, witness-upload, empirical-observation, etc."},
                "id": {"type": "string", "description": "Catalyst ID (e.g., CAT-0001) — for show/resolve"},
                "experience": {"type": "string", "description": "What was learned — for resolve"},
            },
            "required": ["action"],
        },
    ),
    # ── Optimization Protocol (per 08.8.39 — J-RND-2) ──
    Tool(
        name="holos_optimize",
        description="Run the 5-phase optimization protocol on a doc or holon. Phase 1 (Silence): validate. Phase 2 (Self-Acceptance): open joints. Phase 3 (Other-Examination): witnesses + links. Phase 4 (Other-Acceptance): bidirectional refs. Phase 5 (Geometrical-Overview): graph connectivity. Per 08.8.39.",
        inputSchema={
            "type": "object",
            "properties": {
                "doc": {"type": "string", "description": "The doc's relative path (e.g., '02_Ontology/00.md')"},
                "holon": {"type": "string", "description": "The holon's ID"},
            },
        },
    ),
    # ── File Operations (the filesystem-replacement layer) ──
    Tool(
        name="holos_file",
        description="File operations — the filesystem replacement for AI agents. Sandboxed to _THEORY/ and _CREATION/. Supports: view (read file), list (directory listing), search (text search), create (new file), edit (find-and-replace), multi-edit (multiple edits), append (add to end), move (rename), delete (remove), exists (check). Per the user's directive: all R&D file operations go through this tool, not native filesystem access.",
        inputSchema={
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["view", "list", "search", "create", "edit", "multi_edit", "append", "move", "delete", "exists"],
                           "description": "Which action: view (read), list (directory), search (text search), create (new file), edit (find-replace), multi_edit (multiple edits), append (add to end), move (rename), delete (remove), exists (check)"},
                "path": {"type": "string", "description": "The file's relative path (e.g., '02_Ontology/00.md') — for view/create/edit/multi_edit/append/delete/exists"},
                "dir": {"type": "string", "description": "The directory path — for list/search"},
                "query": {"type": "string", "description": "The search query — for search"},
                "content": {"type": "string", "description": "The file content — for create/append"},
                "old_str": {"type": "string", "description": "The string to find — for edit"},
                "new_str": {"type": "string", "description": "The replacement string — for edit"},
                "replace_all": {"type": "boolean", "description": "Replace all occurrences — for edit"},
                "edits": {"type": "array", "description": "Array of {old_str, new_str, replace_all?} — for multi_edit", "items": {"type": "object", "properties": {"old_str": {"type": "string"}, "new_str": {"type": "string"}, "replace_all": {"type": "boolean"}}}},
                "old_path": {"type": "string", "description": "The current path — for move"},
                "new_path": {"type": "string", "description": "The new path — for move"},
                "overwrite": {"type": "boolean", "description": "Overwrite if exists — for create"},
                "confirm": {"type": "boolean", "description": "Must be true to delete — for delete"},
                "pattern": {"type": "string", "description": "Glob pattern (default: *.md) — for list"},
                "start_line": {"type": "integer", "description": "Start line (0-indexed) — for view"},
                "end_line": {"type": "integer", "description": "End line (0-indexed) — for view"},
            },
            "required": ["action"],
        },
    ),
]


# ─── Tool handler ─────────────────────────────────────────────────────────

_holo = HoloOS()


def _call_tool(name: str, args: dict) -> str:
    """Dispatch a tool call to the appropriate agent_api method. Returns JSON string."""
    try:
        if name == "holos_get":
            ref = _holo.get(args["holon_id"])
            return json.dumps(ref.to_dict() if ref else None)
        if name == "holos_find":
            refs = _holo.find(scale=args.get("scale"), type_code=args.get("type_code"),
                              type_class=args.get("type_class"), stage=args.get("stage"),
                              limit=args.get("limit", 100))
            return json.dumps([r.to_dict() for r in refs])
        if name == "holos_fetch_context":
            pack = _holo.fetch_context(args["holon_id"], scope=args.get("scope", "intra+inter+extra"),
                                        depth=args.get("depth", 2))
            return json.dumps(pack.to_dict())
        if name == "holos_aggregate":
            return json.dumps(_holo.aggregate(type_class=args.get("type_class"),
                                               scale=args.get("scale"), stage=args.get("stage")))
        if name == "holos_attractor":
            return json.dumps(_holo.attractor_field(args["holon_id"]))
        if name == "holos_health":
            return json.dumps(_holo.health(args["holon_id"]))
        if name == "holos_resonance":
            r = _holo.resonance(args["h1"], args["h2"])
            return json.dumps({"R": r, "interpretation": "strong" if r and r > 0.7 else "moderate" if r and r > 0.3 else "weak"})
        if name == "holos_basin":
            return json.dumps({"type_class": args["type_class"], "holons": _holo.basin(args["type_class"])})
        if name == "holos_neighbors":
            from lib.query_graph import QueryBuilder
            qb = QueryBuilder().start_at(args["holon_id"]).hop(args.get("hops", 2))
            if args.get("edge_type"):
                qb = qb.edge_type(args["edge_type"])
            if args.get("canonical_only"):
                qb = qb.canonical_only()
            sg = qb.execute()
            return json.dumps(sg.to_dict())
        if name == "holos_tree":
            return json.dumps(_holo.tree(root=args.get("root"), depth=args.get("depth", 2)))
        if name == "holos_parents":
            refs = _holo.parents(args["holon_id"], depth=args.get("depth", 5))
            return json.dumps([r.to_dict() for r in refs])
        if name == "holos_children":
            refs = _holo.children(args["holon_id"], depth=args.get("depth", 1))
            return json.dumps([r.to_dict() for r in refs])
        if name == "holos_provenance":
            return json.dumps(_holo.provenance(args["holon_id"], since=args.get("since")))
        if name == "holos_submit_synthesis":
            return json.dumps(_holo.submit_synthesis(args["synthesis_id"], args["content"], args["provenance"]))
        if name == "holos_validate":
            return json.dumps(_holo.validate(args["synthesis_id"]))
        if name == "holos_elevate":
            return json.dumps(_holo.elevate(args["synthesis_id"], args["to_status"],
                                             args.get("current_status", "ai-draft")))
        if name == "holos_specialize":
            from lib.specialization import compute_specialization, read_specialization_from_meta
            h = find_holon_by_id(args["holon_id"])
            if not h:
                return json.dumps({"error": "Holon not found"})
            cycle = read_specialization_from_meta(h) or compute_specialization(h)
            return json.dumps(cycle.to_dict())
        if name == "holos_explore":
            from lib.exploration import HolographicExplorer, render_toon
            explorer = HolographicExplorer()
            result = explorer.explore(
                holon_id=args["holon_id"],
                intra_depth=args.get("intra_depth", 1),
                extra_depth=args.get("extra_depth", 1),
                density=args.get("density", "auto"),
                include=args.get("include"),
                token_budget=args.get("token_budget", 4000),
            )
            if args.get("format", "toon") == "json":
                return json.dumps({"focal": result.focal, "extra": result.extra, "intra": result.intra, "metadata": result.metadata})
            else:
                return render_toon(result)
        if name == "holos_shadow":
            from lib.shadow import compute_shadow, read_shadow_from_meta
            h = find_holon_by_id(args["holon_id"])
            if not h:
                return json.dumps({"error": "Holon not found"})
            sc = read_shadow_from_meta(h) or compute_shadow(h)
            return json.dumps(sc.to_dict())
        if name == "holos_ray":
            from lib.ray_center import compute_ray_center, read_ray_center_from_meta
            h = find_holon_by_id(args["holon_id"])
            if not h:
                return json.dumps({"error": "Holon not found"})
            rc = read_ray_center_from_meta(h) or compute_ray_center(h)
            return json.dumps(rc.to_dict())
        if name == "holos_project":
            from lib.frequency import FrequencyCoordinate, project_to_octave, project_to_density, project_to_sub_density, project_to_composition
            h = find_holon_by_id(args["holon_id"])
            if not h:
                return json.dumps({"error": "Holon not found"})
            coord = FrequencyCoordinate.from_meta(h.meta)
            coord.slug = h.holon_id or h.path.name
            if args.get("to_octave"):
                projected = project_to_octave(coord, args["to_octave"])
            elif args.get("to_density"):
                projected = project_to_density(coord, int(args["to_density"]))
            elif args.get("to_sub_density"):
                projected = project_to_sub_density(coord, int(args["to_sub_density"]))
            elif args.get("to_composition"):
                projected = project_to_composition(coord, int(args["to_composition"]))
            else:
                return json.dumps({"error": "Must specify to_octave, to_density, to_sub_density, or to_composition"})
            return json.dumps(projected.to_dict())
        # ── New tools (per 08.8.20 Gap 11 — MCP parity) ──
        if name == "holos_lineage":
            from lib.primal_distortion import get_cross_octave_lineage, ESTABLISHING_OCTAVES
            from lib.frequency import FrequencyCoordinate
            h = find_holon_by_id(args["holon_id"])
            if not h:
                return json.dumps({"error": "Holon not found"})
            coord = FrequencyCoordinate.from_meta(h.meta)
            ancestry_depth = args.get("ancestry", 4)
            lineage = get_cross_octave_lineage(depth=ancestry_depth)
            result = {
                "holon_id": args["holon_id"],
                "coordinate": coord.coordinate_label,
                "ancestry": lineage,
                "descent_depth": args.get("descent", 0),
                "big_bang": args.get("big_bang", False),
            }
            return json.dumps(result, default=str)
        if name == "holos_law":
            from lib.primal_distortion import query_law_for_density, get_three_distortions_framework
            from lib.frequency import FrequencyCoordinate
            h = find_holon_by_id(args["holon_id"])
            if not h:
                return json.dumps({"error": "Holon not found"})
            coord = FrequencyCoordinate.from_meta(h.meta)
            result = query_law_for_density(coord.density)
            return json.dumps({
                "holon_id": args["holon_id"],
                "coordinate": coord.coordinate_label,
                "current_density_law": result.to_dict(),
            }, default=str)
        if name == "holos_quantum":
            from lib.primal_distortion import QUANTUM_LAW_MAP
            from lib.frequency import FrequencyCoordinate
            h = find_holon_by_id(args["holon_id"])
            if not h:
                return json.dumps({"error": "Holon not found"})
            coord = FrequencyCoordinate.from_meta(h.meta)
            return json.dumps({
                "holon_id": args["holon_id"],
                "coordinate": coord.coordinate_label,
                "quantum_law_map": QUANTUM_LAW_MAP,
                "veil_status": coord.veil_status,
            }, default=str)
        if name == "holos_veil":
            from lib.frequency import FrequencyCoordinate
            h = find_holon_by_id(args["holon_id"])
            if not h:
                return json.dumps({"error": "Holon not found"})
            coord = FrequencyCoordinate.from_meta(h.meta)
            veil_meanings = {
                "absent": "No consciousness to veil.",
                "active": "The Veil gates conscious access to the cross-octave established Laws.",
                "thinning": "Higher-density entities begin to perceive the Laws consciously.",
                "dissolved": "The Veil has dissolved. The holon directly perceives the established Laws.",
            }
            return json.dumps({
                "holon_id": args["holon_id"],
                "coordinate": coord.coordinate_label,
                "veil_status": coord.veil_status,
                "veil_meaning": veil_meanings.get(coord.veil_status, "Unknown"),
                "default_realm": coord.default_realm,
                "accessible_realms": coord.accessible_realms,
            }, default=str)
        # ── New tool: the R&D lens (per 08.8.27) ──
        if name == "holos_lens":
            from lib.holon import Holon
            from lib.frequency import FrequencyCoordinate
            from lib.primal_distortion import query_law_for_density
            h = find_holon_by_id(args["holon_id"])
            if not h:
                return json.dumps({"error": "Holon not found"})
            coord = FrequencyCoordinate.from_meta(h.meta)
            view = args.get("view", "coordinate-map")
            if view == "coordinate-map":
                return json.dumps({
                    "holon_id": args["holon_id"],
                    "coordinate": coord.coordinate_label,
                    "V": {"octave": coord.octave, "density": coord.density, "sub_density": coord.sub_density,
                          "ray": coord.ray, "substrate": coord.substrate, "veil_status": coord.veil_status},
                    "C": {"collectivity": coord.collectivity, "constituent_count": coord.constituent_count,
                          "is_individual": coord.is_individual, "is_collective": coord.is_collective},
                    "R": {"realm": coord.realm, "default_realm": coord.default_realm,
                          "accessible_realms": coord.accessible_realms},
                    "N": {"sub_depth": coord.density - 1, "sup_depth": 7 - coord.density},
                }, default=str)
            elif view == "archetypes":
                return json.dumps({
                    "holon_id": args["holon_id"],
                    "coordinate": coord.coordinate_label,
                    "lesser_cycle": {"M": "current-state organizer", "P": "latent-state generator",
                                     "C": "input perturbation", "E": "integrated state-update"},
                    "greater_cycle": {"S": "persistent identity-pattern", "G": "operating environment",
                                      "T": "threshold restructuring", "Ch": "directional commitment"},
                }, default=str)
            elif view == "axis":
                axis = args.get("axis", "V").upper()
                if axis == "V":
                    return json.dumps({"axis": "V", "verticality": coord.verticality, "octave": coord.octave,
                                       "density": coord.density, "ray": coord.ray, "substrate": coord.substrate,
                                       "veil_status": coord.veil_status}, default=str)
                elif axis == "C":
                    return json.dumps({"axis": "C", "collectivity": coord.collectivity,
                                       "constituent_count": coord.constituent_count,
                                       "is_individual": coord.is_individual, "is_collective": coord.is_collective}, default=str)
                elif axis == "R":
                    return json.dumps({"axis": "R", "realm": coord.realm, "default_realm": coord.default_realm,
                                       "accessible_realms": coord.accessible_realms, "veil_status": coord.veil_status}, default=str)
                elif axis == "N":
                    return json.dumps({"axis": "N", "sub_depth": coord.density - 1, "sup_depth": 7 - coord.density}, default=str)
            return json.dumps({"error": f"Unknown view: {view}"})
        # ── New tool: ontology docs (per 08.8.28) ──
        if name == "holos_docs":
            from lib.docs import get_lens_text, list_all_docs, extract_headings, read_doc, find_doc_by_id, get_resolution
            action = args.get("action", "lens")
            if action == "lens":
                return json.dumps({"content": get_lens_text()})
            elif action == "list":
                return json.dumps({"docs": list_all_docs()})
            elif action == "headings":
                doc_path = find_doc_by_id(args.get("doc_id", ""))
                if not doc_path:
                    return json.dumps({"error": "Doc not found"})
                return json.dumps({"file": doc_path.name, "headings": extract_headings(doc_path, 3)})
            elif action == "read":
                doc_path = find_doc_by_id(args.get("doc_id", ""))
                if not doc_path:
                    return json.dumps({"error": "Doc not found"})
                return json.dumps({"file": doc_path.name, "content": read_doc(doc_path)})
            elif action == "resolution":
                res = args.get("resolution", "H1")
                return json.dumps(get_resolution(res))
            return json.dumps({"error": f"Unknown action: {action}"})
        # ── New tool: full _THEORY/ navigation (per 08.8.29) ──
        if name == "holos_theory":
            from lib.paths import find_repo_root
            from lib.docs import extract_headings
            repo = find_repo_root()
            theory_dir = repo / "_THEORY"
            action = args.get("action", "list")
            if action == "list":
                subdirs = []
                for subdir in sorted(theory_dir.iterdir()):
                    if subdir.is_dir() and not subdir.name.startswith(".") and subdir.name != "99_ARCHIVE":
                        md_count = len(list(subdir.rglob("*.md")))
                        subdirs.append({"name": subdir.name, "docs": md_count})
                return json.dumps({"subdirs": subdirs})
            elif action == "read":
                target = theory_dir / args.get("path", "")
                if not target.exists():
                    return json.dumps({"error": "File not found"})
                with open(target) as f:
                    return json.dumps({"path": args["path"], "content": f.read()})
            elif action == "headings":
                target = theory_dir / args.get("path", "")
                if not target.exists():
                    return json.dumps({"error": "File not found"})
                return json.dumps({"path": args["path"], "headings": extract_headings(target, 3)})
            elif action == "navigate":
                subdir_name = args.get("subdir", "")
                subdir = theory_dir / subdir_name
                if not subdir.exists():
                    return json.dumps({"error": "Subdirectory not found"})
                docs = []
                for md in sorted(subdir.rglob("*.md")):
                    lines = sum(1 for _ in open(md))
                    title = md.stem
                    with open(md) as f:
                        for line in f:
                            if line.startswith("# "):
                                title = line[2:].strip()
                                break
                    docs.append({"file": str(md.relative_to(subdir)), "lines": lines, "title": title})
                return json.dumps({"subdir": subdir_name, "docs": docs})
            return json.dumps({"error": f"Unknown action: {action}"})
        # ── Open-Joints Kanban (per 08.8.33 §4.3) ──
        if name == "holos_joints":
            from lib.open_joints import OpenJointsKanban
            k = OpenJointsKanban()
            k.load()
            action = args.get("action", "board")
            if action == "list":
                joints = k.list_joints(
                    status=args.get("status"),
                    series=args.get("series"),
                    tag=args.get("tag"),
                    linked_holon=args.get("holon_id"),
                    priority=args.get("priority"),
                )
                return json.dumps({"count": len(joints), "joints": [j.to_dict() for j in joints]}, default=str)
            elif action == "show":
                joint = k.get_joint(args.get("joint_id", ""))
                if not joint:
                    return json.dumps({"error": f"Joint not found: {args.get('joint_id')}"})
                return json.dumps(joint.to_dict(), default=str)
            elif action == "stats":
                return json.dumps(k.stats(), default=str)
            elif action == "tag":
                ok = k.add_tag(args["joint_id"], args["tag"])
                if ok:
                    k.save()
                return json.dumps({"ok": ok, "joint_id": args["joint_id"], "tag": args["tag"]})
            elif action == "untag":
                ok = k.remove_tag(args["joint_id"], args["tag"])
                if ok:
                    k.save()
                return json.dumps({"ok": ok, "joint_id": args["joint_id"], "tag": args["tag"]})
            elif action == "link":
                ok = k.link_holon(args["joint_id"], args["holon_id"])
                if ok:
                    k.save()
                return json.dumps({"ok": ok, "joint_id": args["joint_id"], "holon_id": args["holon_id"]})
            elif action == "unlink":
                ok = k.unlink_holon(args["joint_id"], args["holon_id"])
                if ok:
                    k.save()
                return json.dumps({"ok": ok, "joint_id": args["joint_id"], "holon_id": args["holon_id"]})
            elif action == "same_as":
                ok = k.add_same_as(args["joint_id"], args["other_id"])
                if ok:
                    k.save()
                return json.dumps({"ok": ok, "joint_id": args["joint_id"], "other_id": args["other_id"]})
            elif action == "by_tag":
                return json.dumps({"tags": {t: [j.to_dict() for j in js] for t, js in k._joints_by_tag.items()}}, default=str)
            elif action == "by_holon":
                return json.dumps({"holons": {h: [j.to_dict() for j in js] for h, js in k._joints_by_holon.items()}}, default=str)
            elif action == "board":
                return json.dumps({"kanban": k.format_kanban()})
            return json.dumps({"error": f"Unknown action: {action}"})
        # ── Stratified Influences (per 08.8.33 §4.1 — J-STRAT-6) ──
        if name == "holos_stratified_influences":
            action = args.get("action", "render")
            if action == "read":
                holon_id = args.get("holon_id", "")
                # Find the holon's directory
                from lib.holon import find_holon_by_id
                h = find_holon_by_id(holon_id)
                if not h:
                    return json.dumps({"error": f"Holon not found: {holon_id}"})
                si_path = h.path / "_STRATIFIED_INFLUENCES.md"
                if not si_path.exists():
                    return json.dumps({"error": f"_STRATIFIED_INFLUENCES.md not found for {holon_id}"})
                return json.dumps({"holon_id": holon_id, "content": si_path.read_text()})
            elif action == "render":
                from lib.templates import TemplateRenderer
                r = TemplateRenderer()
                coord = args.get("coordinate", {})
                ctx = {
                    "holon_id": f"H.{coord.get('octave', 'N')}.D{coord.get('density', 3)}.S{coord.get('sub_density', 3)}.C{int(coord.get('collectivity', 0))}.{coord.get('realm', 'Gross')[0]}.{coord.get('slug', 'unknown')}",
                    "slug": coord.get("slug", "unknown"),
                    "name": coord.get("name", "Unknown"),
                    "holon_type": "thing",
                    "scale_code": "S20",
                    "type_code": "T00",
                    "canonical_parent": None,
                    "canonical_path": "/",
                    "octave": coord.get("octave", "N"),
                    "density": coord.get("density", 3),
                    "sub_density": coord.get("sub_density", 3),
                    "collectivity": coord.get("collectivity", 0.0),
                    "realm": coord.get("realm", "Gross"),
                }
                files = r.render_holon_root(None, ctx)
                return json.dumps({"content": files.get("_STRATIFIED_INFLUENCES.md", "")})
            return json.dumps({"error": f"Unknown action: {action}"})
        # ── _THEORY Doc Management (per the _THEORY doc schema pass, 2026-07-04) ──
        if name == "holos_theory_docs":
            from lib.theory_docs import TheoryDocRegistry
            reg = TheoryDocRegistry()
            reg.load()
            action = args.get("action", "stats")
            if action == "list":
                docs = reg.list_docs(
                    realm=args.get("realm"),
                    subdir=args.get("subdir"),
                    status=args.get("status"),
                    tag=args.get("tag"),
                )
                return json.dumps({"count": len(docs), "docs": [d.to_dict() for d in docs]}, default=str)
            elif action == "show":
                doc = reg.get_doc(args.get("path", ""))
                if not doc:
                    return json.dumps({"error": f"Doc not found: {args.get('path')}"})
                return json.dumps(doc.to_dict(), default=str)
            elif action == "validate":
                path = args.get("path")
                if path:
                    doc = reg.get_doc(path)
                    if not doc:
                        return json.dumps({"error": f"Doc not found: {path}"})
                    issues = reg.validate_doc(doc)
                    return json.dumps({"path": path, "issues": [i.to_dict() for i in issues]}, default=str)
                else:
                    issues_by_doc = reg.validate_all()
                    return json.dumps({"docs_with_issues": len(issues_by_doc),
                                       "issues": {k: [i.to_dict() for i in v] for k, v in issues_by_doc.items()}}, default=str)
            elif action == "lint":
                path = args.get("path")
                if path:
                    doc = reg.get_doc(path)
                    if not doc:
                        return json.dumps({"error": f"Doc not found: {path}"})
                    issues = reg.lint_doc(doc)
                    return json.dumps({"path": path, "issues": [i.to_dict() for i in issues]}, default=str)
                else:
                    issues_by_doc = reg.lint_all()
                    return json.dumps({"docs_with_issues": len(issues_by_doc),
                                       "issues": {k: [i.to_dict() for i in v] for k, v in issues_by_doc.items()}}, default=str)
            elif action == "fix":
                path = args.get("path")
                dry_run = args.get("dry_run", False)
                if path:
                    doc = reg.get_doc(path)
                    if not doc:
                        return json.dumps({"error": f"Doc not found: {path}"})
                    fixes = reg.fix_doc(doc, dry_run=dry_run)
                    return json.dumps({"path": path, "fixes": fixes, "dry_run": dry_run})
                else:
                    fixes_by_doc = reg.fix_all(dry_run=dry_run)
                    return json.dumps({"docs_fixed": len(fixes_by_doc), "fixes": fixes_by_doc, "dry_run": dry_run})
            elif action == "stats":
                return json.dumps(reg.stats(), default=str)
            return json.dumps({"error": f"Unknown action: {action}"})
        # ── Archetypes Navigator (per 08.8.41) ──
        if name == "holos_archetypes":
            from lib.archetypes import ArchetypeRegistry
            reg = ArchetypeRegistry()
            reg.load()
            action = args.get("action", "grid")
            if action == "show":
                arch = reg.get(args.get("number", 0))
                if not arch:
                    return json.dumps({"error": f"Archetype not found: {args.get('number')}"})
                return json.dumps(arch.to_dict(), default=str)
            elif action == "vertical":
                role = args.get("role", "M").upper()
                return json.dumps({"role": role, "variants": [a.to_dict() for a in reg.get_vertical(role)]}, default=str)
            elif action == "complex":
                complex_name = args.get("complex", "mind").capitalize()
                return json.dumps({"complex": complex_name, "archetypes": [a.to_dict() for a in reg.get_complex(complex_name)]}, default=str)
            elif action == "grid":
                return json.dumps(reg.get_grid(), default=str)
            elif action == "protocol":
                return json.dumps(reg.get_protocol_mapping(), default=str)
            elif action == "couplings":
                return json.dumps({"couplings": reg.get_couplings()}, default=str)
            elif action == "list":
                return json.dumps({"archetypes": [a.to_dict() for a in reg.list_all()]}, default=str)
            return json.dumps({"error": f"Unknown action: {action}"})
        # ── Catalyst Tracker (per 08.8.39 — J-RND-1) ──
        if name == "holos_catalyst":
            from pathlib import Path as _P
            from datetime import datetime, timezone, timedelta
            import yaml as _yaml
            ist = timezone(timedelta(hours=5, minutes=30))
            ts = datetime.now(ist).strftime("%Y-%m-%dT%H:%M:%S%z")
            repo = _P(__file__).resolve().parent.parent
            cat_file = repo / "_THEORY" / "02_Ontology" / "_CATALYST_LOG.yaml"
            catalysts = []
            if cat_file.exists():
                with open(cat_file) as f:
                    data = _yaml.safe_load(f) or {}
                    catalysts = data.get("catalysts", [])
            action = args.get("action", "list")
            if action == "intake":
                cat_id = f"CAT-{len(catalysts) + 1:04d}"
                entry = {
                    "id": cat_id,
                    "description": args.get("description", ""),
                    "source": args.get("source", "user"),
                    "type": args.get("type", "user-prompt"),
                    "status": "intake",
                    "timestamp": ts,
                    "phase": 1,
                    "experience": None,
                    "resolved_at": None,
                }
                catalysts.append(entry)
                with open(cat_file, "w") as f:
                    _yaml.dump({"catalysts": catalysts}, f, sort_keys=False, default_flow_style=False)
                return json.dumps(entry, default=str)
            elif action == "list":
                return json.dumps({"count": len(catalysts), "catalysts": catalysts}, default=str)
            elif action == "show":
                cat_id = args.get("id", "")
                c = next((c for c in catalysts if c["id"] == cat_id), None)
                if not c:
                    return json.dumps({"error": f"Catalyst not found: {cat_id}"})
                return json.dumps(c, default=str)
            elif action == "resolve":
                cat_id = args.get("id", "")
                c = next((c for c in catalysts if c["id"] == cat_id), None)
                if not c:
                    return json.dumps({"error": f"Catalyst not found: {cat_id}"})
                c["status"] = "resolved"
                c["phase"] = 5
                c["experience"] = args.get("experience", "(resolved)")
                c["resolved_at"] = ts
                with open(cat_file, "w") as f:
                    _yaml.dump({"catalysts": catalysts}, f, sort_keys=False, default_flow_style=False)
                return json.dumps(c, default=str)
            return json.dumps({"error": f"Unknown action: {action}"})
        # ── Optimization Protocol (per 08.8.39 — J-RND-2) ──
        if name == "holos_optimize":
            from pathlib import Path as _Path
            from lib.theory_docs import TheoryDocRegistry
            reg = TheoryDocRegistry()
            reg.load()
            doc_path = args.get("doc")
            holon_id = args.get("holon")
            target = None
            target_type = None
            if doc_path:
                target = reg.get_doc(doc_path)
                target_type = "doc"
            elif holon_id:
                from lib.holon import find_holon_by_id
                target = find_holon_by_id(holon_id)
                target_type = "holon"
            if not target:
                return json.dumps({"error": f"Target not found: {doc_path or holon_id}"})
            # Run the 5 phases — inline the logic instead of importing from cli.holos
            results = []
            # Phase 1: Silence — validate
            phase1_issues = []
            if target_type == "doc":
                issues = reg.validate_doc(target)
                phase1_issues = [i for i in issues if i.severity == "error"]
            results.append({"phase": 1, "name": "Silence", "passed": len(phase1_issues) == 0, "issues": f"{len(phase1_issues)} errors" if phase1_issues else "clean"})
            # Phase 2: Self-Acceptance — open joints
            phase2_issues = []
            if target_type == "doc":
                linked_joints = target.frontmatter.get("linked_joints", [])
                if linked_joints:
                    try:
                        from lib.open_joints import OpenJointsKanban
                        k = OpenJointsKanban()
                        k.load()
                        for jid in linked_joints:
                            j = k.get_joint(jid)
                            if j and j.is_open:
                                phase2_issues.append(jid)
                    except Exception:
                        pass
            results.append({"phase": 2, "name": "Self-Acceptance", "passed": len(phase2_issues) == 0, "issues": f"{len(phase2_issues)} open joints" if phase2_issues else "all charges balanced"})
            # Phase 3: Other-Examination — witness sources + links
            phase3_issues = []
            if target_type == "doc":
                witness_sources = target.frontmatter.get("witness_sources", [])
                if not witness_sources and target.realm == "witness":
                    phase3_issues.append("witness doc has no witness_sources")
                related = target.frontmatter.get("related_documents", [])
                for rel_path in related:
                    doc_dir = target.path.parent
                    target_path = (doc_dir / rel_path).resolve()
                    if not target_path.exists():
                        phase3_issues.append(f"broken link: {rel_path}")
            results.append({"phase": 3, "name": "Other-Examination", "passed": len(phase3_issues) == 0, "issues": f"{len(phase3_issues)} issues" if phase3_issues else "witnesses and links checked"})
            # Phase 4: Other-Acceptance — bidirectional refs
            phase4_issues = []
            inbound = 0
            if target_type == "doc":
                for d in reg.docs:
                    if d.relative_path == target.relative_path:
                        continue
                    for rel_path in d.frontmatter.get("related_documents", []):
                        doc_dir = d.path.parent
                        resolved = (doc_dir / rel_path).resolve()
                        if resolved == target.path.resolve():
                            inbound += 1
                            break
                if inbound == 0 and target.synthesis_status in ("canonical", "canonical-hypothesis"):
                    phase4_issues.append("no inbound references")
            results.append({"phase": 4, "name": "Other-Acceptance", "passed": len(phase4_issues) == 0, "issues": f"{len(phase4_issues)} issues" if phase4_issues else f"{inbound} inbound references"})
            # Phase 5: Geometrical-Overview — graph connectivity
            phase5_issues = []
            outbound_count = 0
            if target_type == "doc":
                graph = reg.build_graph()
                target_id_graph = target.doc_id or target.relative_path
                outbound_edges = [e for e in graph["edges"] if e["source"] == target_id_graph]
                outbound_count = len(outbound_edges)
                if outbound_count == 0:
                    phase5_issues.append("no outbound edges (isolated node)")
            results.append({"phase": 5, "name": "Geometrical-Overview", "passed": len(phase5_issues) == 0, "issues": f"{len(phase5_issues)} issues" if phase5_issues else f"{outbound_count} outbound edges"})
            return json.dumps({"target": doc_path or holon_id, "type": target_type, "phases": results}, default=str)
        # ── File Operations (the filesystem-replacement layer) ──
        if name == "holos_file":
            from lib.file_ops import FileOps
            fo = FileOps()
            action = args.get("action", "list")
            if action == "view":
                result = fo.view(args.get("path",""), start_line=args.get("start_line",0) or 0, end_line=args.get("end_line",0) or 0)
            elif action == "list":
                result = fo.list_files(args.get("dir",""), args.get("pattern","*.md"))
            elif action == "search":
                result = fo.search(args.get("query",""), args.get("dir",""), max_results=args.get("max",50) or 50)
            elif action == "create":
                result = fo.create(args.get("path",""), args.get("content",""), overwrite=args.get("overwrite",False))
            elif action == "edit":
                result = fo.edit(args.get("path",""), args.get("old_str",""), args.get("new_str",""), replace_all=args.get("replace_all",False))
            elif action == "multi_edit":
                result = fo.multi_edit(args.get("path",""), args.get("edits",[]))
            elif action == "append":
                result = fo.append(args.get("path",""), args.get("content",""))
            elif action == "move":
                result = fo.move(args.get("old_path",""), args.get("new_path",""))
            elif action == "delete":
                result = fo.delete(args.get("path",""), confirm=args.get("confirm",False))
            elif action == "exists":
                result = fo.exists(args.get("path",""))
            else:
                return json.dumps({"error": f"Unknown action: {action}"})
            return json.dumps(result, default=str)
        return json.dumps({"error": f"Unknown tool: {name}"})
    except Exception as e:
        return json.dumps({"error": str(e), "tool": name})


# ─── Server setup ─────────────────────────────────────────────────────────

server = Server("holoos-mcp")


@server.list_tools()
async def list_tools() -> list[Tool]:
    return TOOLS


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    result = _call_tool(name, arguments or {})
    return [TextContent(type="text", text=result)]


async def run_stdio():
    """Run the MCP server on stdio (for Claude Desktop)."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main():
    parser = argparse.ArgumentParser(description="HoloOS MCP Server — 35 tools for AI agents")
    parser.add_argument("--http", type=int, help="Run on HTTP port (default: stdio)")
    args = parser.parse_args()

    if args.http:
        # HTTP transport (for remote agents) — uses uvicorn if available
        try:
            import uvicorn
            from mcp.server.sse import SseServerTransport
            print(f"HoloOS MCP server starting on HTTP port {args.http}")
            print("NOTE: HTTP transport requires additional SSE setup; falling back to stdio demo")
        except ImportError:
            print("uvicorn not available; falling back to stdio")

    # Default: stdio transport
    import asyncio
    print("HoloOS MCP server starting on stdio (35 tools registered)", file=sys.stderr)
    asyncio.run(run_stdio())


if __name__ == "__main__":
    main()
