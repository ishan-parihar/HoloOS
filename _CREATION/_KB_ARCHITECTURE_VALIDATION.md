# KB Architecture — Active R&D Validation Map

> **Purpose:** this document gives the user a complete map of the current KB
> architecture so it can be validated for active R&D. It is a SNAPSHOT as of
> 2026-07-04 (after the 08.8.33 red-team pass + J-STRAT-6/7 implementation + the
> open-joints kanban).

---

## 0. The Three-Pillar Architecture

The HoloOS KB is structured as three pillars, each with a distinct role:

```
HoloOS/
├── _THEORY/         ← The FRAMEWORK (the invariant — how ALL holons work)
├── _CREATION/       ← The KB (the INSTANTIATIONS — specific holons being researched)
├── _INSTRUMENTS/    ← The TOOLING (the CLI/MCP/templates/schemas that operate on both)
└── _RESEARCH/       ← R&D work-in-progress (sub-agent syntheses, briefings, investigations)
```

| Pillar | Role | Status |
|---|---|---|
| **`_THEORY/`** | The canonical framework — epistemology, ontology, witnesses, applications, instrumentation | 133 docs across 5 subdirs (10 epistemology + 69 ontology + 14 witnesses + 11 applications + 15 instrumentation + 14 archive) |
| **`_CREATION/`** | The KB — the actual holons being researched (currently empty, scaffolded for Octave N) | 5 octave-level dirs + 7 density dirs + General/ (no holons populated yet) |
| **`_INSTRUMENTS/`** | The tooling — CLI (1), lib modules (51), templates (24), schemas (30), MCP server (30 tools) | Fully operational; 30 MCP tools registered |

---

## 1. The `_THEORY/` Framework

### 1.1 The Waterfall Structure

```
_THEORY/
├── 01_Epistemology/    ← How we know: the METHOD (10 docs)
├── 02_Ontology/        ← What is: the MODELS (69 docs)
├── 03_Witnesses/       ← What corroborates: EXTERNAL KNOWLEDGE (14 docs + 22 raw JSONs)
├── 04_Applications/    ← What we do with it: DERIVED FRAMEWORKS (11 docs)
├── 05_Instrumentation/ ← How we tool it: CLI/MCP/KB DESIGN (15 docs)
└── 99_ARCHIVE/         ← Stale/superseded material (14 docs)
```

### 1.2 The Epistemology (10 docs)

The method — how all claims are derived, red-teamed, and validated.

| Doc | Title |
|---|---|
| 0 | Method of Holonic Inquiry |
| 1 | Grounding Discipline |
| 2 | Red-Team Protocol |
| 3 | Derivation Patterns |
| 4 | Type Validation Protocol |
| 5 | Active Refactor Methodology |
| 6 | Holonic Semantics Protocol |
| 7 | Meta-Perspectival Audit |
| provenance/ | The QIM excision case study |

### 1.3 The Ontology (69 docs — including the new 08.8.32 + 08.8.33)

The models — what the holonic architecture IS. Numbered in dependency/study order.

**Foundational (01.x-07.x):**
- 00.md — the master map
- 01.x — Primordial Architecture, Tetra-Axes, Scalar Metric, Intelligent-Infinity Distribution
- 02.x — Microcosmic/Macrocosmic Metabolic Architecture, Holonic Typology, Significator Valence
- 03.x — Universal Archetype Anatomy, 22 Named Archetypes Index
- 04.x — Complexity Differentiation, Intra-Holonic Specialization, Mind/Body/Spirit Complex Architectures, Biological Compartmentalization
- 05.x — Causal/Subtle/Gross Realm Octaves + the inter-octave bridges
- 06.x — Involution Sequence, Previous Octaves, Universal Evolutionary Protocol
- 07.x — Applied Holonics
- 08.1-08.7 — Synthesis docs (Attractor Field, Vibrational Frequency, Gz/Pz, Polarity, Extra-Holonic, Previous-Octaves Research)

