# HoloOS — Agent Memory

## Project Identity
**Name**: HoloOS (formerly CivilizationOS)
**Purpose**: Research OS for collective actualization — mapping the developmental trajectory of holons across the meta-systemic reality, and synthesizing strategies for collective evolution that would not be possible without integral, multi-scale, interior-exterior analysis.

**Core claim**: Most civilizational analysis is blind in two quadrants (UL/LL). HoloOS makes the interior legible.

**Schema version**: 3.0 (systems-theoretic, tetra-holonic drives & shadows)

## Repo Structure
```
_UNIVERSE/         ← Holarchical tree (68+ holons, Universe → Person)
_THEORY/           ← AQAL, Spiral Dynamics, Shadow Architecture, Archetypal Mind
_RESEARCH/         ← Active investigations, briefings, stage-slices, comparisons
_INSTRUMENTS/      ← CLI (./holos), lib/, schemas/, manifests/, templates/
99_ARCHIVE/        ← Historical snapshots, migration artifacts, dry-run outputs
docs/              ← Architecture docs, specs, audit reports
```

## Holon Anatomy (identical at every scale)
```
[Holon]/
├── _meta.yaml              # v3.0: metabolic_dynamics, evolutionary_dynamics, drives_and_shadows
├── _PROFILE.md, _NARRATIVE.md, _RELATIONS.md, _OPEN_QUESTIONS.md
├── _INDEX.md, _COVERAGE.md (auto-gen)
├── UL/  ← _OVERVIEW.md + _focal/[_Aspects/, by_Stage/] + _sub/People/
├── UR/  ← same structure
├── LL/  ← same structure + _sub/[Religions/, Ideologies/, Movements/...]
├── LR/  ← same structure + _sub/[States/, Organizations/, Things/...]
├── _Theaters/  (conditional — has_theaters: true in taxonomy)
├── _Evidence/[Datasets/, Primary/, Secondary/, AI_Generated/, Images/]
└── _Synthesis/[_INTEGRAL_COHERENCE.md, _SHADOW_ANALYSIS.md, _DRIVES_INTEGRATION.md,
                _CATALYST_PROCESSING.md, _GREAT_WAY.md, _TRANSFORMATION_EVENTS.md,
                _synthesis_prompts/]
```

## Key Navigation

| To find... | Go to... |
|---|---|
| Holarchical tree | `_UNIVERSE/` |
| A civilization's interior | `_UNIVERSE/.../india/UL/_focal/_Aspects/` |
| Shadow architecture (aspect) | `_UNIVERSE/.../india/UL/_focal/_Aspects/Submergent_Knot_Inventory/` |
| Drives + shadow (meta) | `_UNIVERSE/.../india/_meta.yaml` → `drives_and_shadows` |
| Lesser Cycle (metabolic) | `_meta.yaml` → `metabolic_dynamics` |
| Greater Cycle (evolutionary) | `_meta.yaml` → `evolutionary_dynamics` |
| A civilization's culture map | `_UNIVERSE/.../india/LL/_focal/_Aspects/vMeme_Map/` |
| A person's Significator | `_UNIVERSE/.../modi/_meta.yaml` → `evolutionary_dynamics.persistent_self_pattern` |
| Active research | `_RESEARCH/investigations/` |
| Synthesis prompts | `[holon]/_Synthesis/_synthesis_prompts/` |
| Taxonomy (all typologies) | `_INSTRUMENTS/schemas/taxonomy.yaml` |
| Schema (v3.0) | `_INSTRUMENTS/schemas/holon_meta_v3.schema.json` |
| Theory | `_THEORY/` |

## Critical Commands

