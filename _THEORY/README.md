# _THEORY — HoloOS Theoretical Foundation

The canonical home for all theoretical frameworks, developmental models, and meta-analytical lenses. Everything in the research system derives from or references these foundations.

**Waterfall structure**: Epistemology (how we know) → Ontology (what is) → Witnesses (what corroborates) → Applications (what we do with it) → Instrumentation (how we tool it).

> **Where to start:** read [`02_Ontology/00.md`](./02_Ontology/00.md) first — it is the master map. Then read [`01_Epistemology/`](./01_Epistemology/) for the method. Then call `holos docs --lens` for the Framework Lens (~200 tokens — the epistemology injection that prevents framework divergence).

> **Framework Lens:** the V/C/R/N coordinate system (Doc 08.8 rev 2) is the ONLY lens. External frameworks (AQAL, Vedic, Spiral Dynamics, Law of One, Chakra system) are WITNESSES in `03_Witnesses/` — they corroborate but never dictate. Per Grounding Rule 3 and Epistemology doc 6.

---

## Directory Structure

```
_THEORY/
├── 01_Epistemology/               ← How we know: the METHOD (10 docs)
│   ├── 0-4                        ← The original 5 method docs (grounding, red-team, derivation, validation)
│   ├── 5_Active_Refactor_Methodology.md  ← The 5-act R&D pattern
│   ├── 6_Holonic_Semantics_Protocol.md   ← The universal-semantics discipline
│   ├── 7_Meta_Perspectival_Audit.md      ← The meta-audit of the R&D methodology
│   └── provenance/                ← The worked case study (QIM excision)
│
├── 02_Ontology/                   ← What is: the MODELS (65 docs)
│   ├── 00.md                      ← The master overview
│   ├── OPEN_JOINTS.md             ← The active research agenda (130+ open joints)
│   ├── 01.x-07.x                  ← Foundational docs (origin, engine, archetypes, specialization, realms, dynamics)
│   ├── 08.1-08.7                  ← Synthesis docs (attractor, frequency, Gz/Pz, polarity, etc.)
│   └── 08.8.x                     ← Active R&D (28 docs — theorems, audits, corrections)
│
├── 03_Witnesses/                  ← What corroborates: EXTERNAL KNOWLEDGE (27 files)
│   ├── cosmology/                 ← Law of One cosmology (JSON)
│   ├── rays/                      ← Energy-ray-center docs (JSON, uploaded by user)
│   ├── biology/                   ← Biological evolution as grounding witness
│   ├── developmental_psychology/  ← Spiral Dynamics / developmental stages
│   └── physics/                   ← Physics as grounding witness
│
├── 04_Applications/               ← What we do with it: DERIVED FRAMEWORKS (11 docs)
│   ├── civilization_assessment/   ← CAT, LSAP, research prompts (needs V/C/R/N reframing)
│   ├── collective_patterns/       ← Cultural gravity, elite capture, mimetic warfare, trauma
│   └── leadership_analysis/       ← Complexity matching, Barrett model
│
├── 05_Instrumentation/            ← How we tool it: CLI/MCP/KB DESIGN (15 docs)
│   ├── CLI_UPGRADE_PROTOCOL.md    ← The mandatory protocol for CLI upgrades
│   └── (historical design docs)   ← Pre-08.8.x design docs (retained for provenance)
│
└── 99_ARCHIVE/                    ← Stale/superseded material (14 files)
    ├── 04_Octave_Research/        ← Superseded by 08.8.7-08.8.10
    ├── 05_Collective_Interior_old/← Stubs moved to 04_Applications/collective_patterns/
    ├── 06_Stage_Theory/           ← Stale (uses AQAL as source)
    ├── 07_Cross_Domain_Integration/← Stale
    ├── 09_Thermodynamic_Framework/← Superseded by 08.8.25
    └── _THEORY_redundant/         ← Redundant docs from pre-restructuring era
```

---

## The Waterfall Principle

```
Epistemology (how we know)  →  Ontology (what is)  →  Witnesses (corroborates)  →  Applications (applied)  →  Instrumentation (tools)
     ▲                                                                                                              │
     └────────────────────  feedback: findings refine method  ◄──────────────────────────────────────────────────────┘
```

Epistemology enables ontology; ontology is corroborated by witnesses; ontology grounds applications; applications inform instrumentation; instrumentation generates findings that refine the method. No stage is downstream-only — each layer constrains and informs the others cyclically.

---

## The Framework Lens (Per 08.8.27 §9)

**Every AI agent MUST know these 8 docs (the Level-1 Framework Lens):**

1. `02_Ontology/00.md` — The master overview
2. `02_Ontology/02.1` — The lesser cycle (M·P·C·E) — THE TRUSTED ANCHOR
3. `02_Ontology/02.2` — The greater cycle (S·T·G·Ch)
4. `02_Ontology/04.2` — The specialization mechanism (compartmentalization)
5. `02_Ontology/08.8` — The V/C/R/N coordinate system
6. `02_Ontology/08.8.7` — The Primal Distortion Genesis Theorem
7. `02_Ontology/08.8.24` — System emergence + compartmentalization
8. `02_Ontology/08.8.25` — Holonic dynamics grounded in reality

**NOT our framework (witnesses only, never sources):**
- AQAL (Wilber) — our R and C axes are continuous gradients, not binary quadrants
- Vedic philosophy — our R axis is derived from the Three Primal Distortions
- Spiral Dynamics — our developmental arcs are derived from the lesser cycle
- Law of One — corroborates our derived structure
- Chakra system — our Energy-Ray-Center Profile is derived from the 8 archetypal roles

---

## CLI/MCP Access

```bash
holos docs --lens                    # The Framework Lens (~200 tokens)
holos docs --list                    # All ontology docs
holos docs --read <doc_id>           # Read a specific doc
holos docs --resolution H1           # All docs' titles (~500 tokens)
holos theory --list                  # All _THEORY/ subdirectories
holos theory --read <path>           # Read any _THEORY/ file
holos theory --epistemology          # Navigate 01_Epistemology/
holos theory --ontology              # Navigate 02_Ontology/
holos theory --derivative            # Navigate 04_Applications/ (renamed)
holos theory --collective-interior   # (now in 04_Applications/collective_patterns/)
holos theory --system-architecture   # Navigate 05_Instrumentation/ (renamed)
```
