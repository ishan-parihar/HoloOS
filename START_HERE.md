# START HERE — CivilizationOS

> **A holonically hierarchical research operating system for civilizational analysis.**
> *Map → Reality. Lens → Frameworks. Tool → holos CLI.*

---

## The Five-Minute Orientation

CivilizationOS maps reality through **holons** — entities that are simultaneously wholes and parts. From Universe down to a single document, every entity has the **same internal anatomy**. The directory structure IS the map. The gaps in the map ARE the research agenda.

### The Top-Level Architecture

```
CivilizationOS/
├── _UNIVERSE/        ← THE ONTOLOGY: everything that exists, fractally nested
├── _THEORY/          ← THE LENS: frameworks, stage theory, archetypal mind, shadow
├── _RESEARCH/        ← THE WORK: investigations, comparisons, syntheses
├── _OPERATIONS/      ← REAL-WORLD: journalism, interventions, impact
├── _OUTPUTS/         ← PRODUCTS: tangible deliverables
├── _INSTRUMENTS/     ← THE TOOL: holos CLI + templates + schemas
└── ./holos           ← Primary CLI entry point
```

### The Holonic Anatomy (same at every scale)

```
[Any_Holon]/
├── _meta.yaml                  Machine-readable identity
├── _PROFILE.md                 Q1: What is this holon?
├── _NARRATIVE_ARC.md           Q2: How did it become this?
├── _TRAJECTORY_PROJECTION.md   Q3: Where is it heading?
├── _KEY_DYNAMICS.md            Q4: Why does it behave so?
├── _RELATIONS.md               Q5: Where does it sit relationally?
├── _COMPARATIVE_CONTEXT.md     Q6: How does it compare to peers?
├── _INTERVENTION_LEVERAGE.md   Q7: What could change it?
├── _INTEGRAL_COHERENCE.md      Q8: What contradicts itself?
├── _OPEN_QUESTIONS.md          Q9: What don't we know?
├── _COVERAGE.md                Q10: How well do we know it? (auto)
│
├── UL/                             Individual Interior (psyche, worldview, shadow)
├── UR/                             Individual Exterior (observable behavior, habits)
├── LL/                             Collective Interior (cultural/intersubjective field)
├── LR/                             Collective Exterior (systemic position, PESTLE)
├── _Theaters/                      Cross-quadrant phenomena at this scale
├── _Evidence/                      Raw data: Datasets/Primary/Secondary/AI_Generated/Images
└── _Synthesis/                     Cross-cutting integrations & dynamic reports
```

Each quadrant contains:
- `_super/` — How this holon relates to its parent's quadrant
- `_focal/` — This holon's own quadrant analysis (with `_Aspects/[Aspect]/01_Diagnosis/by_Stage/`)
- `_sub/` — Nested child holons of matching type

### The Holonic ID System

Every holon has a **stable, self-derivatory ID**:

```
H.{scale}.{type}.{slug}
```

Examples:
- `H.S03.T12.earth` — Earth (planet)
- `H.S11.T01.india` — India (civilization)
- `H.S30.T03.rss` — RSS (organization)
- `H.S40.T13.modi` — Modi (person)
- `H.S70.T03.hinduism` — Hinduism (concept)
- `H.S60.T16.theological-conflict` — Theological Conflict (theater)

The ID survives moves. The script (`./holos refresh`) updates all references when a holon is repositioned.

### The Stage Code System (L-notation)

| Code | Stage | Spiral | Tier |
|------|-------|--------|------|
| L1 | Infrared/Archaic | Beige | 1st |
| L2 | Magenta/Magic | Purple | 1st |
| L3 | Red/Power | Red | 1st |
| L4 | Amber/Mythic-Membership | Blue | 1st |
| L5a | Orange/Rational (Inflowing) | Orange | 1st |
| L5b | Green/Pluralistic (Outflowing) | Green | 1st |
| L6a | Teal/Integral (Gateway Open) | Yellow | **2nd** |
| L6b | Turquoise/Super-Integral (Gateway Adept) | Turquoise | **2nd** |
| L7 | Violet/Harvest | Coral/Clear | Beyond |
| L8 | 4D Unity (Post-Harvest) | — | 4D |

