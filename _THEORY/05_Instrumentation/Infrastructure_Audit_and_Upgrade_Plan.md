---
synthesis_status: canonical-hypothesis
generated_by: infrastructure-audit-and-upgrade-plan
generated_at: 2026-07-03 00:00:00+05:30
realm: instrumentation
holon_id: meta-theory-core
read_order: 99
related_documents:
- _THEORY/01_Epistemology/0_Method_of_Holonic_Inquiry.md
- _THEORY/01_Epistemology/1_Grounding_Discipline.md
- _THEORY/01_Epistemology/2_Red_Team_Protocol.md
- _THEORY/01_Epistemology/3_Derivation_Patterns.md
- _THEORY/01_Epistemology/4_Type_Validation_Protocol.md
- _THEORY/02_Ontology/00_Complete_Holonic_Architecture.md
- _THEORY/02_Ontology/02_Engine/20_Attractor_Field_Model.md
- _THEORY/04_Octave_Research/Cross_Octave/CLI_Gap_Analysis.md
- implementation_plan.md
subtitle: A File-by-File Audit of the HoloOS Infrastructure Against the Epistemological
  Method, and a Phased Roadmap to Enable AI-Agent Operations at Full Capability
scope_notice: canonical
---
# Infrastructure Audit and Upgrade Plan

> **Read alongside:** [`01_Epistemology/`](../01_Epistemology/0_Method_of_Holonic_Inquiry.md) (the
> standard), [`implementation_plan.md`](../../implementation_plan.md) (the v4.0 design intent), and
> [`04_Octave_Research/Cross_Octave/CLI_Gap_Analysis.md`](../04_Octave_Research/Cross_Octave/CLI_Gap_Analysis.md)
> (the prior gap analysis — this document supersedes it).

---

## 0. Executive Summary

This audit examines the HoloOS infrastructure — 41 `lib/` modules (16,112 lines), 100 CLI leaf
subcommands, ~24 schema/taxonomy files, and 29 ontology documents — against the epistemological
method that governs the entire knowledge base. The audit answers one question: **Can the current
infrastructure enable AI-agents to fetch, aggregate, and synthesize findings across holonic-adjacent
intra/inter/extra-holonic relationships, grounded in factual ontology?**

### The Headline

**The ontology is rigorous; the infrastructure is not yet aligned with it.** The epistemological
method (Docs 0–4) is canonical and sound. The ontological anchor (Docs 06+07, the dual metabolism)
is canonical. But the infrastructure that operationalizes this ontology has **seven systemic gaps**
that collectively prevent AI-agents from operating at the capability level the user's vision
requires:

| # | Gap | Severity | Blocks |
|---|---|---|---|
| 1 | **Provenance is dead code** — `kb.append_event()` exists but is called by ZERO write paths | CRITICAL | Epistemology obligation (memory of derivation); agent-output traceability |
| 2 | **Status-ladder is unenforced** — `ai-draft` content is validated, indexed, and synthesized identically to `canonical` | CRITICAL | Epistemology obligation (status ladder); agent grounding reliability |
| 3 | **The trusted anchor's metrics are formulas, not computations** — $G_z$ and $P_z$ are articulated in Docs 06/07 but computed by NO CLI command | CRITICAL | Every agent synthesis that grounds in "the holon's actual health state" |
| 4 | **No agent-facing API layer** — agents must shell out to `holos` and parse stdout; no programmatic `fetch_context()` / `aggregate()` / `synthesize()` | HIGH | All 12 agent operations (1 YES, 7 PARTIAL, 4 NO) |
| 5 | **Cross-dimensional (octave) operations are scaffold-only** — no analysis/synthesis module differentiates Causal/Subtle/Gross | HIGH | Cosmological scope (epistemology Rule 4); cross-octave research |
| 6 | **Schema coherence breaks** — 6 critical mismatches between schemas and taxonomy (holon_type enum vs type_codes, atman_project vs atman_defenses, etc.) | HIGH | Data integrity; agent queries returning wrong/incomplete results |
| 7 | **52% of ontology is `ai-draft`; 11 of 29 docs have ZERO CLI implementation** — including Doc 09e (the central research question: the general specialization template) | HIGH | Research capability ceiling; agents cannot operationally test the core hypothesis |

### The Scorecard

**Agent-operation capability (12 operations audited):**

| Status | Count | Operations |
|---|---|---|
| ✅ YES (fully supported) | 1 | Compute resonance R(H1,H2) |
| ⚠️ PARTIAL (multiple calls / incomplete) | 7 | Fetch intra context, Fetch inter context, Aggregate cross-domain, Synthesize cross-holon, Trace provenance, Map relationship graph, Programmatic API |
| ❌ NO (not supported) | 4 | Fetch extra-holonic context, Aggregate cross-dimensional, Validate type assignment (T1/T2/T3), Stream synthesis |

**Ontology implementation status (29 docs audited):**

| Status | Count | Docs |
|---|---|---|
| ✅ DONE (CLI implements the doc) | 5 | 03, 08b, 10, 11, 20 |
| ⚠️ PARTIAL (CLI partially implements) | 13 | 00, 02, 04, 06, 07, 08, 09a, 09b, 09c, 12, 13, 14, 19 |
| ❌ NONE (no CLI implementation) | 11 | 01, 05, 09d, 09e, 15, 16, 17, 18, 09h, 09i, 09j |

### The Plan

This document proposes a **7-phase upgrade roadmap** (Phases 0–6) that closes all seven gaps in
dependency order, plus an **agent-operation capability matrix** mapping each phase to the operations
it unblocks. The total estimated effort is **~18–22 days of focused R&D**, producing:

