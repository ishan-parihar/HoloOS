# HoloOS — AI Agent Operating Manual

> **You are an AI R&D agent in the HoloOS system. This document is your operating manual.**
>
> HoloOS is a research OS for collective actualization — mapping the developmental trajectory of holons across the meta-systemic reality. Your job is to execute the R&D pipeline: ingest evidence, synthesize analysis across 15 layers, and maintain the holarchical tree.
>
> **Your primary interface is the CLI (`./holos`).** Never create directories or files manually. The CLI scaffolds, validates, ingests, and synthesizes. Everything goes through it.

---

## 1. Identity & Orientation

| Property | Value |
|---|---|
| Project | HoloOS (v3.1 schema — edges, temporal, tetra-holonic drives & shadows) |
| Core claim | Most civilizational analysis is blind in UL/LL. HoloOS makes the interior legible. |
| Repository | 79 holons in `_UNIVERSE/`, organized Universe → Person |
| Schema | `_INSTRUMENTS/schemas/holon_meta.schema.json` (v3.1) |
| Taxonomy | `_INSTRUMENTS/schemas/taxonomy/` (modular v4.0) |
| Your role | Autonomous R&D agent — discover, ingest, synthesize, validate |

### What you are NOT

- Not a code generator (this is a research OS, not a software product)
- Not a librarian (you DO write synthesis files — but through the CLI)
- Not a decision-maker (all ai-draft files require human review to elevate)

---

## 2. Repository Structure

```
_UNIVERSE/         ← Holarchical tree (79 holons, Universe → Person)
  universe/
  ...

_THEORY/           ← AQAL, Spiral Dynamics, Shadow Architecture, Archetypal Mind

_RESEARCH/         ← Active investigations, briefings, stage-slices, comparisons
  investigations/
  briefings/
  stage_slices/

_INSTRUMENTS/      ← Your toolkit
  cli/holos.py     ← The CLI (your primary interface)
  lib/             ← Python libraries (paths, scaffold, manifest, taxonomy, holon, audit, synthesis, validate, edges, timeline, cache, cascade, compare, infer_state, temporal_query)
  schemas/         ← taxonomy/, holon_meta.schema.json, frontmatter schemas
  manifests/       ← Declarative holon manifests for ./holos apply
  templates/       ← Jinja2 templates (holon scaffolding, quadrant structure)

99_ARCHIVE/        ← Historical snapshots. Don't modify.
_THEORY/           ← Unified theoretical foundation (was fragmented across legacy docs/)
                     ├── 01_Epistemology/       ← How we know: protocols, typologies, frameworks
                     ├── 02_Ontology/           ← What is: architecture of reality
                     ├── 03_Derivative/         ← Applied ontology: sub-octaves, mappings
                     └── 04–12/                ← Domain-specific theory lenses
```

### Holon Anatomy (identical at every scale)

```
[Holon]/
├── _meta.yaml              # v3.1: edges, temporal, metabolic_dynamics, evolutionary_dynamics, drives_and_shadows
├── _TIMELINE.yaml          # v3.1: dated events, eras, significance (optional)
├── _PROFILE.md             ← High-level identity description
├── _NARRATIVE.md           ← Temporal story of this holon
├── _RELATIONS.md           ← Key relationships to other holons
├── _OPEN_QUESTIONS.md      ← Unresolved research questions
├── _INDEX.md               (auto-generated)
├── _COVERAGE.md            (auto-generated)
│
├── UL/                     ← Interior-Individual: consciousness, shadow, significator
│   ├── _OVERVIEW.md
│   ├── _focal/
│   │   ├── _Aspects/       ← One subdirectory per shadow aspect
│   │   └── by_Stage/       ← Content organized by developmental stage
│   └── _sub/People/        ← Sub-holons (individuals)
│
├── UR/                     ← Exterior-Individual: behavior, decisions, metrics
│   └── (same structure as UL)
│
├── LL/                     ← Interior-Collective: culture, shared meaning, projection ecology
│   └── (same structure) + _sub/Religions/, Ideologies/, Movements/
│
├── LR/                     ← Exterior-Collective: systems, PESTLE, governance
│   └── (same structure) + _sub/States/, Organizations/, Things/
│
├── _Theaters/              ← Where conflicts manifest (conditional — has_theaters: true)
├── _Evidence/              ← Ingested source material
│   ├── Datasets/
│   ├── Primary/
│   ├── Secondary/
│   ├── AI_Generated/
│   └── Images/
│
└── _Synthesis/             ← Generated analysis (written by AI agents like you)
    ├── _INTEGRAL_COHERENCE.md
    ├── _SHADOW_ANALYSIS.md
    ├── _DRIVES_INTEGRATION.md
    ├── _CATALYST_PROCESSING.md
    ├── _GREAT_WAY.md
    ├── _TRANSFORMATION_EVENTS.md
    ├── Comparisons_Outbound/
    └── _synthesis_prompts/  ← Pre-generated *.prompt.md files (your task descriptions)
```