```bash
# Core research loop
./holos check                          # Validate all holons (0 errors target)
./holos readiness                      # All-holons synthesis dashboard
./holos readiness H.S11.T01.india      # Single holon readiness
./holos agenda H.S11.T01.india         # Prioritized research agenda
./holos agenda H.S11.T01.india --branch # Recursive branch-level agenda

# Synthesis (9 legacy + 6 new v3.0 layers)
./holos synthesize --holon-id H.S11.T01.india --layer aspect --quadrant UL --aspect Significator_Configuration
./holos synthesize --holon-id H.S11.T01.india --layer quadrant --quadrant UL
./holos synthesize --holon-id H.S11.T01.india --layer shadow --force    # v3.0
./holos synthesize --holon-id H.S11.T01.india --layer drives --force    # v3.0
./holos synthesize --holon-id H.S11.T01.india --layer catalyst --force  # v3.0
./holos synthesize --holon-id H.S11.T01.india --layer great-way --force # v3.0
./holos synthesize --holon-id H.S11.T01.india --layer transformation --force # v3.0
./holos synthesize --holon-id H.S11.T01.india --layer polarity --force  # v3.0
./holos synthesize --layer compare --holon-id H.S11.T01.india --compare-with H.S11.T01.china

# Evidence ingestion
./holos ingest <file> --holon-id <id> --quadrant UL --aspect Significator_Configuration
./holos ingest-batch --dir <dir> --holon-id <id> --ev-type Primary  # v3.0

# Validation & diagnostics
./holos validate-meta <path/to/_meta.yaml>  # v3.0: schema + coupling rule checks
./holos diff H.S11.T01.india                # v3.0: compare vs git HEAD
./holos validate                            # structural validation
./holos lint                                # markdown frontmatter lint

# Maintenance
./holos upgrade-all                    # Add new taxonomy aspects to all holons
./holos brief H.S11.T01.india          # Export research brief
./holos search "shadow projection"     # Full-text search across all content
```

## v3.0 Meta Schema — Root Blocks

Every `_meta.yaml` now has three new root-level blocks:

```yaml
metabolic_dynamics:          # Lesser Cycle — intra-holonic catalyst processing
  conscious_will_matrix: undetermined       # Was: matrix_state
  latent_emergent_potential: undetermined   # Was: potentiator_access
  environmental_inputs:
    catalyst_ingestion_rate: undetermined
    processing_quality: undetermined
    integration_trajectory: undetermined
  contact_boundary:
    permeability_state: undetermined
    distortion_mode: undetermined           # confluence|isolation|retroflection|projection
    dominant_unfinished_business: undetermined

evolutionary_dynamics:       # Greater Cycle — inter-holarchic progression
  persistent_self_pattern:                  # Was: significator (string)
    description: undetermined
    crystallization_degree: undetermined
  structural_frame_change_status:           # Was: transformation_phase
    transition_state: undetermined
    crucible_intensity: undetermined
  macro_environmental_container:            # Was: great_way
    parent_holon_id: <id>
    pestle_alignment: {political, economic, social, technological, legal, environmental}
  teleological_polarity:                    # Was: choice_polarity
    dominant_orientation: undetermined
    crystallization_ratio: 0.0
  epistemological_veil_status: heavy        # Was: veil_status

drives_and_shadows:          # Tetra-holonic (not quadrant-siloed)
  drives:
    primary_vector: undetermined
    momentum: undetermined
    inertia: undetermined
    eros_agape_balance: undetermined
    agency_communion_balance: undetermined
    distortion_factors: []
  shadows:
    submergent_structural_fractures: []     # Was: submergent_knots
    emergent_potential_horizon: []          # Was: emergent_horizon
    substitute_transcendence_mechanisms: []
    actualization_resistance: []
    projection_ecology: {dark_targets: [], golden_targets: []}
    quadrant_expressions: {UL, UR, LL, LR}
```

## Drive-Shadow Coupling (Diagnostic Enforcement)

The validator enforces 4 logical coupling rules:
1. **Stagnation**: `distortion_mode == isolation` → `drives.momentum` must be stagnant
2. **Dissolution**: `distortion_mode == confluence` → `drives.primary_vector` erratic
3. **Drainage**: `submergent_structural_fractures` non-empty → `drives.momentum` low/stagnant
4. **Stalling**: `emergent_potential_horizon` with resistance → ascending drive stalled

## The Shadow Architecture (Primary UL/LL Focus)

