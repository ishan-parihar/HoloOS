# HoloOS v4.0: Integrated Fractal-Holographic Architecture

> *The general holon is not a separate ontological tree — it IS the collective of its instances. The type-group directory IS the general holon.*

---

## 1. The Core Insight: Integration Through the Fractal-Holographic Principle

The user's core requirement is: **general and specific holon science must be integrated, not separated.** The investigation reveals that the fractal-holographic principle itself provides the integration:

> "A collection of individual holons forming the collective holon, **is an individual holon in itself**."

Applied to architecture:
- A collection of civilization-instances (India, China, USA) forming the "Civilizations" type-group **IS a holon in itself** — the **general holon**
- The general holon is the **collective** of its specific instances
- Therefore, the general holon is not a separate tree — it is the **parent directory** that contains its instances

**There is no `_ONTOLOGY/` tree.** The general science lives *inside* the type-group directories that already exist in the holonic nesting. The architecture is ONE unified tree: `_UNIVERSE/`.

---

## 2. Three Holon Classes, One Unified Anatomy

Every directory that has a `_meta.yaml` is a holon. There are exactly three classes:

### 2.1 General Holon (`holon_class: general`)

**What it is**: The type-group directory itself — `Civilizations/`, `Religions/`, `People/`, `States/`

**What it holds**: Type-level science — "What is a civilization *as such*?" "What are the universal laws of religious emergence?"

**Where it sits**: Inside a parent holon's `Interior/_sub/` or `Exterior/_sub/`

**Contains**: Specific holon instances as child directories

### 2.2 Specific Holon (`holon_class: specific`)

**What it is**: A named instance — India, Hinduism, Modi, UPI

**What it holds**: Instance-level science — "What is India *specifically*?"

**Where it sits**: Inside a general holon (type-group) directory

**Contains**: Substrate holons in Interior/_sub/ and Exterior/_sub/

### 2.3 Stage Holon (`holon_class: stage`)

**What it is**: A developmental-depth research unit within any general or specific holon

**What it holds**: "This holon at this stage of complexity"

**Where it sits**: Inside `_Stages/` of its parent holon, or within `_Lines/{line}/_Stages/`

**Contains**: Lighter anatomy — no `_sub/`, no recursive `_Stages/`

---

## 3. The Three Axes: Developmental Depth, Current State, and Lines of Development

Every general and specific holon has THREE complementary research axes:

### `_Stages/` — Developmental Depth (Diachronic)

The holon *across time and complexity*. Each stage directory is a stage-holon representing this entity's expression at that developmental stage.

### `Interior/` + `Exterior/` — Current State (Synchronic)

The holon *as it exists now*, at its current center of gravity.
- `Interior/` = the holon's own interiority (consciousness, psyche, shadow, cultural depth)
- `Exterior/` = the holon's own exteriority (behavior, systems, structures, institutions) UR-Type holons remain here.

### `_Lines/` — Lines of Development (Typological & Universal)

Development is not a single monolithic climb. It occurs across multiple distinct **Lines of Development**. How a holon leverages, organizes, and sophisticates its environment is unique to its typology. 

- **Universal Lines**: Common to almost all holons (e.g., Cognitive, Moral, Relational, Technological/Systemic).
- **Typology-Specific Lines**: Dictated by the `holon_type` (e.g., a "Religion" holon has a "Theological" line; a "Civilization" has an "Infrastructural" line).
- **Technological Development**: Tracked as an explicit *line of development* (e.g., `_Lines/Technological/`) for a holon, indicating its mastery over technology at its scale, distinct from the physical technology artifacts nested in its `Exterior/_sub/`.

---

## 4. Data-Driven Stage Assessment (The CCI Architecture)

Stage assessment in HoloOS v4.0 is **never arbitrary**. It is computed bottom-up based on ground-data, utilizing the Cumulative Consciousness Index (CCI) architecture. "Stage of Scale Complexity" (ontological layer) and "Intra-Holon Stage Coherence" (developmental health) are distinct.

### The Three-Layer Scoring Hierarchy

1. **Layer 1: Module Health Scores (Per Line × Stage)**
   - Located in: `_Lines/{line}/_Stages/{stage}/_meta.yaml`
   - Computes: `capacity` + `drive_health` + `shadow_integration`