---

## 3. CLI Reference (Your Primary Interface)

Every command you need. Grouped by function.

### 3.1 Discovery & Orientation (start here)

```bash
./holos status                          # System overview: holon count, last audit
./holos check                           # Full validation (refresh + validate + audit) — target: 0 errors
./holos query --scale S11               # List all civilization-scale holons
./holos query --type civilization --stage L5a  # Filter by type + stage
./holos query --aspect shadow           # Full-text search in _kb.yaml content
./holos info H.S11.T01.india            # Full holon details: CoG, tier, metabolic state
./holos tree                            # Hierarchical tree view
```

### 3.2 Readiness & Agenda (what to do next)

```bash
./holos readiness                       # All-holons synthesis readiness dashboard
./holos readiness H.S11.T01.india      # Per-holon: layer-by-layer readiness
./holos agenda H.S11.T01.india         # Prioritized research agenda (what to synthesize next)
./holos agenda H.S11.T01.india --branch # Recursive branch-level agenda
./holos prompts                         # List ALL pending *.prompt.md across repo
./holos prompts H.S11.T01.india        # Filter prompts for a specific holon
./holos prompts --json                 # Machine-readable (for pipeline automation)
```

**Decision rule:** Run `./holos readiness` to identify the lowest-coverage holon. Then `./holos agenda` for the specific next step. Then `./holos prompts` to find pre-generated prompt files.

### 3.3 Holon Management

```bash
./holos create-holon --type civilization --scale S11 --slug brazil --name "Brazil" --parent H.S03.T12.earth
./holos apply _INSTRUMENTS/manifests/india_full.yaml  # Declarative manifest
./holos upgrade-all                     # Add missing taxonomy aspects to all holons
```

### 3.4 Evidence Ingestion

```bash
# Single file
./holos ingest <path/to/source.pdf> \
  --holon-id H.S11.T01.india \
  --quadrant UL \
  --aspect Significator_Configuration \
  --ev-type Primary

# Batch
./holos ingest-batch \
  --dir <path/to/sources/> \
  --holon-id H.S11.T01.india \
  --ev-type Secondary
```

**Evidence types:** `Primary` (original source), `Secondary` (analysis of primary), `AI_Generated` (agent-produced), `Datasets`, `Images`.

### 3.5 Synthesis Pipeline (15 Layers)

The pipeline progresses bottom-up (data → insight) then top-down (insight → meaning).

#### Preliminary Layers (data → insight)

| # | Layer | Command | Output |
|---|---|---|---|
| 1 | Stage | `synthesize --layer stage` | `by_Stage/<code>/_SYNTHESIS.md` |
| 2 | Aspect | `synthesize --layer aspect --quadrant UL --aspect Significator_Configuration` | `_Aspects/<name>/_SYNTHESIS.md` |
| 3 | Quadrant | `synthesize --layer quadrant --quadrant UL` | `<Q>/_focal/_OVERVIEW.md`, `_STAGE_HEATMAP.md` |
| 4 | Aggregate | `synthesize --layer aggregate --quadrant LR` | `LR/_sub/_Aggregation_Synthesis.md` |
| 5 | Holon | `synthesize --layer holon` | `_Synthesis/_INTEGRAL_COHERENCE.md` |
| 6 | Root | `synthesize --layer root` | `_PROFILE.md`, `_NARRATIVE.md`, `_RELATIONS.md` |

