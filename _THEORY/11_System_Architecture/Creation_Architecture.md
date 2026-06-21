---
synthesis_status: ai-draft
generated_by: creation-architecture-design
generated_at: 2026-06-18
realm: system_architecture
holon_id: meta-theory-core
read_order: 22
subtitle: "Canonical Intra-Holonic Directory Structure for _CREATION/"
status_note: >
  Defines the standard directory template, file schemas, and path normalization rules
  for every holon in _CREATION/. Grounded in the established ontology: Layer 1/2/3 model
  (Reservoirs/Currencies/Drives), symmetrical four-drive boundary regulation, and
  fractal holographic recursion. This is a SYSTEM ARCHITECTURE document — practical
  and implementable, not theory. Revised 2026-06-21: Octave recursion updated to
  5-octave structure (CO/LO/LiO/SO/GO). XO eliminated.
related_documents:
  - _THEORY/02_Ontology/00_Complete_Holonic_Architecture.md
  - _THEORY/02_Ontology/01_Architecture/02_Tetra_Axes_Coordinate_System.md
  - _THEORY/02_Ontology/02_Engine/06_Microcosmic_Metabolic_Architecture.md
  - _THEORY/02_Ontology/03_Archetypal_Anatomy/08_Universal_Archetype_Anatomy.md
  - _THEORY/02_Ontology/06_Evolutionary_Dynamics/21_Drive_Archetype_Relationship_Hypothesis.md
  - _THEORY/11_System_Architecture/Holonic_ID_Taxonomy.md
  - _THEORY/11_System_Architecture/System_Design_Refinements.md
---

# Creation Architecture

> **Status.** This document specifies the **canonical intra-holonic directory structure**
> for all holons in `_CREATION/`. It is the implementation-level companion to the
> ontological architecture ([Doc 00](../02_Ontology/00_Complete_Holonic_Architecture.md))
> and the drive-archetype relationship ([Doc 21](../02_Ontology/06_Evolutionary_Dynamics/21_Drive_Archetype_Relationship_Hypothesis.md)).
> Every holon — atom, cell, person, civilization, galaxy — uses the **same template**.
> The template is **fractal**: it recurs at every scale, in every quadrant, at every
> ontological level.

---

## 0. Ontological Grounding

Before specifying file structures, this section establishes what each file is grounded in.

### 0.1 The Three Layers

Every holon's state is described across three layers, each contributing a distinct structural role:

| Layer | Name | Components | Function |
|-------|------|-----------|----------|
| **Layer 1** | **Reservoirs** | Matrix (M), Potentiator (P), Significator (S), Great Way (G) | What accumulates — stable domains that hold state |
| **Layer 2** | **Currencies** | Catalyst (C), Experience (E), Transformation (T), Choice (Ch) | What creates relationships — dynamic flows that cross boundaries |
| **Layer 3** | **Drives** | Agency, Communion, Eros, Agape | How currencies flow — dynamic operators regulating all boundary exchange |

### 0.2 The Symmetrical Drive Model

All four drives operate at **every boundary** — the lesser boundary (M↔P), the greater boundary (S↔G), and the cycle coupling. Drives do not assign currencies to specific boundaries; they **regulate the rate, quality, and direction** of currency flow across all boundaries simultaneously.

```
                      Eros (Ascent)
                           ▲
                           │
  Agency ◀─────────────────┼─────────────────▶ Communion
  (Sovereignty)            │                   (Relationality)
                           │
                           ▼
                      Agape (Descent)
```

- **Agency** — boundary resistance; contracts ingestion to preserve coherence
- **Communion** — field conductance; expands boundary to admit exchange
- **Eros** — ascending vector; pulls toward higher-order potential
- **Agape** — descending vector; grounds potential into stable organization

### 0.3 The Eight Functional Roles

The eight functional roles (M, P, C, E, S, T, G, Ch) are the abstract operators that recur at every scale. Each role is a **holon** with its own internal lesser cycle. They are NOT a typology of 8 distinct entities — they are 8 processing functions that every holon runs.

```
LESSER CYCLE (Continuous Metabolism)
  Matrix (M) ◀── Catalyst (C) ── Potentiator (P) ──▶ Experience (E)
       │                                                  │
       └──────────── Accumulates into Significator ───────┘

GREATER CYCLE (Discontinuous Evolution)
  Significator (S) ◀── Transformation (T) ── Great Way (G) ──▶ Choice (Ch)
       │                                                          │
       └────────────── Downward Rewrite Operator ────────────────┘
```

### 0.4 The Tetra-Axes Coordinate System

Each holon occupies a tetra-coordinate `(UL_n, UR_n, LL_n, LR_n)` across four co-arising dimensions:

| Axis | Name | Role in Architecture |
|------|------|---------------------|
| **UL** | Interior-Individual | The Matrix — consciousness, subtle energy, subjective interiority |
| **UR** | Exterior-Individual | The Infrastructure — body, brain, technology, gross structure |
| **LL** | Interior-Collective | The Potentiator — shared subtle patterns, collective meaning-field |
| **LR** | Exterior-Collective | The Catalyst Field — shared gross systems, collective structures |

---

## 1. The Holon Directory Template

Every holon in `_CREATION/` follows an identical directory structure. This is the **fractal invariant** — the same template at every scale, from sub-atomic particles to galaxies.

```
_CREATION/
  <holon_id>/
    _meta.yaml                          # Identity + holarchy address
    _kb.yaml                            # Synthesis metadata (evidence, provenance)
    matrix_state.yaml                   # Layer 1: Matrix (current-state organizer)
    potentiator_state.yaml              # Layer 1: Potentiator (latent-state generator)
    catalyst_state.yaml                 # Layer 2: Catalyst (input perturbation)
    experience_state.yaml               # Layer 2: Experience (integrated state-update)
    significator_state.yaml             # Layer 1: Significator (persistent identity-pattern)
    transformation_state.yaml           # Layer 2: Transformation (threshold restructuring)
    greatway_state.yaml                 # Layer 1: Great Way (operating environment)
    choice_state.yaml                   # Layer 2: Choice (directional commitment)
    quadrants/
      UL.yaml                           # Interior-Individual manifestation
      UR.yaml                           # Exterior-Individual manifestation
      LL.yaml                           # Interior-Collective manifestation
      LR.yaml                           # Exterior-Collective manifestation
    sub/
      _groups.yaml                      # Manifest of sub-holonic groupings
      <sub-holon_id>/                   # Each sub-holon flat by its ID
        _meta.yaml
        _kb.yaml
        ... (same template recurses)
    evidence/                           # Primary and secondary evidence sources
    synthesis/                          # Integration outputs, cross-domain analyses
    open_questions/                     # Unresolved joints, competing hypotheses
```

### 1.1 File Inventory

