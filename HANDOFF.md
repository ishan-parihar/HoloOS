# HANDOFF.md — The Agent Handoff Document

> **Purpose:** this is the SINGLE document an agent reads to pick up from where the
> previous agent left off. It provides the complete context: where the project is, what
> was just done, what's next, and how to navigate.
>
> **Last updated:** 2026-07-04 (end of the archetypal-mind-correlation + full-pass session)
> **Session:** web-9119425d-3991-450c-938a-89736b3dcc18
> **Previous commits:** see `git log --oneline -10`

---

## 0. The 30-Second Orientation

HoloOS is a **holonic-science meta-theory** — a framework that models everything (atoms,
cells, persons, civilizations, galaxies) as holons running ONE invariant systems
architecture with TWO metabolic cycles (lesser + greater) on THREE substrates (Body/Mind/
Spirit ↔ Gross/Subtle/Causal) across SEVEN densities and multiple octaves.

**The trusted anchor:** Doc 02.1 (the lesser cycle M·P·C·E). Everything is derived from
this; nothing is derived from witnesses.

**The 4-axis coordinate system (V/C/R/N):** every holon and every doc has a coordinate —
Verticality (octave/density/sub-density), Collectivity (individual↔collective gradient),
Realm-placement (Gross/Subtle/Causal), Nesting (substrate/superstrate depth).

**The 5-phase optimization protocol (08.8.36):** every holon runs a 5-phase polarity-
balancing protocol (Silence → Self-Acceptance → Other-Examination → Other-Acceptance →
Geometrical-Overview) that IS the archetype-activation sequence (08.8.40).

**The R&D process IS a holon (08.8.39):** the framework self-evolves through the same
5-phase protocol — the controlled opening (disciplined revision) vs. the random opening
(undisciplined change, the QIM lesson).

---

## 1. Where the Project Is

### 1.1 The Repository Structure

```
HoloOS/
├── _THEORY/          ← The FRAMEWORK (148 docs total)
│   ├── 01_Epistemology/     ← 10 docs (the method)
│   ├── 02_Ontology/         ← 64 docs (the models — theses + antitheses only)
│   ├── 03_Witnesses/        ← 18 docs + 51 raw JSONs (corroborating knowledge)
│   ├── 04_Applications/     ← 11 docs (derived frameworks)
│   ├── 05_Instrumentation/  ← 15 docs (CLI/MCP/KB design)
│   └── 99_ARCHIVE/          ← 28 docs (stale/superseded/process-artifacts)
├── _CREATION/        ← The KB (empty — scaffolded, no holons populated yet)
├── _INSTRUMENTS/     ← The tooling (51 lib modules, 31 MCP tools, 25 templates, 31 schemas)
├── _RESEARCH/        ← R&D work-in-progress (sub-agent syntheses, briefings)
└── HANDOFF.md        ← THIS FILE
```

### 1.2 The 08.8.x Thesis Chain (the active R&D sequence)

The 08.8.x docs are the active R&D theses + antitheses. They form a derivation chain:

| Doc | Title | What It Establishes |
|---|---|---|
| 08.8 | Redesigned Coordinate System | The V/C/R/N 4-axis coordinate system |
| 08.8.1-4 | The 4 axes | Verticality, Collectivity, Realm-Placement, Nesting |
| 08.8.7 | Primal Distortion Genesis Theorem | Free Will → Love → Light; the 3 prior octaves |
| 08.8.8 | Quantum Realm Backtrace | The D1 quantum-realm established by N-1's Light |
| 08.8.10 | Dimensions/Universes Clarity | Big Bang = Octave N's D1 |
| 08.8.12 | Big Bang Phenomenological Fracture | The Big Bang as the Great Way of N-1 |
| 08.8.14 | Phase-Transition Theorem | Significator-Liminality (the "disorientation" correction) |
| 08.8.16 | Indigo-Ray / DNA-Phantom | The Spirit's S6 phase-locking observable |
| 08.8.22 | Vibrational-Frequency vs Energy-Ray-Centers | Disambiguating two concepts |
| 08.8.23 | Cross-Octave Complex Architecture | Each octave has its own 3-complex structure |
| 08.8.24 | System Emergence Compartmentalization | [causal/subtle/gross] is DECORATION; the mechanism is systemic-coherence-driven compartmentalization |
| 08.8.25 | Holonic Dynamics Grounded | Validating against real-world systems |
| 08.8.26 | Archetypal Component Architecture | The 8 functional roles (M·P·C·E·S·T·G·Ch) |
| 08.8.30 | R&D KB Operationalization | General-holon / specific-holon architecture |
| 08.8.31 | KB Correction + Cross-Octave Domains | Sciences are octave-specific; all octaves within each holon |
| **08.8.32** | **Intra-Holonic Stratification** (THESIS) | The 2×2 stratification matrix + general-science placement |
| **08.8.33** | **Red-Team Stratification Correction** (ANTITHESIS) | The 3×2 corrected model (constitutive-ground / strate-proper / developmental-attractor) |
| **08.8.34** | **Doc-Holon Schema v2** | Each _THEORY doc IS a holon (8 roles + 4-axis + typed-edge graph + self-evolution) |
| **08.8.35** | **KB-Holon Schema v2** | Isomorphic to the doc-holon schema; self-evolving, flexible, adaptable |
| **08.8.36** | **Polarity-Balancing Protocol** (the THESIS) | The universal 5-phase optimization protocol (Mind instance) |
| **08.8.37** | **Body-Complex Optimization Protocol** | Biological-bias balancing + dense-to-fine transmutation + balanced-AND-polarized |
| **08.8.38** | **Spirit-Complex Optimization Protocol** | Shuttle-activation + controlled-vs-random gateway opening + ordinary-miracle state |
| **08.8.39** | **R&D-Process Optimization Protocol** | The framework upgrade: _THEORY + _INSTRUMENTS + _CREATION; the controlled framework-revision discipline |
| **08.8.40** | **Archetypal Mind Correlation** (the latest) | The 7×3 grid (7 roles × 3 complexes) + the Choice; the 5-phase protocol IS the archetype-activation sequence |

### 1.3 The Witness Collection

The `03_Witnesses/01_law_of_one/` directory has 11 structural wrapper docs backed by 51
raw JSON artifacts:

| Doc ID | File | What It Covers |
|---|---|---|
| W-LOO-IDX | 00_index.md | The tradition-level index |
| W-LOO-COSM | 01_cosmology.md | The octave spectrum (V-axis) |
| W-LOO-DEN | 02_density_spectrum.md | The 7 densities (N-axis) |
| W-LOO-RAY | 03_ray_centers.md | The 7 energy-ray-centers (C-axis) |
| W-LOO-HS | 04_higher_self.md | The D6-emergent superstrate |
| W-LOO-MBS | 05_mbs_totality.md | The octave-boundary totality |
| W-LOO-HB | 06_healing_and_balancing.md | Contact-boundary dynamics |
| W-LOO-ET | 07_energy_transfers.md | Catalyst↔Experience flow mechanics |
| W-LOO-DMIND | 08_disciplines_of_mind.md | The 5-phase Mind protocol (silence + charge-balancing + geometrical-overview) |
| W-LOO-DBODY | 09_disciplines_of_body.md | The Body protocol (biological-bias + dense-to-fine transmutation) |
| W-LOO-DSPIRIT | 10_disciplines_of_spirit.md | The Spirit protocol (shuttle-activation + controlled-vs-random gateway) |
| W-LOO-ARCHSYS | 11_archetypical_mind_system.md | The 22 archetypes (7 Mind + 7 Body + 7 Spirit + the Choice); the vertical relationships |

Four witness-tradition placeholders await upload: `02_developmental_psychology/`,
`03_biology/`, `04_physics/`, `05_cross_tradition/`.

### 1.4 The Open-Joints Kanban

**287 joints across 33 series** (14 resolved, 264 open, 7 in progress, 2 partially
resolved). Managed via `holos joints` CLI commands and the `holos_joints` MCP tool.

