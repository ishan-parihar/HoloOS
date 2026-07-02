# HoloOS

> **Research OS for collective actualization.** A holonic-science research knowledge base
> modeling the architecture of reality from the one-infinite-creator down through all
> scales — atoms → cells → organisms → civilizations → galaxies — with an AI-agent-facing
> CLI and MCP server for fetching, aggregating, and synthesizing cross-domain findings.

<p align="center">
  <a href="#what-is-holoos">What</a> •
  <a href="#quick-start">Quick Start</a> •
  <a href="#repository-structure">Structure</a> •
  <a href="#the-three-pillars">Pillars</a> •
  <a href="#cli-and-mcp-interface">CLI & MCP</a> •
  <a href="#for-ai-agents">For AI Agents</a>
</p>

---

## What Is HoloOS?

HoloOS is a **holonic-science research knowledge base**. It is not a library, not an app,
and not a framework — it is a structured research environment that organizes knowledge
about reality's holonic architecture into a consistent, queryable, derivable form.

### The Core Premise

Every holon — atom, molecule, cell, organism, civilization, galaxy — runs **one invariant
systems architecture** with **two symmetrical but inverted metabolic cycles** (the lesser
cycle and the greater cycle) operating through a shared contact-boundary. HoloOS formalizes
this architecture, derives its consequences, and provides tools for AI-agents to research
across all scales simultaneously.

### The Research Question

> **What is the general evolutionary pattern of holonic reorganization enabled by the
> holonic architecture?**