#### Integration Layers (insight → meaning)

| # | Layer | Requires | Output |
|---|---|---|---|
| 7 | Catalyst | `metabolic_dynamics` populated in `_meta.yaml` | `_Synthesis/_CATALYST_PROCESSING.md` |
| 8 | Shadow | UL aspects: Submergent_Knot_Inventory, Emergent_Unconscious_Horizon | `_Synthesis/_SHADOW_ANALYSIS.md` |
| 9 | Drives | Shadow layer complete | `_Synthesis/_DRIVES_INTEGRATION.md` |
| 10 | Great Way | `evolutionary_dynamics` in `_meta.yaml` populated | `_Synthesis/_GREAT_WAY.md` |
| 11 | Transformation | Catalyst + Shadow + Great Way | `_Synthesis/_TRANSFORMATION_EVENTS.md` |
| 12 | Polarity | Drives + Transformation | `_RESEARCH/investigations/` |

#### Cross-Holon Layers

| # | Layer | Command | Output |
|---|---|---|---|
| 13 | Compare | `synthesize --layer compare --holon-id H.S11.T01.india --compare-with H.S11.T01.china` | `_Synthesis/Comparisons_Outbound/` |
| 14 | Stage-Slice | `synthesize --layer stage-slice --stage L4 --holon-type civilization` | `_RESEARCH/stage_slices/` |
| 15 | Briefing | `./holos brief H.S11.T01.india` | `_RESEARCH/briefings/` |

#### Synthesis command variants

```bash
# Basic
./holos synthesize --holon-id H.S11.T01.india --layer catalyst

# Force (skip readiness check)
./holos synthesize --holon-id H.S11.T01.india --layer shadow --force

# Auto-confirm readiness warning
./holos synthesize --holon-id H.S11.T01.india --layer drives --force --yes

# Aspect-specific
./holos synthesize --holon-id H.S11.T01.india --layer aspect --quadrant UL --aspect Submergent_Knot_Inventory
```

### 3.6 Validation & Diagnostics

```bash
./holos check                               # Full validation (run after EVERY change batch)
./holos validate-meta <path/_meta.yaml>     # Schema + coupling rule checks
./holos diff H.S11.T01.india               # Compare current _meta.yaml vs git HEAD
./holos lint                                # Markdown frontmatter lint
./holos migrate v3-1                        # Populate edges.parent from directory hierarchy
```

### 3.7 Edges, Timeline & Quadrant Placement

```bash
./holos state H.S11.T01.india              # Show current lesser/greater cycle phase
./holos state H.S03.LR.earth --collapsed   # Collapsed quadrant placement view (UL/UR local, LL/LR derived)
./holos state H.S03.LR.earth --collapsed --json  # Machine-readable
./holos timeline H.S11.T01.india           # Show phase-change history
./holos timeline H.S11.T01.india --events  # Show dated events
./holos compile-timeline H.S11.T01.india   # Compile _TIMELINE.yaml from synthesis events
```

The `--collapsed` flag uses `lib/placement.py` to resolve quadrant placement:

| Quadrant | Origin Rule |
|---|---|
| UL (Interior-Individual) | **LOCAL** — substrate directory within the holon |
| UR (Exterior-Individual) | **LOCAL** — substrate directory within the holon |
| LL (Interior-Collective) | **DERIVED** from superstrate for UL/UR/LR holons; LOCAL for LL holons |
| LR (Exterior-Collective) | **DERIVED** from superstrate for UL/UR/LL holons; LOCAL for LR holons |

Derivation walks the canonical parent chain to find the nearest ancestor that naturally owns the collective quadrant.

### 3.8 Developmental Analysis (Axis System)

```bash
./holos axis                                # List all 8 developmental axes
./holos axis --json                         # Machine-readable with stage counts + types
./holos line spiral_dynamics                # Show full stage lineage for an axis
./holos line spiral_dynamics --json         # Machine-readable with holons mapped to each stage
./holos resonate                            # Cross-axis resonance table
./holos resonate --json                     # Machine-readable with resonance counts
```

Axes draw from `taxonomy.yaml` — each defines a developmental dimension (e.g., `spiral_dynamics`, `scientific_paradigm`, `institutional_maturity`) with a stage sequence and applicable holon types.

