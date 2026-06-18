<p align="center">
  <h1 align="center">HoloOS</h1>
  <p align="center"><strong>Research OS for collective actualization</strong></p>
  <p align="center">Mapping the developmental trajectory of holons across the meta-systemic reality — synthesizing strategies for collective evolution through integral, multi-scale, interior-exterior analysis.</p>
</p>

<p align="center">
  <a href="#quick-start">Quick Start</a> •
  <a href="#architecture">Architecture</a> •
  <a href="#cli-reference">CLI Reference</a> •
  <a href="#the-four-quadrants">Four Quadrants</a> •
  <a href="#synthesis-pipeline">Synthesis Pipeline</a>
</p>

---

**Core claim:** Most civilizational analysis is blind in two quadrants (UL/LL). HoloOS makes the interior legible.

This repository is a structured research environment — not a library, not an app. It organizes knowledge about 79 holons (civilizations, people, organizations, movements) into a consistent holarchical tree, each node populated across four quadrants (UL/UR/LL/LR) at every scale (Universe → Person).

### Schema Version: 3.1

The v3.1 schema extends the v3.0 systems-theoretic framing with **explicit edge typing** (parent, children, semantic relations, bridges between domains) and a **temporal layer** for tracking holon development over time. Every holon now has a structured `edges` block alongside the existing Lesser Cycle, Greater Cycle, and tetra-holonic drives & shadows.

---

## Quick Start

```bash
# Prerequisites: Python 3.10+, PyYAML, jsonschema
./holos check                          # Full validation (refresh + validate + audit) — ~10s
./holos readiness                      # Synthesis dashboard across all holons
./holos agenda H.S11.T01.india         # Research agenda for a specific holon
./holos synthesize --holon-id H.S11.T01.india --layer quadrant --quadrant UL
./holos state H.S11.T01.india          # Show holon state and cycle phases
./holos info H.S11.T01.india           # Show full holon metadata
```

## Installation

```bash
git clone <repo-url>
cd HoloOS
pip install pyyaml jsonschema
# On newer Python (Debian 12+, Ubuntu 24+): pip install --break-system-packages pyyaml jsonschema
```

No build step. The CLI (`./holos`) is a single-file Python script.

## Architecture

```
_CREATION/         ← Holarchical tree (octave-based: CO/SO/GO/XO, 588 quadrant positions)
_THEORY/           ← Unified theoretical foundation (waterfall: epistemology → ontology → derivative)
                     ├── 01_Epistemology/       ← How we know: protocols, typologies, ID taxonomy
                     ├── 02_Ontology/           ← What is: architecture of reality, octaves, QIM
                     ├── 03_Derivative/         ← Applied ontology: sub-octaves, mappings
                     └── 04–12/                ← Domain-specific theory lenses
_RESEARCH/         ← Active investigations, briefings, stage-slices, comparisons
_INSTRUMENTS/      ← CLI (./holos), lib/ (cache, cascade, compare, edges, holon, infer-state, synthesis, temporal-query, timeline, validate, ...), schemas/, manifests/, templates/
99_ARCHIVE/        ← Historical snapshots, migration artifacts, dry-run outputs
```

### Holon Anatomy (identical at every scale)

```
[Holon]/
├── _meta.yaml              # v3.1: edges, temporal, metabolic_dynamics, evolutionary_dynamics, drives_and_shadows
├── _TIMELINE.yaml          # v3.1: dated events, eras, significance (optional)
├── _PROFILE.md, _NARRATIVE.md, _RELATIONS.md, _OPEN_QUESTIONS.md
├── UL/  UL_Consciousness/  ← interior-experiential quadrant
├── UR/  UR_Behavior/       ← exterior-behavioral quadrant
├── LL/  LL_Culture/        ← intersubjective-cultural quadrant
├── LR/  LR_Systems/        ← interobjective-systemic quadrant
├── _Theaters/              (conditional — where conflicts manifest)
├── _Evidence/              ← ingested source material
└── _Synthesis/             ← generated analysis at every layer
```

## The Four Quadrants

| Quadrant | Focus | Primary Aspects |
|---|---|---|
| **UL** (Interior-Individual) | Consciousness | Significator, Shadow Architecture, Atman Project, Jonah Complex, Contact Boundary |
| **UR** (Exterior-Individual) | Behavior | Decision patterns, crisis responses, performance metrics, observable traits |
| **LL** (Interior-Collective) | Culture | vMeme map, projection ecology, intersubjective contact quality, trauma substrate |
| **LR** (Exterior-Collective) | Systems | PESTLE analysis, governance, economics, technology, infrastructure |

## CLI Reference