| File/Directory | Count | Purpose |
|----------------|-------|---------|
| `_meta.yaml` | 1 | Identity, address, coordinates, relations |
| `_kb.yaml` | 1 | Knowledge base metadata, provenance, verification |
| 8 archetype state files | 8 | One per functional role (M, P, C, E, S, T, G, Ch) |
| `quadrants/` | 4 files | Tetra-axes manifestation per quadrant |
| `sub/` | variable | Sub-holonic children (flat by ID, grouped by manifest) |
| `evidence/` | variable | Evidence sources supporting this holon's state |
| `synthesis/` | variable | Integration outputs and cross-references |
| `open_questions/` | variable | Unresolved questions, competing models |

---

## 2. `_meta.yaml` — Identity and Holarchy Address

This file defines the holon's identity, its position in the holarchy, and its relations to other holons.

```yaml
# ============================================================
# _meta.yaml — Identity + Holarchy Address
# ============================================================

# --- Identity ---
id: H.UL07.UR08.LL08.LR07.narendra-modi   # Tetra-coordinate holon ID
slug: narendra-modi                          # URL-safe unique identifier
name: "Narendra Modi"                        # Human-readable name
holon_class: specific                        # specific | archetype | universal
holon_type: person                           # Domain-specific type
type_code: T10                               # Type code from taxonomy

# --- Tetra-Coordinates ---
# Each axis maps to the 19-level ontological scale
tetra_coordinates:
  UL: 07     # Interior-Individual ontological level
  UR: 08     # Exterior-Individual ontological level
  LL: 08     # Interior-Collective ontological level
  LR: 07     # Exterior-Collective ontological level

# --- Scale and Stage ---
scale_of_complexity: S80                     # Organizational scale (S00-S80)
stage_of_complexity: L4-L5                   # Developmental stage (L1-L8)
density: D3                                 # Density octave (D1-D7)

# --- Holarchy Address ---
# Inter-holonic relationships (vertical hierarchy)
edges:
  parent: H.S00.T20.planetary               # Superstrate (parent holon)
  children:                                  # Substrates (child holons)
    interior:
      - H.S80.T10.some-family-member
    exterior:
      - H.S70.T03.some-organization

# --- Quadrant Coordinates (alternative notation) ---
# For physical-path-based holons, the tetra-coordinates may differ from the
# path location. The tetra-coordinates reflect WHERE the holon EXISTS across
# the four dimensions; the path reflects WHERE the files are stored.
canonical_path: _CREATION/GO/D3/S5/UL/people/narendra-modi

# --- Aliases ---
aliases:
  - "Modi"
  - "PM Modi"

# --- Schema ---
schema_version: "6.0"
created: 2026-06-18T00:00:00Z
last_modified: 2026-06-18T00:00:00Z
```

### 2.1 Key Design Decisions

1. **Tetra-coordinates are primary.** The `tetra_coordinates` block is the single source of truth for ontological position. Physical path location is a storage concern, not an identity concern.

2. **The `id` field encodes coordinates.** Format: `H.UL{ul}.UR{ur}.LL{ll}.LR{lr}.{slug}`. This enables coordinate-based addressing and sorting.

3. **`edges.parent` / `edges.children` track inter-holonic hierarchy.** This is the vertical relationship between superstrate and substrate holons.

4. **`schema_version` tracks structural evolution.** The directory template itself evolves; versioning prevents schema drift.

---

## 3. `_kb.yaml` — Synthesis Metadata

This file tracks the knowledge-base state of the holon: evidence coverage, verification status, and provenance.

```yaml
# ============================================================
# _kb.yaml — Synthesis Metadata
# ============================================================

kb:
  schema_version: "6.0"
  created: 2026-06-18T00:00:00Z
  last_modified: 2026-06-18T00:00:00Z
  language: en
  sensitivity: public                        # public | restricted | confidential

  # --- Verification ---
  verification_status: ai-synthesized       # ai-draft | ai-synthesized | reviewed | published

  # --- Evidence Coverage ---
  evidence_coverage:
    primary: 3                              # Number of primary sources
    secondary: 5                            # Number of secondary sources
    datasets: 2                             # Number of datasets consulted
    ai_generated: 1                         # Number of AI-synthesized components

  # --- Synthesis State ---
  synthesis_state:
    last_synthesized:
      lesser_cycle: 2026-06-18T00:00:00Z
      greater_cycle: 2026-06-18T00:00:00Z
    pending_layers:
      - spirit_complex                      # Layers awaiting population

  # --- Research Questions ---
  research_questions_open: 4
  research_questions_resolved: 12

  # --- Trajectory ---
  trajectory_vector: evolving              # undetermined | stable | evolving | converging

  # --- Provenance Events ---
  # Each significant state change is logged
  provenance_events:
    - timestamp: 2026-06-18T00:00:00Z
      action: created
      agent: ai-synthesis
      description: "Initial archetype state population"
```

---

## 4. Archetype State File Schema

The 8 archetype state files are the core of the intra-holonic structure. Each file captures the state of one functional role within this holon. All eight files share a common schema structure but differ in their archetype-specific state blocks.

### 4.1 Common Schema Structure

Every archetype state file contains these mandatory blocks:

```yaml
# ============================================================
# <role>_state.yaml — Common Schema
# ============================================================

# --- Identity ---
role: <matrix|potentiator|catalyst|experience|significator|transformation|greatway|choice>
polarity: <STO|STS|uncommitted>             # Polarity tendency of this archetype
dimension: <UL|UR|LL|LR|emergent>           # Primary dimensional access

# --- Archetype Ontology ---
# What this role does in the holonic architecture
ontology:
  layer: <1|2|3>                            # Layer 1 (Reservoir), 2 (Currency), or 3 (Drives)
  reservoir_type: <current|latent|identity|environment>  # If Layer 1
  currency_type: <catalyst|experience|transformation|choice>  # If Layer 2
  cycle_membership: <lesser|greater|coupling|pivot>  # Which cycle this role belongs to

# --- State Block ---
# Archetype-specific metrics (differs per role)
state:
  # [Archetype-specific fields — see §4.2]

# --- Drives Block ---
# ALL FOUR drives with values and functions (symmetrical model)
drives:
  agency:
    value: 0.75                             # 0.0–1.0 boundary resistance intensity
    function: "Preserves [role] boundary integrity"
    metric: <A_z or derived>                # Computable from reservoir state
  communion:
    value: 0.60
    function: "Opens [role] boundary for exchange"
    metric: <C_z or derived>
  eros:
    value: 0.80
    function: "Directs [role] output toward higher potential"
    metric: <P_z or derived>
  agape:
    value: 0.70
    function: "Grounds [role] input into stable organization"
    metric: <G_z or derived>

# --- Shadows Block ---
# Archetype-specific shadow conditions (digestive inefficiencies)
shadows:
  addiction:
    type: <dark|golden|transformation|choice>   # Which shadow class
    intensity: 0.2                         # 0.0–1.0
    manifestation: "Description of how shadow manifests"
  allergy:
    type: <dark|golden|transformation|choice>
    intensity: 0.1
    manifestation: "Description of how allergy manifests"
  boundary_distortion:
    mode: <confluence|isolation|retroflection|projection|none>
    severity: 0.1

# --- Currencies Block ---
# What flows through this archetype (ingested and generated)
currencies:
  ingested:
    - name: <C|E|T|Ch>
      source: <archetype or external>
      rate: 0.5                            # Flow rate (normalized)
      quality: coherent                     # coherent | fragmented | absent
  generated:
    - name: <C|E|T|Ch>
      target: <archetype or external>
      rate: 0.4
      quality: refined                      # refined | raw | absent

# --- Boundaries Block ---
# Permeability and distortion mode of this archetype's internal boundary
boundaries:
  permeability: 0.65                       # 0.0 (sealed) to 1.0 (fully open)
  distortion_mode: none                    # none | confluence | isolation | retroflection | projection
  contact_boundary_state: healthy          # healthy | sub-optimal | collapse
```