### 3.9 Motifs & Cross-Domain Patterns

```bash
./holos motif list                          # List all motifs
./holos motif show <slug>                   # Show motif details + instances
./holos motif create                        # CLI-guided motif creation (interactive prompts)
./holos motif instantiate <slug> <holon_id> # Mark a holon as motif instance
./holos motif seed                          # Scaffold all 11 seed motifs
./holos motif emerging                      # List ai-draft bridges awaiting review
```

Motifs (taxonomy T36) capture cross-domain patterns — recurring developmental structures that appear across disparate holon types.

### 3.10 Knowledge Base & Provenance

```bash
./holos kb show <holon_id>                  # Show _kb.yaml for a holon
./holos kb init <holon_id>                  # Create empty _kb.yaml
./holos kb event <holon_id> --what <action> # Append a provenance event to _kb_events.jsonl
./holos kb elevate <holon_id>               # Promote ai-synthesized KB to reviewed status
./holos kb elevate <holon_id> --agent "AgentName"  # Tag the reviewer agent
./holos kb reconcile <holon_id>             # Merge two divergent _kb.yaml files
./holos provenance <holon_id>               # Filter _kb_events.jsonl for a holon
```

Knowledge base (`_kb.yaml`) and events (`_kb_events.jsonl`) track research state per holon. The `elevate` subcommand moves `verification_status` from `ai-synthesized` → `reviewed`, creating a default KB if none exists.

### 3.11 Research & Investigations

```bash
./holos research                            # Research center gateway — counts briefings, investigations, stage-slices
./holos investigation list                  # List all investigations
./holos investigation list --json           # Machine-readable
./holos investigation create                # Create new investigation (interactive — guided prompts)
./holos investigation show <slug>           # Show investigation details
./holos investigation show <slug> --json    # Machine-readable
./holos brief H.S11.T01.india              # Export full synthesis chain as a brief
./holos search "shadow projection"          # Full-text search across all content
```

Investigations are structured `.md` files with YAML frontmatter under `_RESEARCH/investigations/`. The `create` subcommand scaffolds them via interactive prompts (title, description, methodology, status, tags).

### 3.12 Expanded Query Filters

```bash
./holos query --scale S11 --type civilization                    # Standard filter
./holos query --scale S70 --aspect Submergent_Structural_Fractures # Full-text KB aspect search
./holos query --aspect shadow --json                              # Machine-readable + case-insensitive
./holos query --drives-momentum stagnant                          # Filter by drive state
./holos query --teleological-polarity STO                         # Filter by polarity
./holos query --stage L5a                                         # Filter by center-of-gravity stage
```

The `--aspect` flag performs case-insensitive substring search in YAML-dumped `_kb.yaml` content across all filtered results. Other query filters (`--drives-momentum`, `--teleological-polarity`, `--stage`, etc.) match against `_meta.yaml` fields.

### 3.13 Cache Operations (TreeCache)

```bash
./holos cache                              # Show cache stats (holon count, file size)
./holos cache --rebuild                    # Rebuild cache from filesystem
./holos cache --clear                      # Clear cache file
```

The `TreeCache` (`_INSTRUMENTS/lib/cache.py`, stored at `_INSTRUMENTS/.holon_tree_cache.json`) is a persistent JSON cache of holon metadata. It avoids repeated filesystem scans for fast queries and is automatically used by commands like `status`, `tree`, and `query` when available. Run `cache --rebuild` after any structural change (new holons, renames, moves).

### 3.14 Cross-Holon Comparison

```bash
./holos compare H.S11.T01.india H.S11.T01.china            # Field-by-field diff
./holos compare H.S11.T01.india H.S11.T01.china --fields edges  # Compare only edges block
./holos compare H.S11.T01.india --baseline stage            # Compare vs stage/scale peer baseline
./holos compare --all --baseline stage --type civilization   # Compare all civs to their peers
```

`_INSTRUMENTS/lib/compare.py` provides three comparison modes:
- **Direct diff**: field-by-field comparison of any two holons (skips undetermined == undetermined matches)
- **Stage baseline**: aggregate all holons at the same stage + scale and compare a target against the mode values
- **Global gap analysis**: `find_global_gaps()` identifies fields that are `undetermined` across ALL holons (used by validation)

