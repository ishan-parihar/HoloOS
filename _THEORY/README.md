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
├── 02_Ontology/                   ← What is: the MODELS (64 docs — foundational theses + antitheses only)
│   ├── 00.md                      ← The master overview
│   ├── OPEN_JOINTS.md             ← The active research agenda (287 joints across 33 series — managed via `holos joints` kanban)
│   ├── RESTRUCTURING_AUDIT.md     ← The cleanup audit trail (per the thesis + antithesis discipline)
│   ├── 01.x-07.x                  ← Foundational docs (origin, engine, archetypes, specialization, realms, dynamics)
│   ├── 08.1-08.7                  ← Synthesis docs (attractor, frequency, Gz/Pz, polarity, etc.)
│   └── 08.8.x                     ← Active R&D theses + antitheses (27 docs — latest: 08.8.40 Archetypal Mind Correlation)
│
├── 03_Witnesses/                  ← What corroborates: EXTERNAL KNOWLEDGE (standard-structure witness docs)
│   ├── README.md                  ← The witness discipline + map
│   ├── 00_Witness_Index.md        ← Master witness catalogue (Doc IDs, source artifacts, ontology cross-refs)
│   ├── 01_law_of_one/             ← Law of One / Ra Material (11 structural wrapper docs + 51 raw JSONs in _raw/)
│   │   ├── 00_index.md            ← Tradition-level index + provenance
│   │   ├── 01_cosmology.md        ← Witness to the V-axis (octave spectrum)
│   │   ├── 02_density_spectrum.md ← Witness to the N-axis (7 densities)
│   │   ├── 03_ray_centers.md      ← Witness to the C-axis (7 energy-ray-centers)
│   │   ├── 04_higher_self.md      ← Witness to the higher-octave-influence axis (D6-emergent)
│   │   ├── 05_mbs_totality.md     ← Witness to the octave-boundary totality (D7-emergent)
│   │   ├── 06_healing_and_balancing.md ← Witness to contact-boundary dynamics
│   │   ├── 07_energy_transfers.md ← Witness to Catalyst↔Experience flow mechanics
│   │   ├── 08_disciplines_of_mind.md ← Witness to the 5-phase polarity-balancing protocol (Mind)
│   │   ├── 09_disciplines_of_body.md ← Witness to the Body's optimization protocol (biological-bias + dense-to-fine)
│   │   ├── 10_disciplines_of_spirit.md ← Witness to the Spirit's optimization protocol (shuttle-activation + controlled-vs-random)
│   │   ├── 11_archetypical_mind_system.md ← Witness to the 22 archetypes (7×3 grid + the Choice)
│   │   └── _raw/                  ← 51 original JSON artifacts (preserved verbatim)
│   ├── 02_developmental_psychology/ ← Spiral Dynamics / AQAL / Piaget / etc. (placeholder)
│   ├── 03_biology/                ← Biological evolution as grounding witness (placeholder)
│   ├── 04_physics/                ← Physics as grounding witness (placeholder)
│   └── 05_cross_tradition/        ← Vedic / Hermetic / Kabbalistic / etc. (placeholder)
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

## The Framework Lens (Per 08.8.27 §9 — now archived; articulation preserved here as canonical)

**Every AI agent MUST know these 8 docs (the Level-1 Framework Lens):**

1. `02_Ontology/00.md` — The master overview
2. `02_Ontology/02.1` — The lesser cycle (M·P·C·E) — THE TRUSTED ANCHOR
3. `02_Ontology/02.2` — The greater cycle (S·T·G·Ch)
4. `02_Ontology/04.2` — The specialization mechanism (compartmentalization)
5. `02_Ontology/08.8` — The V/C/R/N coordinate system
6. `02_Ontology/08.8.7` — The Primal Distortion Genesis Theorem
7. `02_Ontology/08.8.24` — System emergence + compartmentalization
8. `02_Ontology/08.8.25` — Holonic dynamics grounded in reality

**Level-2 (the optimization-protocol layer — read after Level-1):**
9. `02_Ontology/08.8.36` — The 5-phase polarity-balancing protocol (the universal optimization mechanism)
10. `02_Ontology/08.8.40` — The archetypal mind correlation (the 7×3 grid + protocol-archetype correspondence)
11. `02_Ontology/08.8.39` — The R&D-process optimization protocol (how the framework self-evolves)
12. `02_Ontology/08.8.34` — The doc-holon schema v2 (each _THEORY doc IS a holon)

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
holos joints                         # Open-joints kanban board (per 08.8.33 §4.3)
holos joints list --priority HIGH    # Filter joints by priority
holos joints list --tag psychology   # Filter joints by tag
holos joints show <joint_id>         # Show one joint in detail
holos joints tag <joint_id> <tag>    # Add a tag to a joint
holos joints link <joint_id> <holon_id>  # Link a joint to a holon in the KB
holos joints by-tag                  # Group joints by tag
holos joints by-holon                # Group joints by linked holon
```