This is the question HoloOS exists to answer. The [trusted anchor](AGENTS.md#the-trusted-anchor)
(Doc 02.1, the lesser-cycle metabolism) is the single most undistorted articulation available;
everything else in the KB is derived from it, validated joint-by-joint, and held provisional
per the [epistemological method](AGENTS.md#the-epistemological-standard).

### What Makes This Different

1. **Derived, not borrowed.** Every ontological claim traces to the lesser-cycle anchor.
   External correspondences (Law of One, chemistry, developmental psychology) are
   *witnesses* that corroborate the invariant — never the *source* from which it is derived.
2. **Cosmological scope.** Every claim must hold for atoms AND galaxies. Humanistic-only
   framings are rejected as scale-local decoration.
3. **AI-agent-native.** The CLI and MCP server are designed as the primary interface
   through which AI-agents communicate with the KB — fetching context, aggregating across
   relationships, synthesizing cross-domain findings, and validating results against the
   epistemological status ladder.
4. **Status-ladder enforcement.** Every artifact carries a `synthesis_status`
   (`ai-draft` → `canonical-hypothesis` → `canonical` → `superseded`). AI-produced content
   is `ai-draft` by default and cannot be treated as canonical without human elevation.

---

## Quick Start

```bash
# Prerequisites: Python 3.10+, PyYAML, jsonschema, inquirer
git clone https://github.com/ishan-parihar/HoloOS.git
cd HoloOS
pip install pyyaml jsonschema inquirer

# Verify the CLI works
./holos --help                    # List all 103+ subcommands
./holos status                    # System overview
./holos taxonomy                  # Show scale/type/stage codes

# Compute the trusted anchor's health metrics for a holon
./holos health <holon_id>         # G_z (integrative efficiency) + P_z (transcendental tension)

# Fetch a ContextPack — single-call intra/inter/extra context for AI synthesis
./holos context <holon_id>        # Markdown prompt-block with status tags
./holos context <holon_id> --json # Machine-readable

# Start the MCP server (for Claude Desktop, Cursor, or any MCP-aware agent)
python3 _INSTRUMENTS/mcp_server.py
```

No build step. The CLI (`./holos`) is a single-file Python wrapper around
`_INSTRUMENTS/cli/holos.py`.

---

## Repository Structure

```
HoloOS/
├── _THEORY/                          ← The research foundation (the "what is")
│   ├── 01_Epistemology/              ← How we know: grounding discipline, red-team protocol, derivation patterns
│   ├── 02_Ontology/                  ← What is: the 29 canonical ontology docs (00–20)
│   ├── 03_Octave_Research/           ← Cross-octave research (N, N-1, N-2)
│   ├── 05_Collective_Interior/       ← Cultural-pattern witnesses
│   ├── 11_System_Architecture/       ← Infrastructure audit & upgrade plan
│   └── 12_Thermodynamic_Framework/   ← Phase-transition synthesis
│
├── _INSTRUMENTS/                     ← The tools (the "how to work")
│   ├── cli/holos.py                  ← The `holos` CLI (103+ subcommands)
│   ├── lib/                          ← 47 Python modules (the computational core)
│   ├── schemas/                      ← JSON Schemas + YAML taxonomies (data contracts)
│   ├── templates/                    ← Jinja2 templates for holon scaffolding
│   ├── manifests/                    ← Declarative YAML for bulk holon creation
│   └── mcp_server.py                 ← MCP server (16 tools for AI agents)
│
├── _RESEARCH/                        ← Active investigations, briefings, stage-slices
├── _CREATION/                        ← (Target) Holon content tree — populated by R&D
├── 99_ARCHIVE/                       ← Historical snapshots, migration artifacts
│
├── AGENTS.md                         ← OPERATIONAL GUIDE for AI-agents doing R&D ← READ THIS
├── README.md                         ← This file (project definition & overview)
├── HOLOOS.md                         ← Legacy project brief
├── _MANIFEST.md                      ← KB manifest
└── _COVERAGE.md                      ← Coverage report (auto-generated)
```

**Entry point for AI-agents:** Start with this README for orientation, then read
[AGENTS.md](AGENTS.md) for the full operational guide — directory structure deep-dive,
CLI/MCP usage, _THEORY reading order, R&D process, and the epistemological rules that
govern all work in this repo.

---

## The Three Pillars

HoloOS rests on three pillars. Each has a canonical home in the repo:

### Pillar 1: `_THEORY/` — The Ontological Foundation

31 ontology documents (flat hierarchical numbering 00–08.x) derived in sequence from the trusted anchor.
The [epistemological method](AGENTS.md#the-epistemological-standard) (`_THEORY/01_Epistemology/`)
governs what may enter the ontology and how. The [ontological architecture](AGENTS.md#the-ontological-architecture)
(`_THEORY/02_Ontology/`) specifies the invariant structure of reality. See
[Reading Order](AGENTS.md#reading-order) in AGENTS.md for the derived sequence.

### Pillar 2: `_INSTRUMENTS/` — The Agent Interface

47 lib modules + 103+ CLI subcommands + 16 MCP tools + JSON schemas + Jinja2 templates.
This is how AI-agents communicate with the KB. The [HoloOS façade](AGENTS.md#the-holoos-facade)
(`lib/agent_api.py`) is the stable Python API; the [MCP server](AGENTS.md#the-mcp-server)
exposes it to any MCP-aware agent (Claude Desktop, Cursor, custom).

### Pillar 3: `_CREATION/` — The Holon Knowledge Base

The populated holon tree — civilizations, persons, organizations, atoms, cells, galaxies —
each with full [holon anatomy](AGENTS.md#holon-anatomy). Every holon carries its
[attractor field](AGENTS.md#the-attractor-field-ah), [health metrics](AGENTS.md#health-metrics-g_z--p_z),
archetypal loads, drives, shadows, and provenance trail. (Currently in scaffold/early-population phase.)

---

## CLI and MCP Interface

HoloOS exposes two fully-parity interfaces. **Every CLI capability has an MCP tool
equivalent, and vice versa.** This parity is enforced as a standing rule (see
[CLI/MCP Parity Law](AGENTS.md#climcp-parity-law) in AGENTS.md).

### The `holos` CLI (103+ subcommands)

```bash
# Discovery
./holos get <id>                    # Holon identity
./holos find --scale S11 --type-class strong-donor-sto
./holos tree --root <id> --depth 3

# Context aggregation (THE WORKHORSE for AI agents)
./holos context <id>                # Single-call ContextPack (intra+inter+extra)
./holos context <id> --scope intra  # Just interior state
./holos context <id> --depth 3      # +analogues +provenance

# Attractor field + health (Doc 08.1, Doc 02.1/07)
./holos attractor show <id>         # A(H) = ⟨A_M, A_P, A_G, Γ⟩
./holos attractor compare <id1> <id2>  # Resonance R(H1, H2)
./holos attractor basin --type strong-donor-sto
./holos health <id>                 # G_z + P_z metrics

# Archetype anatomy (Doc 03.1)
./holos archetype show <id>         # 8-role load vector (M·P·C·E·S·T·G·Ch)
./holos archetype loop <id> --loop A
./holos archetype named --role M    # 22 named archetypes for Matrix role

# Graph queries
./holos subgraph --from <id> --hops 3 --edge-type bridge --json

# Synthesis + validation
./holos synthesize --holon-id <id> --layer quadrant --quadrant UL
./holos submit-synthesis <id> <file>  # Submit agent synthesis (5-gate validation)
./holos validate <synthesis_id>
./holos elevate <synthesis_id> --to canonical-hypothesis  # Human-only

# Full reference: ./holos --help
```

### The MCP Server (16 tools)

```bash
python3 _INSTRUMENTS/mcp_server.py  # stdio transport (Claude Desktop)
```

Exposes 16 tools: `holos_get`, `holos_find`, `holos_fetch_context`, `holos_aggregate`,
`holos_attractor`, `holos_health`, `holos_resonance`, `holos_basin`, `holos_neighbors`,
`holos_tree`, `holos_parents`, `holos_children`, `holos_provenance`,
`holos_submit_synthesis`, `holos_validate`, `holos_elevate`.

Each tool description embeds [epistemological constraints](AGENTS.md#epistemological-constraints-in-tool-descriptions)
so the LLM sees them inline (e.g. "type_class is canonical-hypothesis; treat as hypothesis-graded").

Full CLI/MCP usage guide: see [AGENTS.md → Using the CLI](AGENTS.md#using-the-cli) and
[AGENTS.md → Using the MCP Server](AGENTS.md#using-the-mcp-server).

---

## Key Concepts (Quick Reference)

| Concept | What it is | Where to learn more |
|---|---|---|
| **Holon** | A whole that is also a part — atom, cell, person, civilization, galaxy | [AGENTS.md → Holon Anatomy](AGENTS.md#holon-anatomy) |
| **Lesser Cycle** | The intra-holonic metabolic engine (M·P·C·E) — the trusted anchor | Doc 02.1; [AGENTS.md → The Trusted Anchor](AGENTS.md#the-trusted-anchor) |
| **Greater Cycle** | The inter-holarchic evolutionary ascent (S·T·G·Ch) | Doc 02.2 |
| **Attractor Field A(H)** | The unified field ⟨A_M, A_P, A_G, Γ⟩ tying metabolism + typology together | Doc 08.1; [AGENTS.md → The Attractor Field](AGENTS.md#the-attractor-field-ah) |
| **G_z / P_z** | Health metrics: integrative efficiency / transcendental tension | Doc 02.1 §6; [AGENTS.md → Health Metrics](AGENTS.md#health-metrics-g_z--p_z) |
| **Type Class** | The holon's stable bonding-disposition (e.g. `strong-donor-sto`) | Docs 10, 11, 20 |
| **Resonance R(H1,H2)** | Bonding-prediction scalar ∈ [0,1] between two holons | Doc 08.1 §11 |
| **Synthesis Status** | `ai-draft` → `canonical-hypothesis` → `canonical` → `superseded` | [AGENTS.md → Status Ladder](AGENTS.md#the-status-ladder) |
| **ContextPack** | Single-call context aggregation for LLM synthesis | [AGENTS.md → The ContextPack](AGENTS.md#the-contextpack) |

---

## For AI Agents

**If you are an AI agent reading this repo to perform autonomous R&D, your next stop is
[AGENTS.md](AGENTS.md).** It is the complete operational guide and covers:

- **[Directory Structure Deep-Dive](AGENTS.md#directory-structure-deep-dive)** — what every
  directory contains and how to navigate it
- **[The Epistemological Standard](AGENTS.md#the-epistemological-standard)** — the 7 standing
  obligations, 3 acts of inquiry, 5 grounding rules, and 5 failure-modes that govern ALL work
- **[Using the CLI](AGENTS.md#using-the-cli)** — the 103+ subcommands organized by capability
- **[Using the MCP Server](AGENTS.md#using-the-mcp-server)** — the 16 tools and how to
  integrate with Claude Desktop / Cursor / custom agents
- **[Reading Order](AGENTS.md#reading-order)** — the derived sequence for _THEORY docs
- **[The R&D Process](AGENTS.md#the-rd-process)** — how to do research: grounding →
  construction → validation → submission → elevation
- **[CLI/MCP Parity Law](AGENTS.md#climcp-parity-law)** — the standing rule that CLI and MCP
  must always have full parity
- **[Standing Rules](AGENTS.md#standing-rules)** — the 10 rules every agent must follow

**Start here:** [AGENTS.md → Orientation](AGENTS.md#orientation)

---

## Current Status

- **Test suite:** 276 passing / 9 pre-existing failures (test_graph.py requires scaffolded
  holons) / 0 collection errors
- **Ontology:** 29 docs (7 canonical, 7 canonical-hypothesis, 15 ai-draft) — see
  [AGENTS.md → Theory Completion](AGENTS.md#theory-completion-phase-6) for the roadmap
- **Infrastructure:** Phases 0–5 of the
  [Infrastructure Audit & Upgrade Plan](_THEORY/11_System_Architecture/Infrastructure_Audit_and_Upgrade_Plan.md)
  are complete; Phase 6 (theory completion) is the active R&D surface
- **Agent capability:** 10+ of 12 agent operations fully supported (up from 1 of 12 pre-upgrade)

---

## Prerequisites

- Python 3.10+
- `pyyaml`, `jsonschema`, `inquirer`
- (For MCP server) `mcp` Python SDK
- (Optional, for graph visualization) `networkx`, `matplotlib`

---

## License

Research knowledge base. See repository for details.

---

*HoloOS: The structure is the map. The interior is the territory. The gaps are the research agenda.*
