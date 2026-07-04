# R&D Planning Report — Upcoming Priority Moves

> **Purpose:** a planning document for the next R&D session(s). Identifies the highest-
> priority moves, the dependencies between them, and a suggested execution order.
>
> **Date:** 2026-07-04 (morning — after the user woke up)
> **Project state:** 287 open joints across 33 series (264 open, 7 in progress, 14
> resolved, 2 partially resolved). 148 _THEORY docs. 51 witness raw artifacts. 31 MCP
> tools. The KB is scaffolded but empty.

---

## 0. The Big Picture — Where We Are

We've built a **comprehensive theoretical framework** (the holonic-science meta-theory)
with a **complete optimization-protocol layer** (the 5-phase polarity-balancing protocol
and its Mind/Body/Spirit/R&D instances) and a **deep archetypal-mind correlation** (the
7×3 grid + the protocol-archetype correspondence). The framework is self-evolving —
it runs the same 5-phase protocol on itself that it prescribes for all holons.

**What's DONE:**
- The ontology (64 docs covering origin, engine, archetypes, specialization, realms,
  dynamics, synthesis, and 27 active R&D theses/antitheses from 08.8 to 08.8.40)
- The witness collection (11 Law-of-One wrapper docs backed by 51 raw JSONs — cosmology,
  densities, ray-centers, Higher Self, M/B/S Totality, healing/balancing, energy
  transfers, disciplines of Mind/Body/Spirit, and the 22-archetype archetypal mind system)
- The open-joints kanban (287 joints, CLI + MCP, tag/link/same-as support)
- The theory-docs schema + validator + linter + fixer + graphical commands (tree,
  lineage, subgraph, graph, red-team filter)
- The doc-holon schema v2 (each _THEORY doc IS a holon) + the KB-holon schema v2
  (isomorphic, self-evolving, extensions-as-compartments)
- The stratification templates (_STRATIFIED_INFLUENCES.md + _SYNTHESIS_COORDINATION.md)
  wired into the scaffold
- The optimization-protocol layer (08.8.36 Mind + 08.8.37 Body + 08.8.38 Spirit +
  08.8.39 R&D-process + 08.8.40 archetypal-mind correlation)

**What's NOT done (the gaps):**
- The CLI commands that make the protocol operational (`holos catalyst`, `holos optimize`,
  `holos archetypes`) are designed but not implemented
