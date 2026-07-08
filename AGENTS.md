# AGENTS.md — Operational Guide for AI Agents

> **You are an AI agent working in the HoloOS research knowledge base.** This document is
> your operating manual. It tells you how to navigate the repo, use the tools, read the
> theory, do the R&D, and follow the epistemological rules that govern all work here.
>
> **Start here.** Then read [README.md](README.md) for project-level orientation.

---

## Orientation

HoloOS is a holonic-science meta-theory — a framework that models everything (atoms,
cells, persons, civilizations, galaxies) as holons running one invariant systems
architecture with two metabolic cycles (lesser M·P·C·E + greater S·T·G·Ch) on three
substrates (Body/Mind/Spirit ↔ Gross/Subtle/Causal) across seven densities and multiple
octaves.

Your job as an agent is to:

1. **Orient** — read this doc, get the framework lens, see the R&D agenda
2. **Navigate** — read key docs, browse archetypes, browse the doc tree
3. **Identify work** — find HIGH-priority open joints, pick one
4. **Process catalyst** — record the catalyst, run the 5-phase protocol, produce output
5. **Scaffold KB holons** — create holons in `_CREATION/`
6. **Validate + commit** — run `holos validate`, commit + push

**If you read nothing else, read:**
- [The 5-Phase R&D Protocol](#the-5-phase-rd-protocol) — how to process incoming catalyst
- [The CLI Commands](#cli-commands) — your primary interface
- [Standing Rules](#standing-rules) — the non-negotiable rules

---

## The Trusted Anchor

The **lesser-cycle metabolism** (Doc 02.1, `_THEORY/02_Ontology/02.1_Microcosmic_Metabolic_Architecture.md`)
is the single most undistorted articulation available. It is `canonical` and the ground for
all derivation. The lesser cycle has four roles — **M·P·C·E** (Matrix, Potentiator, Catalyst,
Experience) — running continuously in the holon's unconscious. It is mirrored into the greater
cycle (Doc 02.2) with four roles — **S·T·G·Ch** (Significator, Transformation, Great Way, Choice).

**When you derive anything, name Doc 02.1 (or Doc 02.2) as your anchor.** If you cannot trace
your claim to the lesser cycle, it is suspect.

---

## The 4-Axis Coordinate System (V/C/R/N)

Every holon and every doc has a coordinate (per Doc 08.8):
- **V (Verticality)** = ⟨Octave, Density, Sub-Density⟩ — e.g., N.D3.S5
- **C (Collectivity)** = log₁₀(constituents) — individual↔collective gradient
- **R (Realm-Placement)** = Gross | Subtle | Causal — within-octave dimensional layer
- **N (Nesting)** = Sub(N)↓ / Sup(N)↑ — directional exploration

The holon ID format: `H.{octave}.D{density}.S{sub_density}.C{collectivity}.R{realm}.{slug}`
Example: `H.N.D3.S3.C9.G.india`

---

## The 5-Phase Optimization Protocol

The central operational mechanism (per Doc 08.8.36). Every holon — including the R&D process
itself — runs a 5-phase polarity-balancing protocol that IS the archetype-activation sequence
(per Doc 08.8.40):

| Phase | Name | Archetype Activation | What the Agent Does |
|---|---|---|---|
| 1 | **Silence** | M→P (open the Matrix↔Potentiator coupling) | Validate the target — run `holos theory-docs validate` or `holos optimize --doc` |
| 2 | **Self-Acceptance** | C→E (charge-balancing = Catalyst→Experience) | Articulate the claim + run the red-team. Keep both thesis and antithesis |
| 3 | **Other-Examination** | E→S (crystallize the Significator) | Check the catalyst against corroborating witnesses |
| 4 | **Other-Acceptance** | S→T (prepare for Transformation) | Incorporate witness with a structural wrapper doc in `03_Witnesses/` |
| 5 | **Geometrical-Overview** | T→G (realize the Great Way) | Articulate the position in the framework's graph — run `holos theory-docs graph` |

**The 22 archetypes** (per Doc 08.8.40 + W-LOO-ARCHSYS) form a 7×3 grid (7 roles × 3
complexes: Mind/Body/Spirit) + the Choice (22). Each phase activates specific archetypes.
Explore interactively: `holos archetypes protocol`.

---

## Directory Structure

```
HoloOS/
├── _THEORY/                        ← THE FRAMEWORK (184 docs, 161 with frontmatter)
│   ├── 01_Epistemology/            ← 13 docs — the method (grounding, red-team, derivation, semantics)
│   ├── 02_Ontology/                ← 98 docs — the models (theses + antitheses only)
│   │   ├── 00.md                   ← The master overview — READ FIRST
│   │   ├── OPEN_JOINTS.md          ← 287 joints across 33 series — the R&D agenda (`holos joints stats`)
│   │   ├── 01.x-07.x               ← Foundational docs (origin, engine, archetypes, realms, dynamics)
│   │   ├── 08.1-08.7               ← Synthesis docs (attractor, frequency, Gz/Pz, polarity)
│   │   └── 08.8.x                  ← active R&D theses (latest: 08.8.45; the R-axis definition
│   │                                  is unresolved across 08.8/08.8.44/08.8.45/08.8_Realm_As_Prior_Octave —
│   │                                  see OPEN_JOINTS.md J-VEDICFIX before citing R = Gross|Subtle|Causal)
│   ├── 03_Witnesses/               ← 18 docs + 51 raw JSONs — corroborating external knowledge
│   │   ├── 01_law_of_one/          ← 11 wrapper docs (cosmology, densities, rays, archetypes, disciplines)
│   │   ├── 02_developmental_psychology/  ← placeholder (no independent witness yet)
│   │   ├── 03_biology/             ← placeholder (no independent witness yet)
│   │   ├── 04_physics/             ← placeholder (no independent witness yet)
│   │   └── 05_cross_tradition/     ← placeholder (no independent witness yet)
│   ├── 04_Applications/            ← 11 docs (civilization assessment, collective patterns)
│   ├── 05_Instrumentation/         ← 15 docs (CLI/MCP/KB design)
│   └── 99_ARCHIVE/                 ← 28 docs (stale/superseded/process-artifacts)
├── _CREATION/                      ← THE KB
│   ├── CO/LO/LiO/SO/GO/            ← the live 980-holon lattice (schema 6.0): 5 octaves ×
│   │                                  7 densities × 7 sub-densities × 4 quadrants, scaffolded
│   │                                  by scaffold_full_kb.py, 100% template (no authored
│   │                                  content — this is where new R&D findings get written)
│   └── _Octaves/                   ← legacy Gen-2 layer with real ai-draft narrative content
│                                      (octave-n-current, n-1-light, n-2-love, n-3-free-will)
├── _INSTRUMENTS/                   ← THE TOOLS
│   ├── cli/holos.py                ← 108 subcommands
│   ├── mcp_server.py               ← 35 MCP tools
│   ├── lib/                        ← 59 Python modules
│   ├── schemas/                    ← 8 JSON schemas + 24 taxonomy YAMLs
│   └── templates/                  ← 20 Jinja2 templates
├── _RESEARCH/                      ← Active research (sub-agent syntheses) + worklog.md
├── AGENTS.md                       ← THIS FILE
└── README.md                       ← Project overview
```

---

## The Framework Lens

**Every AI agent MUST know these docs:**

**Level-1 (the 8-doc core):**
1. `02_Ontology/00.md` — The master overview
2. `02_Ontology/02.1` — The lesser cycle (M·P·C·E) — THE TRUSTED ANCHOR
3. `02_Ontology/02.2` — The greater cycle (S·T·G·Ch)
4. `02_Ontology/04.2` — The specialization mechanism (compartmentalization)
5. `02_Ontology/08.8` — The V/C/R/N coordinate system
6. `02_Ontology/08.8.7` — The Primal Distortion Genesis Theorem
7. `02_Ontology/08.8.24` — System emergence + compartmentalization
8. `02_Ontology/08.8.25` — Holonic dynamics grounded in reality

**Level-2 (the optimization-protocol layer):**
9. `02_Ontology/08.8.36` — The 5-phase polarity-balancing protocol
10. `02_Ontology/08.8.40` — The archetypal mind correlation (7×3 grid)
11. `02_Ontology/08.8.39` — The R&D-process optimization protocol
12. `02_Ontology/08.8.34` — The doc-holon schema v2 (each doc IS a holon)

Get the lens via CLI: `holos docs --lens`

---

## CLI Commands

Your primary interface. All commands support `--json` for machine-readable output.

### Orientation & Navigation

```bash
holos docs --lens                    # The 8-doc Framework Lens
holos docs --list                    # All ontology docs
holos docs --read <doc_id>           # Read a specific doc
holos theory --list                  # All _THEORY/ subdirectories
holos theory --read <path>           # Read any _THEORY/ file
holos theory --ontology              # Navigate 02_Ontology/
```

### Open-Joints Kanban (the R&D agenda)

```bash
holos joints                         # Board view (columns by status)
holos joints list --priority HIGH    # Filter by priority
holos joints list --tag psychology   # Filter by tag
holos joints list --status OPEN      # Filter by status
holos joints show <joint_id>         # One joint in detail
holos joints tag <joint_id> <tag>    # Add a tag
holos joints link <joint_id> <holon_id>  # Link a joint to a KB holon
holos joints by-tag                  # Group by tag
holos joints by-holon                # Group by linked holon
holos joints stats                   # Summary statistics
```

### Theory-Docs Management (the _THEORY/ doc validator)

```bash
holos theory-docs                    # Stats (184 docs, 161 with frontmatter)
holos theory-docs list --subdir 02_Ontology  # List docs by subdir
holos theory-docs show <path>        # One doc in detail
holos theory-docs validate           # Validate all docs against the schema
holos theory-docs validate <path>    # Validate one doc
holos theory-docs lint               # Lint all docs for structural issues
holos theory-docs fix --dry-run      # Preview auto-fixes
holos theory-docs fix                # Apply safe auto-fixes (realm, scope_notice)
holos theory-docs tree               # The doc-holon hierarchy (subdir → docs)
holos theory-docs graph              # The full typed-edge graph (nodes + edges)
holos theory-docs graph --filter red-team  # Thesis/antithesis pairs
holos theory-docs lineage <path>     # Derivation chain to the trusted anchor
holos theory-docs subgraph <path> --depth 2  # Neighborhood within N hops
```

### Archetypes Navigator (the 22-archetype grid)

```bash
holos archetypes                     # The 7×3 grid + the Choice (default)
holos archetypes show <1-22>         # Full detail for one archetype
holos archetypes vertical <role>     # 3 complex-specific variants (M/P/C/E/S/T/G/Ch)
holos archetypes complex <mind|body|spirit>  # All 7 archetypes in a complex
holos archetypes grid                # The full 7×3 grid
holos archetypes protocol            # 5-phase → archetype-activation mapping
holos archetypes couplings           # Bidirectional Mind↔Body↔Spirit edges
holos archetypes list                # All 22 (brief)
```

### Catalyst & Optimization (the R&D workflow)

```bash
holos catalyst --intake "<description>"  # Record a new catalyst + print 5-phase checklist
holos catalyst --list                    # List all catalysts
holos catalyst --show <CAT-NNNN>         # One catalyst in detail
holos catalyst --resolve <CAT-NNNN> --experience "<what was learned>"  # Resolve

holos optimize --doc <path>              # Run the 5-phase protocol on a _THEORY doc
holos optimize --holon <holon_id>        # Run the 5-phase protocol on a KB holon
```

### KB Scaffolding & Validation

```bash
# NOTE: create-holon writes the pre-schema-6.0 anatomy (_PROFILE.md/_focal/_sub),
# not the quadrants/evidence/synthesis/ layout the live 980-holon CO/LO/LiO/SO/GO
# lattice uses. For new holons inside that lattice, extend scaffold_full_kb.py
# instead until create-holon is ported to schema 6.0.
holos create-holon <slug> --name "Name" --type T01 --scale S20 --type-name General-Science --density 3 --parent <holon_id_or_path>
holos validate                         # Schema + structure validation
holos status                           # System overview
holos info <holon_id>                  # Holon details
```

### Metabolism & Archetype (existing tools)

```bash
holos attractor show <id>              # A(H) = ⟨A_M, A_P, A_G, Γ⟩
holos archetype show <id>              # 8-role load vector
holos health <id>                      # G_z + P_z
holos ray <id>                         # Ray-center + crystallization
holos specialize <id>                  # 5-step specialization cycle
holos lineage <id>                     # Cross-octave lineage
holos lens                             # The universal R&D lens (V/C/R/N map)
```

---

## MCP Server

35 tools. Start: `python3 _INSTRUMENTS/mcp_server.py`

Key tools for R&D:
- `holos_joints` — open-joints kanban (list/show/stats/tag/link/same-as/by-tag/by-holon/board)
- `holos_theory_docs` — _THEORY/ doc management (list/show/validate/lint/fix/stats)
- `holos_archetypes` — 22-archetype navigator (show/vertical/complex/grid/protocol/couplings/list)
- `holos_catalyst` — catalyst tracker (intake/list/show/resolve)
- `holos_optimize` — 5-phase optimization protocol (run on a doc or holon)
- `holos_docs` — ontology doc navigation (lens/list/read/headings)
- `holos_theory` — full _THEORY/ directory navigation
- `holos_lens` — the universal R&D lens
- `holos_stratified_influences` — generate/read _STRATIFIED_INFLUENCES.md
- `holos_attractor` / `holos_archetype` / `holos_health` / `holos_ray` — metabolism tools
- `holos_lineage` / `holos_holograph` — cross-octave + holographic exploration

---

## The R&D Workflow (the Golden Trajectory)

1. **Orient:** read this AGENTS.md → `holos docs --lens` → `holos joints stats`
2. **Navigate:** `holos theory-docs tree` → `holos archetypes` → `holos theory-docs graph --filter red-team`
3. **Identify work:** `holos joints list --priority HIGH` → pick a joint
4. **Process catalyst:** `holos catalyst --intake "<description>"` → run the 5-phase protocol:
   - Phase 1: `holos theory-docs validate` (check noise-floor)
   - Phase 2: articulate the claim + red-team (keep both thesis and antithesis)
   - Phase 3: check witnesses (`holos theory-docs list --realm witness`)
   - Phase 4: incorporate witness with a wrapper doc in `03_Witnesses/`
   - Phase 5: `holos theory-docs graph` (articulate graph position)
5. **Optimize:** `holos optimize --doc <path>` (run the 5-phase protocol on the output)
6. **Scaffold KB holon:** `holos create-holon <slug> ... --parent <path_or_id>`
7. **Validate:** `holos validate`
8. **Resolve catalyst:** `holos catalyst --resolve <CAT-NNNN> --experience "<what was learned>"`
9. **Commit + push:** `git add -A && git commit -m "..." && git push origin HEAD`

---

## The Epistemological Standard

### The 5 Grounding Rules (Doc 1)

1. **The Trusted Anchor** — reduce every question to the lesser-cycle metabolism (Doc 02.1)
2. **Derive, Don't Borrow** — every structure must be earned from the anchor
3. **Witnesses, Not Sources** — external correspondences corroborate; they must not be premises
4. **Cosmological Scope** — every claim must hold for atoms AND galaxies
5. **The Modelable Boundary** — the Absolute is not modeled; every finding is provisional

### The Status Ladder

| Status | Meaning | Who can elevate |
|---|---|---|
| `ai-draft` | Constructed but not red-teamed | Agent starts here |
| `canonical-hypothesis` | Derived from anchor, red-teamed, joints open | Human review |
| `canonical` | Derived, red-teamed, joints validated | Human-only |
| `witness` | External knowledge that corroborates | N/A (witnesses never become canonical) |

### The Thesis + Antithesis Discipline

- Only foundational theses, antitheses, trusted anchors, and reference docs belong in `02_Ontology/`
- Process-artifacts (audits, drafts, KB corrections) go to `99_ARCHIVE/`
- When a thesis is red-teamed, BOTH the thesis and the antithesis remain — the thesis gets a SUPERSEDED NOTICE
- Example: 08.8.32 (thesis, the 2×2 matrix) + 08.8.33 (antithesis, the 3×2 corrected model)

---

## Standing Rules

**Non-negotiable.** Every agent must follow these:

1. **Always commit + push after each iteration.** The user's standing instruction.
2. **Always use the CLI/MCP, not native read/write tools, for _THEORY/ and _CREATION/.**
3. **Always run the 5-phase protocol on every incoming catalyst.** (Per 08.8.39.)
4. **Always keep both the thesis and the antithesis.** (Per RESTRUCTURING_AUDIT.md §6.)
5. **Always preserve witness voice.** (Per the Holonic Semantics Protocol, Epistemology doc 6 §5.7.)
6. **Never derive ontology from witnesses.** (Grounding Rule 3 — witnesses corroborate, they don't dictate.)
7. **Never introduce process-artifacts into 02_Ontology/.** (Process-artifacts go to 99_ARCHIVE/.)
8. **Epistemology first.** Never touch ontology without reading the epistemology layer.
9. **Derive, don't borrow.** Every ontological claim traces to the trusted anchor (Doc 02.1).
10. **Cosmological scope.** Every claim must hold for atoms and galaxies alike.
11. **Draft first.** All agent-written files start with `synthesis_status: ai-draft`.
12. **Use holonically-universal semantics.** D3-human-experiential terms are annotations only.

### Worklog Protocol

Read `_RESEARCH/worklog.md` (repo-relative) before starting work. Append your work record
after finishing using the template:

```markdown
---
Task ID: <task id>
Agent: <agent name>
Task: <the task>

Work Log:
- <step 1>
- <step 2>

Stage Summary:
- <key results>
```

---

## Infrastructure Status

- **CLI subcommands:** 108 in `_INSTRUMENTS/cli/holos.py`
- **MCP tools:** 35 in `_INSTRUMENTS/mcp_server.py`
- **Lib modules:** 59 in `_INSTRUMENTS/lib/`
- **Schemas:** 8 JSON schemas + 24 taxonomy YAMLs in `_INSTRUMENTS/schemas/`
- **Templates:** 20 Jinja2 templates in `_INSTRUMENTS/templates/`
- **Ontology docs:** 98 in `_THEORY/02_Ontology/` (latest R&D thesis: 08.8.45 — see the R-axis
  caveat above; `holos theory-docs` for live stats)
- **Witness docs:** 18 + 51 raw JSONs in `_THEORY/03_Witnesses/` (Law of One only —
  the 4 other witness dirs are placeholders; see the epistemology audit in memory/worklog)
- **Open joints:** 287 across 33 series — run `holos joints stats` for the live breakdown
- **KB:** `_CREATION/{CO,LO,LiO,SO,GO}/` — 980-holon schema-6.0 lattice, `holos validate`
  clean (0 errors, 0 warnings); 100% template, no authored content yet

---

## Quick Reference

| I want to... | Use this |
|---|---|
| Get the framework lens | `holos docs --lens` |
| See the R&D agenda | `holos joints stats` then `holos joints list --priority HIGH` |
| Browse the doc tree | `holos theory-docs tree` |
| See thesis/antithesis pairs | `holos theory-docs graph --filter red-team` |
| Explore the 22 archetypes | `holos archetypes` then `holos archetypes protocol` |
| Record a catalyst | `holos catalyst --intake "description"` |
| Run the 5-phase protocol | `holos optimize --doc <path>` |
| Validate all docs | `holos theory-docs validate` |
| Validate the KB | `holos validate` |
| Scaffold a holon | `holos create-holon <slug> --name "Name" --type T01 --scale S20 --type-name General-Science --density 3` |
| Read a specific doc | `holos docs --read <doc_id>` or `holos theory --read <path>` |
| Read the epistemology | `_THEORY/01_Epistemology/0_Method_of_Holonic_Inquiry.md` |
| Read the ontology overview | `_THEORY/02_Ontology/00.md` |
| Start the MCP server | `python3 _INSTRUMENTS/mcp_server.py` |

---

*You are an AI agent in a research knowledge base. The structure is the map. The interior is
the territory. The gaps are the research agenda. Derive, don't borrow. Mark the unmodelable.*