### 4.2 Archetype-Specific State Blocks

Each of the 8 archetype roles has a distinct state block reflecting its unique function.

#### Matrix (`matrix_state.yaml`) — Layer 1 Reservoir

```yaml
state:
  # Current-state organizer metrics
  consolidation_efficiency: 0.82           # η_M: fraction of Catalyst digested into Experience
  active_configuration:
    description: "Current behavioral/structural patterns"
    stability: high                        # high | medium | low
    adaptability: medium                   # high | medium | low
  ingestion_capacity:
    current_load: 0.4                      # 0.0–1.0 (how much Catalyst currently held)
    max_capacity: 0.9
  experience_accumulation:
    total_integrated: 156
    recent_quality: 0.75                   # Quality of recent Experience generation
```

#### Potentiator (`potentiator_state.yaml`) — Layer 1 Reservoir

```yaml
state:
  # Latent-state generator metrics
  conductance_efficiency: 0.78             # η_P: fraction of Experience converted to evolved Catalyst
  possibility_space:
    description: "Reachable evolutionary attractors"
    openness: high                         # high | medium | low
    diversity: 0.65                        # Number of viable evolutionary paths
  catalyst_generation:
    current_output: 0.5                    # Rate of evolved Catalyst generation
    precision: 0.7                         # How targeted the generated Catalyst is
  blocked_horizons: []                     # Evolutionary paths currently inaccessible
```

#### Catalyst (`catalyst_state.yaml`) — Layer 2 Currency

```yaml
state:
  # Input perturbation metrics
  ingestion_rate: 0.6                      # Volume of Catalyst entering the Matrix
  structuredness: 0.7                      # How organized the incoming perturbation is
  environmental_pressure:
    intensity: 0.5                         # Raw pressure from environment
    alignment: 0.6                         # How aligned with holon's evolutionary path
  active_catalysts:                        # Currently unresolved perturbations
    - description: "Description of active catalyst"
      intensity: 0.4
      duration_cycles: 3
  unfinished_business_count: 5
```

#### Experience (`experience_state.yaml`) — Layer 2 Currency

```yaml
state:
  # Integrated state-update metrics
  generation_rate: 0.5                     # How much Experience the Matrix produces
  integration_coherence: 0.75              # How well Experience integrates into Significator
  accumulation:
    total_generated: 234
    pending_integration: 12
    rejected_count: 3                      # Experience that failed to integrate
  deviation_events: []                     # Trauma-loops, dissociation events
```

#### Significator (`significator_state.yaml`) — Layer 1 Reservoir

```yaml
state:
  # Persistent identity-pattern metrics
  crystallization_degree: 0.7              # How solidified the identity pattern is
  plasticity: 0.6                          # How easily reorganized by Transformation
  developmental_charge:                    # Accumulated from Experience
    total: 450
    recent_trend: increasing              # increasing | stable | decreasing
  polarity_commitment:
    direction: STO                         # STO | STS | uncommitted
    magnitude: 0.65                        # |π|: strength of polarity commitment
    lock_status: semi-locked              # open | semi-locked | locked
  persistent_pattern_history:              # Record of identity reorganizations
    - timestamp: 2026-01-01T00:00:00Z
      description: "Major identity reframe"
      magnitude: 0.8
```

#### Transformation (`transformation_state.yaml`) — Layer 2 Currency

```yaml
state:
  # Threshold restructuring event metrics
  current_phase: between                   # pending | active | post | between
  crucible_intensity: 0.4                  # 0.0–1.0: how intense the current pressure is
  threshold_proximity: 0.3                 # How close to triggering (0 = far, 1 = imminent)
  great_way_push: 0.5                      # Environmental pressure toward transition
  potentiator_pull: 0.4                    # Internal potential pulling toward transition
  transformation_history:
    - timestamp: 2025-06-01T00:00:00Z
      description: "Previous transformation event"
      outcome: integrated
```

#### Great Way (`greatway_state.yaml`) — Layer 1 Reservoir

```yaml
state:
  # Operating environment metrics
  container_quality: 0.7                  # How well the environment holds the holon
  environmental_cohesion: 0.65            # Unity of the collective field
  pestle_alignment:                       # How the environment pressures the holon
    political: neutral
    economic: neutral
    social: mildly_challenging
    technological: neutral
    legal: neutral
    environmental: neutral
  choices_ingested:                        # Choices from other holons in this field
    count: 45
    average_magnitude: 0.5
    dominant_polarity: mixed
  co_creation_partners: []                 # Other holons contributing to this field
```

#### Choice (`choice_state.yaml`) — Layer 2 Currency (Meta-Pivot)

```yaml
state:
  # Directional commitment metrics
  polarity_direction: STO                  # STO | STS | uncommitted
  commitment_magnitude: 0.65              # |π|: strength of the choice
  lock_status: semi-locked               # open | semi-locked | locked
  choice_history:                          # Record of polarity commitments
    - timestamp: 2025-12-01T00:00:00Z
      direction: STO
      magnitude: 0.5
      context: "Previous choice event"
  evolutionary_trajectory:                # Where the choice is leading
    target_density: D3
    target_stage: L5
    trajectory_description: "Moving toward integral-aware leadership"
  rewrite_impact:                         # How this choice rewrote the lesser cycle
    matrix_rewrite: 0.3                   # How much the Matrix was reconfigured
    potentiator_rewrite: 0.4             # How much the Potentiator was reconfigured
```

### 4.3 Shadow Mapping Across Archetypes

Each archetype has specific shadow conditions derived from its role and cycle membership:

| Archetype | Role | Shadow Type | Addiction Name | Allergy Name |
|-----------|------|-------------|----------------|--------------|
| Matrix | Reservoir (Lesser) | Dark | Dark-Addiction (excess Catalyst) | Dark-Allergy (blocked Catalyst) |
| Potentiator | Reservoir (Lesser) | Golden | Golden-Addiction (excess Experience) | Golden-Allergy (blocked Experience) |
| Catalyst | Currency (Lesser) | Dark | Overstimulation (flooding) | Starvation (deprivation) |
| Experience | Currency (Lesser) | Golden | Overflow (unintegrated output) | Drought (no output) |
| Significator | Reservoir (Greater) | Transformation | Identity Churn (perpetual reorg) | Identity Ossification (rigid lock) |
| Great Way | Reservoir (Greater) | Choice | Premature Order (crystallization) | Sinkhole of Indifference (depolarization) |
| Transformation | Currency (Greater) | Transformation | Crisis Addiction (constant crisis) | Crisis Avoidance (never transitions) |
| Choice | Currency (Greater) | Choice | Compulsive Commitment | Indecision Paralysis |

### 4.4 The Contact Boundary

The contact boundary is the interaction between paired reservoirs. Each archetype state file documents its boundary state:

| Boundary Pair | Shared Between | Currencies Flowing |
|---------------|----------------|-------------------|
| **Lesser Boundary** | Matrix ↔ Potentiator | Catalyst (P→M), Experience (M→P) |
| **Greater Boundary** | Significator ↔ Great Way | Transformation (G→S), Choice (S→G) |
| **Cycle Coupling** | Lesser ↔ Greater | Experience→Significator (upward), Rewrite→M,P (downward) |

The `boundaries` block in each archetype state file captures the state of the boundary that archetype participates in.

---

## 5. Quadrant File Schema

The `quadrants/` directory contains four YAML files documenting how the holon manifests across each tetra-axes dimension. Quadrant files are **not** redundant copies of archetype state files — they describe the holon's **observable expression** in each quadrant.

```yaml
# ============================================================
# quadrants/UL.yaml — Interior-Individual Manifestation
# ============================================================

quadrant: UL
name: "Interior-Individual"
dimension: "Consciousness / Subtle Energy"

# --- What this quadrant holds for this holon ---
manifestation:
  description: "How this holon's interiority expresses"
  primary_archetypes: [matrix, potentiator, significator]  # Dominant roles in this quadrant
  ontological_level: 07                    # Which tetra-level this quadrant operates at
  expression_quality: clarified            # clarified | obscured | latent | undetermined

# --- Archetype State References ---
# Which archetype states are most active in this quadrant
active_states:
  matrix:
    state_summary: "Interior patterns are [description]"
    efficiency: 0.8
  potentiator:
    state_summary: "Latent interior possibilities are [description]"
    openness: 0.7

# --- Interior Dynamics ---
dynamics:
  consciousness_quality:                   # Subjective quality of interiority
    depth: 0.65                            # How deep the interior access goes
    clarity: 0.7                           # How clear the self-model is
    coherence: 0.75                        # Internal consistency
  shadow_expression:                       # How shadows manifest in interiority
    dark: "Description of dark shadow in UL"
    golden: "Description of golden shadow in UL"

# --- Metrics ---
metrics:
  experience_quality: 0.75                 # Quality of interior experience
  integration_depth: 0.6                   # How deeply integrated the interior is
  self_model_accuracy: 0.7                 # How well the holon models itself
```

```yaml
# ============================================================
# quadrants/UR.yaml — Exterior-Individual Manifestation
# ============================================================

quadrant: UR
name: "Exterior-Individual"
dimension: "Body / Infrastructure / Behavior"

manifestation:
  description: "How this holon's exterior expresses"
  primary_archetypes: [matrix, catalyst, greatway]
  ontological_level: 08
  expression_quality: active

active_states:
  matrix:
    state_summary: "External behavioral patterns are [description]"
    stability: high
  catalyst:
    state_summary: "External perturbations are [description]"
    rate: 0.6

dynamics:
  body_quality:
    structural_integrity: 0.8
    functional_capacity: 0.7
    adaptability: 0.6
  shadow_expression:
    dark: "Description of dark shadow in UR"
    golden: "Description of golden shadow in UR"

metrics:
  behavioral_coherence: 0.7
  structural_health: 0.8
  resource_throughput: 0.65
```

```yaml
# ============================================================
# quadrants/LL.yaml — Interior-Collective Manifestation
# ============================================================

quadrant: LL
name: "Interior-Collective"
dimension: "Shared Meaning / Cultural Field"

manifestation:
  description: "How this holon participates in collective interiority"
  primary_archetypes: [potentiator, significator, experience]
  ontological_level: 08
  expression_quality: partial

active_states:
  potentiator:
    state_summary: "Collective possibility-space participation is [description]"
    alignment: 0.6
  significator:
    state_summary: "Shared identity patterns are [description]"
    resonance: 0.7

dynamics:
  collective_field_quality:
    cultural_coherence: 0.5
    shared_meaning_depth: 0.6
    field_resonance: 0.55
  shadow_expression:
    dark: "Description of dark shadow in LL"
    golden: "Description of golden shadow in LL"

metrics:
  collective_resonance: 0.6
  cultural_integration: 0.5
  field_clarity: 0.55
```

```yaml
# ============================================================
# quadrants/LR.yaml — Exterior-Collective Manifestation
# ============================================================

quadrant: LR
name: "Exterior-Collective"
dimension: "Systems / Institutions / Shared Structures"

manifestation:
  description: "How this holon participates in collective exteriority"
  primary_archetypes: [greatway, transformation, choice]
  ontological_level: 07
  expression_quality: active

active_states:
  greatway:
    state_summary: "Participation in collective systems is [description]"
    container_quality: 0.7
  choice:
    state_summary: "Directional commitment into collective field is [description]"
    magnitude: 0.65

dynamics:
  systemic_quality:
    institutional_integration: 0.7
    systemic_influence: 0.5
    collective_output: 0.6
  shadow_expression:
    dark: "Description of dark shadow in LR"
    golden: "Description of golden shadow in LR"

metrics:
  systemic_health: 0.7
  collective_influence: 0.5
  institutional_alignment: 0.65
```

### 5.1 Quadrant-Archetype Correspondence

The primary archetype-to-quadrant mapping is:

| Quadrant | Primary Archetypes | Dimension |
|----------|-------------------|-----------|
| **UL** | Matrix, Potentiator, Significator | Interior-Individual |
| **UR** | Matrix, Catalyst, Great Way | Exterior-Individual |
| **LL** | Potentiator, Significator, Experience | Interior-Collective |
| **LR** | Great Way, Transformation, Choice | Exterior-Collective |

This mapping is a tendency, not a rule. All archetypes operate across all quadrants; the quadrant files document which are most active in each dimension.

---

## 6. Sub-Holonic Structure