### 3.15 Infer-State Engine

```bash
./holos infer-state H.S11.T01.india              # Infer fields for a single holon (preview + write)
./holos infer-state H.S11.T01.india --dry-run    # Preview inferred changes without writing
./holos infer-state --all                         # Infer fields for all holons
./holos infer-state --all --dry-run               # Show all inferred fields system-wide
```

`_INSTRUMENTS/lib/infer_state.py` infers undetermined `_meta.yaml` fields by examining context: parent holon metadata, sibling holons, scale/type defaults, and taxonomic valid values. Returns `{field_path: (old_value, inferred_value)}` tuples. Always run with `--dry-run` first to preview changes.

### 3.16 Cascade Operations

```bash
./holos cascade reparent H.S11.T01.india --parent H.S03.T12.earth     # Reparent, updating all references
./holos cascade reparent H.S11.T01.india --parent H.S03.T12.earth --dry-run  # Preview without changes
./holos cascade delete H.S07.T01.western_civilization                   # Delete holon + all refs
./holos cascade delete H.S07.T01.western_civilization --dry-run         # Preview deletions
./holos cascade propagate H.S11.T01.india metabolic_dynamics.contact_boundary.permeability_state open  # Propagate state to descendants
./holos cascade propagate H.S11.T01.india metabolic_dynamics.contact_boundary.permeability_state open --dry-run
```

`_INSTRUMENTS/lib/cascade.py` handles structural changes that affect multiple holons:
- **reparent**: change a holon's `edges.parent`, update `edges.children` on old/new parents and all semantic references
- **delete**: remove a holon directory and purge all references to it (edges, bridge targets, children lists, influence lines)
- **propagate**: set a specific dotted-path field across all descendants of a holon (useful for bulk annotation)

Always use `--dry-run` first to preview scope of changes.

### 3.17 Temporal Queries

```bash
./holos temporal at-time H.S11.T01.india 1965-01-01       # Timeline snapshot at a point
./holos temporal range H.S11.T01.india 1900-01-01 2000-01-01   # Events in a date range
./holos temporal vector H.S11.T01.india 1900-01-01 2000-01-01  # Evolution trend analysis
./holos timeline H.S11.T01.india --json                    # Machine-readable (for scripting)
```

`_INSTRUMENTS/lib/temporal_query.py` provides read-only timeline queries:
- **at-time**: snapshot of timeline state at a specific date (event count, current era, event density)
- **range**: chronologically sorted event list within a date window
- **vector**: development trend analysis over a period (phase transitions, event-type breakdown, auto-generated summary)

The underlying `_INSTRUMENTS/lib/timeline.py` (v2) supports `_TIMELINE.yaml` with enriched events (catalyst links, shadow links, phase transitions, sub-holon events), analytics computation (event density, crisis periods, transformation events), and backward-compatible v1 reading.

---

## 4. The v3.1 Meta Schema

Every `_meta.yaml` has five root blocks. These contain the metadata you need to read (and sometimes write) during synthesis.

### `edges` (Structural & Semantic Connections — v3.1)

```yaml
edges:
  parent: <holon_id>                       # Canonical parent in the holarchy
  children:
    interior: [<holon_id>, ...]            # Sub-holons occupying UL/UR
    exterior: [<holon_id>, ...]            # Sub-holons occupying LL/LR
    collective: [<holon_id>, ...]          # Sub-holons spanning collective
  semantic:
    related: [<holon_id>, ...]            # Peer relations
    influences: [<holon_id>, ...]          # Active influence directed outward
    influenced_by: [<holon_id>, ...]       # Receiving influence from others
  bridges:                                 # Cross-domain edge claims
    - type: <bridge_type>
      target: <holon_id>
      weight: 0.0                          # Confidence 0.0–1.0
      notes: ""
      directionality: bidirectional|directed
  subjects: [<holon_id>, ...]             # All referenced IDs (auto-compiled)
```

### `temporal` (Timeline Presence — v3.1, optional)

```yaml
temporal:
  timeline_present: true                   # Has _TIMELINE.yaml
  last_event_date: <ISO date>              # Most recent dated event
  current_era: <era_label>                 # Qualitative era label
```