The most important series for the next agent:

| Series | Doc | Joints | What's Needed |
|---|---|---|---|
| J-STRAT | 08.8.32 | 10 | J-STRAT-6/7 are IN PROGRESS (templates implemented); J-STRAT-1 (the 3×2 validation) needs cross-scale testing |
| J-RT | 08.8.33 | 8 | J-RT-8 (the 08.8.32 §1.2 excision) is IN PROGRESS (Superseded Notice added) |
| J-TDHOLON | 08.8.34 | 7 | J-TDHOLON-1 (v1→v2 migration), J-TDHOLON-4 (graphical CLI — done!), J-TDHOLON-5 (epistemological-grounding requirement) |
| J-KBHOLON | 08.8.35 | 7 | J-KBHOLON-1 (v7→v2 migration), J-KBHOLON-2 (extensions-as-compartments validation), J-KBHOLON-6 (isomorphism validation) |
| J-POL | 08.8.36 | 8 | J-POL-4 (holos optimize CLI), J-POL-5 (Body+Spirit protocols — DONE!) |
| J-BPOL | 08.8.37 | 5 | J-BPOL-1 (co-presence in Doc 08.4), J-BPOL-2 (balanced-AND-polarized in Doc 08.3) |
| J-SPOL | 08.8.38 | 5 | J-SPOL-2 (controlled-vs-random as R&D discipline — same as J-RND-5) |
| J-RND | 08.8.39 | 6 | J-RND-1 (holos catalyst CLI), J-RND-2 (holos optimize CLI), J-RND-5 (controlled-vs-random detector) |
| J-ARCH | 08.8.40 | 7 | J-ARCH-1 (7×3 grid in Doc 03.1), J-ARCH-2 (protocol-archetype correspondence in 08.8.36/37/38), J-ARCH-6 (holos archetypes CLI) |
| J-THEORY-DOCS | schema pass | 7 | J-THEORY-DOCS-1 (113 docs missing doc_id), J-THEORY-DOCS-3 (240 broken related-doc links), J-THEORY-DOCS-6 (holos validate integration) |

### 1.5 The CLI/MCP Tools

**31 MCP tools** registered. The key tools:

| Tool | Purpose |
|---|---|
| `holos_joints` | Open-joints kanban (list/show/stats/tag/link/same-as/by-tag/by-holon/board) |
| `holos_theory_docs` | _THEORY/ doc management (list/show/validate/lint/fix/stats) |
| `holos_stratified_influences` | Generate or read the _Stratified_Influences.md for a holon |
| `holos_docs` | Ontology doc navigation + semantic ingestion |
| `holos_theory` | Full _THEORY/ directory navigation |
| `holos_lens` | The universal R&D lens (V/C/R/N coordinate map) |
| `holos_lineage` | Cross-octave lineage (ancestry + descent) |
| `holos_holograph` | Holographic neighborhood exploration |
| `holos_attractor` / `holos_archetype` / `holos_health` / `holos_ray` | The metabolism tools |

**CLI commands for the graphical doc-holon graph (per 08.8.34):**
- `holos theory-docs tree` — the subdir → doc hierarchy
- `holos theory-docs lineage <path>` — derivation chain to the trusted anchor
- `holos theory-docs subgraph <path> --depth N` — neighborhood within N hops
- `holos theory-docs graph` — the full typed-edge graph (nodes + edges)
- `holos theory-docs graph --filter red-team` — thesis/antithesis pairs

### 1.6 The Schemas

| Schema | Purpose |
|---|---|
| `theory_doc.schema.json` (v1) | The original _THEORY/ doc schema (still used by the validator) |
| `theory_doc_v2.schema.json` (v2) | The holonomic doc-holon schema (per 08.8.34 — each doc IS a holon) |
| `holon_meta.schema.json` (v6.0) | The KB holon schema (bloated — to be migrated to v2.0 per 08.8.35) |
| `doc_frontmatter_v2.schema.json` | The old doc-frontmatter schema (pre-dates theory_doc) |
| `profile_frontmatter.schema.json` | The _PROFILE.md frontmatter schema |
| `synthesis_frontmatter.schema.json` | The _Synthesis/ doc frontmatter schema |