Sub-holons are stored **flat by their holon ID** under the `sub/` directory, with a `_groups.yaml` manifest providing logical groupings. This avoids deep physical nesting while maintaining the fractal hierarchy through metadata.

### 6.1 Directory Layout

```
<holon_id>/
  sub/
    _groups.yaml                    # Logical grouping manifest
    H.UL03.UR04.LL03.LR03.ecoli/   # Sub-holon flat by ID
      _meta.yaml
      _kb.yaml
      matrix_state.yaml
      ... (same template)
    H.UL04.UR05.LL04.LR05.mitochondria/
      _meta.yaml
      _kb.yaml
      matrix_state.yaml
      ...
```

### 6.2 `_groups.yaml` Manifest

```yaml
# ============================================================
# sub/_groups.yaml — Sub-Holonic Grouping Manifest
# ============================================================

groups:
  - id: prokaryotes
    name: "Prokaryotic Cells"
    description: "Simple single-celled organisms"
    members:
      - H.UL03.UR04.LL03.LR03.ecoli
      - H.UL03.UR04.LL03.LR03.cyanobacteria
    relationship: compositional           # compositional | functional | emergent

  - id: organelles
    name: "Cellular Organelles"
    description: "Internal structures of eukaryotic cells"
    members:
      - H.UL04.UR05.LL04.LR05.mitochondria
      - H.UL04.UR05.LL04.LR05.nucleus
    relationship: compositional

  - id: signaling-pathways
    name: "Signaling Pathways"
    description: "Functional communication networks"
    members:
      - H.UL04.UR05.LL04.LR05.nucleus    # Note: a holon can appear in multiple groups
      - H.UL04.UR05.LL04.LR05.membrane
    relationship: functional

# --- Summary Statistics ---
total_sub_holons: 5
total_groups: 3
unassigned_sub_holons: []                  # Sub-holons not in any group
```

### 6.3 Group Relationship Types

| Type | Meaning | Example |
|------|---------|---------|
| `compositional` | Physical/structural containment | Atoms compose molecules |
| `functional` | Shared functional role | Signaling pathway components |
| `emergent` | Emergent from interaction | Consciousness emerging from neurons |
| `developmental` | Sequential developmental stages | Embryonic → fetal → neonatal |
| `relational` | Bonded relationship | Parent → child holons |

---

## 7. Path Normalization

Holon IDs are the **primary addressing mechanism**. Physical file paths are derived from IDs through a normalization function.

### 7.1 ID Format

```
H.UL{ul}.UR{ur}.LL{ll}.LR{lr}.{slug}
```

Examples:
| Holon | ID | Physical Path |
|-------|-----|---------------|
| Hydrogen | `H.UL01.UR02.LL01.LR01.hydrogen` | `_CREATION/GO/D1/S2/LR/atoms/hydrogen/` |
| E. coli | `H.UL03.UR04.LL03.LR03.ecoli` | `_CREATION/GO/D2/S2/LR/cells/ecoli/` |
| Narendra Modi | `H.UL07.UR08.LL08.LR07.narendra-modi` | `_CREATION/GO/D3/S5/UL/people/narendra-modi/` |
| India | `H.UL13.UR13.LL13.LR13.india` | `_CREATION/GO/D3/S7/LR/countries/india/` |

### 7.2 Resolution Rules

```
CLI Command                           Resolution Path
────────────────────────────────────   ──────────────────────────────────────
holon resolve <id>                     → physical path (read from _meta.yaml canonical_path)
holon resolve <id> --sub <sub-id>      → <parent_path>/sub/<sub-id>/
holon resolve <id> --quadrant UL       → <parent_path>/quadrants/UL.yaml
holon resolve <id> --archetype matrix  → <parent_path>/matrix_state.yaml
holon get <id>                         → load _meta.yaml + all archetype states
holon list <id> --children             → list sub-holons from sub/_groups.yaml
```

### 7.3 Physical Path Convention

The physical path is a **storage optimization**, not an identity:

```
_CREATION/GO/
  <density>/          # D1-D7 (density octave)
    <scale>/          # S1-S7 (scale within density)
      <quadrant>/     # UL, UR, LL, LR (primary quadrant expression)
        <type>/       # Domain-specific grouping (atoms, cells, people, etc.)
          <slug>/     # The holon's slug
            ...
```

**Key rule:** The physical path is a *suggestion* for where to store files. The canonical address is always the holon ID. If a holon is moved, only `_meta.yaml → canonical_path` needs updating.

### 7.4 Cross-Reference by ID

Any reference to another holon uses its ID, never its path:

```yaml
# In _meta.yaml
edges:
  parent: H.S00.T20.planetary

# In sub/_groups.yaml
members:
  - H.UL03.UR04.LL03.LR03.ecoli

# In evidence files
source_holon: H.UL07.UR08.LL08.LR07.narendra-modi
```

---

## 8. Fractal Recursion

The template is **scale-free and depth-free**. Every holon — regardless of its ontological level — uses the same directory structure. The recursion works at three scales simultaneously:

### 8.1 Intra-Holonic Recursion

Every holon contains sub-holons that are themselves complete holons with the same template:

```
Holon H.UL07.UR08.LL08.LR07.narendra-modi (person)
├── _meta.yaml
├── 8 archetype state files
├── quadrants/
├── sub/
│   ├── _groups.yaml
│   ├── H.UL06.UR07.LL07.LR06.left-prefrontal-cortex/  (sub-holon: brain region)
│   │   ├── _meta.yaml
│   │   ├── 8 archetype state files    ← SAME TEMPLATE
│   │   ├── quadrants/
│   │   └── sub/
│   │       └── H.UL05.UR06.LL05.LR05.pyramidal-neurons/  (sub-sub-holon)
│   │           └── ... (same template again)
│   └── H.UL07.UR08.LL08.LR07.psychological-complex/
│       └── ... (same template)
├── evidence/
├── synthesis/
└── open_questions/
```

### 8.2 Archetype-as-Holon Recursion

Each archetype is itself a holon with its own internal lesser cycle. This means each archetype state file can itself contain a `sub/` directory:

```
matrix_state.yaml  →  The Matrix's current state
sub/
  H.<matrix-sub-id>/
    _meta.yaml            # The Matrix's own identity as a holon
    matrix_state.yaml     # The Matrix's internal Matrix (m)
    potentiator_state.yaml # The Matrix's internal Potentiator (p)
    catalyst_state.yaml   # The Matrix's internal Catalyst (c)
    experience_state.yaml # The Matrix's internal Experience (e)
    ...
```

This is the mathematical recursion from Doc 08 §7: every archetype has internal `⟨m, p, c, e⟩`.

### 8.3 Octave Recursion

The same template recurs across the five density octaves (Causal → Love → Light → Subtle → Gross):