- The v1→v2 schema migration is designed but not implemented
- 113 docs are missing doc_ids (semantic task — can't auto-fix)
- 240 related-document links are broken (paths point to renamed/moved docs)
- The KB is scaffolded but empty — no holons populated
- The witness-tradition placeholders (developmental psychology, biology, physics,
  cross-tradition) are empty — no source material uploaded except the staged actualizeOS
- The holon_meta.schema.json (v6.0) is bloated and needs migration to v2.0

---

## 1. The Three Strategic Thrusts

The 287 open joints cluster into three strategic thrusts. Each thrust has a clear goal,
a set of dependencies, and a measurable completion criterion.

### Thrust A — Make the Framework Operational (CLI/MCP Implementation)

**Goal:** transform the theoretical protocols into working CLI/MCP commands that agents
can use without native read/write tools.

**Why it's the highest priority:** the framework is theoretically complete but not
operationally usable. An agent currently cannot run the 5-phase protocol, cannot navigate
the 22 archetypes interactively, and cannot track catalyst intake. Without these commands,
the framework is a document collection, not a working system.

**The joints:**
- J-RND-1: `holos catalyst --intake` (record a new catalyst + trigger the 5-phase protocol)
- J-RND-2 / J-POL-4: `holos optimize <holon_id>` (run the 5-phase protocol on a holon)
- J-ARCH-6: `holos archetypes show/vertical/complex/grid` (interactive 7×3 grid navigator)
- J-RND-5 / J-SPOL-2: the controlled-vs-random revision detector (flag undisciplined changes)
- J-TDHOLON-1 / J-KBHOLON-1: the v1→v2 schema migration script
- J-THEORY-DOCS-6: integrate theory-docs validation into `holos validate`

**Completion criterion:** an agent can process an incoming catalyst end-to-end (intake →
5-phase protocol → resolution) using ONLY the CLI/MCP, without touching the filesystem.

### Thrust B — Deepen the Theoretical Articulation (Doc Updates)

**Goal:** incorporate the optimization-protocol and archetypal-mind insights into the
foundational ontology docs (03.1, 03.2, 04.2.1-3, 08.3, 08.4).

**Why it's important:** the new theses (08.8.36-08.8.40) are currently ISOLATED — they
reference the foundational docs but the foundational docs don't reference back. The
co-presence principle, the balanced-AND-polarized state, the 7×3 grid, and the protocol-
archetype correspondence should be CANONICAL claims in the foundational docs, not just
in the 08.8.x R&D docs.

**The joints:**
- J-ARCH-1: formalize the 7×3 grid in Doc 03.1 (the universal archetype anatomy)
- J-ARCH-2: incorporate the protocol-archetype correspondence into 08.8.36/37/38
- J-ARCH-3: articulate the Choice as the three-complex integrator in Doc 02.2
- J-ARCH-4: formalize the bidirectional couplings (Mind↔Body, Mind↔Spirit, Body↔Spirit)
- J-ARCH-5: articulate the veiling/unveiling dynamics per archetype in Doc 08.8.7
- J-BPOL-1: articulate the co-presence principle in Doc 08.4
- J-BPOL-2: refine G_z in Doc 08.3 (balanced-AND-polarized, not "no polarity")
- J-WIT-LOO-ARCHSYS-3: incorporate the complex-specific archetypal minds into Docs 04.2.1-3

**Completion criterion:** the foundational docs (03.1, 03.2, 04.2.1-3, 08.3, 08.4, 08.8.7)
reference the optimization-protocol and archetypal-mind insights bidirectionally.

### Thrust C — Populate the KB + Witnesses (Content Generation)

**Goal:** start populating the `_CREATION/` KB with actual holons and the witness
placeholders with actual source material.

**Why it's important:** the KB is the INSTANTIATION of the framework — without holons in
the KB, the framework is untested. The witness placeholders are empty — without source
material, the cross-tradition corroboration is incomplete.

**The joints:**
- Scaffold the first general-holon (psychology — the most worked-out example)
- Scaffold the first specific-holon (e.g., Modi-psychology — a concrete test case)
- Upload the actualizeOS material (Ken Wilber's program) as a cross-tradition witness
- Upload developmental-psychology source material (Spiral Dynamics, AQAL, Piaget, etc.)
- Upload biology source material (evolutionary biology, endocrinology, neurobiology)
- Upload physics source material (quantum mechanics, relativity, cosmology)

**Completion criterion:** at least one general-holon and one specific-holon are populated
in the KB, and at least one witness-tradition placeholder is filled.

---

## 2. The Dependency Graph (what blocks what)

```
Thrust A (CLI/MCP implementation)
├── J-RND-1 (holos catalyst) ← standalone, no dependencies
├── J-RND-2 (holos optimize) ← depends on J-RND-1 (catalyst intake)
├── J-ARCH-6 (holos archetypes) ← standalone, no dependencies
├── J-RND-5 (controlled-vs-random detector) ← depends on J-TDHOLON-1 (v2 schema)
├── J-TDHOLON-1 (v1→v2 migration) ← standalone, but affects all docs
├── J-KBHOLON-1 (KB schema migration) ← depends on J-TDHOLON-1
└── J-THEORY-DOCS-6 (holos validate integration) ← depends on J-TDHOLON-1

Thrust B (doc updates)
├── J-ARCH-1 (7×3 grid in Doc 03.1) ← standalone
├── J-ARCH-2 (protocol-archetype in 08.8.36/37/38) ← standalone
├── J-BPOL-1 (co-presence in Doc 08.4) ← standalone
├── J-BPOL-2 (G_z refinement in Doc 08.3) ← standalone
└── J-ARCH-3/4/5 ← standalone

Thrust C (KB + witness population)
├── Scaffold psychology general-holon ← depends on Thrust A (holos optimize) + Thrust B (08.4 co-presence)
├── Scaffold Modi-psychology specific-holon ← depends on the psychology general-holon
├── Upload actualizeOS ← standalone
└── Upload dev-psych/biology/physics ← standalone
```

**The critical path:** J-RND-1 (holos catalyst) → J-RND-2 (holos optimize) → scaffold
the first KB holon → test the full workflow end-to-end.

---

## 3. The Recommended Execution Order

### Phase 1: Quick wins (1-2 hours each, no dependencies)

These can be done immediately, in any order, and each produces a tangible deliverable:

1. **J-ARCH-6: implement `holos archetypes` CLI command.** (~1 hour)
   - Add `lib/archetypes.py` — loads the 22 archetype JSONs from
     `_raw/archetypes/`, provides query functions (show, vertical, complex, grid)
   - Add `cmd_archetypes` to `cli/holos.py` — `holos archetypes show 1`, `holos archetypes
     vertical matrix`, `holos archetypes complex mind`, `holos archetypes grid`
   - Register the `holos_archetypes` MCP tool
   - **Why first:** it's standalone, high-value (makes the 7×3 grid interactive), and
     demonstrates the pattern for the other CLI commands

2. **J-ARCH-2: incorporate the protocol-archetype correspondence into 08.8.36/37/38.** (~1 hour)
   - Update 08.8.36 (Mind protocol): each phase explicitly names the Mind archetype it activates
   - Update 08.8.37 (Body protocol): each phase names the Body archetype
   - Update 08.8.38 (Spirit protocol): each phase names the Spirit archetype
   - **Why first:** it's a pure doc-update task (no code), and it deepens the theoretical
     articulation immediately

3. **J-BPOL-1 + J-BPOL-2: articulate co-presence in Doc 08.4 + refine G_z in Doc 08.3.** (~1 hour)
   - Add the co-presence principle to Doc 08.4 (every polarity pair is always co-present)
   - Refine G_z in Doc 08.3 (balanced-AND-polarized, not "no polarity")
   - **Why first:** these are small, high-impact doc updates that formalize the Body-protocol
     insights

### Phase 2: The operational backbone (2-3 hours)

4. **J-RND-1: implement `holos catalyst` CLI command.** (~2 hours)
   - Add `cmd_catalyst` to `cli/holos.py` — `holos catalyst --intake <description>`,
     `holos catalyst --list`, `holos catalyst --resolve <id>`
   - The intake command: records a catalyst-experience pair in the R&D-process holon's
     `revision_history` (stored in a sidecar file or in OPEN_JOINTS.md), creates a new
     open joint for tracking, and prints the 5-phase protocol checklist for the agent
   - **Why now:** this is the entry point for the entire R&D workflow — without it, the
     5-phase protocol is theoretical

5. **J-RND-2 / J-POL-4: implement `holos optimize` CLI command.** (~2 hours)
   - Add `cmd_optimize` to `cli/holos.py` — `holos optimize <holon_id>` or `holos optimize
     --doc <relative_path>`
   - The command: validates the holon's noise-floor (Phase 1), identifies un-balanced
     charges (Phase 2 — from linked open joints), checks witness sources (Phase 3),
     checks cross-references (Phase 4), renders the graph position (Phase 5), updates
     the holon's `lesser_cycle.experience` and `health.g_z`
   - **Why now:** this is the operational form of the 5-phase protocol — it makes the
     protocol runnable

### Phase 3: The schema migration (2-3 hours)

6. **J-TDHOLON-1: the v1→v2 doc-schema migration.** (~2 hours)
   - Write a migration script (`scripts/migrate_doc_schema.py`) that:
     - Reads each _THEORY doc's v1 frontmatter
     - Maps v1 fields to the v2 `doc_holon` structure (significator, great_way, choice,
       lesser_cycle, etc.)
     - Adds the v2 holonic fields with sensible defaults
     - Writes the v2 frontmatter back
   - Update the validator to use `theory_doc_v2.schema.json` as the canonical schema
   - Rename `theory_doc.schema.json` → `theory_doc_v1_legacy.schema.json`
   - **Why now:** this unblocks J-RND-5 (the controlled-vs-random detector) and
     J-THEORY-DOCS-6 (holos validate integration)

7. **J-THEORY-DOCS-1: assign doc_ids to the 113 docs missing them.** (~2 hours)
   - This is a SEMANTIC task — each doc_id reflects the doc's role
   - The `holos theory-docs fix` command can auto-fix realm and scope_notice, but doc_ids
     require manual (or agent) assignment
   - Approach: run `holos theory-docs validate`, filter for `missing-doc-id` issues, assign
     doc_ids based on the doc's subdir + content (e.g., `EP-METHOD` for the Epistemology
     Method doc, `ON-PRIMORDIAL` for the Ontology Primordial Architecture doc)
   - **Why now:** this resolves the largest category of validation errors (113 of 472)

### Phase 4: The KB population (3-4 hours)

8. **Scaffold the psychology general-holon.** (~1 hour)
   - `holos scaffold general --name psychology --slug psychology`
   - This creates `_CREATION/_Octave_N/General/psychology/` with the full holon structure
     (including the auto-generated _STRATIFIED_INFLUENCES.md and _SYNTHESIS_COORDINATION.md)
   - Populate the psychology general-holon's _PROFILE.md with the stratified-influences
     analysis from 08.8.32 §3 + 08.8.33 §3

9. **Scaffold the first specific-holon (Modi-psychology).** (~1 hour)
   - `holos scaffold specific --name "Modi Psychology" --slug modi-psychology --density 3
     --sub-density 5 --realm Subtle --collectivity 0`
   - This creates the first concrete test case for the KB
   - Populate the _PROFILE.md with a stub psychological profile

10. **Run `holos optimize` on the first KB holon.** (~1 hour)
    - This tests the full workflow end-to-end: scaffold → populate → optimize → validate
    - If the workflow works, the framework is operational

### Phase 5: The witness expansion (ongoing)

11. **Upload the actualizeOS material as a cross-tradition witness.** (~1 hour)
    - Process the 30 Ken Wilber files from `/home/z/my-project/upload/actualizeOS/`
    - Create a witness wrapper doc in `03_Witnesses/05_cross_tradition/`
    - This is the first cross-tradition witness (Wilber's AQAL)

12. **Upload developmental-psychology source material.** (user-driven)
    - Spiral Dynamics, AQAL, Piaget, Kohlberg, Gilligan, Cook-Greuter, Kegan
    - The user needs to provide the source material

---

## 4. The Priority Matrix

| Priority | Joint | Effort | Impact | Dependencies |
|---|---|---|---|---|
| **P0** | J-ARCH-6 (holos archetypes CLI) | ~1h | High — makes the 7×3 grid interactive | None |
| **P0** | J-ARCH-2 (protocol-archetype in 08.8.36/37/38) | ~1h | High — deepens the theoretical articulation | None |
| **P0** | J-BPOL-1 + J-BPOL-2 (co-presence + G_z) | ~1h | High — formalizes the Body-protocol insights | None |
| **P1** | J-RND-1 (holos catalyst CLI) | ~2h | Critical — the entry point for the R&D workflow | None |
| **P1** | J-RND-2 (holos optimize CLI) | ~2h | Critical — makes the 5-phase protocol runnable | J-RND-1 |
| **P1** | J-TDHOLON-1 (v1→v2 migration) | ~2h | High — unblocks J-RND-5, J-THEORY-DOCS-6 | None |
| **P2** | J-THEORY-DOCS-1 (assign doc_ids) | ~2h | Medium — resolves 113 validation errors | None |
| **P2** | J-ARCH-1 (7×3 grid in Doc 03.1) | ~1h | Medium — formalizes the vertical relationships | None |
| **P2** | J-ARCH-3/4/5 (Choice, bidirectional, veiling) | ~2h | Medium — deepens the archetypal dynamics | None |
| **P2** | J-RND-5 (controlled-vs-random detector) | ~2h | Medium — enforces the protocol discipline | J-TDHOLON-1 |
| **P3** | Scaffold psychology general-holon | ~1h | High — first KB holon, tests the workflow | J-RND-2 |
| **P3** | Scaffold Modi-psychology specific-holon | ~1h | High — first concrete test case | Psychology general-holon |
| **P3** | Upload actualizeOS | ~1h | Medium — first cross-tradition witness | None |
| **P3** | J-THEORY-DOCS-3 (fix 240 broken links) | ~2h | Low — cleanup | None |
| **P3** | J-THEORY-DOCS-6 (holos validate integration) | ~1h | Low — integration | J-TDHOLON-1 |

---

## 5. The Recommended First Move

**Start with J-ARCH-6 (the `holos archetypes` CLI command).** Here's why:

1. **It's standalone** — no dependencies on anything else.
2. **It's quick** — ~1 hour of implementation.
3. **It's high-impact** — it makes the 7×3 grid (the deepest structural synthesis,
   per 08.8.40) interactive. An agent can then query `holos archetypes vertical matrix`
   and see the three Matrices (Mind/Body/Spirit) side-by-side.
4. **It demonstrates the pattern** — once `holos archetypes` is implemented, the same
   pattern (load JSONs → query functions → CLI subcommands → MCP tool) applies to
   `holos catalyst` and `holos optimize`.
5. **It's immediately usable** — the 22 archetype JSONs are already in
   `_raw/archetypes/`, ready to be loaded.

**After J-ARCH-6, do J-ARCH-2 + J-BPOL-1/2** (the doc updates — quick, no code, high
theoretical impact).

**Then do J-RND-1 + J-RND-2** (the `holos catalyst` + `holos optimize` commands — the
operational backbone).

**Then do J-TDHOLON-1** (the v1→v2 migration — unblocks the rest).

**Then scaffold the first KB holon** (psychology → Modi-psychology — the end-to-end test).

---

## 6. The 9 HIGH-PRIORITY Joints (the immediate R&D agenda)

These are the 9 joints currently marked HIGH priority in the kanban:

| Joint | Question | Source | Status |
|---|---|---|---|
| J-PDG-7 | D1→D2→D3 recapitulation validation | 08.8.7 §8 | 🔴 OPEN |
| J-HDG-1 | Endosymbiosis prediction method | 08.8.25 §7 | 🔴 OPEN |
| J-HDG-2 | Substrate-transformation law | 08.8.25 §7 | 🔴 OPEN |
| J-HDG-7 | The lens validation (predict a known transition) | 08.8.25 §7 | 🔴 OPEN |
| J-ACA-1 | The 5th dimension? (Does a new dimension emerge at D4+?) | 08.8.26 §7 | 🔴 OPEN |
| J-ACA-7 | The Transformation-class prediction | 08.8.26 §7 | 🔴 OPEN |
| J-STRAT-1 | The four-quadrant stratification formalization | 08.8.32 §7 | 🔴 OPEN |
| J-STRAT-3 | The cross-octave complex correspondence | 08.8.32 §7 | 🔴 OPEN |
| J-STRAT-7 | The synthesis-coordination-protocol implementation | 08.8.32 §7 | 🟡 IN PROGRESS |

**Note:** J-STRAT-6 and J-STRAT-7 are IN PROGRESS — the templates are implemented and
wired into the scaffold, but they haven't been validated through use (no KB holons
scaffolded yet). J-STRAT-7's "6 hierarchies × 4 quadrants" should be updated to "7
hierarchies × 3 relations × 2 activations" per the 08.8.33 red-team correction (J-RT-6).