Full stage theory: see `_THEORY/03_Stage_Theory/`

### The Shadow Architecture

Every holon has a 4-quadrant shadow matrix:

|  | **Submergent** (past, repressed) | **Emergent** (future, blocked) |
|---|---|---|
| **Addiction** (fixation) | Dark Addiction (clinging to lower stages) | Golden Addiction (spiritual bypass) |
| **Allergy** (aversion) | Dark Allergy (transcend-without-include) | Golden Allergy (Jonah complex) |

Full theory: see `_THEORY/05_Shadow_Architecture/`

---

## How To Use This System

### As a Researcher

```bash
./holos status                          # See system overview
./holos taxonomy                        # See all codes
./holos info H.S11.T01.india            # Inspect a holon
./holos query --scale S40               # Find all people
./holos query --stage L4 --tier first   # Find all Amber/first-tier holons
./holos query --golden-allergy L6a      # Find holons resisting integral integration
./holos audit                           # Regenerate _COVERAGE.md + _MANIFEST.md
```

### To Add a New Holon

```bash
./holos create-holon mumbai \
  --name "Mumbai" \
  --type T12 \
  --scale S22 \
  --type-name city \
  --parent H.S20.T12.maharashtra \
  --in-quadrant LR_Systems \
  --under-dir Cities
```

This scaffolds the full holonic anatomy from templates. Templates live in `_INSTRUMENTS/templates/` — edit them to upgrade structure (no hardcoding).

### To Validate Everything

```bash
./holos validate                        # Check all _meta.yaml + frontmatter
./holos refresh                         # Recompute IDs and paths
./holos audit                           # Regenerate coverage reports
```

### As an AI Agent

The CLI is your primary interface. The codebase is structured so any AI agent can:

1. **Discover** any holon via `./holos query` or `_MANIFEST.md`
2. **Understand** any holon via its 10 root synthesis docs
3. **Trace** any synthesis claim down through `_Aspects/by_Stage/` to evidence in `_Evidence/`
4. **Synthesize** across holons via `./holos query` filters
5. **Add** new holons via `./holos create-holon` with auto-generated anatomy
6. **Validate** all changes via `./holos validate`

Every markdown doc has YAML frontmatter declaring its `doc_type`, `scope`, `layer`, `evidence_basis`, `related_docs`. This makes the entire knowledge base machine-queryable.

---

## Reading Order for Theory

If you want to understand the conceptual foundation:

1. `_THEORY/01_Cosmological/` — Law of One, Veil of Forgetting
2. `_THEORY/02_AQAL_Architecture/` — Quadrants, Levels, Lines, States, Types
3. `_THEORY/03_Stage_Theory/` — 13-stage / 7-ray / Integral matrix
4. `_THEORY/04_Archetypal_Mind/` — Significator, Transformation, Great Way, Choice
5. `_THEORY/05_Shadow_Architecture/` — Emergent/Submergent shadows
6. `_THEORY/06_Holon_Template/` — How the universal template works
7. `_THEORY/07_ID_Taxonomy/` — Scale codes, type codes, stage codes
8. `_THEORY/08_System_Architecture/` — How the software is organized

---

## The Core Principle

> **The structure is the map. The gaps are the research agenda.**
>
> Every empty `_focal/_Aspects/[Aspect]/01_Diagnosis/by_Stage/L6a_Teal/` directory is a question
> the system is asking you to investigate. Every missing `_PROFILE.md` is a holon waiting to be
> assessed. The `_COVERAGE.md` reports — auto-generated by `./holos audit` — surface every gap
> at every scale.
>
> Run `./holos audit` after every major change. Treat coverage reports as your research compass.

---

## Quick Links

- [README.md](README.md) — full architecture overview
- [AGENTS.md](AGENTS.md) — AI agent operating manual
- [_THEORY/](\_THEORY/) — frameworks and theory
- [_INSTRUMENTS/](\_INSTRUMENTS/) — tooling source
- [_COVERAGE.md](\_COVERAGE.md) — global gap report (auto-generated)
- [_MANIFEST.md](\_MANIFEST.md) — all holons registry (auto-generated)