```
D9 (Causal)    →  H.UL-01.UR-01.LL-01.LR-01.causal-realm/    (same template)
D8 (Love)      →  H.UL00.UR00.LL00.LR00.logos/               (same template)
D7 (Light)     →  H.UL01.UR01.LL01.LR01.light/               (same template)
D6 (Subtle)    →  H.UL03.UR03.LL03.LR03.subtle-realm/        (same template)
D5-D1 (Gross)  →  H.UL07.UR08.LL08.LR07.some-holon/          (same template)
```

### 8.4 The Invariant

The **fractal invariant** is:

> **Every holon, at every scale, in every quadrant, at every ontological level,
> uses the same directory template. The only things that change are the values
> in the files — never the structure of the files themselves.**

This is what makes the architecture truly holographic: the whole is encoded in every part.

---

## 9. Evidence, Synthesis, and Open Questions Directories

These directories support the epistemological incompleteness principle: nothing in HoloOS is ever final.

### 9.1 `evidence/`

```yaml
# evidence/primary_source_01.yaml
type: primary                             # primary | secondary | dataset | ai_synthesis
source: "Law of One, Session 76"
url: "https://..."
reliability: 0.8                          # 0.0–1.0
extracted_claims:
  - claim: "The Matrix processes Catalyst into Experience"
    confidence: 0.9
    page_reference: "76.12"
```

### 9.2 `synthesis/`

```yaml
# synthesis/cross_domain_analysis.yaml
title: "Mind-Body-Spirit Integration Analysis"
date: 2026-06-18
domains: [mind_complex, body_complex, spirit_complex]
findings:
  - finding: "Spirit complex becomes accessible only when both Body and Mind are sufficiently developed"
    confidence: 0.7
    source_docs: ["09a", "09b", "09c"]
contradictions: []
open_assumptions:
  - "Spirit complex activation threshold is not yet quantified"
```

### 9.3 `open_questions/`

```yaml
# open_questions/joint_01.yaml
id: J1
question: "Does the symmetrical drive model (all drives at all boundaries) hold mathematically?"
status: open                              # open | resolved | superseded
priority: high
related_docs: ["06", "21"]
resolution_path: "Validate against Doc 06 §5.1 formulas"
created: 2026-06-18
```

---

## 10. Complete Example: Person Holon

### 10.1 Overview

A person holon (Narendra Modi) at tetra-coordinates (UL07, UR08, LL08, LR07), density D3, scale S80.

### 10.2 Directory

```
_CREATION/GO/D3/S5/UL/people/narendra-modi/
├── _meta.yaml
├── _kb.yaml
├── matrix_state.yaml
├── potentiator_state.yaml
├── catalyst_state.yaml
├── experience_state.yaml
├── significator_state.yaml
├── transformation_state.yaml
├── greatway_state.yaml
├── choice_state.yaml
├── quadrants/
│   ├── UL.yaml
│   ├── UR.yaml
│   ├── LL.yaml
│   └── LR.yaml
├── sub/
│   ├── _groups.yaml
│   ├── H.UL06.UR07.LL07.LR06.prefrontal-cortex/
│   │   └── ... (full template)
│   ├── H.UL06.UR07.LL07.LR06.limbic-system/
│   │   └── ... (full template)
│   └── H.UL07.UR07.LL08.LR07.psychological-complex/
│       └── ... (full template)
├── evidence/
├── synthesis/
└── open_questions/
```

### 10.3 `_meta.yaml`

```yaml
id: H.UL07.UR08.LL08.LR07.narendra-modi
slug: narendra-modi
name: "Narendra Modi"
holon_class: specific
holon_type: person
type_code: T10

tetra_coordinates:
  UL: 07
  UR: 08
  LL: 08
  LR: 07

scale_of_complexity: S80
stage_of_complexity: L4-L5
density: D3

edges:
  parent: H.S00.T20.planetary
  children:
    interior:
      - H.UL06.UR07.LL07.LR06.prefrontal-cortex
      - H.UL06.UR07.LL07.LR06.limbic-system
      - H.UL07.UR07.LL08.LR07.psychological-complex
    exterior: []

canonical_path: _CREATION/GO/D3/S5/UL/people/narendra-modi
aliases:
  - "Modi"
  - "PM Modi"
  - "Narendra Damodardas Modi"

schema_version: "6.0"
created: 2026-06-18T00:00:00Z
last_modified: 2026-06-18T00:00:00Z
```

### 10.4 `matrix_state.yaml`

```yaml
role: matrix
polarity: STO
dimension: UL

ontology:
  layer: 1
  reservoir_type: current
  cycle_membership: lesser

state:
  consolidation_efficiency: 0.78
  active_configuration:
    description: "Institutional-order operating logic with emerging rational-systemic elements"
    stability: high
    adaptability: medium
  ingestion_capacity:
    current_load: 0.55
    max_capacity: 0.85
  experience_accumulation:
    total_integrated: 4200
    recent_quality: 0.72

drives:
  agency:
    value: 0.85
    function: "Preserves Matrix boundary integrity — selective catalyst admission"
    metric: A_z
  communion:
    value: 0.55
    function: "Opens Matrix boundary for relational exchange"
    metric: C_z
  eros:
    value: 0.70
    function: "Directs Experience upward toward Potentiator's higher possibilities"
    metric: P_z
  agape:
    value: 0.75
    function: "Grounds Potentiator's blueprints into stable institutional structure"
    metric: G_z

shadows:
  addiction:
    type: dark
    intensity: 0.25
    manifestation: "Tendency toward rigid institutional patterns; difficulty releasing outdated frameworks"
  allergy:
    type: dark
    intensity: 0.15
    manifestation: "Selective filtering of challenging feedback from interior sources"
  boundary_distortion:
    mode: isolation
    severity: 0.15

currencies:
  ingested:
    - name: catalyst
      source: greatway
      rate: 0.65
      quality: structured
  generated:
    - name: experience
      target: potentiator
      rate: 0.55
      quality: refined

boundaries:
  permeability: 0.65
  distortion_mode: none
  contact_boundary_state: healthy
```

### 10.5 `choice_state.yaml`

