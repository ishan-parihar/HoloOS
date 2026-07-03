# _CREATION/ — The Holon Knowledge Base

> **The KB is the content tree — the holons themselves.** This is where the ontological
> architecture (in `_THEORY/02_Ontology/`) is INSTANTIATED as concrete holons (atoms,
> cells, organisms, civilizations, galaxies, etc.) that can be researched via the CLI.

## Directory Structure

The KB is organized by the 4-axis coordinate system (per Doc 08.8 rev 2):

```
_CREATION/
├── _Octave_N/          ← Our octave (the Gross octave — all three Laws operative)
│   ├── D1_Quantum/     ← D1 (Red-ray): the Quantum-Realm (Light made physical)
│   │   ├── _Gross/     ← Gross-realm D1 holons (physical quantum systems)
│   │   ├── _Subtle/    ← Subtle-realm D1 holons (archetypal quantum forms)
│   │   └── _Causal/    ← Causal-realm D1 holons (formless quantum qualities)
│   ├── D2_Biological/  ← D2 (Orange-ray): biological/growth (carries Love, N-2's harvest)
│   │   ├── _Gross/
│   │   ├── _Subtle/
│   │   └── _Causal/
│   ├── D3_SelfConscious/ ← D3 (Yellow-ray): self-conscious choice (carries Light, N-1's harvest)
│   │   ├── _Gross/
│   │   ├── _Subtle/
│   │   └── _Causal/
│   ├── D4_SMC/         ← D4 (Green-ray): Social Memory Complex (our octave's contribution)
│   ├── D5_Wisdom/      ← D5 (Blue-ray): Wisdom / archetypal navigation
│   ├── D6_Unity/       ← D6 (Indigo-ray): Unity / Indigo-Ray Access
│   └── D7_Completion/  ← D7 (Violet-ray): Completion / gateway to Octave N+1
├── _Octave_N-1/        ← The Light-establishing octave (behind the Veil)
├── _Octave_N-2/        ← The Love-establishing octave (behind the Veil)
├── _Octave_N-3/        ← The Free-Will-establishing octave (behind the Veil)
└── _Octave_N-X/        ← Pre-Law octaves (indefinite/uncertain, behind the Veil)
```

## The Coordinate System

Each holon in the KB has a 4-axis coordinate (per Doc 08.8 rev 2):

- **V (Verticality)** = ⟨O, D, S⟩ — Octave, Density, Sub-Density
- **C (Collectivity)** = log₁₀(constituents) — Individual↔Collective gradient
- **R (Realm-Placement)** = Gross | Subtle | Causal — within-octave dimensional layer
- **N (Nesting)** = Sub(N) ↓ / Sup(N) ↑ — directional exploration (query parameter)

The holon ID format: `H.{octave}.D{density}.S{sub_density}.C{collectivity}.R{realm}.{slug}`

Example: `H.N.D3.S3.C9.G.india` — India: Octave N, D3, S3, ~10⁹ constituents, Gross realm.

## The Substrate-Layer ↔ Law Correspondence

Per the Primal Distortion Genesis Theorem (08.8.7 §6.2):

| Density | Substrate-Layer | Law Carried | Establishing Octave |
|---|---|---|---|
| D1 (Red) | Elemental | Free Will | N-3 |
| D2 (Orange) | Biological | Love | N-2 |
| D3 (Yellow) | Self-conscious | Light | N-1 |
| D4-D7 | (our octave's contributions) | — | N (ours) |

## KB R&D Status

**The KB is currently EMPTY.** The directory structure has been created (per 08.8.20
KB Architecture Audit), but no holons have been populated yet.

**Before KB R&D begins, the functional foundation must be complete** (per 08.8.19
Pre-KB Ontological Gaps Audit §4). The critical gaps (schema, scaffold, template) must
be resolved first.

## The KB R&D Workflow

1. **Create a holon:** `holos create-holon --slug <slug> --name <name> --density <D>
   --sub-density <S> --collectivity <C> --realm <R>` (per 08.8.19 Gap 4 — pending
   implementation)
2. **Query the holon's coordinate:** `holos holograph <id>` — shows the 4-axis coordinate
3. **Query the holon's Law:** `holos holograph <id> --law` — shows which Law its
   substrate-layer carries
4. **Query the holon's lineage:** `holos lineage <id>` — traces cross-octave ancestry
5. **Compute the holon's health:** `holos health <id>` — computes G_z/P_z
6. **Submit a synthesis:** `holos submit-synthesis <id> <file>` — 5-gate validation

## For New Agents

If you are a new AI agent starting KB R&D:
1. Read `_THEORY/01_Epistemology/6_Holonic_Semantics_Protocol.md` FIRST (the language)
2. Read `_THEORY/01_Epistemology/5_Active_Refactor_Methodology.md` SECOND (the method)
3. Read `_THEORY/02_Ontology/08.8.19_Pre_KB_Ontological_Gaps_Audit.md` to understand
   what functional-foundation gaps remain
4. Read `_THEORY/02_Ontology/08.8.20_KB_Architecture_Audit.md` (this doc's companion)
   for the KB architecture design
5. Check the functional-foundation checklist (08.8.19 §4) — if not complete, work on
   the gaps before creating holons
6. Use holonically-universal semantics in all KB content (per the Semantics Protocol)