- A stable Python agent API (`lib/agent_api.py`) with a `HoloOS` façade class
- A ContextPack data structure for single-call LLM context aggregation
- An MCP server exposing 16 tools to any MCP-aware AI agent
- A 5-gate validation system enforcing the epistemological status ladder on agent outputs
- A provenance system that makes every agent synthesis traceable to its anchor
- A relationship-graph query language for typed, hop-limited subgraph extraction
- Computed $G_z$ / $P_z$ metrics (the trusted anchor's health numbers)
- Cross-octave awareness across all analysis modules
- Schema coherence fixes and 6 new schemas for missing structures

---

## 1. The Epistemological Standard

Before auditing the infrastructure, we must state the standard it is audited against. The
epistemology ([`01_Epistemology/`](../01_Epistemology/0_Method_of_Holonic_Inquiry.md)) is the layer
that *constrains what may enter the ontology and how*. It is `canonical` — the most trusted layer
in the KB. Every infrastructure component must serve it.

### 1.1 The Seven Standing Obligations (Doc 0 §6)

Before writing or revising ontology — or, by extension, before any infrastructure operation that
produces or modifies ontological content — an agent (human or AI) must:

1. **Name its anchor.** From what trusted articulation is this derived?
2. **Show the derivation.** By which pattern (mirror, fractal, etc.) does it follow?
3. **Separate invariant from decoration.** What here is universal, and what is scale-local?
4. **Expose its joints.** Which load-bearing claims require validation, and what is their status?
5. **Refuse borrowed rigor.** No imported formalism unless it is *earned* from the anchor.
6. **Stay cosmological.** The claim must hold across all scales, not just the human one.
7. **Mark the unmodelable.** The Absolute is not modeled; every finding is provisional.

### 1.2 The Three Acts of Inquiry (Doc 0 §3)

Every ontological advance passes through:

1. **Grounding** — reduce to a trusted anchor; refuse un-derivable structure
2. **Construction** — build from the anchor using disciplined derivation patterns
3. **Validation** — red-team against fabrication failure-modes; gate joint-by-joint

### 1.3 The Five Grounding Rules (Doc 1)

1. **The Trusted Anchor** — reduce every question to the single most undistorted articulation (the
   lesser-cycle metabolism, Doc 06)
2. **Derive, Don't Borrow** — every structure must be earned from the anchor
3. **Witnesses, Not Sources** — external correspondences corroborate; they must not be premises
4. **Cosmological Scope** — every claim must hold for atoms AND galaxies
5. **The Modelable Boundary** — the Absolute is not modeled; every finding is provisional

### 1.4 The Status Ladder (Doc 0 §5)

| Status | Meaning | Admission test |
|---|---|---|
| `ai-draft` | Constructed but not red-teamed | none yet |
| `canonical-hypothesis` | Derived from anchor, internally consistent, joints unvalidated | passes grounding + construction |
| `canonical` | Derived, red-teamed, joints validated | passes all three acts |
| `superseded` | Retired; tombstone for provenance | replaced by a derived successor |

### 1.5 What the Epistemology Requires of the Infrastructure

Translating the obligations into infrastructure requirements:

| Epistemology requirement | Infrastructure requirement |
|---|---|
| Name its anchor | Every holon `_meta.yaml` carries a `derivation_trail` linking to anchor docs |
| Show the derivation | Every agent synthesis carries a `derivation_pattern` field |
| Separate invariant from decoration | The schema distinguishes `invariant_claimed` vs `decorations_acknowledged` |
| Expose its joints | Every load-bearing claim carries a `validation_status` (validated/proposed/rejected) |
| Refuse borrowed rigor | A validation gate rejects syntheses using unearned imported formalism |
| Stay cosmological | All analysis modules are octave-aware and cross-scale-testable |
| Mark the unmodelable | Every output carries a `synthesis_status`; nothing claims finality |
| Memory of derivation (Doc 0 §4) | Every write path calls `kb.append_event()` — provenance is alive, not dead code |
| Status ladder (Doc 0 §5) | `validate.py`, `search.py`, `synthesis.py` enforce status-dependent behavior |
| Re-derive rather than patch (Doc 2 §1) | Agent outputs are versioned; supersession is explicit, not silent |

**The audit measures the infrastructure against these requirements. The gap between them is the
upgrade plan.**

---

## 2. Audit Findings

### 2.1 Theory Structure Completeness

**29 substantive ontology docs audited** (excluding 2 navigational READMEs). Frontmatter
`synthesis_status` distribution:

| Status | Count | Percentage | Docs |
|---|---|---|---|
| `canonical` | 7 | 24% | 00, 02, 03, 04, 06, 07, 10 |
| `canonical-hypothesis` | 7 | 24% | 05, 08, 11, 14, 18, 19, 20 |
| `ai-draft` | 15 | **52%** | 01, 08b, 09a, 09b, 09c, 09d, 09e, 12, 13, 15, 16, 17, 09h, 09i, 09j |

**Key observations:**

- **The trusted anchor (Docs 06 + 07) is `canonical`** — consistent with the epistemology's "single
  trusted articulation" rule. This is the KB's strongest point.
- **The typology chain (10 → 11 → 20) is operationally complete but hypothesis-graded.** Doc 10 is
  canonical; Docs 11 + 20 are `canonical-hypothesis` with 8 open joints (J1–J7 in Doc 20, composition
  rule in Doc 11 §8). Agent syntheses using attractor-derived outputs MUST label them
  `canonical-hypothesis`, never `canonical`.
- **More than half the ontology (52%) is `ai-draft`.** This is the dominant risk for agent grounding:
  an agent citing only `ai-draft` docs and treating them as canonical will fabricate.
- **11 of 29 docs (38%) have ZERO CLI implementation.** These include Doc 01 (Primordial
  Architecture — the origin sequence), Doc 05 (Intelligent Infinity Distribution), Doc 09e (the
  general specialization template — identified in AGENTS.md as "THE GENERAL TEMPLATE" and the central
  research question), the entire realm-bridge layer (Docs 15, 16, 17), Doc 18 (Involution Sequence),
  and all derived/applied knowledge (Docs 09h, 09i, 09j).
- **Frontmatter is inconsistent.** 4 docs omit `subtitle`; 9 omit `related_documents`; field naming
  drifts (`validation_status` vs `status_note` vs `subtitle`). A frontmatter JSON-schema would help
  agent-parsers.

**Doc → CLI implementation map** (full table in Appendix A; summary):

| Implementation status | Count | Docs |
|---|---|---|
| ✅ DONE | 5 | 03, 08b, 10, 11, 20 |
| ⚠️ PARTIAL | 13 | 00, 02, 04, 06, 07, 08, 09a, 09b, 09c, 12, 13, 14, 19 |
| ❌ NONE | 11 | 01, 05, 09d, 09e, 15, 16, 17, 18, 09h, 09i, 09j |

**Critical finding: G_z and P_z are formulas, not computations.** Docs 06 and 07 articulate the
universal health metrics ($G_z$ = integrative efficiency, $P_z$ = transcendental tension) as the
trusted anchor's quantitative read-out. But NO CLI command computes them. Every agent synthesis that
grounds in "the holon's actual health state" can only read the formula from the doc, not fetch a
number. This is the single highest-leverage gap for agent grounding.

**Critical finding: Doc 09e (the central research question) is unimplemented.** AGENTS.md identifies
Doc 09e ("Intra-Holonic Specialization and Ascension Mechanism") as "THE GENERAL TEMPLATE" — the
mechanism by which catalytic interference → membrane formation → sub-holonic compartments → parent
integration → Spirit coherence. It is `ai-draft` AND has no CLI. The research question the KB exists
to answer cannot be operationally tested.

### 2.2 Lib Module Audit (41 files, 16,112 lines)

**Cross-cutting findings:**

| Capability | Coverage | Critical gap |
|---|---|---|
| **Intra-holonic** (M·P·C·E·S·T·G·Ch) | GOOD | No typed `Holon` accessors; `meta_compat.py` missing Great Way (G) |
| **Inter-holonic** (edges/bridges/motifs/resonance) | PARTIAL | `bridges.py` writes to wrong storage; resonance never persisted as edge |
| **Extra-holonic** (Great Way/environment) | WEAK | A_G never linked to parent's attractor field; no Great Way coupling operation |
| **Cross-domain synthesis** | GOOD | No attractor-field isomorphism comparison (civilization↔person↔cell) |
| **Cross-dimensional** (Causal/Subtle/Gross) | SCAFFOLD-ONLY | NO analysis/synthesis module differentiates octaves — cosmological scope violation |
| **Provenance tracking** | DEAD CODE | `kb.append_event()` NOT called by any write path in lib/ |
| **Status-ladder compliance** | ABSENT | No module enforces ai-draft ≠ canonical |

**The seven priority lib fixes** (detailed per-file audit in Appendix B):

1. **Wire `kb.append_event()` into all write paths.** Currently called by ZERO of 14+ write methods
   (`holon.write_meta`, `attractor.write_to_meta`, `edges.write_edges`, `bridges.add_bridge`,
   `cascade.cascade_*`, `transitions.execute_state_transition`, `protocol_engine.advance_protocol`,
   `state_machine.transition_phase`, `transmutation_cycle.*`, `synthesis.update_synthesis_state`,
   `infer_state.infer_holon_state`, `migration_v5.migrate_holon_meta_v4_to_v5`). Without this, the
   epistemology's "memory of derivation" obligation is unmet and provenance is dead code.

2. **Enforce status-ladder in `validate.py` and `search.py`.** Add `synthesis_status` field to
   `_meta.yaml` schema; validate that `ai-draft` content cannot be used as input to `canonical`
   layers in `synthesis.collect_content`; tag search results with status. Map `kb.verification_status:
   "ai-synthesized"` to the ladder (likely `ai-draft`).

3. **Fix `bridges.py` storage inconsistency.** `add_bridge()` writes to legacy
   `relations.semantic.bridges` but `edges.py`/`graph.py` read from the v3.1 `edges.bridges` block —
   new bridges don't appear in the graph. Update `add_bridge`, `list_bridges`, `list_motif_instances`,
   `instantiate_motif` to use `edges.bridges`.

4. **Persist `attractor.resonance()` as graph edges.** Add
   `attractor.compute_resonance_edges(holons) -> list[(h1, h2, weight)]` and feed into
   `graph.build_holonic_graph()` as weighted semantic edges. Makes Doc 20 J2 hypothesis operational.

5. **Add cross-octave awareness to analysis modules.** At minimum, `attractor.compute()` should
   branch on `octave_id` (causal/subtle holons need different metabolic models, or at minimum mark
   the field as "not applicable"). `synthesis.compute_readiness` should add octave-specific layers.
   `validate.validate_meta` should validate octave-specific constraints.

6. **Red-team `topological_risk.py` against the epistemology.** This 924-line module implements an
   external whitepaper NOT in `_THEORY/02_Ontology/` and NOT derived from the lesser-cycle anchor —
   exactly the "borrowed rigor" the epistemology forbids (Obligation 5). Either (a) derive the
   spectral formulas from Doc 06 and document the derivation trail, or (b) mark the module as
   `superseded`/external and quarantine it.

7. **Add Great Way (G) accessor to `meta_compat.py`** and link `attractor.A_G` to the parent holon's
   attractor field. `attractor.compute()` should read parent's A_G and use it as the Great-Way basin,
   making the extra-holonic relationship explicit and computable.

**Additional lib-level bugs found:**
- `infer_state.py` Rule 4: string comparison `eros_agape_str > "0.5"` instead of numeric — produces
  wrong results for "0.6" vs "0.4" vs "10"
- `archetype.py` `significator_accumulation()`: docstring says $S_t = S_{t-1} + w_t \cdot \gamma^t
  \cdot e_t$ but implementation uses $w_t \cdot \gamma \cdot e_t$ (drops temporal exponent)
- `placement.py` lines 191–197: unreachable branch (`elif` condition already covered by prior `if`)
- `compare.py` line 40: tautological `has_sub` detection condition
- `scaffold.py` vs `ontology.py`: two independent `_meta.yaml` generators not reconciled
  (`TemplateRenderer` and `derive_full_meta` both produce `_meta.yaml`)

### 2.3 CLI Command Audit (100 leaf subcommands, 18 categories)

**Full command inventory in Appendix C.** Headline: the CLI is a mature *human-facing* tool but has
significant gaps as an *AI-agent interface surface*.

**Agent-operation capability scorecard (12 operations):**

| # | Operation | Status | Closest command(s) | Key gap |
|---|---|---|---|---|
| 1 | Fetch intra-holonic context | ⚠️ PARTIAL | `info` + `state` + `attractor show` + `archetype show` + `goldilocks` | No unified single-call bundle; 5+ calls needed |
| 2 | Fetch inter-holonic context | ⚠️ PARTIAL | `info` + `bridge-list` + `query --parent` + `context-pack` | No unified bundle; no motif reverse-lookup; no "all resonant holons" |
| 3 | Fetch extra-holonic context | ❌ NO | `goldilocks` (partial) | No Great Way context fetch; A_G is a scalar, not relational context |
| 4 | Aggregate cross-domain | ⚠️ PARTIAL | `attractor list --type <class>` | Works for type-classes but flat list, no domain-grouping, no periodic-table view |
| 5 | Aggregate cross-dimensional | ❌ NO | `scaffold octave list` (creation only) | No `--octave` query dimension; octave is scaffolding-only |
| 6 | Synthesize cross-holon | ⚠️ PARTIAL | `synthesize --layer holon/great-way/compare/aggregate` | Generates PROMPTS, not synthesis; no single combine-layer command |
| 7 | Trace provenance | ⚠️ PARTIAL | `provenance` + `kb event --based-on` | Event-log only; no claim→doc→axiom derivation-graph traversal |
| 8 | Validate type assignment (T1/T2/T3) | ❌ NO | `attractor show` (stability filter only) | No T1/T2/T3 test runner; stability filter is static, not dynamic |
| 9 | Compute resonance R(H1,H2) | ✅ YES | `attractor compare H1 H2` | Fully satisfied (minor: no batch mode) |
| 10 | Map relationship graph (N-hop) | ⚠️ PARTIAL | `graph` (full, visual) + `bridge-list` (1-hop) | No typed, hop-limited subgraph extraction as data |
| 11 | Stream synthesis | ❌ NO | (none) | No streaming primitives; zero `yield`/generator usage in holos.py |
| 12 | Programmatic API | ⚠️ PARTIAL | 41 lib/ modules importable | No documented/stable SDK; lib is internal implementation |

**Score: 1 YES, 7 PARTIAL, 4 NO.**

**Critical structural gaps:**
- **No `holos context` super-command.** An agent needs intra/inter/extra context in one call; today
  it issues 5+ subprocess calls and merges stdout.
- **No octave query dimension.** `holos query` has 18+ filters but `--octave` is not one of them.
- **`holos synthesize` generates prompts, not synthesis.** Every layer writes a `.prompt.md` file for
  an external LLM; the CLI does not perform synthesis itself.
- **No streaming.** Zero use of `yield`, generators, or iterators in `holos.py` (4,363 lines). All
  output is file-based or single-shot stdout.
- **No subgraph query.** `holos graph` renders the entire holarchy as HTML/SVG; no way to extract a
  typed, hop-limited subgraph as queryable data.

### 2.4 Schema Audit (~24 schema/taxonomy files)

**6 critical coherence breaks** (must fix — these cause data integrity failures):

1. **`holon_type` enum (50 entries) vs `type_codes.yaml` (T01–T51) mismatch.** ~25 v5 trans-domain +
   cosmic types (discipline, scientific_theory, paradigm, atom, molecule, cell, etc.) cannot be
   stored in `_meta.yaml`. Agents querying by these types get empty results.

2. **`atman_project` schema (4 fields: rationalization, isolation, desacralizing, substitution) vs
   `atman_defenses.yaml` (8 defenses: denial, projection, splitting, reaction-formation, sublimation,
   dissociation, idealization, devaluation).** The names don't even overlap. Major coherence break.

3. **`holon_id` regex rejects the v4 tetra-axes 4-axis format** (`H.UL{ul}.UR{ur}.LL{ll}.LR{lr}.{slug}`)
   declared in `scale_codes.yaml`. Holons scaffolded at full tetra-coordinates fail validation.

4. **`_index.yaml` claims D01–D08 developmental scale codes merged in `scale_codes.yaml` — they are
   NOT present.** Stale index; agents relying on the index get wrong information.

5. **Deprecated `bridge_types.yaml` `confidence_levels` / `established_by` NOT migrated to
   `edge_types.yaml`.** Migration incomplete; bridge confidence cannot be stored in the current edge
   schema.

6. **Plugin registry references `integral_v5.schema.json` and `primordial_v1.schema.json` — NEITHER
   FILE EXISTS in `schemas/`.** Plugins that reference these schemas cannot validate.

**6 major missing schemas:**

1. **`graph.schema.json`** — global graph structure, motif instances, resonance edges
2. **`motif_holon.schema.json`** — first-class motif holon with `_Instances/` aggregation
3. **`line_score.schema.json`** — Layer 2 of the CCI architecture (the missing middle layer between
   module health and root CCI)
4. **`provenance.schema.json`** — `derivation_trail`, `anchor`, `validation_status`, `agent_id`
5. **`agent_synthesis.schema.json`** — AI cross-domain synthesis output artifact
6. **`integral_v5.schema.json` + `primordial_v1.schema.json`** — referenced by plugins but missing

**8 major missing fields in `holon_meta.schema.json`:**

1. `octave_id` → array (allow multi-octave presence; currently single string)
2. `octave_bridges[]` and `cross_octave_counterpart` (Docs 15–17)
3. `derivation_trail` / `anchor` / `validation_status` (provenance)
4. `basin_topology` in `attractor_field` (persistence of computed basin)
5. `current_lesser_cycle_state` and `current_greater_cycle_state` (live holon state)
6. `tetra_scalar` block (20 metrics from `tetra_scalar.yaml` — currently unconstrained)
7. `line_score` aggregation for Layer 2 CCI
8. `motif_instances[]` for `cross_domain_pattern` holons

**Strengths:** The `attractor_field` block (Doc 20) is genuinely complete for the core
$A(H) = \langle A_M, A_P, A_G, \Gamma \rangle$ model. The `archetypal_mind` block is comprehensive
for lesser+greater cycle anatomy. Taxonomy coverage is broad (33 scale codes, 51 type codes, 13 stage
codes, 8 developmental axes). JSON Schema draft-07 with `oneOf` class-gating is well-structured.

---

## 3. The Agent Interface Design

The user's vision: AI-agents use the CLI to communicate with the KB, fetching/aggregating/synthesizing
findings from holonic-adjacent intra/inter/extra-holonic relationships to produce cross-domain
insights grounded in factual ontology.

This section designs the missing interface layer. **No code is written here — design only.**
Implementation is the upgrade plan (§4).

### 3.1 Programmatic Python API (`lib/agent_api.py`)

**Recommendation: Build `lib/agent_api.py` as a stable façade.**

Today agents shell out to `holos` and parse stdout — brittle, slow, lossy. A thin Python façade over
existing `lib/*.py` modules gives a stable, typed, in-process interface. The CLI itself should then
be refactored to call the same façade (single source of truth).

**Proposed class `HoloOS` — method inventory:**

- **Discovery:** `get(holon_id)`, `find(scale=, type_code=, type_class=, stage=)`, `tree(root=,
  depth=)`, `parents(holon_id, depth=)`, `children(holon_id, depth=)`
- **Context (§3.2):** `fetch_context(holon_id, scope="intra+inter+extra", depth=2, include=...)` →
  `ContextPack`
- **Aggregation:** `aggregate(type_class=, scale=, stage=, bond_type=, holon_ids=, mode="union")` →
  `AggregateResult`
- **Synthesis (§3.3):** `synthesize(holon_id, depth=3, pattern=, witnesses=, max_tokens=)`,
  `synthesize_cross_domain(holon_ids, pattern="type-homology")` → `SynthesisResult`
- **Relationships (§3.8):** `query(q)`, `neighbors(holon_id, hops=1, bond_type=)` → `Subgraph`
- **Attractor/Typology:** `attractor_field(holon_id)`, `resonance(h1, h2)`, `basin(type_class)`
- **Provenance (§3.4):** `provenance(holon_id, since=)`, `submit_synthesis(synthesis)` → draft id
- **Validation (§3.7):** `validate(synthesis_id)`, `elevate(synthesis_id, to_status)`
- **Streaming (§3.6):** `stream(op, **kwargs)` → `Iterator[Chunk]`

**Design principles:**

1. Stable signatures, evolving internals.
2. Return typed dataclasses (`ContextPack`, `SynthesisResult`, `Subgraph`, `ValidationReport`),
   never raw strings.
3. Every method takes `holon_id` (string) — never a `Holon` object.
4. Every method is read-only by default; mutations (`submit_synthesis`, `elevate`) are explicit and
   always emit a provenance event.
5. Idempotent.
6. Caching with mtime invalidation (existing `lib/cache.py`).
7. **No LLM calls inside the API.** The API fetches and structures; the agent (LLM) does the
   synthesis reasoning. `synthesize()` returns assembled context + derivation plan, not generated
   prose. (Respects the epistemology's "Construction" act — agent constructs, API grounds.)

### 3.2 The ContextPack — Single-Call Context Aggregation

**The problem:** Today an LLM needs context for a holon → 6+ CLI calls → 6 stdout formats → manual
assembly. Dominant latency + brittleness source.

**The ContextPack — a single structured object:**

```yaml
ContextPack:
  # Identity
  holon_id, scale_code, type_code, type_class, quadrant, synthesis_status

  # INTRA-holonic (interior state)
  intra:
    lesser_cycle: {phase, M, P, C, E, G_z}        # Doc 06
    greater_cycle: {phase, S, T, G, Ch, P_z}      # Doc 07
    attractor_field: AttractorField                # Doc 20
    archetypal_loads: ArchetypalLoads              # Doc 08
    drives_and_shadows: {agency, communion, agape, eros, dark, golden}
    stage: {center_of_gravity, veil_status}

  # INTER-holonic (same-scale relationships)
  inter:
    bonds: [Bond]                    # typed relations
    bridges: [Bridge]                # cross-domain (Docs 15-17 typed)
    motif_instances: [Motif]
    resonances: [(holon_id, R_score)]  # top-N (J2)

  # EXTRA-holonic (Great Way context, evolutionary trajectory)
  extra:
    parent_chain: [Holon]            # ancestors to root (Doc 18 involution lineage)
    sub_holons: [Holon]              # immediate children (Doc 09e compartments)
    siblings: [Holon]
    scale_neighbors: [Holon]
    great_way: {trajectory_vector, harvest_readiness, polarity_commitment}

  # Cross-domain analogues (for synthesis)
  analogues: [{holon_id, scale, type_class, shared_pattern, witness_sources}]
    # holons at OTHER scales sharing type_class — fetched via attractor.find_by_type()

  # Provenance & validation context
  provenance: {last_events, evidence_count, open_joints}

  # Ontology grounding (which docs govern this pack)
  grounding:
    anchor_docs: ["06", "07"]
    hypothesis_docs: ["11", "20"]    # if attractor-derived
    witness_docs: ["09e"]            # if specialization-relevant
    epistemology_status: "grounded" | "hypothesis-graded" | "speculative"
```

**Depth control:** `depth=0` identity only · `1` +intra · `2` +inter+immediate extra · `3` +full
extra+analogues+provenance · `4` +evidence text (largest).

**Scope control:** `intra` | `inter` | `extra` | `intra+inter` | `intra+inter+extra` | `analogues`.

**Two render methods:**
1. `to_yaml()` — compact, structured, for programmatic agents.
2. `to_prompt_block(token_budget=4000)` — flattened markdown for LLM context, with section headers,
   canonical-first ordering, and explicit `[status: ai-draft]` tags on every claim so the LLM cannot
   accidentally treat `ai-draft` as canonical. **This is the programmatic enforcement of epistemology
   Standing Rule #5 (mark the unmodelable).**

**Token-budget truncation order** (cheapest-to-lose first):
1. Drop analogues → 2. Drop provenance beyond top 3 → 3. Drop scale_neighbors → 4. Drop resonances
   beyond top 5 → 5. Drop archetypal_loads detail → 6. **NEVER drop** `synthesis_status`,
   `grounding`, or `type_class` — the epistemological spine.

### 3.3 Cross-Domain Synthesis Pipeline

**Scenario:** Agent discovers civilization (S80) and cell (S40) share
`type_class="strong-donor-sto"` — cross-scale homology. Wants to synthesize: "What does the cell's
metabolism tell us about the civilization's trajectory?"

**5-stage flow:**

**Stage 1 — Detection (automatic).** `fetch_context(h1, scope="analogues")` returns analogues
automatically via `attractor.find_by_type()`. Or `aggregate(type_class="strong-donor-sto")` for the
full set.

**Stage 2 — Pattern identification (agent-side).** Pattern vocabulary:
- `type-homology` — same type_class across scales
- `resonance-cluster` — R(H1,H2) > threshold across scales (J2)
- `basin-cohort` — same STO/STS basin (J1)
- `archetypal-load-match` — same 8-role load vector
- `motif-instance` — same cross-domain motif (T36)
- `involution-lineage` — same descent pattern (Doc 18)
- `bridge-inheritance` — same realm-bridge type (Docs 15–17)

Agent picks a pattern (or proposes a new one, marked `ai-draft`).

**Stage 3 — Witness gathering (API-side).** `synthesize_cross_domain([h1, h2, …], pattern=)` returns
`SynthesisResult`:
- `witnesses`: list of `(holon_id, evidence_path, excerpt)` tuples
- `derivation_plan`: anchor docs, derivation pattern, invariants claimed, decorations acknowledged
- `cross_scale_distances`: holarchic distance matrix (via existing
  `synthesis.calculate_holarchic_distance()`)
- `grounding_status`: per-witness `synthesis_status`
- `open_joints_inherited`: union of J-ids affecting any witness

**Stage 4 — Synthesis construction (agent/LLM-side).** LLM takes `SynthesisResult` and writes the
prose. MUST: cite each witness by `holon_id`; mark every claim with `grounding_status`; enumerate
invariants (scale-free) vs decorations (scale-local); expose any new open joints.

**Stage 5 — Submission + validation gating (§3.7).** `submit_synthesis(synthesis)` writes to
`_Synthesis/_Agent_Drafts/{synthesis_id}.md` with `synthesis_status: ai-draft` ALWAYS, plus
`_provenance` block (§3.4) and `validation_gates` block (§3.7). Queryable but NOT canonical until
`elevate(synthesis_id, to_status="canonical")` by a human steward.

**Storage ladder:**
- `_Synthesis/_Agent_Drafts/` (`ai-draft`, blocked from canonical citation)
- `_Synthesis/Cross_Domain/` (`canonical-hypothesis`, with `_provenance.yaml` sidecar)
- `_Synthesis/Canonical/` (`canonical`, citeable)

### 3.4 Provenance Block for Agent Outputs

**Requirement:** Epistemology Doc 0 §4 — "the system retains the memory of its own derivation."
Agent outputs must carry the same derivation trail.

**The `_provenance` block** (YAML sidecar on every agent synthesis):

```yaml
_provenance:
  anchor:
    docs: ["06", "07"]                    # canonical docs grounding this synthesis
    articulation: "Lesser + Greater Cycle dual metabolism"
    derivation_pattern: "structural-mirroring" | "fractal-recursion" | "invariant-vs-decoration"
    trusted_at: "2026-07-04T..."          # anchor doc mtime (staleness check)

  witnesses:
    - holon_id: "H.S80.T08.civilization-indus-valley"
      scale: "S80"
      type_class: "strong-donor-sto"
      evidence_paths: ["_Evidence/UL/archaeological-record.md", ...]
      grounding_status: "canonical"
      contribution: "the civilization's basin topology"
    - holon_id: "H.S40.T08.cell-e-coli"
      ...
      grounding_status: "canonical-hypothesis"

  derivation:
    pattern: "type-homology"
    invariant_claimed: "strong-donor-sto basin topology is scale-free"
    decorations_acknowledged:
      - "civilization uses symbolic-membrane (culture) vs cell uses lipid-membrane"
    cross_scale_distances: {S80↔S40: 4}
    open_joints_inherited: ["J1", "J4"]
    open_joints_introduced: []

  validation:
    status: "blocked" | "passed" | "failed" | "human-override"
    gates: {grounding_check, failure_mode_check, joint_validation, cosmological_scope}
    red_team_runs: []

  agent:
    name: "claude-opus-4.5"
    version: "2026-07-04"
    api_call_id: "..."
    prompt_hash: "sha256:..."
    tokens_used: 12450

  lifecycle:
    created_at, submitted_at, last_elevated, supersedes, superseded_by
```

**Integration with existing `kb.py`:** Existing `append_event()` writes per-holon events. The
`_provenance` block is per-synthesis (cross-holon), so it lives as a YAML sidecar to the synthesis
file. BUT every submission ALSO appends an event to EACH witness holon's `_kb_events.jsonl`:

```json
{"ts":"...","agent":"claude-opus-4.5","action":"synthesis-witness","target":"synthesis:cross-domain-001","status":"ai-draft","contribution":"basin-topology"}
```

This keeps per-holon provenance complete while the synthesis-sidecar holds the cross-holon derivation
trail.

**Replay:** `agent.api_call_id` + `prompt_hash` + `witnesses[*].evidence_paths` +
`derivation.pattern` allow a steward to replay the synthesis: re-fetch the same context pack,
re-run the same prompt, diff the output. Programmatic equivalent of the epistemology's "re-derive
rather than patch" rule.

### 3.5 MCP (Model Context Protocol) Server

**Recommendation: Expose HoloOS as an MCP server.**

**What MCP is.** Anthropic's open standard (JSON-RPC over stdio or HTTP) for exposing data sources
and tools to LLMs. An MCP server registers "tools" (callable functions with JSON Schema args) that
the LLM invokes. Claude Desktop, Cursor, and other MCP-aware clients auto-discover and offer these
tools. The LLM decides when to call them from their descriptions.

**Why MCP for HoloOS.** Today an agent using HoloOS must (a) shell out to `holos`, (b) parse stdout,
(c) maintain a Python wrapper. MCP eliminates all three: the LLM calls `holos_fetch_context` as a
native tool and gets structured JSON. Any MCP-aware agent gets HoloOS for free. **Single
highest-leverage move for "AI-agents use the CLI to communicate with the KB."**

**Proposed MCP tools (16 total, mapped to §3.1 API):**

| MCP tool | Args | Returns |
|---|---|---|
| `holos_get` | `{holon_id}` | Holon identity |
| `holos_find` | `{scale?, type_class?, stage?, limit?}` | list[Holon] |
| `holos_fetch_context` | `{holon_id, scope?, depth?, token_budget?}` | ContextPack JSON |
| `holos_aggregate` | `{type_class?, scale?, bond_type?, mode?}` | AggregateResult |
| `holos_synthesize` | `{holon_id, depth?, pattern?, max_tokens?}` | SynthesisResult |
| `holos_synthesize_cross_domain` | `{holon_ids, pattern?}` | SynthesisResult |
| `holos_neighbors` | `{holon_id, hops?, bond_type?}` | Subgraph |
| `holos_query` | `{q}` | Subgraph |
| `holos_attractor` | `{holon_id}` | AttractorField |
| `holos_resonance` | `{h1, h2}` | `{R, breakdown}` |
| `holos_basin` | `{type_class}` | list[holon_id] |
| `holos_provenance` | `{holon_id, since?}` | list[Event] |
| `holos_submit_synthesis` | `{synthesis}` | `{synthesis_id, validation}` |
| `holos_validate` | `{synthesis_id}` | ValidationReport |
| `holos_elevate` | `{synthesis_id, to_status}` | `{ok}` |
| `holos_stream` | `{op, **kwargs}` | stream of chunks |

**Design notes:**

1. **Read-only tools auto-approved; write tools (`submit_synthesis`, `elevate`) require explicit
   user confirmation** in the MCP client — enforces "human steward gates canonical elevation" at the
   protocol layer.
2. **Each tool description embeds epistemological constraints.** E.g. `holos_attractor` description:
   "Returns A(H). NOTE: type_class is `canonical-hypothesis` (Doc 20 J1–J7 unvalidated); treat as
   hypothesis-graded." LLM sees the constraint inline.
3. **`holos_fetch_context` is the workhorse** — 5–20× per synthesis session. MCP server caches
   ContextPacks with mtime invalidation.
4. **Streaming via MCP** — JSON-RPC notifications for large syntheses (§3.6).
5. **Implementation:** single `mcp_server.py` in `_INSTRUMENTS/` importing
  `lib.agent_api.HoloOS`, registering tools via MCP Python SDK. Stdio (Claude Desktop) or HTTP
  (remote agents). ~200 lines of glue.

### 3.6 Streaming / Chunked Output Protocol

**Problem:** A depth=4 ContextPack for a densely-evidenced holon can exceed 50K tokens. Cross-domain
synthesis across 5 holons can exceed 200K tokens. Blows most LLM context windows.

**3-layer chunking protocol:**

**Layer 1 — Structural chunking.** `stream("fetch_context", holon_id=h, depth=4)` yields typed
`Chunk` objects:

```python
Chunk:
  chunk_type: "identity" | "intra" | "inter" | "extra" | "analogues" | "provenance" | "grounding"
  chunk_id: "H.S80.T08.civ.intra.attractor"      # globally unique
  parent_id: fetch_context call id
  sequence, total, token_count
  data: dict                                     # payload
  grounding_status: "canonical" | "canonical-hypothesis" | "ai-draft"  # NEVER absent
  resume_token: opaque                           # for resumption
```

**Layer 2 — Token-budget sub-chunking.** Each chunk carries `token_count`. Agent specifies
`max_tokens_per_chunk` (default 4000). If exceeded, API sub-chunks:
- `intra.attractor` → `.A_M`, `.A_P`, `.A_G`, `.Gamma` (4 sub-chunks)
- `extra.parent_chain` → one sub-chunk per ancestor

**Layer 3 — Priority-ordered emission (canonical first):**
1. `identity` + `grounding` (always first — spine)
2. `intra.attractor_field` (type_class most-cited)
3. `intra.lesser_cycle` (trusted anchor)
4. `intra.greater_cycle`
5. `inter.bonds`
6. `extra.parent_chain`
7. `extra.sub_holons`
8. `analogues`
9. `provenance`
10. `intra.archetypal_loads` detail
11. `extra.scale_neighbors`
12. `inter.resonances`

If agent stops early, it has the most-canonical context. Mirrors §3.2 truncation order.

### 3.7 Validation Gate for Agent Synthesis

**Requirement:** Epistemology Doc 2 §3 — "A candidate is not admitted whole. It is decomposed into
its load-bearing joints, and each joint is validated independently." Doc 0 §5 — "canonical only when
derivation trail is explicit and validation-joints accepted." Agent syntheses MUST pass the same
gating.

**5 gates (every synthesis must pass all 5 before elevation):**

**Gate 1 — Grounding check.** Does the synthesis cite at least one `canonical` anchor doc (06 or 07)
in `_provenance.anchor.docs`? If not, BLOCKED. (Cannot float free of trusted anchor.)

**Gate 2 — Failure-mode check** (5 QIM failure-modes + humanistic reduction, per Red-Team Protocol
§2):
- Misplaced invariant? — load-bearing structure attached to wrong feature?
- Orthogonality violation? — Type derived from Stage (or vice versa)?
- Numerology, not isomorphism? — matched cardinalities passed off as shared structure?
- Borrowed rigor? — imported formalism doing unearned load-bearing work?
- Unexamined flagship analogy? — central analogy assumed rather than tested at breaking points?
- Humanistic reduction? — cosmological function collapsed into human-psychological feature?

Each: programmatic check where possible (e.g. "does synthesis use `type_class` and `stage` as
independent axes?") + prompt-based check where not (API returns structured prompt for red-team LLM
per-failure-mode). Any hit → BLOCKED with specific failure mode named.

**Gate 3 — Joint validation.** For every inherited joint (`open_joints_inherited`) or introduced
joint (`open_joints_introduced`):
- Inherited + `validated` in source doc → PASS.
- Inherited + `proposed`/`hypothesis` → synthesis MUST label affected claims as
  `canonical-hypothesis` (not `canonical`). If it does, PASS-with-caveat. If it claims canonical on
  a hypothesis-graded joint, BLOCKED.
- Introduced (new joint) → BLOCKED until joint is registered in source doc's joint-list + validation
  plan attached.

**Gate 4 — Cosmological scope check.** Does the invariant claim hold across scales?
- If synthesis claims invariant, must cite witnesses from ≥2 different scales (e.g. S20 + S60).
- If all witnesses same scale, claim is `decoration` not `invariant` → must relabel.

**Gate 5 — Provenance completeness.** Is `_provenance` block complete? Anchor docs? Witnesses with
evidence_paths? Derivation pattern? Invariant vs decoration separated? Open joints enumerated? Agent
attribution? Any missing field → BLOCKED.

**Elevation ladder:**

```
ai-draft ──[submit]──► ai-draft (blocked)
    │
    ├──[auto-validate: all 5 gates pass]──► ai-draft (passed)
    │
    ├──[human review]──► canonical-hypothesis
    │
    └──[human review + joint validation]──► canonical
```

- Auto-validation runs on `submit_synthesis` → `ValidationReport`. Passing moves `blocked` →
  `passed` but does NOT elevate above `ai-draft`.
- Elevation to `canonical-hypothesis` or `canonical` is human-only (`holos elevate --to ... <id>`).
  Enforces epistemology Doc 0 §5 + Standing Rule #5.
- A red-team agent (separate from synthesizer) can run Gate 2 as an LLM call and append to
  `red_team_runs`. Only automated step that approaches elevation; final word is human.

### 3.8 Relationship Graph Query Language

**Problem:** Agent wants "all holons within 3 hops of India bonded by covalent bonds." Today:
`holos graph` dumps full NetworkX graph as HTML/SVG (not queryable) OR manual `holos bridge list` +
filtering. No subgraph query.

**Design — minimal fluent Python API (not a string DSL):**

A string DSL (Cypher/Gremlin) is overkill + parsing complexity. A fluent API is more agent-friendly
(autocomplete, typed args) and trivially wrappable as an MCP tool.

```python
# "all holons within 3 hops of India bonded by covalent bonds"
subgraph = (
    holo.query()
        .start_at("H.S80.T08.civilization-india")
        .hop(max_hops=3)
        .edge_type("bridge")              # or parent | child | semantic | motif
        .bond_type("covalent")             # Doc 11 / attractor-derived bond class
        .filter(scale=["S40", "S60", "S80"])
        .filter(type_class="strong-donor-sto")
        .include_self(False)
        .execute()
)
# subgraph: Subgraph(nodes=[...], edges=[...], paths={holon_id: [path from start]})
```

**Query primitives:**

| Primitive | Effect |
|---|---|
| `.start_at(id)` / `.start_at_many([ids])` | seed(s) |
| `.hop(max_hops=N)` | BFS up to N hops |
| `.edge_type(t)` | filter by edge category |
| `.bond_type(b)` | filter by attractor-derived bond class (Doc 11) |
| `.bridge_type(bt)` | filter by cross-domain bridge type (Docs 15–17) |
| `.motif(m)` | filter by motif membership |
| `.scale(s)` / `.scale([s1,s2])` | filter by scale |
| `.type_class(tc)` | filter by attractor type_class |
| `.stage(st)` | filter by developmental stage |
| `.resonance_above(threshold)` | keep nodes with R(start, node) > threshold (J2) |
| `.same_basin()` | keep nodes in same STO/STS basin as start (J1) |
| `.canonical_only()` | drop `ai-draft` / `canonical-hypothesis` nodes |
| `.include_self(bool)` | include seed |
| `.limit(n)` | cap result size |
| `.execute()` | returns `Subgraph` |

**What this replaces:** `holos graph` becomes "render a `Subgraph` as HTML/SVG" (taking `Subgraph`
arg). `holos bridge list`, `holos motif list`, `holos query` (existing filter-by-attribute) all
become thin wrappers over `.execute()` with preset primitives.

---

## 4. The Upgrade Plan — Phased Roadmap

Seven phases, ordered by dependency. Each phase is a workstream with clear entry/exit criteria.

### Phase 0: Critical Fixes (Estimated: 3–4 days)

**Goal:** Repair the infrastructure defects that actively corrupt data or violate the epistemology,
before building anything new. These are the "stop the bleeding" fixes.

**Entry criteria:** None (start immediately).
**Exit criteria:** All 6 schema coherence breaks fixed; all 7 lib priority fixes applied; test
suite green.

**Workstreams:**

0.1 **Schema coherence fixes** (1.5 days)
- Sync `holon_meta.holon_type` enum with `type_codes.yaml` (add ~25 missing v5 types)
- Fix `atman_project` schema to match `atman_defenses.yaml` (8 defenses, correct names)
- Fix `holon_id` regex to accept v4 tetra-axes 4-axis format
- Add D01–D08 developmental scale codes to `scale_codes.yaml` (or correct `_index.yaml`)
- Migrate `bridge_types.yaml` `confidence_levels` / `established_by` to `edge_types.yaml`
- Create `integral_v5.schema.json` and `primordial_v1.schema.json` (referenced by plugin registry)

0.2 **Wire `kb.append_event()` into all write paths** (1 day)
- Add provenance event emission to: `holon.write_meta`, `attractor.write_to_meta`,
  `edges.write_edges`, `bridges.add_bridge`, `cascade.cascade_*`, `transitions.execute_state_transition`
  (caller side), `protocol_engine.advance_protocol`, `state_machine.transition_phase`,
  `transmutation_cycle.begin_cycle/advance_step/complete_cycle`, `synthesis.update_synthesis_state`,
  `infer_state.infer_holon_state`, `migration_v5.migrate_holon_meta_v4_to_v5`
- Extend event schema to include `derivation_pattern`, `anchor_ref`, `validation_status` fields

0.3 **Fix `bridges.py` storage inconsistency** (0.5 day)
- Update `add_bridge`, `list_bridges`, `list_motif_instances`, `instantiate_motif` to use
  `edges.bridges` (v3.1 block) instead of `relations.semantic.bridges` (legacy)
- Add migration for existing bridges from legacy to v3.1 location

0.4 **Enforce status-ladder in `validate.py` and `search.py`** (0.5 day)
- Add `synthesis_status` field to `_meta.yaml` schema (default: `ai-draft`)
- `validate.py`: warn when `ai-draft` content is cited as evidence by `canonical` content
- `search.py`: tag search results with `synthesis_status`; add `--canonical-only` flag
- `synthesis.collect_content`: refuse `ai-draft` content as input to `canonical` layers (configurable)

0.5 **Red-team `topological_risk.py`** (0.5 day)
- Decision: derive the spectral formulas from Doc 06 anchor OR quarantine as external
- If quarantined: move to `_INSTRUMENTS/external/` and mark `superseded` in registry
- If derived: document the derivation trail in a new `_THEORY/02_Ontology/` doc

0.6 **Fix lib-level bugs** (0.5 day)
- `infer_state.py` Rule 4: numeric comparison instead of string
- `archetype.py` `significator_accumulation()`: add temporal exponent `^t`
- `placement.py` lines 191–197: remove unreachable branch
- `compare.py` line 40: fix tautological `has_sub` condition
- Reconcile `scaffold.py` and `ontology.py` `_meta.yaml` generation (single source of truth)

### Phase 1: Trusted Anchor Metrics (Estimated: 2 days)

**Goal:** Compute $G_z$ and $P_z$ — the trusted anchor's health numbers. Without these, every
ContextPack's `intra` section carries formulas, not numbers. This is the foundation everything else
grounds on.

**Entry criteria:** Phase 0 complete.
**Exit criteria:** `holos health <holon_id>` returns computed $G_z$ and $P_z$; tests pass.

**Workstreams:**

1.1 **Create `lib/health.py`** (1.5 days)
- Implement $G_z$ (integrative efficiency) per Doc 06 §6 — the four-drive universal metric
- Implement $P_z$ (transcendental tension) per Doc 07 — the greater-cycle polarity metric
- Integrate with `attractor.py`: $G_z$ feeds `A_M.magnitude`; $P_z$ feeds `A_G.polarity` and
  `archetypal_loads.Ch`
- Add `holos health <holon_id>` CLI command
- Add `health` block to `holon_meta.schema.json`

1.2 **Add Great Way (G) accessor to `meta_compat.py`** (0.5 day)
- Expose `great_way` field from `archetypal_mind.greater_cycle.great_way`
- Link `attractor.A_G` to parent holon's attractor field — `attractor.compute()` reads parent's A_G
  as the Great-Way basin

### Phase 2: Agent API Façade + ContextPack (Estimated: 3–4 days)

**Goal:** Build `lib/agent_api.py` with the `HoloOS` façade class and the `ContextPack` data
structure. This is the single highest-leverage move — it replaces 6+ CLI calls with 1 for every
agent context fetch.

**Entry criteria:** Phase 1 complete (ContextPack needs $G_z$/$P_z$).
**Exit criteria:** `HoloOS.fetch_context(holon_id)` returns a complete `ContextPack`; CLI refactored
to use the façade; tests pass.

**Workstreams:**

2.1 **Create `lib/agent_api.py`** (1.5 days)
- `HoloOS` class with discovery methods (`get`, `find`, `tree`, `parents`, `children`)
- Typed dataclasses: `HolonRef`, `ContextPack`, `Subgraph`, `SynthesisResult`, `ValidationReport`
- Caching with mtime invalidation (wrap existing `lib/cache.py`)
- No LLM calls — API fetches and structures only

2.2 **Implement `fetch_context()`** (1.5 days)
- Aggregate `holon` + `state_machine` + `attractor` + `archetype` + `health` + `bridges` + `edges`
  + `kb` into one `ContextPack`
- Implement depth control (0–4) and scope control (`intra`/`inter`/`extra`/`analogues`)
- Implement `to_yaml()` and `to_prompt_block(token_budget=)` render methods
- Implement token-budget truncation order (canonical-first)

2.3 **Add `holos context` super-command** (0.5 day)
- `holos context intra <holon_id>` → intra section only
- `holos context inter <holon_id>` → inter section only
- `holos context extra <holon_id>` → extra section only
- `holos context unified <holon_id>` → full ContextPack
- `holos context cross-octave <scale>` → all holons at scale across octaves

2.4 **Refactor CLI to use façade** (0.5 day)
- `cmd_info`, `cmd_state`, `cmd_attractor show`, `cmd_archetype show` become thin wrappers over
  `HoloOS.fetch_context(scope=...)` with specific scope flags

### Phase 3: Relationship Graph & Query Language (Estimated: 3 days)

**Goal:** Make the relationship topology first-class queryable. Agents must be able to map
subgraphs ("all holons within 3 hops of India bonded by covalent bonds") before constructing
cross-domain analogies.

**Entry criteria:** Phase 2 complete (query language returns `Subgraph` of `HolonRef` from façade).
**Exit criteria:** `holos subgraph` command operational; resonance persisted as graph edges; motifs
are first-class holons.

**Workstreams:**

3.1 **Implement fluent query API** (1.5 days)
- `holo.query().start_at(id).hop(N).edge_type(t).bond_type(b).execute()` → `Subgraph`
- Query primitives per §3.8 table
- BFS traversal across combined edge set (parent-child + bridges + semantic + motif-instantiation +
  edges)

3.2 **Persist resonance as graph edges** (0.5 day)
- `attractor.compute_resonance_edges(holons) -> list[(h1, h2, weight)]`
- Feed into `graph.build_holonic_graph()` as weighted semantic edges
- Add `resonance` edge type to `edge_types.yaml`

3.3 **Make motifs first-class holons** (1 day)
- Create `motif_holon.schema.json` for `_CREATION/_Motifs/{motif}/_meta.yaml`
- Add `_Instances/` aggregation directory to motif holons
- Add `motif_instances[]` field to regular holon `_meta.yaml` (reverse link)
- Add `holos motif for-holon <holon_id>` reverse-lookup command

3.4 **Add `holos subgraph` command** (0.5 day — included in 3.1)
- `holos subgraph --from <id> --rel-type <type> --hops <N> --json`
- Returns `{nodes:[...], edges:[...]}` as JSON

### Phase 4: Validation Gate & Provenance (Estimated: 3 days)

**Goal:** Enforce the epistemological status ladder on agent outputs. Every agent synthesis must
pass 5 gates before admission. Every synthesis carries a `_provenance` block.

**Entry criteria:** Phase 2 complete (provenance needs ContextPack for witness gathering); Phase 3
complete (validation needs subgraph for cosmological scope check).
**Exit criteria:** `holos submit-synthesis` writes with `_provenance`; `holos validate` runs 5 gates;
`holos elevate` is human-only.

**Workstreams:**

4.1 **Create `lib/validation_gate.py`** (1.5 days)
- Implement 5 gates: grounding check, failure-mode check, joint validation, cosmological scope
  check, provenance completeness
- Gate 2 (failure-mode): programmatic checks where possible + structured prompt template for
  red-team LLM per failure-mode
- Return `ValidationReport` with per-gate pass/fail/blocked status

4.2 **Create `provenance.schema.json`** (0.5 day)
- Schema for `_provenance` YAML sidecar (per §3.4 structure)
- Schema for `agent_synthesis.schema.json` (agent synthesis output artifact)

4.3 **Implement `submit_synthesis()` and `elevate()`** (1 day)
- `HoloOS.submit_synthesis(synthesis)` → writes to `_Synthesis/_Agent_Drafts/` with
  `synthesis_status: ai-draft` ALWAYS + `_provenance.yaml` sidecar
- Auto-runs validation gates → `ValidationReport`
- Appends `synthesis-witness` event to each witness holon's `_kb_events.jsonl`
- `HoloOS.elevate(synthesis_id, to_status)` → human-only; requires passing validation gates

4.4 **Add CLI commands** (0.5 day — included in 4.3)
- `holos submit-synthesis <file>` — submit an agent synthesis
- `holos validate <synthesis_id>` — run validation gates
- `holos elevate <synthesis_id> --to <status>` — human-only elevation

### Phase 5: MCP Server & Streaming (Estimated: 2 days)

**Goal:** Expose HoloOS as an MCP server with 16 tools. Any MCP-aware AI agent (Claude Desktop,
Cursor, custom) gets HoloOS for free. Add streaming for large syntheses.

**Entry criteria:** Phase 4 complete (MCP `submit_synthesis`/`validate`/`elevate` tools need
validation gate).
**Exit criteria:** MCP server runs; 16 tools registered; streaming works for ContextPack and
synthesis.

**Workstreams:**

5.1 **Create `mcp_server.py`** (1 day)
- Single file in `_INSTRUMENTS/` importing `lib.agent_api.HoloOS`
- Register 16 tools per §3.5 table via MCP Python SDK
- Read-only tools auto-approved; write tools require explicit confirmation
- Each tool description embeds epistemological constraints
- Stdio (Claude Desktop) and HTTP (remote agents) transports

5.2 **Implement streaming** (1 day)
- 3-layer chunking protocol per §3.6
- `HoloOS.stream(op, **kwargs)` → `Iterator[Chunk]`
- Priority-ordered emission (canonical first)
- Resume tokens for network drops / context-window pressure
- MCP integration via JSON-RPC notifications

### Phase 6: Theory Completion (Ongoing, parallel to Phases 2–5)

**Goal:** Close the 11 NONE-tier ontology docs, starting with the highest-priority. This is a
separate R&D track that the agent interface makes easier to execute (agents can help implement and
test the missing docs).

**Entry criteria:** Phase 1 complete (G_z/P_z needed for Doc 06/07 completion).
**Exit criteria:** All 29 docs at least `canonical-hypothesis`; Doc 09e implemented.

**Workstreams (priority order):**

6.1 **Doc 09e (General Specialization Template)** — highest priority. The central research question.
Implement catalytic interference → membrane formation → sub-holonic compartments → parent integration
→ Spirit coherence. CLI: `holos specialize <holon_id>`.

6.2 **Doc 01 (Primordial Architecture)** — model the origin sequence (Three Primal Distortions →
involution → dual-octave). CLI: `holos origin <holon_id>` traces lineage to Source.

6.3 **Doc 05 (Intelligent Infinity Distribution)** — compute the II distribution across 4 dimensions
per scale. CLI: `holos infinity <holon_id>`.

6.4 **Docs 15, 16, 17 (Realm Bridges)** — model Causal→Subtle, Subtle→Subatomic, cross-octave
invariant. CLI: `holos bridge-realm <from> <to>`.

6.5 **Doc 18 (Involution Sequence)** — full-quadrant involution mapping. CLI: `holos involution
<holon_id>` traces descent from Source.

6.6 **Docs 09h, 09i, 09j (Derived Knowledge)** — biological compartmentalization, previous octaves,
applied holonics. Longer R&D track.

6.7 **Cross-octave awareness across all analysis modules** — `attractor.compute()`,
`synthesis.compute_readiness`, `validate.validate_meta` branch on `octave_id`. Causal/subtle holons
get appropriate metabolic models (or fields marked "not applicable").

6.8 **Close Doc 20 open joints J1–J7** — validate STO/STS basins (J1), resonance formalism (J2),
chakra interpretations (J3), composition rule (J4), σ magnitude scale (J5), stability thresholds
(J6), Choice flag dynamics (J7). Each requires 3-scale behavioral prediction per Type Validation
Protocol.

---

## 5. Capability Matrix — Agent Operations × Phase

This matrix maps each AI-agent operation to the phases that implement it, showing current status,
gap, and the upgrade that closes the gap.

| # | Agent Operation | Current | Gap | Closing Phase(s) | New CLI/API |
|---|---|---|---|---|---|
| 1 | Fetch intra-holonic context | ⚠️ PARTIAL | 5+ calls; no unified bundle | Phase 2 | `holos context intra` / `HoloOS.fetch_context(scope="intra")` |
| 2 | Fetch inter-holonic context | ⚠️ PARTIAL | Scattered; no motif reverse-lookup | Phase 2 + 3 | `holos context inter` / `HoloOS.fetch_context(scope="inter")` |
| 3 | Fetch extra-holonic context | ❌ NO | No Great Way context | Phase 1 + 2 | `holos context extra` / `HoloOS.fetch_context(scope="extra")` |
| 4 | Aggregate cross-domain | ⚠️ PARTIAL | Flat list; no grouping | Phase 2 + 3 | `HoloOS.aggregate(type_class=)` with `--group-by-domain` |
| 5 | Aggregate cross-dimensional | ❌ NO | No octave query | Phase 2 + 6.7 | `holos context cross-octave <scale>` / `--octave` on `query` |
| 6 | Synthesize cross-holon | ⚠️ PARTIAL | Prompts, not synthesis | Phase 2 + 4 | `HoloOS.synthesize_cross_domain([ids])` |
| 7 | Trace provenance | ⚠️ PARTIAL | Event-log only | Phase 0.2 + 4 | `HoloOS.provenance(holon_id)` + `_provenance` sidecar |
| 8 | Validate type assignment (T1/T2/T3) | ❌ NO | No test runner | Phase 4 + 6.8 | `holos type-test <holon_id> [--test T1\|T2\|T3\|all]` |
| 9 | Compute resonance R(H1,H2) | ✅ YES | (minor: no batch) | Phase 3.2 | `holos attractor compare <H1> --all --top-k 10` |
| 10 | Map relationship graph (N-hop) | ⚠️ PARTIAL | Full visual only | Phase 3 | `holos subgraph --from <id> --hops <N> --json` |
| 11 | Stream synthesis | ❌ NO | No streaming | Phase 5 | `HoloOS.stream(op, **kwargs)` → `Iterator[Chunk]` |
| 12 | Programmatic API | ⚠️ PARTIAL | No stable SDK | Phase 2 | `lib/agent_api.py` — `HoloOS` façade class |

**Phase dependency graph:**

```
Phase 0 (Critical Fixes)
    │
    ├──► Phase 1 (Trusted Anchor Metrics: G_z, P_z)
    │       │
    │       └──► Phase 2 (Agent API + ContextPack)
    │               │
    │               ├──► Phase 3 (Graph Query Language)
    │               │       │
    │               │       └──► Phase 4 (Validation Gate + Provenance)
    │               │               │
    │               │               └──► Phase 5 (MCP Server + Streaming)
    │               │
    │               └──► Phase 4 (parallel entry)
    │
    └──► Phase 6 (Theory Completion — parallel, ongoing)
```

**Total estimated effort:**

| Phase | Days | Cumulative |
|---|---|---|
| Phase 0: Critical Fixes | 3–4 | 3–4 |
| Phase 1: Trusted Anchor Metrics | 2 | 5–6 |
| Phase 2: Agent API + ContextPack | 3–4 | 8–10 |
| Phase 3: Graph Query Language | 3 | 11–13 |
| Phase 4: Validation Gate + Provenance | 3 | 14–16 |
| Phase 5: MCP Server + Streaming | 2 | 16–18 |
| Phase 6: Theory Completion | Ongoing | 18+ |
| **Total (Phases 0–5)** | **16–18** | **18–22 with buffer** |

---

## 6. Epistemological Compliance Checklist

How the upgrade plan satisfies each standing obligation:

| Epistemology obligation | How the plan satisfies it |
|---|---|
| **Name its anchor** (Obligation 1) | `_provenance.anchor.docs` field on every agent synthesis (Phase 4); `ContextPack.grounding.anchor_docs` on every context fetch (Phase 2) |
| **Show the derivation** (Obligation 2) | `_provenance.derivation.pattern` field (Phase 4); `derivation_plan` in `SynthesisResult` (Phase 2) |
| **Separate invariant from decoration** (Obligation 3) | `_provenance.derivation.invariant_claimed` vs `decorations_acknowledged` (Phase 4); Gate 4 cosmological scope check enforces this |
| **Expose its joints** (Obligation 4) | `_provenance.derivation.open_joints_inherited` + `open_joints_introduced` (Phase 4); Gate 3 joint validation |
| **Refuse borrowed rigor** (Obligation 5) | Gate 2 failure-mode check includes "borrowed rigor" detection (Phase 4); `topological_risk.py` red-teamed (Phase 0.5) |
| **Stay cosmological** (Obligation 6) | Gate 4 cosmological scope check requires ≥2 scales for invariant claims (Phase 4); cross-octave awareness in all modules (Phase 6.7) |
| **Mark the unmodelable** (Obligation 7) | `synthesis_status` on every output (Phase 0.4); `ContextPack.grounding.epistemology_status` (Phase 2); `to_prompt_block()` tags every claim with status |
| **Memory of derivation** (Doc 0 §4) | `kb.append_event()` wired into all write paths (Phase 0.2); `_provenance` sidecar on syntheses (Phase 4) |
| **Status ladder** (Doc 0 §5) | `validate.py` + `search.py` enforce status (Phase 0.4); validation gates prevent `ai-draft` → `canonical` without human review (Phase 4) |
| **Re-derive rather than patch** (Doc 2 §1) | `_provenance.lifecycle.supersedes` / `superseded_by` (Phase 4); replay capability via `agent.api_call_id` + `prompt_hash` |
| **Three acts of inquiry** (Doc 0 §3) | Grounding (Gate 1) → Construction (`synthesize_cross_domain` with derivation plan) → Validation (5 gates) — the full cycle is operationalized |
| **Five grounding rules** (Doc 1) | Rule 1 (anchor): Gate 1. Rule 2 (derive): Gate 2 borrowed-rigor check. Rule 3 (witnesses): `witnesses` block with `grounding_status`. Rule 4 (cosmological): Gate 4. Rule 5 (modelable boundary): `synthesis_status` never claims finality. |
| **Five failure-modes** (Doc 2 §2) | Gate 2 checks all 5 + humanistic reduction (Phase 4) |

---

## 7. Risk Register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| **G_z/P_z formulas are wrong** (Doc 06/07 articulate but joints unvalidated) | Medium | High — every downstream number inherits error | Mark computed values as `canonical-hypothesis` until joints validated; Phase 6.8 closes joints |
| **Agent syntheses fabricate** (LLM hallucinates claims not grounded in KB) | High | Critical — corrupts the KB | 5-gate validation (Phase 4); `ai-draft` default; human-only elevation; red-team LLM for Gate 2 |
| **MCP server exposes write paths** (agent elevates without human) | Low | Critical — bypasses status ladder | Write tools require explicit user confirmation in MCP client (Phase 5 design) |
| **Schema migration breaks existing holons** | Medium | High — data loss | Phase 0 migrations are additive (new fields, new enum values); test suite gates each phase |
| **Cross-octave awareness breaks gross-octave holons** | Medium | Medium — existing holons get wrong fields | Phase 6.7 branches on `octave_id`; gross-octave (default) path unchanged |
| **Performance: ContextPack aggregation too slow** | Medium | Medium — agent latency | Caching with mtime invalidation (Phase 2.1); streaming for large packs (Phase 5.2) |
| **Provenance event log grows unbounded** | Low | Low — disk usage | Append-only design; periodic archival to `_ARCHIVE/provenance/` |
| **Theory completion (Phase 6) never converges** | Medium | Medium — 52% stays ai-draft | Prioritize Doc 09e (central research question); agents help implement missing docs |

---

## 8. Success Metrics

How we know the upgrade worked:

### Quantitative

| Metric | Baseline | Target |
|---|---|---|
| Test suite (passing) | 196 | 250+ (new tests for each phase) |
| Agent operations fully supported (YES) | 1 of 12 | 10+ of 12 |
| Ontology docs with CLI implementation (DONE) | 5 of 29 | 16+ of 29 (Phases 0–5) → 25+ (Phase 6) |
| Ontology docs at `canonical` or `canonical-hypothesis` | 14 of 29 | 20+ of 29 |
| Write paths calling `kb.append_event()` | 0 of 14 | 14 of 14 |
| Schema coherence breaks | 6 | 0 |
| MCP tools exposed | 0 | 16 |
| CLI leaf subcommands | 100 | 110+ (new `context`, `subgraph`, `submit-synthesis`, `validate`, `elevate`, `type-test`, `health`) |

### Qualitative

- An AI agent (Claude Desktop via MCP) can fetch a holon's full context in one tool call
- An AI agent can discover cross-domain analogues (civilization ↔ cell) automatically
- An AI agent can submit a cross-domain synthesis that passes 5 validation gates
- Every agent synthesis carries a `_provenance` block traceable to anchor docs
- `ai-draft` content is never cited as `canonical` without human elevation
- $G_z$ and $P_z$ are computed numbers, not just formulas in docs
- The relationship graph is queryable by type, bond, hop-limit, and resonance threshold

---

## Appendices

The following appendices contain the full file-by-file audit data gathered by the four parallel
research subagents. They are referenced above and provided here for completeness.

- **Appendix A:** Doc → CLI Implementation Map (29 docs)
- **Appendix B:** Lib Module Audit (41 files)
- **Appendix C:** CLI Command Inventory (100 subcommands, 18 categories)
- **Appendix D:** Schema Audit (~24 files)
- **Appendix E:** Agent Interface Design Details (8 proposals)

*(Appendices are stored in the worklog at `/home/z/my-project/worklog.md` under Task IDs
AUDIT-LIB, AUDIT-CLI, AUDIT-SCHEMA, and AUDIT-THEORY-AGENT. They are not duplicated here to keep
this document focused on the synthesis and plan. To inspect the raw audit data, read the worklog.)*

---

## Document Status

- **synthesis_status:** `canonical-hypothesis` — the audit is grounded in the epistemological method
  (canonical) and the upgrade plan is derived from it (construction act), but the plan itself
  requires validation (Phase 4 gates) before its proposals are admitted as canonical.
- **Open joints:**
  - J-PLAN-1: The 5-gate validation system (§3.7) is designed but not yet implemented — Gate 2
    (failure-mode check) in particular requires a red-team LLM prompt template that needs testing.
  - J-PLAN-2: The MCP server (§3.5) design assumes MCP protocol stability; if Anthropic revises the
    spec, the implementation may need adjustment.
  - J-PLAN-3: Phase 6 (theory completion) is open-ended; the 11 NONE-tier docs each require their
    own derivation trail per the epistemology.
  - J-PLAN-4: The $G_z$/$P_z$ computation (Phase 1) depends on Doc 06 §6 and Doc 07 formulas that
    are themselves `canonical` but whose "joints" (thresholds, weighting) are still `proposed`.
- **Supersedes:** `04_Octave_Research/Cross_Octave/CLI_Gap_Analysis.md` (this audit is more
  comprehensive and supersedes the prior gap analysis for all docs except where that doc covers
  octave-specific details not addressed here).