```yaml
role: choice
polarity: STO
dimension: emergent

ontology:
  layer: 2
  currency_type: choice
  cycle_membership: pivot

state:
  polarity_direction: STO
  commitment_magnitude: 0.65
  lock_status: semi-locked
  choice_history:
    - timestamp: 2014-05-26T00:00:00Z
      direction: STO
      magnitude: 0.5
      context: "First term as PM — committed to developmental governance"
    - timestamp: 2019-05-23T00:00:00Z
      direction: STO
      magnitude: 0.6
      context: "Second term — deepened institutional transformation commitment"
  evolutionary_trajectory:
    target_density: D3
    target_stage: L5
    trajectory_description: "Moving toward integral-aware governance integrating rational and systemic elements"
  rewrite_impact:
    matrix_rewrite: 0.4
    potentiator_rewrite: 0.5

drives:
  agency:
    value: 0.80
    function: "Preserves choice coherence during environmental pressure"
    metric: null
  communion:
    value: 0.60
    function: "Admits collective input into choice direction"
    metric: null
  eros:
    value: 0.75
    function: "Pulls choice toward higher developmental trajectory"
    metric: null
  agape:
    value: 0.70
    function: "Grounds choice in developmental continuity"
    metric: null

shadows:
  addiction:
    type: choice
    intensity: 0.10
    manifestation: "Minor tendency toward premature commitment before full information"
  allergy:
    type: choice
    intensity: 0.05
    manifestation: "Minimal — choice commitment is generally timely"
  boundary_distortion:
    mode: none
    severity: 0.05

currencies: []
boundaries:
  permeability: 0.70
  distortion_mode: none
  contact_boundary_state: healthy
```

---

## 11. Complete Example: Sub-Atomic Particle Holon

### 11.1 Overview

A hydrogen atom holon at tetra-coordinates (UL01, UR02, LL01, LR01), density D1, scale S11. This demonstrates the template working at the most fundamental physical scale.

### 11.2 Directory

```
_CREATION/GO/D1/S2/LR/atoms/hydrogen/
├── _meta.yaml
├── _kb.yaml
├── matrix_state.yaml
├── potentiator_state.yaml
├── catalyst_state.yaml
├── experience_state.yaml
├── significator_state.yaml
├── transformation_state.yaml
├── greatway_state.yaml
├── choice_state.yaml
├── quadrants/
│   ├── UL.yaml
│   ├── UR.yaml
│   ├── LL.yaml
│   └── LR.yaml
├── sub/
│   ├── _groups.yaml
│   ├── H.UL01.UR01.LL01.LR01.proton/
│   │   └── ... (full template)
│   └── H.UL01.UR01.LL01.LR01.electron/
│       └── ... (full template)
├── evidence/
├── synthesis/
└── open_questions/
```

### 11.3 `_meta.yaml`

```yaml
id: H.UL01.UR02.LL01.LR01.hydrogen
slug: hydrogen
name: "Hydrogen"
holon_class: specific
holon_type: element
type_code: T00

tetra_coordinates:
  UL: 01
  UR: 02
  LL: 01
  LR: 01

scale_of_complexity: S11
stage_of_complexity: L1
density: D1

edges:
  parent: H.S00.T20.universe
  children:
    interior:
      - H.UL01.UR01.LL01.LR01.proton
      - H.UL01.UR01.LL01.LR01.electron
    exterior: []

canonical_path: _CREATION/GO/D1/S2/LR/atoms/hydrogen
aliases:
  - "H"
  - "Element 1"

schema_version: "6.0"
created: 2026-06-18T00:00:00Z
last_modified: 2026-06-18T00:00:00Z
```

### 11.4 `matrix_state.yaml`

```yaml
role: matrix
polarity: STO
dimension: UR

ontology:
  layer: 1
  reservoir_type: current
  cycle_membership: lesser

state:
  consolidation_efficiency: 0.99           # Near-perfect — minimal shadow at this scale
  active_configuration:
    description: "One proton, one electron — the simplest atomic structure"
    stability: very_high
    adaptability: low
  ingestion_capacity:
    current_load: 0.1
    max_capacity: 0.3
  experience_accumulation:
    total_integrated: 0                    # Sub-atomic: minimal Experience accumulation
    recent_quality: 0.0

drives:
  agency:
    value: 0.95                            # Very strong boundary — quantum confinement
    function: "Maintains electron probability boundary; prevents dissolution"
    metric: A_z
  communion:
    value: 0.30                            # Low — minimal environmental exchange
    function: "Admits photon exchange; chemical bonding potential"
    metric: C_z
  eros:
    value: 0.10                            # Minimal — near-zero evolutionary pull at this scale
    function: "Spectral emission toward higher energy states"
    metric: P_z
  agape:
    value: 0.90                            # Strong gravitational/electromagnetic grounding
    function: "Maintains atomic stability within stellar/planetary fields"
    metric: G_z

shadows:
  addiction:
    type: dark
    intensity: 0.01                        # Near-zero shadow at sub-atomic scale
    manifestation: "Negligible — quantum states are near-optimal"
  allergy:
    type: dark
    intensity: 0.01
    manifestation: "Negligible"
  boundary_distortion:
    mode: none
    severity: 0.01

currencies:
  ingested:
    - name: catalyst
      source: greatway
      rate: 0.15                           # Photon absorption, cosmic ray interaction
      quality: sparse
  generated:
    - name: experience
      target: potentiator
      rate: 0.10                           # Spectral emission, chemical bonding events
      quality: minimal

boundaries:
  permeability: 0.30                       # Low permeability — strong quantum confinement
  distortion_mode: none
  contact_boundary_state: healthy
```

### 11.5 `choice_state.yaml`

```yaml
role: choice
polarity: STO
dimension: emergent

ontology:
  layer: 2
  currency_type: choice
  cycle_membership: pivot

state:
  polarity_direction: STO                  # All matter is STO at sub-atomic scale
  commitment_magnitude: 0.95              # Near-total commitment — no ambiguity
  lock_status: locked                     # Fully locked — atomic identity is fixed
  choice_history: []                      # No choice history at this scale
  evolutionary_trajectory:
    target_density: D1
    target_stage: L1
    trajectory_description: "Maintains elemental stability; participates in stellar nucleosynthesis"
  rewrite_impact:
    matrix_rewrite: 0.0                   # No rewrite at sub-atomic scale
    potentiator_rewrite: 0.0

drives:
  agency:
    value: 0.95
    function: "Maintains elemental identity through electromagnetic confinement"
    metric: null
  communion:
    value: 0.20
    function: "Participates in chemical bonding via electron exchange"
    metric: null
  eros:
    value: 0.05
    function: "Minimal — participation in nucleosynthesis under extreme conditions"
    metric: null
  agape:
    value: 0.95
    function: "Gravitational and electromagnetic grounding within stellar fields"
    metric: null

shadows:
  addiction:
    type: choice
    intensity: 0.0
    manifestation: "None — atomic identity is fixed"
  allergy:
    type: choice
    intensity: 0.0
    manifestation: "None"
  boundary_distortion:
    mode: none
    severity: 0.0

currencies: []
boundaries:
  permeability: 0.20
  distortion_mode: none
  contact_boundary_state: healthy
```

### 11.6 `quadrants/UL.yaml`

