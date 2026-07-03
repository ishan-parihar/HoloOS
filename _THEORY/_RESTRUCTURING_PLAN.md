---
generated_at: 2026-07-04T04:14:27+0530
---
# _THEORY/ Restructuring Plan

> **The user's directive:** "Remove all stale documentations. Propose the ideal _THEORY
> directory structure aside from Epistemology and Ontology. Do not keep redundant directory
> structures, nor miss relevant directory structures. Everything else must be chosen and
> placed carefully as the foundation for the _THEORY of holonic-sciences."

## Analysis: What Does Holonic-Science R&D Actually Need?

Beyond Epistemology (the method) and Ontology (the models of reality), holonic-science
R&D needs exactly **three** additional theoretical domains:

1. **Witnesses** — external knowledge sources (Cosmology, developmental psychology,
   biology, physics) that CORROBORATE the ontology but do NOT dictate it. These are
   Grounding Rule 3 material: "Witnesses, not sources."

2. **Applications** — derivative frameworks that APPLY the ontology to specific research
   domains (civilization assessment, leadership analysis, cultural-pattern analysis).
   These are DERIVED from the ontology using the V/C/R/N lens.

3. **Instrumentation** — the design docs for the CLI/MCP/KB infrastructure itself. These
   are NOT ontology (they don't model reality) and NOT epistemology (they don't describe
   method) — they are the TOOL DESIGN that implements the method and the models.

Everything else is either redundant, stale, or belongs inside one of these three domains.

## The Proposed Structure

```
_THEORY/
├── 01_Epistemology/          ← KEEP (the method — 10 docs)
├── 02_Ontology/              ← KEEP (the models — 65 docs)
├── 03_Witnesses/             ← RENAME from scattered sources (external knowledge that corroborates)
├── 04_Applications/          ← RENAME from 03_Derivative_Applications (derived frameworks)
├── 05_Instrumentation/       ← RENAME from 08_System_Architecture (CLI/MCP/KB design)
└── 99_ARCHIVE/               ← KEEP (stale/superseded material)
```

**REMOVED (archived):**
- `04_Octave_Research/` → superseded by 08.8.7-08.8.10 (archive)
- `05_Collective_Interior/` → stubs, content will be developed inside 04_Applications/ (archive stubs)
- `06_Stage_Theory/` → stale, uses AQAL as source (archive)
- `09_Thermodynamic_Framework/` → stale, superseded by 08.8.25 (archive)

**What goes where:**

### 03_Witnesses/ (external knowledge that corroborates the ontology)

```
03_Witnesses/
├── README.md                          ← The witness-protocol (Grounding Rule 3)
├── cosmology/                         ← The Law of One cosmology witness
│   ├── law_of_one_cosmology.json     ← (moved from _RESEARCH/witnesses/)
│   └── density_descriptions/          ← The 7 density description JSONs
├── rays/                              ← The energy-ray-center witness docs
│   ├── 00_general_overview.json       ← (moved from _RESEARCH/witnesses/rays/)
│   ├── 01_red_ray.json through 07_violet_ray.json
│   └── 08_ray_based_transfers.json
├── biology/                           ← Biological evolution as grounding witness
│   └── README.md                      ← Points to 08.8.25 (holonic dynamics grounded in reality)
├── developmental_psychology/          ← Spiral Dynamics / developmental stages as witness
│   └── README.md                      ← Points to 08.8.22 §4.2 (Mind's VIBGYOR stages)
└── physics/                           ← Physics as grounding witness
    └── README.md                      ← Points to 08.8.8 (Quantum-Realm backtrace)
```

### 04_Applications/ (derived frameworks — applied ontology)

```
04_Applications/
├── README.md                          ← The application-protocol (how to derive from ontology)
├── civilization_assessment/           ← Reframed from 03_Derivative_Applications/
│   ├── CAT_Template.md                ← Reframed in V/C/R/N (not AQAL)
│   ├── LSAP_Protocol.md               ← Leader Stage Assessment (reframed)
│   └── Research_Prompts.md            ← Research prompts (reframed)
├── collective_patterns/               ← Developed from 05_Collective_Interior/ stubs
│   ├── cultural_gravity.md            ← Developed using C-axis + attractor-field
│   ├── elite_capture.md               ← Developed using compartmentalization
│   ├── mimetic_warfare.md             ← Developed using Catalyst/Experience dynamics
│   └── weaponized_trauma.md           ← Developed using Significator-Fragmentation
└── leadership_analysis/               ← From 03_Derivative_Applications/
    ├── complexity_matching.md         ← Leadership complexity (reframed)
    └── barrett_worldview.md           ← Barrett model (as witness, not source)
```

### 05_Instrumentation/ (CLI/MCP/KB design docs)

```
05_Instrumentation/
├── README.md                          ← The instrumentation overview
├── CLI_UPGRADE_PROTOCOL.md            ← (moved from _INSTRUMENTS/)
├── holos_lens_design.md               ← The lens command design (from 08.8.27)
├── holos_docs_design.md               ← The docs command design (from 08.8.28)
├── holos_theory_design.md             ← The theory command design (from 08.8.29)
├── kb_architecture.md                 ← The KB architecture (from 08.8.20)
├── mcp_cli_audit.md                   ← The MCP/CLI R&D utility audit (from 08.8.21)
└── coordinate_system_implementation.md ← The V/C/R/N implementation (from 08.8.13)
```

## Implementation Steps

1. Archive stale dirs: `04_Octave_Research/`, `06_Stage_Theory/`, `09_Thermodynamic_Framework/`
2. Create `03_Witnesses/` and move witness JSONs from `_RESEARCH/witnesses/`
3. Rename `03_Derivative_Applications/` → `04_Applications/` and reframe
4. Move `05_Collective_Interior/` stubs into `04_Applications/collective_patterns/`
5. Rename `08_System_Architecture/` → `05_Instrumentation/` and keep only current docs
6. Update `_THEORY/README.md` with the new structure
7. Update `holos theory` command with the new subdirectory names
8. Update AGENTS.md with the new structure