```bash
# ── Discovery ──────────────────────────────────────────────────
./holos status                              # System overview: holon count, last audit
./holos query --scale S11 --type civilization
./holos query --scale S11 --aspect Significator  # Full-text search within _kb.yaml on query results
./holos info H.S11.T01.india               # Full holon details: CoG, tier, metabolic state
./holos tree                                # Hierarchical tree view

# ── Readiness & Agenda ─────────────────────────────────────────
./holos readiness                           # All-holons synthesis readiness dashboard
./holos readiness H.S11.T01.india           # Single holon
./holos agenda H.S11.T01.india              # Prioritized research agenda
./holos agenda H.S11.T01.india --branch    # Recursive branch-level
./holos prompts                             # List ALL pending prompts across repo
./holos prompts H.S11.T01.india            # Filter by holon
./holos prompts --json                      # Machine-readable output

# ── Holon Management ───────────────────────────────────────────
./holos create-holon --type civilization --scale S11 --slug brazil --name "Brazil" --parent H.S03.T12.earth
./holos apply _INSTRUMENTS/manifests/india_full.yaml
./holos upgrade-all                          # Add missing taxonomy aspects
./holos cascade reparent <holon_id> --parent <new_parent_id>   # Change holon parent
./holos cascade delete <holon_id>            # Remove holon and all references
./holos cascade propagate <holon_id> <field> <value>            # Propagate state to descendants

# ── Evidence Ingestion ─────────────────────────────────────────
./holos ingest <source.pdf> --holon-id H.S11.T01.india --quadrant UL --aspect Significator --ev-type Primary
./holos ingest-batch --dir sources/ --holon-id H.S11.T01.india --ev-type Secondary

# ── Synthesis Pipeline (15 layers) ─────────────────────────────
./holos synthesize --holon-id H.S11.T01.india --layer aspect --quadrant UL --aspect Significator_Configuration
./holos synthesize --holon-id H.S11.T01.india --layer shadow --force
./holos synthesize --holon-id H.S11.T01.india --layer drives --force
./holos synthesize --holon-id H.S11.T01.india --layer catalyst --force
./holos synthesize --holon-id H.S11.T01.india --layer great-way --force
./holos synthesize --holon-id H.S11.T01.india --layer transformation --force
./holos synthesize --holon-id H.S11.T01.india --layer polarity --force
./holos synthesize --layer compare --holon-id H.S11.T01.india --compare-with H.S11.T01.china
./holos synthesize --layer stage-slice --stage L4 --holon-type civilization

# ── State, Edges & Timeline ──────────────────────────────────
./holos state H.S11.T01.india              # Show current lesser/greater cycle phase
./holos state H.S03.LR.earth --collapsed   # Collapsed quadrant placement view
./holos state H.S03.LR.earth --collapsed --json  # Machine-readable
./holos timeline H.S11.T01.india           # Show phase-change history
./holos timeline H.S11.T01.india --events  # Show dated events
./holos timeline H.S11.T01.india --json    # Machine-readable timeline
./holos compile-timeline H.S11.T01.india   # Compile _TIMELINE.yaml from synthesis events
./holos temporal at-time H.S11.T01.india 1965-01-01   # Snapshot at a point in time
./holos temporal range H.S11.T01.india 1900-01-01 2000-01-01  # Range query
./holos temporal vector H.S11.T01.india 1900-01-01 2000-01-01   # Evolution vector
./holos migrate v3-1                       # Populate edges.parent from directory hierarchy

# ── Analysis & Diff ─────────────────────────────────────────────
./holos compare H.S11.T01.india H.S11.T01.china --fields edges  # Field-by-field comparison
./holos compare H.S11.T01.india --baseline stage                # Compare to stage peer baseline
./holos infer-state H.S11.T01.india        # Infer undetermined _meta.yaml fields
./holos infer-state --all --dry-run        # Show all inferred fields without writing
./holos cache                              # Show tree cache stats
./holos cache --rebuild                    # Rebuild cache from scratch
./holos diff H.S11.T01.india               # Compare vs git HEAD

# ── Validation ─────────────────────────────────────────────────
./holos check                               # Full validation (refresh + validate + audit)
./holos validate-meta <path/_meta.yaml>     # Schema + coupling rule checks
./holos lint                                # Markdown frontmatter lint

# ── Developmental Analysis ─────────────────────────────────────
./holos axis                                # List 8 developmental axes with stage counts
./holos line spiral_dynamics                # Show full stage lineage for an axis
./holos resonate                            # Cross-axis resonance table (holons on 2+ axes)

# ── Motifs (Cross-Domain Patterns) ────────────────────────────
./holos motif list                          # List all motifs
./holos motif show <slug>                   # Show motif details + instances
./holos motif create                        # CLI-guided motif creation (interactive)
./holos motif instantiate <slug> <holon_id> # Mark holon as motif instance

# ── Knowledge Base & Provenance ───────────────────────────────
./holos kb show <holon_id>                  # Show _kb.yaml for a holon
./holos kb init <holon_id>                  # Create empty _kb.yaml
./holos kb event <holon_id> --what <action> # Append a provenance event
./holos kb elevate <holon_id>               # Promote ai-synthesized KB to reviewed
./holos provenance <holon_id>               # Filter _kb_events.jsonl for a holon

# ── Research & Investigations ──────────────────────────────────
./holos research                            # Research center gateway
./holos investigation list                  # List all investigations
./holos investigation create                # Create new investigation (interactive)
./holos investigation show <slug>           # Show investigation details
./holos brief H.S11.T01.india              # Export full synthesis chain as a brief
./holos search "collective shadow projection"  # Full-text search
```

## Synthesis Pipeline

```
         [evidence ingest] → stage → aspect → quadrant → holon → root
                                           ↕
                         catalyst → shadow → drives → great-way → transformation → polarity
```

Each layer builds on the ones below it. The pipeline progresses from raw data (evidence ingest) through increasingly integrated layers of meaning, culminating in polarity analysis and cross-holon comparison.

## Key Principles

- **Interior first**: UL/LL are primary research targets. LLMs handle UR/LR well already.
- **Shadow is generative**: Shadow architecture reveals the *causes* of observable patterns.
- **Everything through `./holos`**: No manual directory creation.
- **Gaps are the research agenda**: Empty directories = what needs to be done next.

## Prerequisites

- Python 3.10+
- `pyyaml`
- `jsonschema`

## For AI Agents

If you are an AI agent reading this repo to perform autonomous R&D, see **[AGENTS.md](AGENTS.md)** — the complete operating manual from an agent's perspective, with full CLI workflow protocol, prompt execution loop, and autonomous operation rules.

---

*HoloOS: The structure is the map. The interior is the territory. The gaps are the research agenda.*
