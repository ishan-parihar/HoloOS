# CivilizationOS — System Architecture

The structural design of CivilizationOS as a fractal, self-similar knowledge system.

---

## Core Principle: Fractal Holonic Structure

Every entity in the system — from the planetary scale down to a single artifact — is a **holon**: a whole that is simultaneously part of a larger whole. The critical design choice is that every holon has **identical internal anatomy**, regardless of scale.

```
[Any Holon]/
├── _meta.yaml              # Machine-readable identity
├── _PROFILE.md             # Human-readable developmental assessment
├── _COVERAGE.md            # Auto-generated gap analysis
├── _RELATIONS.md           # Parent/sibling/child/cross-links
├── _OPEN_QUESTIONS.md      # Known unknowns
├── LR_Systems/             # Collective Exterior (Lower-Right quadrant)
├── LL_Culture/             # Collective Interior (Lower-Left quadrant)
├── UR_Behavior/            # Individual Exterior (Upper-Right quadrant)
├── UL_Consciousness/       # Individual Interior (Upper-Left quadrant)
├── People/                 # Person sub-holons
├── Places/                 # Place sub-holons
└── Things/                 # Artifact sub-holons
```

This scales infinitely: `Earth → India → Maharashtra → Mumbai → [Org] → [Person]`

---

## Quadrant Placement Rules

Content is placed according to the AQAL quadrant model:

| Quadrant | Directory | Contains | Examples |
|----------|-----------|----------|----------|
| **LR** (Collective Exterior) | `LR_Systems/` | Observable systems, structures, institutions | PESTLE domains, infrastructure, governance mechanisms |
| **LL** (Collective Interior) | `LL_Culture/` | Shared meaning, values, worldviews | vMeme maps, cultural narratives, collective trauma |
| **UR** (Individual Exterior) | `UR_Behavior/` | Observable individual patterns | Leadership behavior, decision patterns, public actions |
| **UL** (Individual Interior) | `UL_Consciousness/` | Subjective experience, development | Stage assessment, shadow dynamics, meaning-making |

### Placement Decision Tree

1. Is it about **systems/structures** that multiple people participate in? → **LR**
2. Is it about **shared meaning/culture** that a group holds? → **LL**
3. Is it about **observable behavior** of an individual? → **UR**
4. Is it about **inner experience/development** of an individual? → **UL**

### For Civilizations (LR_Systems/ expanded)

Civilization holons expand LR_Systems into PESTLE domains:

```
LR_Systems/
├── Political/
├── Economic/
├── Social/
├── Technological/
├── Legal/
└── Environmental/
```

Each domain follows the diagnosis structure:

```
[Domain]/
├── 01_Diagnosis/
│   └── by_Stage/           # Beige → Turquoise stratification
├── 02_Models/
├── 03_Implementation/
└── _Sources/
```

---

## _focal / _sub Anatomy

Within complex holons, content is organized into focal (primary) and subordinate layers:

### _focal

The **focal layer** contains the holon's own direct content — its primary identity, assessment, and quadrant material. This is what the holon *is*.

```
[Holon]/
├── _meta.yaml          ← focal identity
├── _PROFILE.md         ← focal assessment
├── LR_Systems/         ← focal systems
└── LL_Culture/         ← focal culture
```

### _sub

The **sub layer** contains nested holons — entities that exist *within* this holon but have their own full anatomy.

```
[Holon]/
├── People/             ← sub-holons (each with full anatomy)
├── Places/             ← sub-holons
└── Things/             ← sub-holons
```

### Rule

A sub-holon's content lives **inside the sub-holon**, not scattered across the parent's quadrants. Modi's shadow dynamics live at `India/People/Modi/UL_Consciousness/`, not at `India/UL_Consciousness/modi-shadow.md`.

---

## Synthesis Pipeline

Research flows through a defined pipeline from raw observation to integrated understanding:

```
1. SOURCES        → Raw evidence, citations, data
   (_Sources/)

2. DIAGNOSIS      → Stage-stratified analysis of what exists
   (01_Diagnosis/by_Stage/)

3. MODELS         → Theoretical frameworks explaining the patterns
   (02_Models/)

4. IMPLEMENTATION → Actionable interventions or designs
   (03_Implementation/)

5. INTEGRATION    → Cross-domain and cross-holon synthesis
   (05_CROSS_HOLON/ or 08_Cross_Domain_Integration/)
```

### Stage Stratification

Inside every diagnosis, content is stratified by developmental stage:

```
by_Stage/
├── 1_Beige_Survival/
├── 2_Purple_Tribal/
├── 3_Red_Power/
├── 4_Blue_Order/
├── 5_Orange_Achievement/
├── 6_Green_Pluralistic/
├── 7_Yellow_Integrative/
└── 8_Turquoise_Holistic/
```

**Empty directories are intentional** — they represent visible research gaps. The file system itself surfaces what you don't know.

---

## Top-Level Directory Architecture

```
CivilizationOS/
├── _THEORY/                 ← Theoretical foundations (this directory)
├── 01_PLANETARY/            ← Scale 0: global patterns + theaters
├── 02_CIVILIZATIONS/        ← Scale 40: civilization-state holons
├── 03_ORGANIZATIONS/        ← Scale 30: supra-individual holons
├── 04_INVESTIGATIONS/       ← Active research lab + tracker
├── 05_CROSS_HOLON/          ← Comparative studies across holons
├── 06_OPERATIONS/           ← Journalism, interventions, impact
├── 98_PRODUCTS/             ← Tangible outputs (Sovereign Syllabus, etc.)
├── _GLOBAL_COVERAGE.md      ← Auto-generated: all holons, all gaps
└── holon_audit.py           ← Coverage report generator
```

---

## Self-Awareness Mechanisms

### holon_audit.py

Finds all holons (via `_meta.yaml`), validates anatomy completeness, counts quadrant density, detects stage coverage, and generates:
- Per-holon `_COVERAGE.md` — what's mapped, what's gap
- `_GLOBAL_COVERAGE.md` — all holons, all gaps, one view

### _OPEN_QUESTIONS.md

Every holon carries its own list of known unknowns — questions that have been identified but not yet researched.

### _TRACKER.md

Active investigations are logged in `04_INVESTIGATIONS/_TRACKER.md` with holon, quadrant, stage, priority, and status.

---

## Design Principles

1. **Single canonical home** — every file lives in exactly one place
2. **Gaps are visible** — empty directories = research agenda
3. **Stages are structural** — `by_Stage/` makes developmental gaps findable
4. **Evidence separated** — `_Sources/` keeps raw data distinct from synthesis
5. **Self-aware** — tooling generates coverage reports automatically
6. **Scale-invariant** — same anatomy at every level of nesting
7. **Quadrant-complete** — all four quadrants represented for every holon

---

*The structure is the map. The gaps are the research agenda. The architecture is the methodology.*