### 1.7 The Templates

| Template | Renders | Purpose |
|---|---|---|
| `holon/base/_STRATIFIED_INFLUENCES.md.j2` | `_STRATIFIED_INFLUENCES.md` | The 3×2 stratification map (per 08.8.33 + 08.8.34) |
| `holon/base/_SYNTHESIS_COORDINATION.md.j2` | `_SYNTHESIS_COORDINATION.md` | The 7-hierarchy × 3-relation × 2-activation checklist (per 08.8.33) |
| `holon/base/_PROFILE.md.j2` | `_PROFILE.md` | The holon's primary assessment |
| `holon/base/_meta.yaml.j2` | `_meta.yaml` | The holon's metadata |

---

## 2. What Was Just Done (this session)

This session covered 7 major passes, each committed and pushed:

1. **03_Witnesses restructuring** — converted 26 loose/duplicated JSONs into a standard-
   structure witness collection (5 tradition subdirs, 11 Law-of-One wrapper docs, 51 raw
   artifacts). Witness docs follow the standard template (YAML frontmatter → Executive
   Summary → Concept Inventory → Witness↔Ontology Cross-Reference → Witness Voice
   Preservation → What This Witness Contributes → Open Joints → Status & Maintenance).

2. **08.8.32 + 08.8.33** — the intra-holonic stratification thesis (2×2 matrix) + the
   red-team antithesis (3×2 corrected model). The 2×2 was found incoherent (10 issues,
   3 load-bearing); the corrected model uses 3 depth-relations (constitutive-ground /
   strate-proper / developmental-attractor) × 2 activation-states (embedded / emergent).

3. **Open-joints kanban** — `lib/open_joints.py` + `holos joints` CLI (11 subcommands) +
   `holos_joints` MCP tool. OPEN_JOINTS.md is the canonical source; `_JOINTS_META.yaml`
   is the sidecar for tags + linked holons.

4. **02_Ontology cleanup** — 13 process-artifact docs archived to
   `99_ARCHIVE/08.8_Process_Artifacts/`. The canonical structure now contains only
   foundational theses, antitheses, trusted anchors, and reference docs. 2 hybrid docs
   (08.8.30, 08.8.31) carry Canonical Scope Notices.

5. **Theory-doc schema + CLI/MCP** — `theory_doc.schema.json` (v1) + `theory_doc_v2.schema.json`
   (v2, the holonic doc-holon schema) + `lib/theory_docs.py` (parser/validator/linter/
   fixer + graphical functions) + `holos theory-docs` CLI (list/show/validate/lint/fix/
   tree/lineage/subgraph/graph) + `holos_theory_docs` MCP tool.

6. **KB holon schema brainstorm + audit** — `_CREATION/_KB_HOLON_SCHEMA_BRAINSTORM.md`
   (v7.0, the first pass) → `08.8.35_KB_Holon_Schema_v2.md` (the audited v2.0 — isomorphic
   to the doc-holon schema, self-evolving, flexible, adaptable, extensions-as-compartments).

7. **The optimization-protocol layer** — the 5-phase polarity-balancing protocol (08.8.36,
   the Mind instance) + the Body-complex protocol (08.8.37, biological-bias + dense-to-fine)
   + the Spirit-complex protocol (08.8.38, shuttle-activation + controlled-vs-random) +
   the R&D-process protocol (08.8.39, the framework upgrade) + the archetypal mind
   correlation (08.8.40, the 7×3 grid + protocol-archetype correspondence).

---

## 3. What's Next (the prioritized R&D agenda)

### 3.1 HIGH PRIORITY (the next implementation steps)

1. **J-RND-1 + J-RND-2: implement `holos catalyst` and `holos optimize` CLI commands.**
   These make the 5-phase R&D-process protocol (08.8.39) operational. `holos catalyst
   --intake` records a new catalyst and triggers the 5-phase protocol. `holos optimize
   <holon_id>` runs the 5-phase protocol on a specific holon.