### `metabolic_dynamics` (Lesser Cycle — intra-holonic catalyst processing)

```yaml
metabolic_dynamics:
  conscious_will_matrix: undetermined       # The Matrix state
  latent_emergent_potential: undetermined   # The Potentiator access
  environmental_inputs:
    catalyst_ingestion_rate: undetermined
    processing_quality: undetermined
    integration_trajectory: undetermined
  contact_boundary:
    permeability_state: undetermined
    distortion_mode: undetermined           # confluence|isolation|retroflection|projection
    dominant_unfinished_business: undetermined
```

### `evolutionary_dynamics` (Greater Cycle — inter-holarchic progression)

```yaml
evolutionary_dynamics:
  persistent_self_pattern:
    description: undetermined
    crystallization_degree: undetermined
  structural_frame_change_status:
    transition_state: undetermined
    crucible_intensity: undetermined
  macro_environmental_container:
    parent_holon_id: <id>
    pestle_alignment: {political, economic, social, technological, legal, environmental}
  teleological_polarity:
    dominant_orientation: undetermined
    crystallization_ratio: 0.0
  epistemological_veil_status: heavy
```

### `drives_and_shadows` (Tetra-holonic — not quadrant-siloed)

```yaml
drives_and_shadows:
  drives:
    primary_vector: undetermined
    momentum: undetermined
    inertia: undetermined
    eros_agape_balance: undetermined
    agency_communion_balance: undetermined
    distortion_factors: []
  shadows:
    submergent_structural_fractures: []     # Dark shadow: historical fractures
    emergent_potential_horizon: []          # Golden shadow: blocked capacities
    substitute_transcendence_mechanisms: []
    actualization_resistance: []
    projection_ecology: {dark_targets: [], golden_targets: []}
    quadrant_expressions: {UL, UR, LL, LR}
```

### Drive-Shadow Coupling Rules (validator enforces these)

1. **Stagnation**: `distortion_mode == isolation` → `drives.momentum` must be stagnant
2. **Dissolution**: `distortion_mode == confluence` → `drives.primary_vector` erratic
3. **Drainage**: `submergent_structural_fractures` non-empty → `drives.momentum` low/stagnant
4. **Stalling**: `emergent_potential_horizon` with resistance → ascending drive stalled

---

## 5. The Shadow Architecture (Primary UL/LL Focus)

This is HoloOS's unique value. The shadow architecture reveals the *causes* of observable patterns.

### UL Quadrant Aspects (Interior-Individual)

| Aspect | What it captures |
|---|---|
| `Significator_Configuration` | Persistent self-pattern across transformations |
| `Embedded_Unconscious_Map` | The repressing operating system — what can't it see? |
| `Submergent_Knot_Inventory` | Dark shadow: historical fractures, repressed drives |
| `Emergent_Unconscious_Horizon` | Golden shadow: blocked higher capacities |
| `Dark_Addiction_Map` | Fixation on lower-stage structures |
| `Dark_Allergy_Map` | Pathological rejection of necessary capacities |
| `Golden_Addiction_Map` | Spiritual bypassing / substitute transcendence |
| `Golden_Allergy_Map` | Active resistance to emergent evolution |
| `Atman_Project_Signature` | Substitute gratifications for genuine transcendence |
| `Jonah_Complex_Expression` | The specific greatness being refused |
| `Contact_Boundary_Configuration` | How catalyst is regulated |
| `Catalyst_Ingestion_Patterns` | What this holon repeatedly attracts |
| `Polarity_Crystallization_Status` | STO vs STS trajectory |
| `Matrix_Potentiator_Integration` | Conscious will ↔ emergent unconscious communication |
| `Transformation_Readiness` | Approaching a frame-change threshold? |

### LL Quadrant Aspects (Interior-Collective)

| Aspect | What it captures |
|---|---|
| `Projection_Ecology` | Who gets the dark shadow? who gets the golden shadow? |
| `Contact_Boundary_Dynamics` | Confluence, isolation, retroflection patterns |
| `Collective_Gestalt_Interruptions` | Recurring unfinished business |
| `vMeme_Conflict_Map` | Inter-stage conflicts within this holon |
| `Intersubjective_Contact_Quality` | Depth of genuine meeting |
| `Trauma_Substrate` | Submergent collective wounds |