Every holon's UL quadrant aspects include:
- `Significator_Configuration` — persistent self-pattern across transformations
- `Embedded_Unconscious_Map` — the repressing operating system (what can't it see?)
- `Submergent_Knot_Inventory` — dark shadow: historical fractures, repressed drives
- `Emergent_Unconscious_Horizon` — golden shadow: blocked higher capacities
- `Dark_Addiction_Map` — fixation on lower-stage structures
- `Dark_Allergy_Map` — pathological rejection of necessary capacities
- `Golden_Addiction_Map` — spiritual bypassing / substitute transcendence
- `Golden_Allergy_Map` — active resistance to emergent evolution
- `Atman_Project_Signature` — substitute gratifications for genuine transcendence
- `Jonah_Complex_Expression` — the specific greatness being refused
- `Contact_Boundary_Configuration` — how catalyst is regulated
- `Catalyst_Ingestion_Patterns` — what this holon repeatedly attracts
- `Polarity_Crystallization_Status` — service-to-others vs service-to-self trajectory
- `Matrix_Potentiator_Integration` — conscious will ↔ emergent unconscious communication
- `Transformation_Readiness` — approaching a frame-change threshold?

Every holon's LL quadrant aspects include:
- `Projection_Ecology` — who gets the dark shadow? who gets the golden shadow?
- `Contact_Boundary_Dynamics` — confluence, isolation, retroflection patterns
- `Collective_Gestalt_Interruptions` — recurring unfinished business
- `vMeme_Conflict_Map` — inter-stage conflicts within this holon
- `Intersubjective_Contact_Quality` — depth of genuine meeting
- `Trauma_Substrate` — submergent collective wounds

## Workflows

### Adding a new holon
```bash
./holos create-holon --type civilization --scale S11 --slug brazil --name "Brazil" --parent H.S03.T12.earth
# OR declaratively:
./holos apply _INSTRUMENTS/manifests/my_manifest.yaml
```

### Research loop
1. `./holos ingest <file> --holon-id H.S11.T01.india --quadrant UL --aspect Significator_Configuration`
2. `./holos readiness H.S11.T01.india` — check what's ready
3. `./holos synthesize --holon-id H.S11.T01.india --layer aspect --quadrant UL --aspect Significator_Configuration`
4. AI agent executes the prompt → writes to output targets
5. `./holos synthesize --holon-id H.S11.T01.india --layer shadow --force` — integrate shadow
6. `./holos readiness H.S11.T01.india` — check progress

### Synthesis pipeline (v3.0)
```
[evidence ingest] → stage → aspect → quadrant → holon → root
                                      ↕
                    catalyst → shadow → drives → great-way → transformation → polarity
```
Each layer feeds the next. The `_Synthesis/_synthesis_prompts/` directory holds ready-to-execute AI prompts.

## Key Principles
- **Single canonical home**: every file lives in exactly one place
- **Gaps are visible**: empty/stub directories = research agenda
- **Stages are structural**: `by_Stage/` makes developmental gaps findable
- **Interior first**: UL/LL are the primary research targets — LLMs have UR/LR covered
- **Shadow is generative**: the shadow architecture reveals the *causes* of observable patterns
- **Drives are tetra-holonic**: momentum/inertia manifest across all 4 quadrants simultaneously
- **Everything through `./holos`**: no manual directory creation

## Technical Notes
- Python 3.10+, PyYAML, jsonschema
- `_INSTRUMENTS/lib/`: paths.py, scaffold.py, manifest.py, taxonomy.py, holon.py, audit.py, synthesis.py, validate.py
- `_INSTRUMENTS/schemas/taxonomy.yaml`: single source of truth (v2.3)
- `_INSTRUMENTS/schemas/holon_meta_v3.schema.json`: canonical meta schema (v3.0)
- `_INSTRUMENTS/templates/synthesis/`: 15 synthesis prompt templates (01–15)
- `_INSTRUMENTS/scripts/migrate_v3.py`: v2→v3 migration script (completed)
- git: never commit unless requested, never force push

---

## AI Agent CLI & R&D Protocol (SOP v1.0)

This section is the authoritative operational protocol for AI agents executing autonomous R&D loops in HoloOS. The CLI (`./holos`) is the **only** sanctioned interface — never navigate or write to the filesystem directly.

---

### Phase 0 — Orientation (run at session start)

```bash
./holos status                          # System overview: holon count, last audit
./holos check                           # refresh + validate + audit (0 errors target)
./holos query --scale S11               # List all civilization-scale holons
./holos readiness                       # All-holons synthesis readiness dashboard
```

---

### Phase 1 — Target Selection

```bash
./holos query --type civilization --stage L5a    # Filter by type + stage
./holos info H.S11.T01.india                     # Full holon details: CoG, tier, metabolic state
./holos readiness H.S11.T01.india                # Per-holon synthesis readiness (layer by layer)
./holos agenda H.S11.T01.india                   # Prioritized research agenda (what to do next)
./holos agenda H.S11.T01.india --branch          # Recursive agenda for entire branch
./holos prompts                                  # List ALL pending *.prompt.md across repo
./holos prompts H.S11.T01.india                  # Filter prompts for a specific holon
./holos prompts --json                           # Machine-readable prompt list (for pipelines)
```

**Decision rule**: Start with `./holos readiness` to identify the lowest-coverage holon. Use `./holos agenda` to determine the next layer to synthesize. Use `./holos prompts` to discover pre-generated prompts ready for execution.

---

### Phase 2 — Evidence Ingestion

```bash
# Single file ingestion
./holos ingest <path/to/source.pdf> \
  --holon-id H.S11.T01.india \
  --quadrant UL \
  --aspect Significator_Configuration \
  --ev-type Primary

# Batch ingestion (directory of files)
./holos ingest-batch \
  --dir <path/to/sources/> \
  --holon-id H.S11.T01.india \
  --ev-type Secondary

# After ingestion, always verify
./holos readiness H.S11.T01.india
```

**Evidence types**: `Primary` (original source), `Secondary` (analysis of primary), `AI_Generated` (agent-produced), `Datasets`, `Images`.

---

### Phase 3 — Synthesis (15-Layer Pipeline)

The synthesis pipeline is strictly bottom-up for preliminary layers and top-down for integration layers. **Each layer depends on the layers below it being populated.**

#### Bottom-Up Layers (data → insight)

| Layer | Command | Preliminary Files Required | Output |
|-------|---------|---------------------------|--------|
| 1. Stage (by_Stage) | `synthesize --layer stage` | Evidence in `_Evidence/` | `by_Stage/<code>/_SYNTHESIS.md` |
| 2. Aspect | `synthesize --layer aspect --quadrant UL --aspect Significator_Configuration` | Stage files for aspect | `_Aspects/<name>/_SYNTHESIS.md` |
| 3. Quadrant | `synthesize --layer quadrant --quadrant UL` | All aspect syntheses in quadrant | `<Q>/_focal/_OVERVIEW.md`, `_STAGE_HEATMAP.md` |
| 4. Aggregate | `synthesize --layer aggregate --quadrant LR` | All quadrant overviews | `LR/_sub/_Aggregation_Synthesis.md` |
| 5. Holon | `synthesize --layer holon` | All 4 quadrant syntheses | `_Synthesis/_INTEGRAL_COHERENCE.md`, `_SHADOW_ANALYSIS.md` |
| 6. Root | `synthesize --layer root` | Holon synthesis complete | `_PROFILE.md`, `_NARRATIVE.md`, `_RELATIONS.md` |

#### Integration Layers (insight → meaning)

| Layer | Command | Preliminary Files Required | Output |
|-------|---------|---------------------------|--------|
| 7. Catalyst | `synthesize --layer catalyst` | `metabolic_dynamics` in `_meta.yaml` populated | `_Synthesis/_CATALYST_PROCESSING.md` |
| 8. Shadow | `synthesize --layer shadow` | UL aspects: Submergent_Knot_Inventory, Emergent_Unconscious_Horizon | `_Synthesis/_SHADOW_ANALYSIS.md` |
| 9. Drives | `synthesize --layer drives` | Shadow layer complete | `_Synthesis/_DRIVES_INTEGRATION.md` |
| 10. Great Way | `synthesize --layer great-way` | `evolutionary_dynamics` in `_meta.yaml` populated | `_Synthesis/_GREAT_WAY.md` |
| 11. Transformation | `synthesize --layer transformation` | Catalyst + Shadow + Great Way complete | `_Synthesis/_TRANSFORMATION_EVENTS.md` |
| 12. Polarity | `synthesize --layer polarity` | Drives + Transformation complete | Written to `_RESEARCH/investigations/` |

#### Cross-Holon Layers

| Layer | Command | Notes |
|-------|---------|-------|
| 13. Compare | `synthesize --layer compare --holon-id H.S11.T01.india --compare-with H.S11.T01.china` | Output in `_Synthesis/Comparisons_Outbound/` |
| 14. Stage-Slice | `synthesize --layer stage-slice --stage L4 --holon-type civilization` | Output in `_RESEARCH/stage_slices/` |
| 15. Briefing | `./holos brief H.S11.T01.india` | Exports synthesis chain to `_RESEARCH/briefings/` |

#### Full synthesis command pattern

```bash
# Basic
./holos synthesize --holon-id H.S11.T01.india --layer catalyst

# Force (skip readiness check)
./holos synthesize --holon-id H.S11.T01.india --layer shadow --force

# Auto-confirm readiness warning
./holos synthesize --holon-id H.S11.T01.india --layer drives --force --yes

# Aspect-specific
./holos synthesize \
  --holon-id H.S11.T01.india \
  --layer aspect \
  --quadrant UL \
  --aspect Submergent_Knot_Inventory
```

---

### Phase 4 — Prompt Execution

Each `./holos synthesize` call generates a `*.prompt.md` file inside the holon's `_Synthesis/_synthesis_prompts/` directory. The file is a **complete, self-contained AI task** including:
- All context fields drawn from `_meta.yaml`
- Explicit preliminary files that must be read first
- Exact output file paths and required YAML frontmatter

**Standard execution loop for an AI agent:**

```
1. ./holos prompts H.S11.T01.india          ← list pending prompts
2. Read the *.prompt.md file                 ← understand the task
3. Read all listed "Preliminary Files"       ← load context
4. Execute the synthesis task                ← write output files
5. ./holos readiness H.S11.T01.india        ← verify progress
6. ./holos check                             ← validate repo health
7. Repeat from step 1
```

**Output file conventions (mandatory frontmatter):**
```yaml
---
synthesis_status: ai-draft        # always start here
generated_by: <template_name>
generated_at: <ISO timestamp>
holon_id: <holon_id>
---
```

---

### Phase 5 — Validation & Maintenance

```bash
./holos check                               # Full validation (always run after changes)
./holos validate-meta <path/_meta.yaml>     # Validate a single meta file
./holos diff H.S11.T01.india               # Compare current _meta.yaml vs git HEAD
./holos lint                                # Lint all markdown frontmatter
./holos upgrade-all                         # Add missing taxonomy aspects to all holons
```

---

### Autonomous Execution Rules

1. **CLI-only**: Never create directories or files by hand. Always use `./holos create-holon`, `./holos add-aspect`, `./holos ingest`, or `./holos synthesize`.
2. **Validate first**: Always run `./holos check` at session start and after any batch of changes.
3. **Readiness gating**: Do not synthesize a layer until its prerequisite layers are populated. Use `./holos readiness` to check.
4. **Prompts are canonical**: The generated `*.prompt.md` file is the ground truth for what a synthesis task requires. Read it completely before executing.
5. **Never overwrite evidence**: Evidence files in `_Evidence/` are read-only once ingested. Use `--ev-type AI_Generated` for agent-produced research files.
6. **Draft first**: All agent-written synthesis files must start with `synthesis_status: ai-draft`. Elevation to `reviewed` or `published` requires human review.
7. **Interior first**: Prioritize UL and LL quadrant synthesis. The LLM ecosystem already has UR/LR covered; HoloOS's unique value is making the interior legible.
8. **No git commits**: Never commit to git unless explicitly instructed by the user.

---

### Quick Reference: Command Cheatsheet

```bash
# ── Discovery ──────────────────────────────────────────────────
./holos status                              # system overview
./holos query --scale S11 --type civilization
./holos info <holon_id>                     # full holon details
./holos tree                                # holarchical tree

# ── Readiness & Agenda ─────────────────────────────────────────
./holos readiness                           # all holons dashboard
./holos readiness <holon_id>               # single holon
./holos agenda <holon_id>                  # what to do next
./holos agenda <holon_id> --branch         # recursive branch agenda
./holos prompts                            # list ALL pending prompts
./holos prompts <holon_id>                 # filter by holon
./holos prompts --json                     # machine-readable

# ── Ingestion ──────────────────────────────────────────────────
./holos ingest <file> --holon-id <id> --quadrant UL --aspect <name>
./holos ingest-batch --dir <dir> --holon-id <id> --ev-type Primary

# ── Synthesis ──────────────────────────────────────────────────
./holos synthesize --holon-id <id> --layer <layer>
./holos synthesize --holon-id <id> --layer aspect --quadrant UL --aspect <name>
./holos synthesize --layer compare --holon-id <id> --compare-with <id2>
./holos synthesize --layer stage-slice --stage L4 --holon-type civilization

# ── Validation ─────────────────────────────────────────────────
./holos check                              # refresh + validate + audit
./holos validate-meta <path/_meta.yaml>
./holos diff <holon_id>
./holos lint

# ── Research Export ────────────────────────────────────────────
./holos brief <holon_id>
./holos search "shadow projection"
```