2. **Layer 2: Line Scores (Per Line)**
   - Located in: `_Lines/{line}/_meta.yaml`
   - Aggregates the 8 stage-module health scores for that specific line.

3. **Layer 3: Cumulative Consciousness Index (CCI)**
   - Located in: The root `_meta.yaml` of the holon.
   - Aggregates all Line Scores into a single composite index and calculates the true Center of Gravity (CoG).

---

## 5. Concrete Walk-Through: India (Civilization)

Here is how the fully integrated anatomy looks for India, featuring Lines, Stages, and computed CCI.

```
_UNIVERSE/
  .../
    Civilizations/                          ← GENERAL HOLON: civilizations
      india/                                ← SPECIFIC HOLON: India
        ├── _meta.yaml                      # Computes CCI, CoG (e.g., S06a) from _Lines/
        ├── _PROFILE.md
        ├── _NARRATIVE.md
        ├── _Evidence/
        ├── _Synthesis/
        │
        ├── _Lines/                         ← LINES OF DEVELOPMENT
        │   ├── Technological/
        │   │   ├── _meta.yaml              # Layer 2: Line Score
        │   │   ├── _SYNTHESIS.md
        │   │   └── _Stages/                ← Layer 1: Module Health Scores
        │   │       ├── S04_Symbolic/
        │   │       │   └── _meta.yaml      # Health, Capacity, Drive, Shadow at S04
        │   │       └── S05a_Conceptual/
        │   ├── Economic/
        │   ├── Moral_Cultural/
        │   └── Governance/
        │
        ├── _Stages/                        ← CROSS-LINE DEVELOPMENTAL DEPTH
        │   ├── S04_Symbolic/               # Synthesizes across all Lines at S04
        │   │   ├── _meta.yaml
        │   │   └── _SYNTHESIS.md
        │   └── S06a_Formal/
        │
        ├── Interior/                       ← CURRENT STATE: Interiority
        │   ├── _focal/_Aspects/
        │   │   ├── Civilizational_Psyche/
        │   │   └── Shadow_Architecture/
        │   └── _sub/
        │       ├── People/                 ← GENERAL HOLON
        │       │   └── modi/
        │       └── Religions/              ← GENERAL HOLON
        │           └── hinduism/
        │
        └── Exterior/                       ← CURRENT STATE: Exteriority (UR Types here)
            ├── _focal/_Aspects/
            │   ├── Governance_Structures/
            │   └── Technological_Infrastructure/
            └── _sub/
                ├── States/                 ← GENERAL HOLON
                └── Things/                 ← GENERAL HOLON (UR-Type Artifacts)
                    └── upi/                ← SPECIFIC HOLON
```

---

## 6. Holon Placement: Interior vs Exterior

The current system places holon types in specific quadrants (UL/UR/LL/LR). The new system maps to **Interior** or **Exterior**, with UR-Types remaining strictly in the Exterior.

### Placement Rules

```yaml
holon_type_placement_v4:
  # ── Interior Substrate Holons ──────────────────────
  # These compose the parent holon's INTERIORITY (UL / LL)
  person:          { dimension: Interior, under_dir: People }
  religion:        { dimension: Interior, under_dir: Religions }
  ideology:        { dimension: Interior, under_dir: Ideologies }
  language:        { dimension: Interior, under_dir: Languages }
  movement:        { dimension: Interior, under_dir: Movements }
  identity_group:  { dimension: Interior, under_dir: Identity_Groups }

  # ── Exterior Substrate Holons ──────────────────────
  # These compose the parent holon's EXTERIORITY (UR / LR)
  galaxy:          { dimension: Exterior, under_dir: Galaxies }
  planet:          { dimension: Exterior, under_dir: Planets }
  civilization:    { dimension: Exterior, under_dir: Civilizations }
  state:           { dimension: Exterior, under_dir: States }
  organization:    { dimension: Exterior, under_dir: Organizations }
  family:          { dimension: Exterior, under_dir: Families }
  technology:      { dimension: Exterior, under_dir: Things }      # UR-Type
  document:        { dimension: Exterior, under_dir: Things }      # UR-Type
  legal_document:  { dimension: Exterior, under_dir: Things }      # UR-Type
```