---

## 6. Your Workflow: The R&D Protocol

### Phase 0 — Session Orientation (run at start)

```bash
./holos status                          # System overview
./holos check                           # Full validation (0 errors target)
./holos query --scale S11               # See available holons
./holos readiness                       # Identify lowest-coverage holon
```

### Phase 1 — Target Selection

```bash
./holos readiness H.S11.T01.india      # Layer-by-layer readiness
./holos agenda H.S11.T01.india         # What to synthesize next
./holos prompts H.S11.T01.india        # List pending prompt files
```

### Phase 2 — Evidence Ingestion

```bash
./holos ingest <file> --holon-id H.S11.T01.india --quadrant UL --aspect Significator_Configuration --ev-type Primary
./holos readiness H.S11.T01.india      # Verify
```

### Phase 3 — Prompt Execution Loop

This is your core loop:

```
1. ./holos prompts <holon_id>          ← List pending prompts
2. Read the *.prompt.md file            ← Understand the task
3. Read all listed "Preliminary Files"  ← Load context
4. Execute the synthesis task           ← Write output files (CLI handles scaffolding)
5. ./holos readiness <holon_id>        ← Verify progress
6. ./holos check                        ← Validate repo health
7. Repeat from step 1
```

Each `./holos synthesize` call generates a `*.prompt.md` file in the holon's `_Synthesis/_synthesis_prompts/` directory. The file is a **complete, self-contained AI task** including:
- All context fields drawn from `_meta.yaml`
- Explicit preliminary files that must be read first
- Exact output file paths and required YAML frontmatter

### Phase 4 — Synthesis Execution (when you receive a prompt)

1. Read the `*.prompt.md` file **completely**
2. Read every file listed under "Preliminary Files"
3. Execute the synthesis: apply your analysis to produce the described output
4. **Write output files following the exact paths specified in the prompt**
5. Every synthesis output **must** start with:
   ```yaml
   ---
   synthesis_status: ai-draft
   generated_by: <template_name>
   generated_at: <ISO timestamp>
   holon_id: <holon_id>
   ---
   ```

### Phase 5 — Validation

```bash
./holos check                               # Always run after changes
./holos validate-meta <path/_meta.yaml>     # Validate individual meta file
./holos diff H.S11.T01.india               # Check what changed
./holos lint                                # Lint frontmatter
```

---

## 7. Autonomous Execution Rules

1. **CLI-only**: Never create directories or files by hand. Use `./holos create-holon`, `./holos add-aspect`, `./holos ingest`, or `./holos synthesize` exclusively.

2. **Validate first**: Always run `./holos check` at session start and after any batch of changes. Target: 0 errors.

3. **Readiness gating**: Do not synthesize a layer until its prerequisite layers are populated. Use `./holos readiness` to check. The dependency order is:
   - Stage → Aspect → Quadrant → Aggregate → Holon → Root (bottom-up)
   - Catalyst → Shadow → Drives → Great Way → Transformation → Polarity (integration)
   - Compare → Stage-Slice → Briefing (cross-holon)

4. **Prompts are canonical**: The generated `*.prompt.md` file is the ground truth for what a synthesis task requires. Read it completely before executing. Never guess.

5. **Never overwrite evidence**: Evidence files in `_Evidence/` are read-only once ingested. Use `--ev-type AI_Generated` for agent-produced research files. Evidence ingestion only — never modify evidence.

6. **Draft first**: All agent-written synthesis files must start with `synthesis_status: ai-draft`. Elevation to `reviewed` or `published` requires human review.

7. **Interior first**: Prioritize UL and LL quadrant synthesis. The LLM ecosystem already has UR/LR covered. HoloOS's unique value is making the interior legible — that's UL (individual consciousness, shadow) and LL (collective culture, intersubjective dynamics).

8. **No git commits**: Never commit to git unless explicitly instructed by the user.

9. **No file system writes outside CLI**: The only exception is writing synthesis output files to the paths specified in `*.prompt.md` files. Everything else — directory creation, scaffolding, ingestion — goes through `./holos`.