**The 7 IN-PROGRESS joints:**

| Joint | What's IN PROGRESS |
|---|---|
| J-STRAT-6 | Template + renderer + scaffold hook IMPLEMENTED; needs validation through use |
| J-STRAT-7 | Template + renderer + scaffold hook IMPLEMENTED; needs the 7-hierarchy update (J-RT-6) |
| J-RT-8 | Superseded Notice added to 08.8.32 §1.2; full excision pending |
| J-THEORY-DOCS-1 | 113 docs missing doc_id — IN PROGRESS (semantic task, needs agent assignment) |
| J-THEORY-DOCS-2 | 30 docs missing frontmatter — IN PROGRESS |
| J-TDHOLON-4 | Graphical CLI commands (tree/lineage/subgraph/graph) IMPLEMENTED; the --render html flag pending |
| J-POL-5 | Body and Spirit protocols DONE (08.8.37 + 08.8.38 + W-LOO-DBODY + W-LOO-DSPIRIT) |

---

## 7. The Strategic Recommendation

**The framework's theoretical layer is essentially complete.** The 5-phase optimization
protocol (08.8.36-08.8.40) is the deepest structural synthesis — it correlates the
optimization protocols with the 22 archetypes and reveals that the protocol IS the
archetype-activation sequence. The theoretical layer doesn't need more theses right now;
it needs the theses it already has to become OPERATIONAL.

**The next session should focus on Thrust A (CLI/MCP implementation)** — specifically:
1. `holos archetypes` (J-ARCH-6) — quick win, makes the 7×3 grid interactive
2. `holos catalyst` (J-RND-1) — the entry point for the R&D workflow
3. `holos optimize` (J-RND-2) — the operational form of the 5-phase protocol

These three commands transform the framework from a document collection into a working
system. Once they're implemented, the agent can process catalyst end-to-end, navigate
the archetypes interactively, and run the optimization protocol on any holon.

**After Thrust A, do Thrust C (KB population)** — scaffold the psychology general-holon
and the Modi-psychology specific-holon. This tests the full workflow end-to-end
(scaffold → populate → optimize → validate) and produces the first concrete KB content.

**Thrust B (doc updates) can be interleaved** — the J-ARCH-2 and J-BPOL-1/2 updates are
quick and high-impact, and can be done between the CLI implementation tasks.

---

*This report is the planning document for the next R&D session. Read it, pick a starting
point (recommended: J-ARCH-6), and proceed.*