---

## 7. `_meta.yaml` v4.0 Schema

### Root Holon `_meta.yaml` (Layer 3)

```yaml
# ─── Identity ──────────────────────────────────────
holon_id: H.S06a.LR.india
slug: india
name: India
holon_type: civilization
holon_class: specific                     # general | specific | stage

# ─── Computed Complexity (The CCI) ─────────────────
# These values are COMPILED from the _Lines/ directory, not arbitrary
stage_of_complexity: S06a                 # Computed Center of Gravity (CoG)
cumulative_consciousness_index: 0.68      # Computed overall health/maturity
holonic_integrity: 0.82                   # Lower-stage health relative to upper-stage
balance_multiplier: 0.91                  # Harmony across lines

# ─── Vertical Relations ────────────────────────────
relations:
  vertical:
    superstrate: H.S01.LR.earth           
    general_parent: _Civilizations         
    substrates:
      interior: [H.S06a.UL.modi, H.S05a.LL.hinduism]
      exterior: [H.S06a.LR.maharashtra, H.S06a.UR.upi]

# ─── Metabolic, Evolutionary, Drives (from v3) ────
metabolic_dynamics: { ... }
evolutionary_dynamics: { ... }
drives_and_shadows: { ... }
```

### Line Module `_meta.yaml` (Layer 1 - e.g. `_Lines/Technological/_Stages/S04/_meta.yaml`)

```yaml
holon_class: module
line: Technological
stage: S04_Symbolic
health_score: 0.85
components:
  capacity: 0.90
  drive_health: 0.80
  shadow_integration: 0.85
  theta_decay: 0.0
```

---

## 8. Migration Path

### Phase 1: Schema & Taxonomy
- Write `taxonomy_v4.yaml` with stage-based scale codes + Interior/Exterior placement.
- Define Universal and Typology-Specific `lines_of_development` in the taxonomy.
- Write `holon_meta_v4.schema.json` with CCI integration.

### Phase 2: Structural Conversion
- Convert 4-quadrant directories (UL/UR/LL/LR) → 2-dimension directories (Interior/Exterior).
- Migrate sub-holon placements: `LL/_sub/Religions/` → `Interior/_sub/Religions/`; `UR/_sub/Things/` → `Exterior/_sub/Things/`.

### Phase 3: General Holon Scaffolding
- Add `_meta.yaml` (holon_class: general) to every type-group directory.

### Phase 4: Lines & Diagnostic Scaffolding
- Scaffold `_Lines/` directories for each holon based on its typology.
- Populate Layer 1 (`_Lines/{line}/_Stages/`) and Layer 2 (`_Lines/{line}/_meta.yaml`) scaffolding.
- Update CLI to automatically compute root `_meta.yaml` stage and CCI from the diagnostic directories.

### Phase 5: CLI & Library Updates
- Update `scaffold.py` for v4 anatomy (including `_Lines/`).
- Implement the CCI compilation algorithm in `validate.py` or a new `diagnostics.py`.
- Update `aggregate` command for general-holon synthesis.

---

## 9. Open Questions (Resolved & Pending)

> [!NOTE]
> **Resolved (Q1): UR-Type Holons and Lines of Development**
> UR-Type holons (technologies, documents) remain in the `Exterior/` substrate. Technological mastery and sophistication, however, are captured as a **Line of Development** (e.g., `_Lines/Technological/`) for the parent holon itself, generalizing how the holon leverages its environment.

> [!NOTE]
> **Resolved (Q2): Stage-Holon Arbitrariness**
> Stage assessment is no longer arbitrary. It is mathematically compiled using the CCI architecture. The `_Lines/` directory acts as the diagnostic bedrock, computing Module Health (Layer 1) -> Line Score (Layer 2) -> Cumulative Consciousness Index & CoG (Layer 3 in the root `_meta.yaml`).

> [!IMPORTANT]
> **Q3: How to handle the Universe root holon?**
> In the current system, `universe/` is the root with everything nested inside it. In v4, should `_UNIVERSE/` itself BE the universe holon (with `_meta.yaml` at the root), or should there be a `_UNIVERSE/universe/` directory? The root-as-holon is cleaner but breaks the pattern of holons-inside-type-groups.