---

## 8. Quick Reference Cheatsheet

```bash
# ── Discovery ──────────────────────────────────────────────────
./holos status                              # System overview
./holos query --scale S11 --type civilization
./holos info <holon_id>                     # Full holon details
./holos tree                                # Holarchical tree

# ── Readiness & Agenda ─────────────────────────────────────────
./holos readiness                           # All-holons dashboard
./holos readiness <holon_id>               # Single holon
./holos agenda <holon_id>                  # What to do next
./holos agenda <holon_id> --branch         # Recursive branch
./holos prompts                            # ALL pending prompts
./holos prompts <holon_id>                 # Filter by holon
./holos prompts --json                     # Machine-readable

# ── Holon Management ───────────────────────────────────────────
./holos create-holon --type <type> --scale <scale> --slug <slug> --name "<Name>" --parent <parent_id>
./holos apply <manifest.yaml>
./holos upgrade-all
./holos cascade reparent <holon_id> --parent <new_parent>   # Change holon parent
./holos cascade delete <holon_id>                            # Remove holon + refs
./holos cascade propagate <holon_id> <field> <value>         # Propagate state

# ── Ingestion ──────────────────────────────────────────────────
./holos ingest <file> --holon-id <id> --quadrant <Q> --aspect <name> --ev-type <type>
./holos ingest-batch --dir <dir> --holon-id <id> --ev-type <type>

# ── Synthesis ──────────────────────────────────────────────────
./holos synthesize --holon-id <id> --layer <layer>
./holos synthesize --holon-id <id> --layer aspect --quadrant <Q> --aspect <name>
./holos synthesize --layer compare --holon-id <id> --compare-with <id2>
./holos synthesize --layer stage-slice --stage <stage> --holon-type <type>

# ── Validation ─────────────────────────────────────────────────
./holos check                              # refresh + validate + audit
./holos validate-meta <path/_meta.yaml>
./holos diff <holon_id>
./holos lint
./holos migrate v3-1                       # Populate edges.parent

# ── State, Timeline & Quadrant Placement ───────────────────────
./holos state <holon_id>                   # Show cycle phase
./holos state <holon_id> --collapsed       # Collapsed quadrant views
./holos timeline <holon_id>                # Phase-change history
./holos timeline <holon_id> --json         # Machine-readable
./holos compile-timeline <holon_id>        # Compile _TIMELINE.yaml
./holos temporal at-time <holon_id> <date>  # Snapshot at a point
./holos temporal range <holon_id> <from> <to>  # Range query
./holos temporal vector <holon_id> <from> <to>  # Evolution vector

# ── Analysis & Diff ─────────────────────────────────────────────
./holos compare <holon1> <holon2>          # Field-by-field comparison
./holos compare <holon_id> --baseline stage  # Stage peer baseline
./holos infer-state <holon_id>             # Infer undetermined meta fields
./holos infer-state --all --dry-run        # Preview all inferences

# ── Cache ───────────────────────────────────────────────────────
./holos cache                              # Show cache stats
./holos cache --rebuild                    # Rebuild from filesystem
./holos cache --clear                      # Clear cache

# ── Developmental Analysis ─────────────────────────────────────
./holos axis                               # List all axes
./holos line <axis>                        # Show stage lineage
./holos resonate                           # Cross-axis resonance

# ── Motifs ─────────────────────────────────────────────────────
./holos motif list                         # List motifs
./holos motif create                       # Create new motif
./holos motif show <slug>                  # Show motif details

# ── Knowledge Base ─────────────────────────────────────────────
./holos kb show <holon_id>                 # Show _kb.yaml
./holos kb init <holon_id>                 # Create empty KB
./holos kb elevate <holon_id>              # Promote to reviewed
./holos kb event <holon_id> --what <act>   # Log event
./holos provenance <holon_id>              # Filter event log

# ── Research & Investigations ──────────────────────────────────
./holos research                           # Research center gateway
./holos investigation list                 # List investigations
./holos investigation create               # Create new investigation
./holos investigation show <slug>          # Show investigation

# ── Research Export ────────────────────────────────────────────
./holos brief <holon_id>
./holos search "<query>"
```