2. **J-ARCH-6: implement `holos archetypes` CLI command.** An interactive 7×3 grid
   navigator — `holos archetypes show <number>`, `holos archetypes vertical <role>`,
   `holos archetypes complex <mind|body|spirit>`, `holos archetypes grid`. Makes the
   22 archetypes navigable.

3. **J-ARCH-2: incorporate the protocol-archetype correspondence into 08.8.36/37/38.**
   Each protocol phase should explicitly name the archetype it activates (e.g., "Phase 1
   activates Matrix→Potentiator of the Mind"). This is a doc-update task, not code.

4. **J-TDHOLON-1 / J-KBHOLON-1: the v1→v2 migration script.** Migrate existing docs from
   v1 frontmatter to v2 (the holonic doc-holon schema). Migrate the KB holon schema from
   v6.0 to v2.0 (per 08.8.35).

5. **J-THEORY-DOCS-1: assign doc_ids to the 113 docs missing them.** This is a semantic
   task — each doc_id reflects the doc's role. The `holos theory-docs fix` command can
   auto-fix realm and scope_notice, but doc_ids require manual assignment.

### 3.2 MEDIUM PRIORITY

6. **J-THEORY-DOCS-3: fix the 240 broken related-document links.** These point to docs
   that were renamed or moved during the cleanup passes. The `holos theory-docs validate`
   command identifies them.

7. **J-ARCH-1: formalize the 7×3 grid in Doc 03.1.** The vertical relationships (the
   three Matrices, three Potentiators, etc.) should be articulated in the canonical
   archetype-anatomy doc.

8. **J-BPOL-1: articulate the co-presence principle in Doc 08.4.** The witness's "each
   biological male is female" is the co-presence principle — every polarity pair is
   always co-present. This should be a canonical claim in Doc 08.4.

9. **J-BPOL-2: refine G_z in Doc 08.3.** G_z is not "no polarity"; G_z is "all polarities
   balanced + a chosen polarity commitment" (the balanced-AND-polarized state).

10. **J-RND-5 / J-SPOL-2: implement the controlled-vs-random revision detector.** The
    validator should flag revisions that bypass the 5-phase protocol (no red-team edge,
    no witness cross-reference, no derivation chain).

### 3.3 LOW PRIORITY (longer-term)

11. **Populate the witness-tradition placeholders.** Upload developmental-psychology,
    biology, physics, and cross-tradition source material. The actualizeOS.zip (Ken
    Wilber's program, 30 files) is staged at `/home/z/my-project/upload/actualizeOS/` —
    it could be the first cross-tradition witness.

12. **Populate the KB.** The `_CREATION/` KB is scaffolded but empty. The first holon
    to scaffold should be a general-holon for psychology (it has the most worked-out
    example in 08.8.32 §3 + 08.8.33 §3).

13. **J-ARCH-7: archetype-activation tracking in the doc-holon schema.** Each doc-holon's
    `self_evolution.revision_history` should track which archetypes were activated
    during each revision.

---

## 4. How to Navigate

### 4.1 If you're a new agent picking up:

1. **Read this HANDOFF.md first** (you're here).
2. **Read `_THEORY/README.md`** for the directory structure and the Framework Lens.
3. **Read `_THEORY/02_Ontology/00.md`** for the master overview of the ontology.
4. **Read `_THEORY/02_Ontology/08.8.36`** for the 5-phase optimization protocol (the
   central operational mechanism).
5. **Read `_THEORY/02_Ontology/08.8.40`** for the archetypal mind correlation (the
   deepest structural synthesis — the 7×3 grid + the protocol-archetype correspondence).
6. **Read `_THEORY/02_Ontology/08.8.39`** for the R&D-process protocol (how the framework
   self-evolves — the active R&D methodology).
7. **Run `holos joints stats`** to see the current R&D agenda.
8. **Run `holos theory-docs tree`** to see the full doc hierarchy.
9. **Run `holos theory-docs graph --filter red-team`** to see all thesis/antithesis pairs.
10. **Check `git log --oneline -10`** for the most recent commits.

### 4.2 The key CLI commands:

```bash
# The framework lens (read first)
holos docs --lens

# The open-joints kanban
holos joints                         # board view
holos joints list --priority HIGH    # high-priority joints
holos joints list --tag psychology   # joints tagged 'psychology'
holos joints show J-ARCH-2           # one joint in detail

# The theory-docs management
holos theory-docs                    # stats
holos theory-docs tree               # the doc hierarchy
holos theory-docs graph              # the full typed-edge graph
holos theory-docs graph --filter red-team  # thesis/antithesis pairs
holos theory-docs lineage 02_Ontology/08.8.40_The_Archetypal_Mind_Correlation.md
holos theory-docs validate           # validate all docs
holos theory-docs fix --dry-run      # preview auto-fixes

# The theory navigation
holos theory --list                  # _THEORY/ subdirectories
holos theory --ontology              # navigate 02_Ontology/
holos docs --list                    # all ontology docs
holos docs --read 08.8.40            # read a specific doc
```

### 4.3 The standing rules:

1. **ALWAYS commit + push after each iteration.** (The user's standing instruction.)
2. **ALWAYS use the CLI/MCP, not native read/write tools, for _THEORY/ and _CREATION/.**
   (The schema-pass discipline.)
3. **ALWAYS run the 5-phase protocol on every incoming catalyst.** (The R&D-process
   protocol, per 08.8.39.)
4. **ALWAYS keep both the thesis and the antithesis.** (The thesis+antithesis discipline,
   per RESTRUCTURING_AUDIT.md §6.)
5. **ALWAYS preserve witness voice.** (The Holonic Semantics Protocol, per Epistemology
   doc 6 §5.7.)
6. **NEVER derive ontology from witnesses.** (Grounding Rule 3 — witnesses corroborate,
   they don't dictate.)
7. **NEVER introduce process-artifacts into 02_Ontology/.** (The thesis+antithesis
   discipline — process-artifacts go to 99_ARCHIVE/.)

### 4.4 The worklog:

The shared worklog is at `/home/z/my-project/worklog.md`. Every agent MUST:
- Read it before starting work (to see what previous agents have done).
- Append a new section after finishing (using the `---` + Task ID + Agent + Task + Work
  Log + Stage Summary template).

---

## 5. The Staged Material (not yet processed)

### 5.1 The actualizeOS.zip (Ken Wilber's program)

- **Location:** `/home/z/my-project/upload/actualizeOS/` (30 JSON files: transcripts,
  Q&A, workbooks from a Ken Wilber "Actualize OS" program)
- **Status:** extracted but NOT yet processed. It's potentially relevant as a cross-
  tradition witness (Wilber's AQAL is already in the cross-tradition placeholder).
- **Next step:** if the user wants this processed, create a witness wrapper doc in
  `03_Witnesses/05_cross_tradition/` following the standard witness-doc template.

### 5.2 The law-of-one.zip (the complete Law of One archive)

- **Location:** `/home/z/my-project/upload/law-of-one/` (extracted — the full archive
  including Archetypes, Densities, Energy-Ray-Centers, Energy-Transfer, Disciplines,
  Cosmology, Balancing, Healing, Higher_Self, MBS_Totality, White Magic)
- **Status:** MOSTLY processed. The archetypes (22 JSONs), the disciplines (3 JSONs),
  the cosmology, the densities, the ray-centers, the higher-self, the MBS-totality, the
  healing+balancing, and the energy-transfers are all incorporated as witness wrapper
  docs. The `White Magic.json` has NOT been processed yet — it could be a future witness
  doc (W-LOO-WMAGIC) if the user wants.
- **Note:** the law-of-one.zip also includes more-complete versions of some files that
  were previously uploaded individually. The archive versions are now the canonical raw
  artifacts in `_raw/`.

---

## 6. The Known Issues

### 6.1 The theory-docs validation issues

Running `holos theory-docs validate` surfaces **472 errors, 241 warnings across 148 docs**.
The breakdown:

| Rule | Count | What's Needed |
|---|---|---|
| schema-violation | ~350 | Mostly missing required fields (doc_id, subtitle). The v1 schema requires these; the v2 schema is more permissive. |
| broken-related-document-link | ~240 | Paths point to renamed/moved docs. Need path updates. (J-THEORY-DOCS-3) |
| missing-doc-id | ~113 | Doc_ids are semantic — need manual assignment. (J-THEORY-DOCS-1) |
| realm-subdir-mismatch | ~23 | Old realm values (ontology, system_architecture) need correction. |
| broken-witness-source-link | ~24 | Paths point to missing raw artifacts. |

### 6.2 The v1 → v2 schema migration

The v1 schema (`theory_doc.schema.json`) is still the one the validator uses. The v2
schema (`theory_doc_v2.schema.json`) is the holonomic redesign (per 08.8.34) but is not
yet wired into the validator. The migration (J-TDHOLON-1) will: rename v1 → v1-legacy,
make v2 the canonical schema, and the auto-fixer will add the v2 holonic fields with
sensible defaults.

### 6.3 The KB is empty

The `_CREATION/` KB is scaffolded (`_Octave_N/` with 7 density dirs + `General/`) but
no holons have been populated yet. The first holon to scaffold should be a general-holon
for psychology (the most worked-out example).

### 6.4 The holon_meta.schema.json is bloated (v6.0)

The current KB holon schema has 38 top-level properties (including QIM-era remnants like
`tetra_coordinates` and `quantum_isomorphism`). The v2.0 KB holon schema (per 08.8.35)
is the clean redesign, but the migration script (J-KBHOLON-1) has not been implemented
yet.

---

## 7. The Key Files to Know

| File | Purpose |
|---|---|
| `_THEORY/README.md` | The _THEORY/ directory structure + the Framework Lens |
| `_THEORY/02_Ontology/00.md` | The master overview of the ontology |
| `_THEORY/02_Ontology/OPEN_JOINTS.md` | The canonical open-joints register (287 joints) |
| `_THEORY/02_Ontology/RESTRUCTURING_AUDIT.md` | The cleanup audit trail (thesis+antithesis discipline) |
| `_THEORY/02_Ontology/08.8.36_The_Polarity_Balancing_Protocol.md` | The universal 5-phase optimization protocol |
| `_THEORY/02_Ontology/08.8.40_The_Archetypal_Mind_Correlation.md` | The 7×3 grid + protocol-archetype correspondence |
| `_THEORY/02_Ontology/08.8.39_The_RnD_Process_Optimization_Protocol.md` | How the framework self-evolves (the active R&D methodology) |
| `_THEORY/02_Ontology/08.8.34_The_Doc_Holon_Schema_v2.md` | Each _THEORY doc IS a holon |
| `_THEORY/02_Ontology/08.8.35_KB_Holon_Schema_v2.md` | The KB holon schema (isomorphic, self-evolving) |
| `_THEORY/03_Witnesses/00_Witness_Index.md` | The master witness catalogue |
| `_CREATION/_KB_ARCHITECTURE_VALIDATION.md` | The KB architecture map for validation |
| `_CREATION/_KB_HOLON_SCHEMA_BRAINSTORM.md` | The v7.0 brainstorm (superseded by 08.8.35) |
| `_INSTRUMENTS/schemas/theory_doc_v2.schema.json` | The holonic doc-holon schema (v2) |
| `_INSTRUMENTS/lib/theory_docs.py` | The theory-docs library (parser/validator/linter/fixer + graphical) |
| `_INSTRUMENTS/lib/open_joints.py` | The open-joints kanban library |
| `/home/z/my-project/worklog.md` | The shared multi-agent worklog |

---

*This HANDOFF.md is the single entry point for any agent picking up the HoloOS project.
Read it first, then follow the navigation guide in §4.1.*
