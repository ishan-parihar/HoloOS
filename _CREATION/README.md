# _CREATION/ — The Holon Knowledge Base

> **The KB is the content tree — the holons themselves.** This is where the ontological
> architecture (in `_THEORY/02_Ontology/`) is INSTANTIATED as concrete holons that can
> be researched via the CLI/MCP.

## Directory Structure (Octave-Agnostic Vibrational-Frequency Naming)

The KB is organized by the 4-axis coordinate system (per Doc 08.8 rev 2). The density
directories use **octave-agnostic vibrational-frequency terminology** (VIBGYOR ray names),
NOT D3-civilizational labels like "SMC" or "Wisdom." This ensures the structure is valid
across ALL octaves, not just ours.

```
_CREATION/
├── _Octave_N/              ← Our octave (the current focal octave)
│   ├── D1_RedRay/          ← D1: elemental substrate (carries Free Will, N-3's harvest)
│   │   ├── _Gross/         ← Gross-realm D1 holons (physical quantum systems)
│   │   ├── _Subtle/        ← Subtle-realm D1 holons (archetypal elemental forms)
│   │   └── _Causal/        ← Causal-realm D1 holons (formless elemental qualities)
│   ├── D2_OrangeRay/       ← D2: growth substrate (carries Love, N-2's harvest)
│   │   ├── _Gross/ _Subtle/ _Causal/
│   ├── D3_YellowRay/       ← D3: self-conscious substrate (carries Light, N-1's harvest)
│   │   ├── _Gross/ _Subtle/ _Causal/
│   ├── D4_GreenRay/        ← D4: collective substrate (our octave's contribution)
│   │   ├── _Gross/ _Subtle/ _Causal/
│   ├── D5_BlueRay/         ← D5: archetypal substrate (our octave's contribution)
│   │   ├── _Gross/ _Subtle/ _Causal/
│   ├── D6_IndigoRay/       ← D6: unity substrate (Indigo-Ray access to source-field)
│   │   ├── _Gross/ _Subtle/ _Causal/
│   └── D7_VioletRay/       ← D7: completion substrate (gateway to octave-closure)
│       ├── _Gross/ _Subtle/ _Causal/
├── _Octave_N-1/            ← Light-establishing octave (behind the Veil)
├── _Octave_N-2/            ← Love-establishing octave (behind the Veil)
├── _Octave_N-3/            ← Free-Will-establishing octave (behind the Veil)
└── _Octave_N-X/            ← Pre-Law octaves (indefinite/uncertain, behind the Veil)
```

### Why Octave-Agnostic Naming?

The previous naming (D4_SMC, D5_Wisdom, etc.) was D3-civilizational — it described what
D4-D7 look like FROM A D3-human perspective. But the holonic architecture is scale-
invariant: D4 in Octave N-3 (the Free-Will-establishing octave) was NOT an "SMC" — it
was the Free-Will octave's collective substrate.

The corrected naming (D1_RedRay through D7_VioletRay) uses the **vibrational-frequency
spectrum** (VIBGYOR), which is the invariant structural property of each density across
all octaves. This is octave-agnostic and scientifically precise (per the Holonic Semantics
Protocol, Epistemology doc 6).

## The Intra-Holonic Directory Structure

Each holon is a directory containing a structured set of files that support depth,
relationships, and R&D-focused queryability:

```
<slug>/
├── _meta.yaml                  ← The holon's metadata (coordinate + metabolic state)
│
├── _PROFILE.md                 ← Primary assessment — the holon's identity, coordinate, state
├── _NARRATIVE.md               ← Arc + trajectory — developmental history and projections
├── _RELATIONS.md               ← Vertical + horizontal relations — parent/child/sibling/bridge
├── _OPEN_QUESTIONS.md          ← Research questions — the open joints for this holon
├── _TIMELINE.yaml              ← Phase-change history — metabolic events and transformations
│
├── _Evidence/                  ← Evidence subdirectory (UR-quadrant: exterior-individual)
│   ├── Datasets/               ← Quantitative data
│   ├── Primary/                ← Primary sources (observations, measurements)
│   ├── Secondary/              ← Secondary sources (analysis, commentary)
│   ├── AI_Generated/           ← AI-generated syntheses
│   └── Images/                 ← Visual evidence
│
├── _Synthesis/                 ← Synthesis subdirectory (the R&D output)
│   ├── _STATE.md               ← Current synthesis state (auto-generated)
│   ├── _PROMPTS.md             ← Pending synthesis prompts
│   └── <layer>/                ← Per-layer syntheses (UL, UR, LL, LR, etc.)
│
├── _SubHolons/                 ← Sub-holonic structure (the holon's substrate-layers)
│   ├── _INDEX.md               ← Index of sub-holons
│   └── <sub-holon-slug>/       ← Each sub-holon is itself a holon directory
│
└── _kb.yaml                    ← Research-state tracking (provenance, events, status)
```

### The Intra-Holonic Structure Design Principles

1. **Depth-first:** Each holon can contain `_SubHolons/` — its own substrate-layers.
   This enables recursive depth: a D3 holon contains its D2 and D1 sub-holons, each
   with their own `_meta.yaml`, `_PROFILE.md`, etc.

2. **Relationship-explicit:** `_RELATIONS.md` documents the holon's vertical (parent/
   child) and horizontal (sibling/bridge) relations. This makes the holonic-hierarchy
   navigable without traversing the directory structure.

3. **R&D-focused:** `_OPEN_QUESTIONS.md` records the open joints for this specific
   holon. `_Synthesis/` contains the R&D output. `_Evidence/` contains the input data.
   This separation makes the R&D workflow explicit: Evidence → Synthesis → Open Questions.

4. **Queryable:** The `_meta.yaml` contains the 4-axis coordinate (V, C, R) which the
   CLI/MCP uses for universal navigation. The `_kb.yaml` tracks the research state
   (provenance, events, synthesis status).

5. **Universal:** The structure is the same for ALL holons at ALL octaves — a D1
   quantum system has the same directory structure as a D3 civilization. This is the
   holonic principle: every holon contains the whole architecture.

## The 4-Axis Coordinate System

Each holon has a coordinate (per Doc 08.8 rev 2):

- **V (Verticality)** = ⟨O, D, S⟩ — Octave, Density, Sub-Density
- **C (Collectivity)** = log₁₀(constituents) — Individual↔Collective gradient
- **R (Realm-Placement)** = Gross | Subtle | Causal — within-octave dimensional layer
- **N (Nesting)** = Sub(N) ↓ / Sup(N) ↑ — directional exploration (query parameter)

The holon ID format: `H.{octave}.D{density}.S{sub_density}.C{collectivity}.R{realm}.{slug}`

Example: `H.N.D3.S3.C9.G.india` — Octave N, D3 (Yellow-ray), S3, ~10⁹ constituents, Gross realm.

## KB R&D Status

**The KB is currently EMPTY.** The directory structure has been created with the
corrected octave-agnostic naming, but no holons have been populated yet.

**Before KB R&D begins, the functional foundation must be complete** (per 08.8.19
Pre-KB Ontological Gaps Audit §4).
