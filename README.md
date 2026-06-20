<p align="center">
  <h1 align="center">HoloOS</h1>
  <p align="center"><strong>Fractal-Holographic Systems Theory — An Epistemological Lens for Reality</strong></p>
  <p align="center">A microscope/telescope for investigating any domain of reality through nested, interconnected holons sharing the same foundational architecture.</p>
</p>

<p align="center">
  <a href="#quick-start">Quick Start</a> •
  <a href="#the-three-systems">Three Systems</a> •
  <a href="#architecture">Architecture</a> •
  <a href="#cli-reference">CLI Reference</a> •
  <a href="#investigation-workflow">Investigation Workflow</a>
</p>

---

**Core claim:** All reality is organized as nested holons — from subatomic particles to galaxies, from individual consciousness to collective culture — all sharing the same 8-role metabolic architecture, 4 drives, and dual cycles. The theory IS the lens; it doesn't pre-answer questions but provides the framework for investigating any domain.

This repository implements the theory as an R&D instrument with three integrated systems:

| System | Role | Contents |
|--------|------|----------|
| **_THEORY** | The Lens | 81 ontological documents, mathematical core, investigation protocol |
| **_CREATION** | The Observation Field | 607 holons, 4,856 archetype state files, schema 6.0 |
| **_INSTRUMENTS** | The Mechanism | 100+ CLI commands, spectral analysis, replicator dynamics |

---

## Quick Start

```bash
# Install
git clone <repo-url> && cd HoloOS
pip install pyyaml jsonschema networkx

# The master command — complete holonic analysis
python3 _INSTRUMENTS/cli/holos.py lens H.S31.T01.gross-d3-s1-ul

# Navigate the knowledge base
python3 _INSTRUMENTS/cli/holos.py status              # System overview
python3 _INSTRUMENTS/cli/holos.py list                 # List holons
python3 _INSTRUMENTS/cli/holos.py tree                 # Hierarchical tree

# Analysis instruments
python3 _INSTRUMENTS/cli/holos.py shadows H.S31.T01.gross-d3-s1-ul
python3 _INSTRUMENTS/cli/holos.py evolution H.S31.T01.gross-d3-s1-ul
python3 _INSTRUMENTS/cli/holos.py compare H.S11.T01.* H.S31.T01.*
python3 _INSTRUMENTS/cli/holos.py risk H.S31.T01.gross-d3-s1-ul
```

---

## The Three Systems

### _THEORY — The Epistemological Lens

81 documents deriving the invariant structure of reality from the trusted anchor (Doc 06 — lesser-cycle metabolism). The mathematical core (Doc 22) fills all computational gaps. The Investigation Protocol provides the step-by-step R&D procedure.

**Key documents:**
- Doc 06: Lesser Cycle (trusted anchor)
- Doc 22: Formal Derivations (mathematical core)
- Investigation Protocol: 8-phase R&D workflow
- Domain Mapping: translation rules for any domain
- Falsification Criteria: 15 testable predictions

### _CREATION — The Observation Field

607 holons across 4 octaves, each with 8 archetype state files containing:
- Ontology blocks (layer, reservoir_type, cycle_membership)
- Named shadows (dark_addiction, dark_allergy, golden_addiction, golden_allergy)
- Structured currencies (ingested/generated with name, source, rate)
- Independent drive values (Agency, Communion, Eros, Agape)
- Graph edges (599 edges connecting the holarchical tree)

```
_CREATION/
├── CO/          # Cosmic Octave (196 holons)
├── SO/          # Subtle Octave (196 holons)
├── GO/          # Gross Octave (196 holons)
├── XO/          # Causal/Extra-Octave (19 holons)
└── Each holon: _meta, _kb, 8 archetype states, 4 quadrants,
               evidence/, synthesis/, open_questions/
```

### _INSTRUMENTS — The Research Mechanism

100+ CLI commands including:

| Command | Function |
|---------|----------|
| `lens` | Complete holonic analysis (Gz, Pz, drives, shadows, evolution) |
| `risk` | Topological risk (OCI, BVI, Kirchhoff, spectral analysis) |
| `spectrum` | Laplacian eigenvalues, Fiedler vector, connectivity |
| `simulate` | Replicator dynamics forward simulation |
| `batch-lens` | Apply lens across multiple holons |
| `shadows` | Per-archetype shadow analysis |
| `evolution` | Evolutionary trajectory and direction |
| `compare` | Cross-holonic comparison |
| `domain-synth` | Domain-wide synthesis with pattern detection |

---

## Architecture