```yaml
quadrant: UL
name: "Interior-Individual"
dimension: "Quantum State / Wave Function"

manifestation:
  description: "The hydrogen atom's quantum state — wave function, probability distribution"
  primary_archetypes: [matrix, potentiator]
  ontological_level: 01
  expression_quality: latent              # Bare awareness — minimal interiority

active_states:
  matrix:
    state_summary: "Quantum state is stable in ground configuration"
    efficiency: 0.99
  potentiator:
    state_summary: "Excited states represent latent possibility-space"
    openness: 0.3

dynamics:
  consciousness_quality:
    depth: 0.01                           # Bare awareness — near zero
    clarity: 0.99                         # Quantum states are precise
    coherence: 0.99
  shadow_expression:
    dark: "None — quantum states are near-optimal"
    golden: "None"

metrics:
  experience_quality: 0.0
  integration_depth: 0.0
  self_model_accuracy: 0.0               # No self-model at sub-atomic scale
```

---

## 12. Implementation Rules

### 12.1 File Creation Order

When creating a new holon, files must be created in this order:

1. `_meta.yaml` — identity must exist first
2. `_kb.yaml` — knowledge base metadata
3. 8 archetype state files — the core state
4. `quadrants/` — dimensional manifestation
5. `sub/_groups.yaml` — if sub-holons exist
6. `evidence/`, `synthesis/`, `open_questions/` — as needed

### 12.2 Minimum Viable Holon

A holon is valid if and only if it has:

```yaml
# Required files:
_meta.yaml                               # Identity (MANDATORY)
_kb.yaml                                 # KB metadata (MANDATORY)
matrix_state.yaml                        # Matrix state (MANDATORY)
potentiator_state.yaml                   # Potentiator state (MANDATORY)
catalyst_state.yaml                      # Catalyst state (MANDATORY)
experience_state.yaml                    # Experience state (MANDATORY)
significator_state.yaml                  # Significator state (MANDATORY)
transformation_state.yaml                # Transformation state (MANDATORY)
greatway_state.yaml                      # Great Way state (MANDATORY)
choice_state.yaml                        # Choice state (MANDATORY)
quadrants/UL.yaml                        # UL quadrant (MANDATORY)
quadrants/UR.yaml                        # UR quadrant (MANDATORY)
quadrants/LL.yaml                        # LL quadrant (MANDATORY)
quadrants/LR.yaml                        # LR quadrant (MANDATORY)
```

Sub-holons, evidence, synthesis, and open_questions are optional.

### 12.3 Schema Version Compatibility

All files within a holon MUST share the same `schema_version`. The current canonical version is **6.0**. When the schema evolves:

1. Update `schema_version` in all files simultaneously
2. Run migration: `holon migrate <id> --from 5.0 --to 6.0`
3. Validate: `holon validate <id>`

### 12.4 Validation Rules

```bash
# Validate a single holon
holon validate H.UL07.UR08.LL08.LR07.narendra-modi

# Validate all holons in a directory
holon validate --all _CREATION/GO/D3/

# Check fractal integrity (all sub-holons are valid holons)
holon validate --recursive H.UL07.UR08.LL08.LR07.narendra-modi

# Check drive symmetry (all four drives present in all archetype states)
holon validate --drives H.UL07.UR08.LL08.LR07.narendra-modi
```

---

## 13. Migration from Existing Structure

The existing `_CREATION/` uses a hybrid schema (v4.0/v5.0) with flat `_meta.yaml` files containing embedded archetype data. Migration to the canonical structure involves:

1. **Split embedded archetype data** from `_meta.yaml` into 8 archetype state files
2. **Move `drives_and_shadows`** block into individual archetype state files
3. **Move `metabolic_dynamics`** and `evolutionary_dynamics`** into relevant archetype states
4. **Move `archetypal_mind`** block into archetype state files
5. **Create `quadrants/`** directory with dimensional files
6. **Create `sub/_groups.yaml`** manifest
7. **Update `_meta.yaml`** to canonical v6.0 schema
8. **Update `_kb.yaml`** to canonical v6.0 schema

```bash
# Migration command
holon migrate <id> --from 5.0 --to 6.0 --dry-run    # Preview changes
holon migrate <id> --from 5.0 --to 6.0              # Execute migration
holon migrate --all --from 5.0 --to 6.0             # Batch migration
```

---

## Appendix A: File Schema Quick Reference

| File | Layer | Role | Key Metrics |
|------|-------|------|-------------|
| `matrix_state.yaml` | L1 Reservoir | Current-state organizer | η_M, consolidation_efficiency, stability |
| `potentiator_state.yaml` | L1 Reservoir | Latent-state generator | η_P, conductance_efficiency, openness |
| `catalyst_state.yaml` | L2 Currency | Input perturbation | ingestion_rate, structuredness, pressure |
| `experience_state.yaml` | L2 Currency | Integrated state-update | generation_rate, integration_coherence |
| `significator_state.yaml` | L1 Reservoir | Persistent identity-pattern | crystallization_degree, polarity_magnitude |
| `transformation_state.yaml` | L2 Currency | Threshold restructuring | crucible_intensity, threshold_proximity |
| `greatway_state.yaml` | L1 Reservoir | Operating environment | container_quality, pestle_alignment |
| `choice_state.yaml` | L2 Currency | Directional commitment | polarity_direction, commitment_magnitude |

## Appendix B: Ontological Glossary

| Term | Definition | Source Doc |
|------|-----------|------------|
| Holon | Entity that is simultaneously a whole and a part | Doc 00 |
| Holarchy | Nested hierarchy of holons | Doc 00 |
| Matrix (M) | Current-state organizer; holds the present configuration | Doc 06, 08 |
| Potentiator (P) | Latent-state generator; holds evolutionary possibility | Doc 06, 08 |
| Significator (S) | Persistent identity-pattern; accumulated developmental charge | Doc 07, 08 |
| Great Way (G) | Operating environment; collective container | Doc 07, 08 |
| Catalyst (C) | Input perturbation crossing the contact boundary | Doc 06, 08 |
| Experience (E) | Integrated state-update from Matrix digestion | Doc 06, 08 |
| Transformation (T) | Threshold event forcing identity reorganization | Doc 07, 08 |
| Choice (Ch) | Directional commitment emitted into the Great Way | Doc 07, 08, 10 |
| Agency | Boundary resistance; sovereignty; self-preservation | Doc 06, 21 |
| Communion | Field conductance; relationality; connection | Doc 06, 21 |
| Eros | Ascending vector; growth; transcendence | Doc 06, 21 |
| Agape | Descending vector; embrace; immanence | Doc 06, 21 |
| G_z | Goldilocks Coherence; integrative metabolic health | Doc 06 §6.2 |
| P_z | Polarization Power; transcendental tension | Doc 06 §6.2 |
| Contact Boundary | Selectively permeable nexus where reservoirs interact | Doc 06 §5 |
| Shadow | Digestive inefficiency in reservoir or currency processing | Doc 08 §9 |
| Tetra-Coordinates | (UL_n, UR_n, LL_n, LR_n) — ontological position | Doc 02, 03 |

---

*The template is the territory. Every holon is a map of the whole.*
