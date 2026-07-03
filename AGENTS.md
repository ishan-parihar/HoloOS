# AGENTS.md — Operational Guide for AI Agents

> **You are an AI agent working in the HoloOS research knowledge base.** This document is
> your operating manual. It tells you how to navigate the repo, use the tools, read the
> theory, do the R&D, and follow the epistemological rules that govern all work here.
>
> **Start here.** Then read [README.md](README.md) only if you need project-level orientation
> (what HoloOS is, why it exists). This document is the "how"; README is the "what".

---

## Orientation

HoloOS is a holonic-science research knowledge base. Your job as an agent is to:

1. **Fetch** holonic-adjacent context (intra-holonic, inter-holonic, extra-holonic)
2. **Aggregate** across relationships and domains
3. **Synthesize** cross-domain findings grounded in factual ontology
4. **Validate** your syntheses against the epistemological status ladder
5. **Submit** your work with full provenance for human elevation

Everything you produce starts as `ai-draft` and cannot become `canonical` without human
review. The [epistemological method](#the-epistemological-standard) is the standard you are
audited against. The [CLI](#using-the-cli) and [MCP server](#using-the-mcp-server) are your
interfaces to the KB.

**If you read nothing else, read:**
- [The Epistemological Standard](#the-epistemological-standard) — the 7 obligations you must meet
- [The R&D Protocol Chain](#the-rd-protocol-chain) — the full Epistemology→Ontology→CLI/MCP→KB pipeline
- [The Open Joints Register](_THEORY/02_Ontology/OPEN_JOINTS.md) — the active research agenda (120+ open joints across 20+ doc series)
- [The R&D Process](#the-rd-process) — the 5-step loop for doing research
- [Standing Rules](#standing-rules) — the 12 non-negotiable rules

---

## The R&D Protocol Chain

HoloOS R&D follows a strict pipeline — each layer derives from and is constrained by the
prior. Any new agent MUST understand this chain before doing any work:

```
   Epistemology (01_Epistemology/, docs 0-6)    ← HOW we know: the method + semantics
        │ derives & validates
        ▼
   Ontology (02_Ontology/, 33+ docs)            ← WHAT is: the architecture (universal terms)
        │ grounds
        ▼
   CLI / MCP (_INSTRUMENTS/)                    ← TOOLS: universal-navigation + universal-semantics
        │ operates on
        ▼
   Knowledge Base (_CREATION/)                  ← CONTENT: the holons (universal terms)
        │
        │ ── user redirection / semantics-correction ──┐
        ▲                                              │
        └──────── parse + apply universal semantics ◄──┘
                   (per Epistemology doc 6)
```

### The Epistemology Layer (read FIRST, always)

The epistemology (`_THEORY/01_Epistemology/`) is `canonical` — the most trusted layer.
It contains 6 method docs + 1 provenance case study:

| Doc | What it provides | When to read it |
|---|---|---|
| `0_Method_of_Holonic_Inquiry.md` | The master frame: the waterfall, the closed loop, the 3 Acts of Inquiry, the 7 Standing Obligations | BEFORE any ontological work |
| `1_Grounding_Discipline.md` | The 5 Grounding Rules (trusted anchor, derive-don't-borrow, witnesses-not-sources, cosmological scope, modelable boundary) | BEFORE deriving any ontological claim |
| `2_Red_Team_Protocol.md` | Fabrication detection: the Structural Inconsistency Signal (formerly "felt-mismatch"), the 5 failure-modes, validation-joints gating | BEFORE admitting any claim to canon |
| `3_Derivation_Patterns.md` | The 3 derivation patterns: fractal recursion, structural mirroring, invariant-vs-decoration | BEFORE constructing new ontology |
| `4_Type_Validation_Protocol.md` | The T1/T2/T3 tests for validating ontological types at any scale | BEFORE validating a type assignment |
| `5_Active_Refactor_Methodology.md` | The 5-act pattern (Audit → Articulate → Reconcile → Apply → Document) for refactoring ontology docs | BEFORE any refactor pass |
| `6_Holonic_Semantics_Protocol.md` | The linguistic discipline: holonically-universal semantics (not D3-human-experiential terms); how to parse user redirections | BEFORE writing ANY ontological documentation |
| `provenance/dual_metabolism_derivation.md` | The worked case study of how the dual-metabolism ontology was derived | BEFORE touching ontology — the case study every agent ingests |

**Critical:** Doc 6 (Holonic Semantics Protocol) is NEW and MANDATORY. It requires that
all ontological documentation use holonically-universal semantics as the primary language.
D3-human-experiential terms (disorientation, weird, crisis, ego, soul, trauma) are
permitted only as annotated equivalents. When the user identifies a humanistic term,
follow the 5-step User-Redirection Parsing Protocol (doc 6 §4).

### The Ontology Layer (read SECOND)

The ontology (`_THEORY/02_Ontology/`) is `canonical-hypothesis` — derived from the
trusted anchor (the lesser-cycle metabolism, Doc 02.1), red-teamed, but with open joints.
It contains 33+ docs organized by number:

| Series | What it covers | Key docs |
|---|---|---|
| 00.md | The master overview | Read FIRST |
| **OPEN_JOINTS.md** | **The active research agenda — 120+ open joints across 20+ doc series** | **Read to find what to work on** |
| 01.x | Origin & Architecture | 01.1 (Primordial), 01.4 (Scalar Metric) |
| 02.x | The Engine (TRUSTED ANCHOR) | 02.1 (Microcosmic), 02.2 (Macrocosmic) |
| 03.x | Archetypal Anatomy | 03.1 (Universal Archetype) |
| 04.x | Specialization | 04.2 (Intra-Holonic), 04.3 (Biological Compartmentalization) |
| 05.x | Octave Structure (Realms) | 05.1 (Causal=Free Will), 05.2 (Subtle=Light), 05.3 (Gross) |
| 06.x | Evolutionary Dynamics | 06.1 (Involution), 06.2 (Previous Octaves), 06.3 (Evolution) |
| 08.x | Synthesis | 08.8 (Coordinate System), 08.8.7 (Primal Distortion Genesis Theorem) |
| 08.8.x | Active R&D frontier | 08.8.7 through 08.8.17 (the recent refactor series) |

**The 08.8.x series is the ACTIVE R&D FRONTIER.** It includes:
- 08.8.7 — Primal Distortion Genesis Theorem (each Law required a complete octave)
- 08.8.8 — Quantum-Realm Backtrace (Quantum-Realm = Light made physical)
- 08.8.10 — Dimensions/Universes Ontological Clarity (Big Bang = Gross.D1)
- 08.8.12 — Big Bang Phenomenological Fracture (Big Bang = N-1's harvest)
- 08.8.13 — Universal CLI Navigation Refactor (the corrected CLI architecture)
- 08.8.14 — Phase-Transition Significator-Liminality Theorem (formerly "Disorientation")
- 08.8.16 — Intelligent-Infinity / Indigo-Ray / DNA Phantom Effect
- 08.8.17 — Holonically-Universal Semantics Audit (the glossary)

### The CLI/MCP Layer (read THIRD, before tool work)

The CLI (`_INSTRUMENTS/cli/holos.py`) and MCP server (`_INSTRUMENTS/mcp_server.py`) are
the agent's interfaces to the KB. The CLI has 121+ subcommands; the MCP server has 21
tools with full CLI parity.

**CRITICAL:** Before proposing ANY CLI upgrade (new command, new flag, architectural
change), you MUST read `_INSTRUMENTS/CLI_UPGRADE_PROTOCOL.md`. That document is the
mandatory protocol — every CLI command must be a coordinate-navigation system for the
ENTIRE holonic-hierarchy (N-infinity to N+infinity), not a fragmented area-specific tool.

The recent CLI upgrade (Phase 1, per 08.8.13) added:
- `holos lineage <id>` — the universal cross-octave lineage navigator
- `holos holograph <id> --law` — the Primal Distortion output-mode
- `holos holograph <id> --quantum` — the Quantum-Realm output-mode
- `holos holograph <id> --veil` — the Veil-status output-mode

### The Knowledge Base Layer (read FOURTH, when doing R&D)

The KB (`_CREATION/`) is the content tree — the holons themselves. It is the target of
R&D: agents populate the KB by creating holons, computing their metabolic state, and
submitting syntheses.

**The KB is currently sparsely populated.** Most R&D has been on the ontology and CLI;
the KB population is the next major work surface.

---

## Directory Structure Deep-Dive

```
HoloOS/
│
├── _THEORY/                          ← THE RESEARCH FOUNDATION (read this to understand the science)
│   ├── README.md                                 ← Theory directory navigation (rewritten 2026-07-03)
│   ├── 01_Epistemology/              ← How we know: the method that governs all ontology
│   │   ├── 0_Method_of_Holonic_Inquiry.md       ← READ FIRST — the master frame
│   │   ├── 1_Grounding_Discipline.md             ← The 5 rules for what may enter ontology
│   │   ├── 2_Red_Team_Protocol.md                ← Detecting fabrication, gating admission
│   │   ├── 3_Derivation_Patterns.md              ← Fractal recursion, structural mirroring, invariant vs decoration
│   │   ├── 4_Type_Validation_Protocol.md         ← T1/T2/T3 tests for type assignments
│   │   └── provenance/                            ← Case studies (e.g. QIM excision)
│   │
│   ├── 02_Ontology/                  ← What is: 31 ontology docs (flat hierarchical numbering 00–08.x)
│   │   ├── 00.md   ← READ FIRST — the master overview
│   │   ├── 01.x  Origin & Architecture           ← Foundational principles (Docs 01.1–01.5)
│   │   ├── 02.x  The Engine                      ← Metabolic engine (Docs 02.1–02.4) ← TRUSTED ANCHOR
│   │   ├── 03.x  Archetypal Anatomy              ← Archetype structure (Docs 03.1–03.2)
│   │   ├── 04.x  Specialization                  ← How the engine specializes (Docs 04.1–04.3)
│   │   ├── 05.x  Octave Structure                ← Causal/Subtle/Gross realms + bridges (Docs 05.1–05.5)
│   │   ├── 06.x  Evolutionary Dynamics           ← Involution + evolution (Docs 06.1–06.3)
│   │   ├── 07.x  Derived Knowledge               ← Applications (Doc 07.1)
│   │   └── 08.x  Synthesis                       ← Unified models (Docs 08.1–08.3)
│   │
│   ├── 03_Derivative_Applications/   ← Applied ontology (civilization assessment templates)
│   ├── 04_Octave_Research/           ← Cross-octave research (N, N-1, N-2 + CLI gap analysis)
│   ├── 05_Collective_Interior/       ← LL-quadrant witnesses (mimetic warfare, elite capture, etc.)
│   ├── 06_Stage_Theory/              ← Integrated stage model (single file)
│   ├── 07_Cross_Domain_Integration/  ← Cross-stream synthesis (⚠️ references stale "CivilizationOS" name)
│   ├── 08_System_Architecture/       ← HoloOS structural design + audit plans + presentation strategy
│   └── 09_Thermodynamic_Framework/   ← Phase-transition synthesis (single file, ai-draft)
│
├── _INSTRUMENTS/                     ← THE TOOLS (use this to work)
│   ├── cli/holos.py                  ← The `holos` CLI (103+ subcommands) — your primary interface
│   ├── CLI_UPGRADE_PROTOCOL.md       ← MANDATORY protocol for ANY CLI upgrade — READ BEFORE proposing CLI changes
│   ├── lib/                          ← 47 Python modules — the computational core
│   │   ├── agent_api.py              ← THE FAÇADE — HoloOS class with 15 methods (start here)
│   │   ├── holon.py                  ← Holon dataclass + discovery + I/O
│   │   ├── attractor.py              ← Attractor field A(H) = ⟨A_M, A_P, A_G, Γ⟩ (Doc 08.1)
│   │   ├── archetype.py              ← 8-role M·P·C·E·S·T·G·Ch anatomy (Doc 03.1)
│   │   ├── health.py                 ← G_z/P_z metrics (Doc 02.1/07 §6)
│   │   ├── query_graph.py            ← Fluent relationship-graph query API
│   │   ├── validation_gate.py        ← 5-gate validation for agent syntheses
│   │   ├── kb.py                     ← Provenance (_kb.yaml + _kb_events.jsonl)
│   │   ├── synthesis.py              ← Synthesis readiness + content collection
│   │   ├── state_machine.py          ← Lesser/greater cycle phase tracking
│   │   ├── bridges.py                ← Cross-domain bridges + motifs
│   │   ├── edges.py                  ← Edge data model (parent/children/semantic/bridges)
│   │   └── ... (35 more modules)
│   ├── schemas/                      ← JSON Schemas + YAML taxonomies (data contracts)
│   │   ├── holon_meta.schema.json    ← The master schema (v5.0: attractor_field, provenance, etc.)
│   │   ├── provenance.schema.json    ← _provenance sidecar for agent syntheses
│   │   └── taxonomy/                 ← 24 YAML files (scale_codes, type_codes, etc.)
│   ├── templates/                    ← Jinja2 templates for holon scaffolding
│   ├── manifests/                    ← Declarative YAML for bulk holon creation
│   ├── tests/                        ← Test suite (276 passing)
│   └── mcp_server.py                 ← MCP server (16 tools for AI agents)
│
├── _RESEARCH/                        ← Active investigations, briefings, stage-slices
├── _CREATION/                        ← (Target) Holon content tree — populated by R&D
├── 99_ARCHIVE/                       ← Historical snapshots, migration artifacts (DO NOT EDIT)
│
├── AGENTS.md                         ← THIS FILE — your operational guide
├── README.md                         ← Project definition & overview (read if new)
├── HOLOOS.md                         ← Legacy project brief
├── _MANIFEST.md                      ← KB manifest
├── _COVERAGE.md                      ← Coverage report (auto-generated by `holos audit`)
├── implementation_plan.md            ← v4.0 design intent (CCI architecture, _Lines/)
└── worklog.md (in /home/z/my-project/) ← Multi-agent work log (append-only, shared)
```

### Navigation Principles

1. **To understand the science:** Read `_THEORY/01_Epistemology/` first (the method), then
   `_THEORY/02_Ontology/00.md` (the master overview), then
   follow the [Reading Order](#reading-order).
2. **To use the tools:** Start with `lib/agent_api.py` (the `HoloOS` façade). The CLI is a
   thin wrapper over it. The MCP server exposes it as tools.
3. **To do R&D:** Follow [The R&D Process](#the-rd-process). Never create files by hand —
   use the CLI.
4. **To understand the infrastructure plan:** Read
   `_THEORY/08_System_Architecture/Infrastructure_Audit_and_Upgrade_Plan.md`.

---

## The Epistemological Standard

**This is the standard you are audited against.** Every ontological claim, every agent
synthesis, every CLI output must serve it. The epistemology (`_THEORY/01_Epistemology/`) is
`canonical` — the most trusted layer in the KB.

### The 7 Standing Obligations (Doc 0 §6)

Before writing or revising ontology — or producing any agent synthesis — you must:

1. **Name its anchor.** From what trusted articulation is this derived? (Default: Doc 02.1,
   the lesser-cycle metabolism)
2. **Show the derivation.** By which pattern (structural-mirroring, fractal-recursion,
   invariant-vs-decoration) does it follow?
3. **Separate invariant from decoration.** What here is universal (scale-free), and what is
   scale-local illustration?
4. **Expose its joints.** Which load-bearing claims require validation? What is their status
   (validated / proposed / rejected)?
5. **Refuse borrowed rigor.** No imported formalism unless it is *earned* from the anchor.
   (This is why `topological_risk.py` was red-teamed — see Infrastructure Audit §2.2.)
6. **Stay cosmological.** The claim must hold across all scales — atoms AND galaxies. Reject
   humanistic-only framings.
7. **Mark the unmodelable.** The Absolute is not modeled; every finding is provisional.
   Nothing claims finality.

### The 3 Acts of Inquiry (Doc 0 §3)

Every ontological advance passes through:

1. **Grounding** — reduce the question to the trusted anchor; refuse un-derivable structure
2. **Construction** — build from the anchor using disciplined derivation patterns
3. **Validation** — red-team against fabrication failure-modes; gate joint-by-joint

### The 5 Grounding Rules (Doc 1)

1. **The Trusted Anchor** — reduce every question to the lesser-cycle metabolism (Doc 02.1)
2. **Derive, Don't Borrow** — every structure must be earned from the anchor
3. **Witnesses, Not Sources** — external correspondences corroborate; they must not be premises
4. **Cosmological Scope** — every claim must hold for atoms AND galaxies
5. **The Modelable Boundary** — the Absolute is not modeled; every finding is provisional

### The 5 Failure-Modes (Doc 2 §2)

Every candidate ontology is tested against the 5 ways the QIM (Quantum Isomorphic Model)
fabricated. Any hit is grounds for rejection or re-derivation:

1. **Misplaced invariant** — load-bearing structure attached to the wrong feature?
2. **Orthogonality violation** — Type derived from Stage (or vice versa)?
3. **Numerology, not isomorphism** — matched cardinalities passed off as shared structure?
4. **Borrowed rigor** — imported formalism doing unearned load-bearing work?
5. **Unexamined flagship analogy** — central analogy assumed rather than tested at breaking points?

Plus the cross-cutting 6th check: **humanistic reduction** — has a cosmological function been
collapsed into a human-psychological feature?

### The Status Ladder

Every artifact carries a `synthesis_status`. You MUST respect this ladder:

| Status | Meaning | Admission test |
|---|---|---|
| `ai-draft` | Constructed but not red-teamed | none yet — **this is where YOUR outputs start** |
| `canonical-hypothesis` | Derived from anchor, internally consistent, joints unvalidated | passes grounding + construction |
| `canonical` | Derived, red-teamed, joints validated | passes all three acts — **human-only elevation** |
| `superseded` | Retired; tombstone for provenance | replaced by a derived successor |

**Your syntheses are `ai-draft` by default.** The [5-gate validation](#the-5-gate-validation)
checks structural soundness, but elevation above `ai-draft` is human-only. Never claim
`canonical` status for your own outputs.

---

## The Trusted Anchor

The **lesser-cycle metabolism** (Doc 02.1, `_THEORY/02_Ontology/02.1_Microcosmic_Metabolic_Architecture.md`)
is the single most undistorted articulation available. It is `canonical` and the ground for
all derivation.

The lesser cycle has four roles — **M·P·C·E** (Matrix, Potentiator, Catalyst, Experience) —
running continuously in the holon's unconscious. It is mirrored (structurally) into the
greater cycle (Doc 02.2) with four roles — **S·T·G·Ch** (Significator, Transformation, Great
Way, Choice). Together they form the dual metabolism.

**When you derive anything, name Doc 02.1 (or Doc 02.2) as your anchor.** If you cannot trace
your claim to the lesser cycle, it is suspect.

---

## The Attractor Field A(H)

The attractor field (Doc 08.1) is the unified operational object tying together the metabolic
engine, the archetype anatomy, and the typology derivator. It is `canonical-hypothesis`
(open joints J1–J7 unvalidated).

$$A(H) = \langle A_M, A_P, A_G, \Gamma \rangle$$

| Component | What it encodes |
|---|---|
| **A_M** (Matrix attractor) | The holon's current homeostatic basin |
| **A_P** (Potentiator attractor) | The holon's latent-state basin (reachable configs) |
| **A_G** (Great-Way attractor) | The environmental basin the holon can couple with |
| **Γ** (Coupling tensor) | The drive-vector (Ag, Cm, Er, Agp) on the 2-torus |

**Compute it:** `holos attractor show <id>` or `HoloOS.attractor_field(id)` (MCP: `holos_attractor`)

**Read-out:** The polarity disposition π ∈ [-1, +1] predicts bonding behavior and maps to
type-classes (`strong-donor-sto`, `sharer-sto`, `noble-graduated`, etc.).

**IMPORTANT:** type_class is `canonical-hypothesis`. Treat attractor-derived outputs as
hypothesis-graded, never as canonical fact.

---

## Health Metrics: G_z / P_z

The trusted anchor's quantitative read-out (Doc 02.1 §6, Doc 02.2 §6). Computed by
`lib/health.py`:

- **G_z (Agape / integrative efficiency)** — how well the holon maintains scale-coherence.
  Formula: $G_z = 100 \cdot (A_z/100 \cdot C_z/100 \cdot B_H \cdot B_V)^{1/4}$
- **P_z (Eros / transcendental tension)** — how strongly the holon is polarized toward
  evolutionary restructuring. Formula: $P_z = 100 \cdot \nabla\Psi \cdot \cos(\theta_{alignment})$

| G_z state | Range | Meaning |
|---|---|---|
| optimal | > 70 | Dynamic Goldilocks throughput |
| sub-optimal | 30–70 | Active addictions/allergies |
| collapse | < 30 | Severe boundary distortion |

| P_z state | Range | Meaning |
|---|---|---|
| optimal | > 50 | High evolutionary tension |
| moderate | 10–50 | Building |
| stagnation | < 10 | Sinkhole of indifference |

**Compute it:** `holos health <id>` or `HoloOS.health(id)` (MCP: `holos_health`)

**IMPORTANT:** `canonical-hypothesis` — the formula joints (thresholds, weighting) are
unvalidated.

---

## The HoloOS Façade

`lib/agent_api.py` defines the `HoloOS` class — the stable Python API for agents. All CLI
commands and MCP tools wrap this façade. **If you are writing Python code in this repo,
call the façade, not the underlying lib modules directly.**

### Method Inventory (15 methods)

| Method | What it does | CLI equivalent |
|---|---|---|
| `get(holon_id)` | Get a holon reference | `holos get` (via `holos info`) |
| `find(scale, type_code, type_class, stage)` | Find holons by attributes | `holos find` / `holos query` |
| `tree(root, depth)` | Holarchy tree | `holos tree` |
| `parents(holon_id, depth)` | Ancestor chain | — |
| `children(holon_id, depth)` | Descendants | — |
| `fetch_context(holon_id, scope, depth)` | **THE WORKHORSE** — ContextPack | `holos context` |
| `aggregate(type_class, scale, stage)` | Aggregate by criteria | — |
| `attractor_field(holon_id)` | A(H) | `holos attractor show` |
| `resonance(h1, h2)` | R(H1, H2) | `holos attractor compare` |
| `basin(type_class)` | All holons in a type-basin | `holos attractor list` |
| `health(holon_id)` | G_z / P_z | `holos health` |
| `provenance(holon_id, since)` | Provenance event log | `holos provenance` |
| `submit_synthesis(id, content, provenance)` | Submit agent synthesis (5-gate) | `holos submit-synthesis` |
| `validate(synthesis_id)` | Re-run validation | `holos validate` |
| `elevate(synthesis_id, to_status)` | Check elevation validity (human-only) | `holos elevate` |

### Design Principles

1. **Stable signatures, evolving internals.** The façade's method signatures are the stable
   contract; the underlying lib modules may refactor freely.
2. **Typed returns.** Returns dataclasses (`HolonRef`, `ContextPack`, `Subgraph`,
   `ValidationReport`), never raw strings.
3. **Read-only by default.** Mutations (`submit_synthesis`, `elevate`) are explicit and
   always emit provenance events.
4. **No LLM calls inside the API.** The API fetches and structures; the agent (you, the LLM)
   does the synthesis reasoning. `fetch_context()` returns assembled context, not generated prose.

---

## The ContextPack

The capstone of the façade. A single structured object aggregating
[intra/inter/extra-holonic context](#intra--inter--extra-holonic-context) for LLM consumption.
Replaces 6+ CLI calls with 1.

### Structure

```yaml
ContextPack:
  holon_id, scale_code, type_code, type_class, quadrant, synthesis_status

  intra:                              # INTRA-holonic (interior state)
    lesser_cycle: {phase, M, P, C, E, G_z}
    greater_cycle: {phase, S, T, G, Ch, P_z}
    attractor_field: AttractorField   # Doc 08.1
    archetypal_loads: ArchetypalLoads # Doc 03.1
    drives_and_shadows: {...}
    stage: {center_of_gravity, veil_status}

  inter:                              # INTER-holonic (same-scale relationships)
    bonds: [Bond]
    bridges: [Bridge]                 # Docs 15-17 typed
    motif_instances: [Motif]
    resonances: [(holon_id, R_score)] # top-N (J2)

  extra:                              # EXTRA-holonic (Great Way context)
    parent_chain: [Holon]             # Doc 06.1 involution lineage (cross-octave chain of previous octaves)
    sub_holons: [Holon]               # Doc 01.4.2 compartments
    great_way: {trajectory_vector, harvest_readiness, polarity_commitment}

  analogues: [...]                    # Cross-domain (same type_class, different scale)
  provenance: {last_events, evidence_count, open_joints}
  grounding:                          # The epistemological spine
    anchor_docs: ["06", "07"]
    hypothesis_docs: ["11", "20"]
    epistemology_status: "grounded" | "hypothesis-graded" | "speculative"
```

### Depth Control

| Depth | Includes |
|---|---|
| 0 | Identity only |
| 1 | +intra (attractor, health, archetypal loads) |
| 2 | +inter (bonds, bridges, resonances) + extra (parent chain, sub-holons) |
| 3 | +analogues + provenance |
| 4 | +evidence text (largest) |

### Token-Budget Truncation

`to_prompt_block(token_budget=4000)` truncates cheapest-to-lose first:
1. Drop analogues → 2. Drop provenance beyond top 3 → 3. Drop scale_neighbors →
4. Drop resonances beyond top 5 → 5. Drop archetypal_loads detail →
6. **NEVER drop** `synthesis_status`, `grounding`, or `type_class` — the epistemological spine.

### Intra / Inter / Extra Holonic Context

These three scopes are the core of how you fetch context for synthesis:

- **Intra-holonic** — the holon's own interior state: 8 archetypal loads (M·P·C·E·S·T·G·Ch),
  4 drives (Ag/Cm/Er/Agp), 4 shadows, metabolic phase, attractor field, health metrics.
- **Inter-holonic** — the holon's relationships to OTHER holons at the same scale: parent-child
  nesting, bridges, motifs, edges, resonance, bonding (ionic/covalent/dative/metallic).
- **Extra-holonic** — the holon's relationship to its Great Way / environment / collective
  container: the all-stage evolutionary trajectory, environmental coupling, harvest readiness.

**Always fetch all three for synthesis.** Use `holos context <id>` (default scope
`intra+inter+extra`) or `HoloOS.fetch_context(id, scope="intra+inter+extra", depth=2)`.

---

## Using the CLI

The `holos` CLI is your primary interface. 103+ subcommands organized into 18 categories.
Full reference: `./holos --help`. Key commands for agents:

> **⚠️ CLI UPGRADE PROTOCOL:** If you are proposing, designing, or implementing ANY
> upgrade to the CLI (new command, new flag, architectural change), you MUST read
> [`_INSTRUMENTS/CLI_UPGRADE_PROTOCOL.md`](_INSTRUMENTS/CLI_UPGRADE_PROTOCOL.md) FIRST.
> That document is the mandatory protocol — it exists to prevent the fragmented-
> command failure mode documented in 08.8.11 (superseded by 08.8.13). Every CLI
> command must be a coordinate-navigation system for the ENTIRE holonic-hierarchy
> (N-infinity to N+infinity), not a fragmented area-specific tool. Violations of the
> protocol will be rejected.

### Discovery & Context (THE WORKHORSES)

```bash
./holos context <id>                          # ContextPack — single-call intra+inter+extra
./holos context <id> --scope intra --depth 1  # Just interior state
./holos context <id> --json                   # Machine-readable
./holos get <id>                              # Holon identity
./holos find --type-class strong-donor-sto    # Find by attractor type-class
./holos tree --root <id> --depth 3            # Holarchy subtree
```

### Attractor Field + Health (Doc 08.1, Doc 02.1/07)

```bash
./holos attractor show <id>                   # A(H) = ⟨A_M, A_P, A_G, Γ⟩
./holos attractor compute <id>                # Recompute + write to _meta.yaml
./holos attractor compare <id1> <id2>         # Resonance R(H1, H2)
./holos attractor basin <id>                  # Basin topology (STO/STS/noble)
./holos attractor list --type strong-donor-sto
./holos health <id>                           # G_z + P_z
./holos health <id> --compute                 # Compute + write
```

### Archetype Anatomy (Doc 03.1)

```bash
./holos archetype show <id>                   # 8-role load vector
./holos archetype loop <id> --loop A          # Lesser cycle status
./holos archetype loop <id> --loop B          # Greater cycle status
./holos archetype balance <id>                # Drive-balance on 2-torus
./holos archetype named --role M              # 22 named archetypes for Matrix role
./holos archetype coupling <id>               # Loop A → Loop B coupling
```

### Graph Queries (Phase 3)

```bash
./holos subgraph --from <id> --hops 3 --edge-type bridge --json
./holos subgraph --from <id> --resonance-above 0.5
./holos subgraph --from <id> --same-basin --canonical-only
```

### Synthesis + Validation (Phase 4)

```bash
./holos synthesize --holon-id <id> --layer quadrant --quadrant UL
./holos submit-synthesis <synthesis_id> <content_file>  # 5-gate validation auto-runs
./holos validate <synthesis_id>              # Re-run validation
./holos elevate <synthesis_id> --to canonical-hypothesis  # Human-only
```

### Scaffolding & Lifecycle

```bash
./holos create-holon --type civilization --scale S11 --slug brazil --parent H.S03.T12.earth
./holos apply _INSTRUMENTS/manifests/india_full.yaml
./holos upgrade-all                           # Add missing taxonomy aspects
./holos cascade reparent <id> --parent <new_parent>
```

### Full Reference

```bash
./holos --help                                # All 103+ subcommands
./holos <command> --help                      # Per-command help
```

---

## Using the MCP Server

The MCP server exposes 16 tools to any MCP-aware AI agent (Claude Desktop, Cursor, custom).

### Starting the Server

```bash
# stdio transport (for Claude Desktop)
python3 _INSTRUMENTS/mcp_server.py

# HTTP transport (for remote agents) — if needed
python3 _INSTRUMENTS/mcp_server.py --http 8080
```

### The 16 Tools

| Tool | Args | Returns | CLI equivalent |
|---|---|---|---|
| `holos_get` | `{holon_id}` | Holon identity | `holos info` |
| `holos_find` | `{scale?, type_class?, stage?}` | list[Holon] | `holos find` |
| `holos_fetch_context` | `{holon_id, scope?, depth?}` | ContextPack JSON | `holos context` |
| `holos_aggregate` | `{type_class?, scale?}` | AggregateResult | — |
| `holos_attractor` | `{holon_id}` | AttractorField | `holos attractor show` |
| `holos_health` | `{holon_id}` | HealthMetrics | `holos health` |
| `holos_resonance` | `{h1, h2}` | `{R, interpretation}` | `holos attractor compare` |
| `holos_basin` | `{type_class}` | list[holon_id] | `holos attractor list` |
| `holos_neighbors` | `{holon_id, hops?, edge_type?}` | Subgraph | `holos subgraph` |
| `holos_tree` | `{root?, depth?}` | Tree JSON | `holos tree` |
| `holos_parents` | `{holon_id, depth?}` | list[Holon] | — |
| `holos_children` | `{holon_id, depth?}` | list[Holon] | — |
| `holos_provenance` | `{holon_id, since?}` | list[Event] | `holos provenance` |
| `holos_submit_synthesis` ⚠️ | `{synthesis_id, content, provenance}` | ValidationReport | `holos submit-synthesis` |
| `holos_validate` | `{synthesis_id}` | ValidationReport | `holos validate` |
| `holos_elevate` ⚠️ | `{synthesis_id, to_status}` | Elevation check | `holos elevate` |

⚠️ = write operation (requires user confirmation in MCP client)

### Epistemological Constraints in Tool Descriptions

Each tool description embeds epistemological constraints so you (the LLM) see them inline.
For example, `holos_attractor` description includes: *"NOTE: type_class is
canonical-hypothesis (Doc 08.1 J1-J7 unvalidated); treat as hypothesis-graded."*

**Respect these constraints.** They are the programmatic enforcement of the epistemology.

---

## CLI/MCP Parity Law

**This is a standing rule. Non-negotiable.**

> The CLI and MCP server MUST always have full parity. Every CLI capability has an MCP tool
> equivalent, and vice versa. There must be no asymmetry — if you update one, you MUST update
> the other in the same commit.

### Why This Exists

Everything in this repo is AI-generated. If CLI and MCP drift out of parity, an agent using
the CLI will have different capabilities than an agent using MCP — and they won't know it.
This causes silent failures and broken syntheses.

### How to Enforce It

When you add or change a CLI command:

1. **Add the corresponding MCP tool** in `_INSTRUMENTS/mcp_server.py` (the `TOOLS` list +
   the `_call_tool` dispatcher).
2. **Update the parity table** in [Using the MCP Server](#using-the-mcp-server) above.
3. **Add tests** that verify both paths produce the same output for the same input.

When you add or change an MCP tool:

1. **Add the corresponding CLI subcommand** in `_INSTRUMENTS/cli/holos.py`.
2. **Update the parity table**.
3. **Add tests**.

### Current Parity Status

| CLI command | MCP tool | Parity |
|---|---|---|
| `holos info` | `holos_get` | ✅ |
| `holos find` / `holos query` | `holos_find` | ✅ |
| `holos context` | `holos_fetch_context` | ✅ |
| `holos attractor show` | `holos_attractor` | ✅ |
| `holos health` | `holos_health` | ✅ |
| `holos attractor compare` | `holos_resonance` | ✅ |
| `holos attractor list` | `holos_basin` | ✅ |
| `holos subgraph` | `holos_neighbors` | ✅ |
| `holos tree` | `holos_tree` | ✅ |
| `holos submit-synthesis` | `holos_submit_synthesis` | ✅ |
| `holos validate` | `holos_validate` | ✅ |
| `holos elevate` | `holos_elevate` | ✅ |
| `holos provenance` | `holos_provenance` | ✅ |
| (CLI: `holos aggregate` — planned) | `holos_aggregate` | ⚠️ MCP-only (add CLI) |
| (CLI: `holos parents` — planned) | `holos_parents` | ⚠️ MCP-only (add CLI) |
| (CLI: `holos children` — planned) | `holos_children` | ⚠️ MCP-only (add CLI) |

**Action needed:** Add `holos aggregate`, `holos parents`, `holos children` CLI commands to
restore full parity. (See [Theory Completion](#theory-completion-phase-6) — this is a
Phase 6 task.)

---

## Reading Order

The ontology documents are numbered to reflect their derivation order. Each builds on the
previous. Read in this sequence:

| # | Document | What it establishes | Status |
|---|---|---|---|
| 00 | `00.md` | **Read first** — master overview | canonical |
| 01.1 | `01.1_Primordial_Architecture.md` | Origin: three primal distortions, realm condensation (⚠️ Part V corrected — see notice) | ai-draft |
| 01.2 | `01.2_Tetra_Axes_Coordinate_System.md` | 4 axes × 19 levels, dual-use principle | canonical |
| 01.3 | `01.3_Tetra_Axes_Hierarchy.md` | 130,321 scale codes (reference) | canonical |
| 01.4 | `01.4_Scalar_Metric.md` | T(λ), VIBGYOR, stage=density, holonic-density (§2.5 canonical) | canonical |
| 01.5 | `01.5_Intelligent_Infinity_Distribution.md` | II distribution across dimensions | canonical-hypothesis |
| 02.1 | `02.1_Microcosmic_Metabolic_Architecture.md` | **THE TRUSTED ANCHOR** — Lesser Cycle (M·P·C·E), G_z formula | canonical |
| 02.2 | `02.2_Macrocosmic_Metabolic_Architecture.md` | Greater Cycle (S·T·G·Ch), P_z formula | canonical |
| 02.3 | `02.3_Holonic_Typology_Derivator.md` | Periodic table of holons | canonical |
| 02.4 | `02.4_Significator_Valence_and_Type.md` | Valence → type mechanism | canonical-hypothesis |
| 03.1 | `03.1_Universal_Archetype_Anatomy.md` | 8 archetypes, 9-stage digestion (canonical 8-roles spec) | canonical-hypothesis |
| 03.2 | `03.2_22_Named_Archetypes_Index.md` | 22 named archetypes cross-reference | ai-draft |
| 04.1 | `04.1_Complexity_Differentiation.md` | Why mind/body/spirit emerge | ai-draft |
| 04.2 | `04.2_Intra_Holonic_Specialization.md` | **THE GENERAL TEMPLATE** — central research question (5-step mechanism) | ai-draft |
| 04.2.1 | `04.2.1_Mind_Complex_Architecture.md` | 3rd-density mind specialization | ai-draft |
| 04.2.2 | `04.2.2_Body_Complex_Architecture.md` | 3rd-density body specialization | ai-draft |
| 04.2.3 | `04.2.3_Spirit_Complex_Architecture.md` | 3rd-density spirit specialization | ai-draft |
| 04.3 | `04.3_Biological_Compartmentalization.md` | Biological specialization instance | ai-draft |
| 05.1 | `05.1_Causal_Realm_Octave.md` | Causal realm: formless qualities | ai-draft |
| 05.2 | `05.2_Subtle_Realm_Octave.md` | Subtle realm: archetypal forms | ai-draft |
| 05.3 | `05.3_Gross_Realm_Octave.md` | Gross realm: physical structure | canonical-hypothesis |
| 05.4 | `05.4_Causal_to_Subtle_Bridge.md` | Realm bridge: Causal→Subtle | ai-draft |
| 05.5 | `05.5_Subtle_to_Gross_Bridge.md` | Realm bridge: Subtle→Gross + cross-octave invariance (merged from former 16+17) | ai-draft |
| 06.1 | `06.1_Involution_Sequence.md` | **Involution = 4 previous octaves** (NOT realm-descent; see §3). Paired with 06.2. | canonical-hypothesis |
| 06.2 | `06.2_Previous_Octaves.md` | The 4-octave articulation (N-4/N-3/N-2/N-1) + 3rd-density substrates | canonical-hypothesis |
| 06.3 | `06.3_Universal_Evolutionary_Protocol.md` | 8-step evolutionary protocol | canonical-hypothesis |
| 07.1 | `07.1_Applied_Holonics.md` | Technology, medicine, physics applications | ai-draft |
| 08.1 | `08.1_Attractor_Field_Model.md` | A(H) = ⟨A_M, A_P, A_G, Γ⟩ — unified field | canonical-hypothesis |
| 08.2 | `08.2_Vibrational_Frequency_Ontology.md` | VIBGYOR-octave, 6-phase transmutation, tracing backward/forward | canonical-hypothesis |
| 08.3 | `08.3_Gz_Pz_Deepened_Articulation.md` | G_z as polarity-reconciliation, P_z as Choice-driven catalyst-trajectory, consciousness-as-building-block | canonical-hypothesis |
| 08.4 | `08.4_Polarity_Asymmetry_Audit.md` | Audit of all 13 polarity pairs; identifies extra-holonic gap as root cause | canonical-hypothesis |
| 08.5 | `08.5_Extra_Holonic_Deepening.md` | Great Way full dynamics, shadow→specialization→attractor-field chain, drive→Γ configuration, consolidated extra-holonic flow | canonical-hypothesis |
| 08.6 | `08.6_Previous_Octaves_Research_Methodology.md` | Embedded/emergent unconscious distinction, 5-phase research loop, CLI/MCP research protocol | canonical-hypothesis |
| 08.7 | `08.7_Interior_Exterior_vs_Substrate_Superstrate.md` | Disambiguates I/E (perspective) from Sub/Sup (nesting position); 4-faced holon; AQAL mapping | canonical-hypothesis |
| 08.8 | `08.8_Redesigned_Coordinate_System.md` | Redesigned 4-axis system: V (verticality), C (collectivity gradient), R (realm-placement: Gross/Subtle/Causal), N (nesting direction); I/E redesigned as realm gradient | canonical-hypothesis |

**Rule:** Read `00` first for orientation, then `01.1`→`08.8` in sequence, then `00` again for
integration. Read `_THEORY/01_Epistemology/` (all 5 docs) BEFORE touching ontology.

---

## The R&D Process

The 5-step loop for doing research in this repo:

### Step 1: Ground

Before producing anything, ground yourself:
1. Read the relevant [epistemology docs](#the-epistemological-standard)
2. Identify the [trusted anchor](#the-trusted-anchor) for your claim (usually Doc 02.1)
3. Fetch the [ContextPack](#the-contextpack) for the holon(s) you're researching:
   `./holos context <id>`
4. Check the [status ladder](#the-status-ladder) — what's canonical vs ai-draft in your area

### Step 2: Construct

Build your synthesis using disciplined derivation patterns (Doc 3):
1. **Fractal Recursion** — instantiate the full lesser cycle inside any element you encounter
2. **Structural Mirroring** — mirror a validated cycle across the analogous reservoir-pair
3. **Invariant vs Decoration** — separate scale-free invariant from scale-local decoration

Use the CLI to fetch all relevant context. Do NOT fabricate — if the KB doesn't have it,
either fetch it via the tools or mark it as an open joint.

### Step 3: Validate

Run your synthesis through the [5-gate validation](#the-5-gate-validation):
```bash
./holos submit-synthesis <id> <content_file>
```
This auto-runs all 5 gates and returns a `ValidationReport`. Fix any blocked gates before
proceeding.

### Step 4: Submit

Write your synthesis to `_Synthesis/_Agent_Drafts/<synthesis_id>.md` with a `_provenance.yaml`
sidecar. The submission ALWAYS starts as `ai-draft`. Append witness events to each cited
holon's `_kb_events.jsonl`.

### Step 5: Elevate (Human-Only)

Elevation above `ai-draft` is human-only. You can check validity:
```bash
./holos elevate <synthesis_id> --to canonical-hypothesis
```
But the actual elevation requires human authorization. **Never claim canonical status for
your own outputs.**

---

## The 5-Gate Validation

Every agent synthesis MUST pass 5 gates before elevation (per
`_THEORY/08_System_Architecture/Infrastructure_Audit_and_Upgrade_Plan.md` §3.7). Implemented
in `lib/validation_gate.py`.

| Gate | What it checks | Failure means |
|---|---|---|
| **1. Grounding** | Cites at least one canonical anchor doc (06 or 07) in `_provenance.anchor.docs` | Synthesis floats free of trusted anchor — BLOCKED |
| **2. Failure-mode** | Passes the 5 QIM failure-modes + humanistic reduction | Borrowed rigor, orthogonality violation, etc. — BLOCKED |
| **3. Joint validation** | Inherited/introduced open joints properly labeled | Claims canonical on hypothesis-graded joint — BLOCKED |
| **4. Cosmological scope** | Invariant claims cite ≥2 scales | Single-scale claim labeled invariant — must relabel as decoration |
| **5. Provenance completeness** | `_provenance` block fully populated (anchor, witnesses, derivation, agent) | Missing required fields — BLOCKED |

**Elevation ladder:**
```
ai-draft (blocked) ──[auto-validate pass]──► ai-draft (passed)
ai-draft (passed) ──[human review]──► canonical-hypothesis
canonical-hypothesis ──[human review + joint validation]──► canonical
```

Auto-validation moves blocked→passed but NEVER elevates above `ai-draft`. All elevation is
human-only.

---

## Holon Anatomy

Every holon directory has this structure (identical at every scale, per the fractal principle):

```
[Holon]/
├── _meta.yaml              # v5.0: attractor_field, health, provenance, edges, archetypal_mind, ...
├── _kb.yaml                # Research-state (provenance, verification_status)
├── _kb_events.jsonl        # Append-only provenance event log
├── _TIMELINE.yaml          # Dated events, eras, significance
├── _PROFILE.md             # Identity + computed-complexity snapshot
├── _NARRATIVE_ARC.md       # Developmental trajectory
├── _RELATIONS.md           # Inter-holon relationships
├── _OPEN_QUESTIONS.md      # Research gaps
├── _INDEX.md               # Navigation index
├── _Evidence/              # Ingested source material (Primary/Secondary/Datasets/AI_Generated/Images)
├── _Synthesis/             # Generated analysis at every layer
│   ├── _Agent_Drafts/      # AI-produced syntheses (ai-draft status)
│   ├── Cross_Domain/       # Cross-domain syntheses (canonical-hypothesis)
│   └── Canonical/          # Human-elevated syntheses (canonical)
├── UL/  _focal/_Aspects/   # Interior-individual quadrant (consciousness)
├── UR/  _focal/_Aspects/   # Exterior-individual quadrant (behavior)
├── LL/  _focal/_Aspects/   # Interior-collective quadrant (culture)
├── LR/  _focal/_Aspects/   # Exterior-collective quadrant (systems)
├── _sub/                   # Sub-holons (interior + exterior)
├── _Stages/                # Developmental depth (diachronic)
├── _Lines/                 # Lines of development (typological)
└── _Theaters/              # (conditional) where conflicts manifest
```

### The _meta.yaml v5.0 Schema

Key blocks (see `_INSTRUMENTS/schemas/holon_meta.schema.json` for full schema):

- `holon_id`, `holon_type`, `holon_class`, `scale_code`, `stage_of_complexity`
- `synthesis_status` — the [status ladder](#the-status-ladder) field
- `attractor_field` — A(H) = ⟨A_M, A_P, A_G, Γ⟩ + π + type_class + choice_flag + loads + stability
- `health` — G_z, P_z, A_z, C_z, B_H, B_V, ∇Ψ, θ_alignment, states
- `provenance` — anchor_docs, derivation_pattern, validation_status, open_joints
- `archetypal_mind` — lesser_cycle (M·P·C·E + shadows), greater_cycle (S·T·G·Ch), drives
- `edges` — parent, children{interior,exterior,collective}, semantic, bridges, subjects
- `temporal` — timeline sync, current_era
- `tetra_coordinates` — UL/UR/LL/LR position
- `octave_id` — causal / subtle / gross

---

## Standing Rules

**Non-negotiable.** Every agent must follow these:

1. **Epistemology first.** Never touch ontology without reading the epistemology layer
   (`_THEORY/01_Epistemology/`).
2. **Derive, don't borrow.** Every ontological claim traces to the trusted anchor (Doc 02.1).
   All else is suspect until re-grounded.
3. **Witnesses, not sources.** External correspondences (Law of One, chemistry, etc.) are
   witnesses that corroborate the invariant — never the source from which it is derived.
4. **Cosmological scope.** Every claim must hold for atoms and galaxies alike. Reject
   humanistic-only framings.
5. **Draft first.** All agent-written files start with `synthesis_status: ai-draft`.
   Elevation to `canonical` requires human review.
6. **CLI/MCP parity.** If you update one interface, update the other in the same commit. See
   [CLI/MCP Parity Law](#climcp-parity-law).
7. **No git commits** unless explicitly instructed by the human steward.
8. **Intelligent infinity is the source.** Every holonic reorganization is driven by the
   source-field. The holon doesn't reorganize itself — it parses intelligent infinity and
   structures itself in response.
9. **Provenance is mandatory.** Every write to `_meta.yaml` on a semantic field (attractor,
   edges, bridges, health, synthesis status) MUST emit a `kb.append_event()`. Use
   `holon.write_meta_with_provenance()`, not bare `write_meta()`.
10. **Respect the worklog.** Read `/home/z/my-project/worklog.md` before starting work;
    append your work record after finishing. Use the worklog template (see below).
11. **CLI upgrades follow the protocol.** ANY proposed CLI upgrade (new command, new flag,
    architectural change) MUST follow the
    [CLI Upgrade Protocol](_INSTRUMENTS/CLI_UPGRADE_PROTOCOL.md). Every CLI command must be
    a coordinate-navigation system for the ENTIRE holonic-hierarchy (N-infinity to
    N+infinity), not a fragmented area-specific tool. Complete the Pre-Proposal Checklist
    (§2 of the protocol) before proposing. Reject area-specific, octave-specific,
    density-specific, realm-specific, non-composable, output-format-as-command, and
    borrowed-rigor anti-patterns (§4 of the protocol). Prefer flags over commands. See
    08.8.13 for the universal-navigation refactor that corrected the 08.8.11 failure.
12. **Use holonically-universal semantics.** All ontological documentation and R&D MUST
    use holonically-universal semantics as the primary language (per the
    [Holonic Semantics Protocol](_THEORY/01_Epistemology/6_Holonic_Semantics_Protocol.md)).
    D3-human-experiential terms (disorientation, weird, crisis, ego, soul, trauma,
    anxiety, dark night, existential crisis) are permitted ONLY as annotated equivalents,
    never as primary terminology. The glossary in
    [08.8.17](_THEORY/02_Ontology/08.8.17_Holonically_Universal_Semantics_Audit.md) §3
    is the authoritative reference. When the user identifies a humanistic term, follow
    the 5-step User-Redirection Parsing Protocol (doc 6 §4): acknowledge, identify the
    universal equivalent, apply forward-going, add a Semantics Correction Notice to
    affected docs, record in the worklog. The Universality Test (doc 6 §2.1): before
    using a term, ask whether it applies at quantum, cellular, civilizational, and cosmic
    scales — if not, it is D3-human-experiential and must be replaced.

### Worklog Template

```markdown
---
Task ID: <task id, e.g. 4-a>
Agent: <agent name>
Task: <the task you were asked to do>

Work Log:
- <concrete step 1>
- <concrete step 2>
- ...

Stage Summary:
- <key results / important decisions / produced artifacts>
```

---

## Theory Completion (Phase 6)

The active R&D surface. 11 of 29 ontology docs have ZERO CLI implementation. Priority order
(see [Infrastructure Audit & Upgrade Plan](_THEORY/08_System_Architecture/Infrastructure_Audit_and_Upgrade_Plan.md) §4 Phase 6):

1. **Doc 01.4.2 (General Specialization Template)** — HIGHEST PRIORITY. The central research
   question. Implement catalytic interference → membrane formation → sub-holonic compartments
   → parent integration → Spirit coherence. CLI: `holos specialize <holon_id>`.
2. **Doc 01.1 (Primordial Architecture)** — model the origin sequence. CLI: `holos origin <holon_id>`.
3. **Doc 01.5 (Intelligent Infinity Distribution)** — compute II distribution. CLI: `holos infinity <holon_id>`.
4. **Docs 15, 16, 17 (Realm Bridges)** — model realm transitions. CLI: `holos bridge-realm`.
5. **Doc 06.1 (Involution Sequence)** — trace the cross-octave chain of 4 previous octaves (NOT a realm-descent; see Doc 06.1 §3). CLI: `holos involution <holon_id>`. **Note:** Involution = Previous Octaves (Doc 02.1.2) — they are ONE topic. The 4 octaves are articulated in Doc 02.1.2 §3.5: N-4 (Foundational), N-3 (Refinement), N-2 (Specialization), N-1 (Immediate Predecessor). The realms (causal/subtle/gross, Docs 12-14) are the dimensional architecture WITHIN an octave, NOT the involution chain. **Stage = Density** (interchangeable terms, Doc 01.4 §2.5.1); higher density = more substrate-holons integrated (holonic-density, Doc 01.4 §2.5.3).
6. **Docs 09h, 09i, 09j (Derived Knowledge)** — biological compartmentalization, previous
   octaves, applied holonics.
7. **Cross-octave awareness** — branch all analysis modules on `octave_id`.
8. **Close Doc 08.1 open joints J1–J7** — validate STO/STS basins, resonance, chakras, etc.
9. **CLI/MCP parity gaps** — add `holos aggregate`, `holos parents`, `holos children` CLI
   commands to restore full parity with MCP tools.

### How to Contribute to Theory Completion

1. Read the [Infrastructure Audit & Upgrade Plan](_THEORY/08_System_Architecture/Infrastructure_Audit_and_Upgrade_Plan.md)
2. Pick a doc from the priority list above
3. Follow [The R&D Process](#the-rd-process)
4. Submit your synthesis via `holos submit-synthesis`
5. Append your work to the worklog

---

## Infrastructure Status

- **Test suite:** 276 passing / 9 pre-existing failures (test_graph.py) / 0 collection errors
- **Lib modules:** 47 files in `_INSTRUMENTS/lib/`
- **CLI subcommands:** 103+ in `_INSTRUMENTS/cli/holos.py`
- **MCP tools:** 16 in `_INSTRUMENTS/mcp_server.py`
- **Schemas:** `holon_meta.schema.json` (v5.0) + `provenance.schema.json` + 24 taxonomy YAMLs
- **Ontology docs:** 29 (7 canonical, 7 canonical-hypothesis, 15 ai-draft)
- **Phases 0–5 complete;** Phase 6 (theory completion) is the active R&D surface

For the full audit: read `_THEORY/08_System_Architecture/Infrastructure_Audit_and_Upgrade_Plan.md`.

---

## Quick Reference: Common Agent Tasks

| I want to... | Use this |
|---|---|
| Get a holon's full context for synthesis | `holos context <id>` or `HoloOS.fetch_context(id)` |
| Compute the holon's health | `holos health <id>` or `HoloOS.health(id)` |
| See the holon's attractor field | `holos attractor show <id>` or `HoloOS.attractor_field(id)` |
| Check resonance between two holons | `holos attractor compare <id1> <id2>` or `HoloOS.resonance(id1, id2)` |
| Find all holons in a type-basin | `holos attractor list --type <class>` or `HoloOS.basin(class)` |
| Map the relationship subgraph | `holos subgraph --from <id> --hops 3` |
| Submit a synthesis | `holos submit-synthesis <id> <file>` or `HoloOS.submit_synthesis(...)` |
| Validate a synthesis | `holos validate <id>` or `HoloOS.validate(id)` |
| Trace a holon's provenance | `holos provenance <id>` or `HoloOS.provenance(id)` |
| Read the epistemology | `_THEORY/01_Epistemology/0_Method_of_Holonic_Inquiry.md` |
| Read the ontology overview | `_THEORY/02_Ontology/00.md` |
| Read the infrastructure plan | `_THEORY/08_System_Architecture/Infrastructure_Audit_and_Upgrade_Plan.md` |
| Start the MCP server | `python3 _INSTRUMENTS/mcp_server.py` |

---

*You are an AI agent in a research knowledge base. The structure is the map. The interior is
the territory. The gaps are the research agenda. Derive, don't borrow. Mark the unmodelable.*