### The Holonic Architecture

Every holon has the same 8-role architecture (fractal holography):

```
Lesser Cycle:  Matrix ←→ Potentiator  (exchanging Catalyst/Experience)
                    ↕
               Transformation (contact boundary)
                    ↕
Greater Cycle: Significator ←→ Great Way  (exchanging Transformation/Choice)
```

### The Three-Layer Model

| Layer | Components | Function |
|-------|-----------|----------|
| Reservoirs | M, P, S, G | Store state |
| Currencies | C, E, T, Ch | Create relationships |
| Drives | Agency, Communion, Eros, Agape | Regulate flow |

**All four drives operate at every boundary** (symmetrical model).

### Canonical Metrics

```
Gz = 100 · (Az/100 · Cz/100 · Bh · Bv)^{1/4}    # Integrative efficiency
Pz = 100 · ∇Ψ · |cos(θ_alignment)|                  # Transcendental tension
```

### Fractal Architecture

- **7^n × 4** is canonical (fractal nesting with 4 quadrants)
- 7×19 VIBGYOR is scale-local decoration
- Each octave has 7 densities × 7 sub-densities × 4 quadrants = 196 positions

---

## CLI Reference

```bash
# ── Navigation ────────────────────────────────────────────────
holos status                              # System overview
holos list                                # List holons
holos info <id>                           # Holon details
holos tree                                # Hierarchical tree
holos find <query>                        # Full-text search

# ── Analysis Instruments ─────────────────────────────────────
holos lens <id>                           # Master analysis
holos shadows <id>                        # Shadow analysis
holos evolution <id>                      # Evolutionary trajectory
holos octave <id>                         # Dimensional position
holos compare <id1> <id2>                 # Cross-holonic comparison
holos domain-synth <path>                 # Domain synthesis
holos batch-lens <query>                  # Batch analysis

# ── Spectral & Topological ──────────────────────────────────
holos risk <id>                           # Topological risk
holos spectrum <id>                       # Spectral analysis
holos simulate <id> --steps N             # Forward simulation
holos iid <id>                            # IID scaling profile

# ── Research Workflow ───────────────────────────────────────
holos create-holon --name "X" --preset quantum  # Create with preset
holos ingest <source> --holon-id <id>     # Ingest evidence
holos synthesize --holon-id <id> --layer <layer>  # Synthesis
holos agenda <id>                         # Research agenda
holos brief <id>                          # Export brief

# ── Legacy Commands ─────────────────────────────────────────
holos state <id>                          # Cycle phase
holos goldilocks <id>                     # Goldilocks analysis
holos metrics <id>                        # Compute metrics
holos validate                            # Schema validation
holos graph                               # Generate knowledge graph
```

---

## Investigation Workflow

```
1. Ask a question about reality
   ↓
2. Scaffold a holon: holos create-holon --name "X" --preset quantum
   ↓
3. Ingest observations: holos ingest <source> --holon-id <id>
   ↓
4. Compute metrics: holos lens <id>
   ↓
5. Analyze archetypes: holos shadows <id>, holos evolution <id>
   ↓
6. Compare across holons: holos compare <id1> <id2>
   ↓
7. Synthesize findings: holos domain-synth <path>
   ↓
8. Record insights: update holon metadata
```

The Investigation Protocol (`_THEORY/01_Epistemology/4_Investigation_Protocol.md`)
provides the detailed step-by-step procedure.

---

## Key Principles

- **The theory IS the lens** — it doesn't pre-answer questions but enables investigation
- **Domain-agnostic** — same commands for quantum mechanics and consciousness
- **Evidence-driven** — conclusions come from data ingested into holons, not assertions
- **Fractal** — same analysis works at every scale
- **Emergent** — domain-specific insights emerge from analysis, not pre-programming
- **Falsifiable** — 15 testable predictions across 5 scales

---

## For AI Agents

See **[AGENTS.md](AGENTS.md)** — the complete operating manual with CLI workflow,
ontological rules, and investigation protocol.

Key rules:
1. Load the `holos-cli` skill for CLI reference
2. Load the `holonic-theory-steward` skill before writing _THEORY documents
3. Never create files by hand — use the CLI
4. Mark all new documents as `synthesis_status: ai-draft`
5. Derive from the trusted anchor (Doc 06), never assert

---

## Prerequisites

- Python 3.10+
- `pyyaml`
- `jsonschema`
- `networkx` (for spectral analysis)

---

*HoloOS: The structure is the map. The interior is the territory. The gaps are the research agenda. The lens is ground and polished. What would you like to investigate?*