**Active R&D (08.8.x — 30 docs):**
- 08.8 — Redesigned Coordinate System (V/C/R/N)
- 08.8.1-08.8.5 — Verticality, Collectivity, Realm-Placement, Nesting, Post-Redesign Audit
- 08.8.6-08.8.10 — Ontological Foundations, Primal Distortion Genesis, Quantum Realm Backtrace, Depth Asymmetry, Dimensions/Universes
- 08.8.11-08.8.15 — CLI Upgrade, Big-Bang Phenomenological Fracture, Universal CLI Navigation, Phase-Transition Significator-Liminality, J-PF Open Joints
- 08.8.16-08.8.20 — Intelligent-Infinity Indigo-Ray DNA-Phantom, Holonically-Universal Semantics, J-HUS Resolution, Pre-KB Gaps, KB Architecture
- 08.8.21-08.8.25 — MCP/CLI RnD, Vibrational-Frequency vs Energy-Ray-Centers, Cross-Octave Complex Architecture, System Emergence Compartmentalization, Holonic Dynamics Grounded
- 08.8.26-08.8.28 — Archetypal Component Architecture, Ontological Restructuring + CLI Lens, HoloOS Next-Phase Architecture
- 08.8.30 — R&D KB Operationalization
- 08.8.31 — KB Correction + Cross-Octave Domains
- **08.8.32 — Intra-Holonic Stratification + General-Science Mapping (this pass's predecessor)**
- **08.8.33 — Red-Team Stratification Correction (NEW in this pass)**

**Active R&D register:**
- `OPEN_JOINTS.md` — the canonical open-joints register (211 joints across 24 series, 13 resolved, 198 open)
- `_JOINTS_META.yaml` — the sidecar metadata file for tags + linked holons (NEW in this pass)
- `OPEN_JOINTS.md` is the source-of-truth; `_JOINTS_META.yaml` is the kanban metadata sidecar

### 1.4 The Witnesses (14 docs + 22 raw JSONs — restructured in the prior pass)

```
03_Witnesses/
├── README.md                              ← The witness discipline + map
├── 00_Witness_Index.md                    ← Master witness catalogue
├── 01_law_of_one/                         ← 7 structural wrapper docs + 22 raw JSONs in _raw/
├── 02_developmental_psychology/           ← placeholder (pending upload)
├── 03_biology/                            ← placeholder (pending upload)
├── 04_physics/                            ← placeholder (pending upload)
└── 05_cross_tradition/                    ← placeholder (pending upload)
```

Every witness doc follows the standard `_THEORY/` template (YAML frontmatter → Executive Summary → Concept Inventory → Witness↔Ontology Cross-Reference → Witness Voice Preservation → What This Witness Contributes → Open Joints → Status & Maintenance). Each has a stable Doc ID (e.g., `W-LOO-HS`) for cross-referencing from ontology docs.

### 1.5 The Applications (11 docs)

Derived assessment frameworks — what we DO with the ontology.

- `civilization_assessment/` — CAT, LSAP, AQAL applied to leaders/civilizations, research prompts
- `collective_patterns/` — cultural gravity, elite capture, mimetic warfare, weaponized trauma

### 1.6 The Instrumentation (15 docs)

CLI/MCP/KB design docs — how we TOOL the framework.

- `CLI_UPGRADE_PROTOCOL.md` — the mandatory protocol for CLI upgrades
- (historical design docs retained for provenance)

---

## 2. The `_CREATION/` KB

### 2.1 The Octave-Agnostic Density-Naming Structure (per 08.8.31)

```
_CREATION/
├── _Octave_N/                  ← Our octave (the current focal octave)
│   ├── General/                ← General-holons (sciences span all D/R) — per 08.8.30 + 08.8.31
│   ├── D1_RedRay/              ← D1: elemental substrate (carries Free Will, N-3's harvest)
│   ├── D2_OrangeRay/           ← D2: growth substrate (carries Love, N-2's harvest)
│   ├── D3_YellowRay/           ← D3: self-conscious substrate (carries Light, N-1's harvest)
│   ├── D4_GreenRay/            ← D4: collective substrate (our octave's contribution)
│   ├── D5_BlueRay/             ← D5: archetypal substrate (our octave's contribution)
│   ├── D6_IndigoRay/           ← D6: unity substrate (Indigo-Ray access to source-field)
│   └── D7_VioletRay/           ← D7: completion substrate (gateway to octave-closure)
├── _Octave_N-1/                ← Light-establishing octave (behind the Veil)
├── _Octave_N-2/                ← Love-establishing octave (behind the Veil)
├── _Octave_N-3/                ← Free-Will-establishing octave (behind the Veil)
└── _Octave_N-X/                ← Pre-Law octaves (indefinite/uncertain, behind the Veil)
```

**Key design points (per 08.8.31):**
- **NO `_Gross/_Subtle/_Causal/` directories** — the realm is a `_meta.yaml` field, not a directory (corrects the prior violation)
- **`General/` at the OCTAVE level** — sciences span all densities + realms, so they live at `_Octave_N/General/<science>/`
- **Specific holons at the DENSITY level** — individual holons (Modi, India) live at `_Octave_N/D3_YellowRay/`
- **`higher_octave_influences` in each holon's `_meta.yaml`** — the Higher Self and M/B/S Totality are recorded as potentiated superstrate influences

### 2.2 The General-Science Holon Structure (per 08.8.32 + 08.8.33)

For each general-science holon (psychology, biology, physics, etc.):

```
_Octave_N/General/<science>/
├── _meta.yaml                          ← V=N, D=*, R=* (spans all densities + realms)
├── _PROFILE.md                         ← What the science IS in Octave N
├── _STRATIFIED_INFLUENCES.md           ← NEW (J-STRAT-6, per 08.8.33) — the 3×2 stratification map
├── _SYNTHESIS_COORDINATION.md          ← NEW (J-STRAT-7, per 08.8.33) — the 7-hierarchy × 3-relation × 2-activation checklist
├── _NARRATIVE.md
├── _RELATIONS.md
├── _OPEN_QUESTIONS.md
├── _TIMELINE.yaml
├── _INDEX.md
├── _COVERAGE.md
├── _SubHolons/
│   ├── D1/                             ← D1-level instances of this science
│   ├── D2/
│   ├── D3/                             ← (the standard instance — e.g., D3 psychology = self-conscious Mind)
│   ├── D4/
│   ├── D5/
│   ├── D6/
│   └── D7/
├── _focal/                             ← The 4-quadrant focal structure (UL/UR/LL/LR)
├── _sub/                               ← The 4-quadrant sub-holons structure
├── _Lines/                             ← The developmental lines
├── _Evidence/                          ← Evidence (Datasets, Primary, Secondary, AI_Generated, Images)
└── _Synthesis/                         ← Synthesis outputs
```

### 2.3 The Specific-Holon Structure

For each specific holon (Modi, India, etc.):

```
_Octave_N/D3_YellowRay/<slug>/
├── _meta.yaml                          ← V=N.D3, R=Gross/Subtle/etc., C=<constituents>
│   └── higher_octave_influences:       ← The higher-octave-influence axis (per 08.8.31 §3.4)
│       higher_self: {density: 6, realm: Causal, status: potentiated}
│       totality: {density: 7, realm: Causal, status: potentiated}
├── _PROFILE.md
├── _STRATIFIED_INFLUENCES.md           ← NEW (J-STRAT-6) — RECOMMENDED for specific holons
├── _SYNTHESIS_COORDINATION.md          ← NEW (J-STRAT-7) — RECOMMENDED for specific holons
├── _NARRATIVE.md
├── _RELATIONS.md
├── _OPEN_QUESTIONS.md
├── _TIMELINE.yaml
├── _INDEX.md
├── _kb.yaml                            ← Research-state tracking (provenance, events, status)
├── _focal/_sub/_Lines/_Evidence/_Synthesis/   ← (same as general-holon)
└── _SubHolons/                         ← Sub-holons (e.g., Modi's psychology, Modi's sociology, etc.)
```

### 2.4 KB Population Status

**The KB is currently EMPTY** — the directory structure is scaffolded (Octave N + 7 densities + General/), but no holons have been populated yet. The scaffold is READY for active R&D.

---

## 3. The `_INSTRUMENTS/` Tooling

### 3.1 The CLI (`holos`)

The CLI is at `_INSTRUMENTS/cli/holos.py` (~5700 lines, ~110 commands). The major command groups:

| Group | Commands | Purpose |
|---|---|---|
| **Holon CRUD** | `create-holon`, `move`, `delete`, `add-aspect`, `relate`, `update-meta` | Create and manage holons |
| **Navigation** | `info`, `list`, `tree`, `find`, `search`, `query`, `explore`, `view`, `graph` | Navigate the holarchy |
| **Validation** | `validate`, `audit`, `check`, `check-structural`, `lint`, `validate-meta` | Validate holons and structure |
| **Metabolism** | `state`, `goldilocks`, `transition`, `timeline`, `compile-timeline`, `synthesize`, `readiness`, `agenda`, `brief` | The lesser/greater cycle |
| **Stratification** | `scaffold position`, `scaffold octave`, `attractor`, `archetype`, `health`, `ray`, `project`, `holograph`, `lineage` | The V/C/R/N coordinate system |
| **Specialization** | `specialize`, `shadow`, `bridge`, `bridge-list`, `motif` | The compartmentalization mechanism |
| **Theory** | `docs`, `theory`, `lens` | Navigate the `_THEORY/` framework |
| **Investigations** | `investigation`, `research`, `prompts` | R&D workflow |
| **KB** | `kb show`, `kb init`, `kb split`, `kb event`, `kb reconcile`, `kb elevate`, `kb-ensure-all` | Research-state tracking |
| **Joints (NEW)** | `joints`, `joints list`, `joints show`, `joints stats`, `joints tag`, `joints untag`, `joints link`, `joints unlink`, `joints same-as`, `joints by-tag`, `joints by-holon` | Open-joints kanban (per 08.8.33 §4.3) |

### 3.2 The Library (`lib/`)

51 Python modules. Key ones for this pass:

| Module | Purpose |
|---|---|
| `lib/scaffold.py` | Holon scaffolding — creates the directory structure + renders templates |
| `lib/templates.py` | Jinja2 template renderer — renders `_STRATIFIED_INFLUENCES.md` and `_SYNTHESIS_COORDINATION.md` (NEW) |
| `lib/open_joints.py` | Open-joints kanban — parses `OPEN_JOINTS.md` + sidecar metadata (NEW) |
| `lib/witness.py` | Witness integration (Cosmology witness) |
| `lib/agent_api.py` | The agent API — used by the MCP server |
| `lib/holon.py` | Holon discovery, ID derivation, parent-finding |
| `lib/frequency.py` | The V/C/R/N coordinate system |
| `lib/ontology.py` | Ontology-doc navigation |

### 3.3 The Templates (`templates/`)

24 Jinja2 templates. The new ones in this pass:

| Template | Renders | Purpose |
|---|---|---|
| `holon/base/_STRATIFIED_INFLUENCES.md.j2` (NEW) | `_STRATIFIED_INFLUENCES.md` | The 3×2 corrected stratification map for a holon (per 08.8.33 §4.1, J-STRAT-6) |
| `holon/base/_SYNTHESIS_COORDINATION.md.j2` (NEW) | `_SYNTHESIS_COORDINATION.md` | The 7-hierarchy × 3-relation × 2-activation checklist (per 08.8.33 §4.2, J-STRAT-7) |

Both templates are wired into `TemplateRenderer.render_holon_root()` and `scaffold_holon()`, so every NEW holon scaffolded will automatically get both documents.

### 3.4 The Schemas (`schemas/`)

30 schema files. The major ones:

- `holon_meta.schema.json` — the `_meta.yaml` schema
- `doc_frontmatter_v2.schema.json` — the doc frontmatter schema
- `synthesis_frontmatter.schema.json` — the synthesis-doc frontmatter schema
- `profile_frontmatter.schema.json` — the `_PROFILE.md` frontmatter schema
- `taxonomy/` — 23 taxonomy YAML files (scale codes, type codes, stage codes, dimensions, etc.)

### 3.5 The MCP Server (`mcp_server.py`)

30 MCP tools (was 28; +2 new in this pass). The new tools:

| Tool | Purpose |
|---|---|
| `holos_joints` (NEW) | Open-joints kanban — list/show/stats/tag/untag/link/unlink/same_as/by_tag/by_holon/board |
| `holos_stratified_influences` (NEW) | Read or render the `_STRATIFIED_INFLUENCES.md` document for a holon |

The other 28 tools cover: `holos_get`, `holos_find`, `holos_query`, `holos_create`, `holos_relate`, `holos_lineage`, `holos_lens`, `holos_docs`, `holos_theory`, `holos_attractor`, `holos_archetype`, `holos_health`, `holos_specialize`, `holos_ray`, `holos_project`, `holos_holograph`, `holos_aggregate`, `holos_parents`, `holos_children`, etc.

---

## 4. The Open-Joints Kanban (NEW in this pass)

### 4.1 The Architecture

```
_THEORY/02_Ontology/
├── OPEN_JOINTS.md          ← The CANONICAL SOURCE (human-editable markdown — 211 joints)
└── _JOINTS_META.yaml       ← The sidemeta sidecar (machine-writable — tags + linked holons)
```

The kanban is a STRUCTURED PARSER over `OPEN_JOINTS.md` — there is no separate database. The markdown file is the source-of-truth; humans edit it directly. The sidecar `_JOINTS_META.yaml` stores the kanban-specific metadata (tags, linked holons) that the markdown table format can't naturally hold.

### 4.2 The Kanban Features

| Feature | How it works |
|---|---|
| **Status tracking** | Parsed from the emoji + text in the markdown table cell (🔴 OPEN, 🟡 IN PROGRESS / PARTIALLY RESOLVED, 🟢 RESOLVED, ⚫ SUPERSEDED) |
| **Tags** | Stored in `_JOINTS_META.yaml` under `joints.<joint_id>.tags`. Added/removed via `holos joints tag` / `holos joints untag` |
| **Linked holons** | Stored in `_JOINTS_META.yaml` under `joints.<joint_id>.linked_holons`. Added/removed via `holos joints link` / `holos joints unlink` |
| **Priority** | Parsed from the Priority Recommendations section (HIGH/MEDIUM/LOW) |
| **Same-as links** | Parsed from the question text ("same as J-COCA-5") + can be added via `holos joints same-as` |
| **Resolution log** | Parsed from the Resolution Log table at the bottom of the markdown file |

### 4.3 The CLI Commands

```bash
# View the kanban board (default — columns by status)
holos joints

# List joints with filters
holos joints list --status OPEN
holos joints list --series J-STRAT
holos joints list --tag psychology
holos joints list --priority HIGH
holos joints list --holon H.N.D3.S3.C9.G.india
holos joints list --verbose   # full details, not just brief

# Show one joint in detail
holos joints show J-STRAT-3

# Show statistics
holos joints stats

# Tag / untag
holos joints tag J-STRAT-3 cross-octave
holos joints untag J-STRAT-3 cross-octave

# Link / unlink holons
holos joints link J-STRAT-3 H.N.D3.S3.C9.G.india
holos joints unlink J-STRAT-3 H.N.D3.S3.C9.G.india

# Mark two joints as same-as each other
holos joints same-as J-STRAT-3 J-COCA-5

# Group views
holos joints by-tag
holos joints by-holon

# JSON output (for AI agents / scripting)
holos joints list --series J-STRAT --json
holos joints show J-STRAT-3 --json
holos joints stats --json
```

### 4.4 The MCP Tools (for AI agents)

```python
# List joints with filters
holos_joints(action="list", series="J-STRAT")

# Show one joint
holos_joints(action="show", joint_id="J-STRAT-3")

# Get statistics
holos_joints(action="stats")

# Tag a joint
holos_joints(action="tag", joint_id="J-STRAT-3", tag="psychology")

# Link a joint to a holon
holos_joints(action="link", joint_id="J-STRAT-3", holon_id="H.N.D3.S3.C9.G.india")

# Group views
holos_joints(action="by_tag")
holos_joints(action="by_holon")

# Render the kanban board
holos_joints(action="board")
```

### 4.5 Current Kanban State

```
Total joints:           211
  🔴 OPEN:              193
  🟡 IN PROGRESS:         3  (J-STRAT-6, J-STRAT-7, J-RT-8)
  🟡 PARTIALLY RESOLVED:  2  (J-INV-1, J-INV-2)
  🟢 RESOLVED:           13

By priority:
  HIGH:    9
  MEDIUM: 12
  LOW:     6

Series count:     24  (J-INV, J-VERT, J-COLL, J-REALM, J-NEST, J-PDG, ..., J-STRAT, J-WIT, J-RT, J-CLI, ...)
Tag count:         7  (stratification, cross-octave, higher-self, totality, psychology, scaffold, cli)
Linked holons:     1  (H.N.D3.S3.C9.G.india → J-STRAT-3)
```

---

## 5. The Stratification Templates (NEW in this pass)

### 5.1 `_STRATIFIED_INFLUENCES.md` (J-STRAT-6)

Every NEW holon scaffolded gets this document automatically. It contains:

- §1 The holon's coordinate (V, D, S, C, R, complex)
- §2 The 3×2 corrected stratification matrix (per 08.8.33 §2.3) + density-parametric articulation (per §2.4)
- §3 The S-axis cross-cut (per §2.5) — the lesser-cycle vertical (S1-S7) as a distinct hierarchy
- §4 The 5-position stratified-influences diagram (per §3.1)
- §5 The 6 influence pathways (per §3.2)
- §6 The bidirectional reciprocity notes (per §3.3)
- §7 The S-axis activation-state table (per §3.4)
- §8 Open joints specific to this holon's stratification

### 5.2 `_SYNTHESIS_COORDINATION.md` (J-STRAT-7)

Every NEW holon scaffolded gets this document automatically. It is a CHECKLIST that prompts the R&D agent to address:

- §1 The 7-hierarchy checklist:
  - §1.1 The vertical-D hierarchy (D1-D7)
  - §1.2 The vertical-S hierarchy (S1-S7)
  - §1.3 The axial hierarchy (octaves N-3 to N+1)
  - §1.4 The realm hierarchy (Gross, Subtle, Causal)
  - §1.5 The complex hierarchy (Body, Mind, Spirit)
  - §1.6 The witness-tradition hierarchy
  - §1.7 The general-holon / specific-holon hierarchy
- §2 The 3-relation × 2-activation checklist (6 stratification cells)
- §3 The 6 influence pathways checklist
- §4 The synthesis-coordination-protocol sign-off

### 5.3 Wiring

Both templates are wired into:
- `lib/templates.py::TemplateRenderer.render_holon_root()` — renders both templates with the holon's context
- `lib/scaffold.py::scaffold_holon()` — writes both files to the holon's directory during scaffolding
- The MCP `holos_stratified_influences` tool — can render the template on-demand for any coordinate

---

## 6. The Active R&D Workflow

### 6.1 Starting a New Research Topic

```bash
# 1. Check the open-joints kanban for relevant work
holos joints list --priority HIGH
holos joints list --tag psychology

# 2. Pick a joint to work on (e.g., J-STRAT-3 — cross-octave complex correspondence)
holos joints show J-STRAT-3

# 3. Tag it with your topic + link it to the holon you're researching
holos joints tag J-STRAT-3 my-research-topic
holos joints link J-STRAT-3 H.N.D3.S3.C9.G.india

# 4. Scaffold a new holon (gets _STRATIFIED_INFLUENCES.md + _SYNTHESIS_COORDINATION.md automatically)
holos create-holon --name "Modi Psychology" --type thing --scale S20 \
    --density 3 --sub-density 5 --realm Subtle --collectivity 0 \
    --parent _CREATION/_Octave_N/General/psychology/_SubHolons/D3

# 5. Populate the stratification documents
#    (fill in the *(fill in: ...)* placeholders in _STRATIFIED_INFLUENCES.md and _SYNTHESIS_COORDINATION.md)

# 6. When the research resolves the joint, mark it resolved (in OPEN_JOINTS.md, since that's the canonical source)
#    Then add the resolution to the Resolution Log table
```

### 6.2 For AI Agents (via MCP)

```python
# 1. Get the kanban board
result = holos_joints(action="board")

# 2. Find high-priority open joints
result = holos_joints(action="list", priority="HIGH", status="OPEN")

# 3. Show a specific joint
result = holos_joints(action="show", joint_id="J-STRAT-3")

# 4. Render the stratification template for a coordinate
result = holos_stratified_influences(
    action="render",
    coordinate={
        "octave": "N", "density": 3, "sub_density": 5,
        "collectivity": 0.0, "realm": "Subtle",
        "slug": "modi-psychology", "name": "Modi Psychology"
    }
)

# 5. Tag and link as you work
holos_joints(action="tag", joint_id="J-STRAT-3", tag="modi-research")
holos_joints(action="link", joint_id="J-STRAT-3", holon_id="H.N.D3.S5.C0.S.modi-psychology")
```

---

## 7. Validation Points for the User

Please validate the following:

1. **The 3×2 stratification model (08.8.33 §2)** — does the corrected model (constitutive-ground / strate-proper / developmental-attractor × embedded / emergent) adequately capture the intra-holonic stratification? Or are there further depth-relations to distinguish?

2. **The 5-position psychology diagram (08.8.33 §3)** — does the corrected diagram (constitutive-ground-below / embedded-substrate-left / current-focal-center / developmental-attractor-right / higher-octave-influence-above) adequately map the stratified influences? Are the 6 arrows correct?

3. **The `_STRATIFIED_INFLUENCES.md` template** — is the template structure (§1-§9) adequate for capturing a holon's stratification? Are there sections missing or redundant?

4. **The `_SYNTHESIS_COORDINATION.md` template** — is the 7-hierarchy checklist complete? Are there hierarchies missing (e.g., the temporal/history hierarchy, the scale hierarchy)?

5. **The open-joints kanban** — is the kanban structure (status + tags + linked holons + priority + same-as + resolution log) adequate for managing the R&D process as a kanban? Are there fields missing (e.g., assignee, due-date, dependencies)?

6. **The KB architecture** — is the `_CREATION/_Octave_N/General/<science>/` placement correct for general-sciences? Should specific holons be at `_CREATION/_Octave_N/D3_YellowRay/<slug>/` or somewhere else?

7. **The witness-tradition placeholders** — the four placeholder traditions (`02_developmental_psychology/`, `03_biology/`, `04_physics/`, `05_cross_tradition/`) need raw artifacts uploaded. Which should be prioritized first?

8. **The KB population** — the KB is currently EMPTY. What should be the first holon scaffolded? (Candidates: a general-holon for psychology, a specific-holon for Modi, a specific-holon for India, etc.)

---

*This document is a SNAPSHOT as of 2026-07-04. It will be updated as the KB is populated and the framework is refined.*
