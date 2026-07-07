---
synthesis_status: ai-draft
generated_by: holonic_science_research_agent
generated_at: 2026-06-13
purpose: Audit of CLI implementation gaps against ontological understanding
realm: archive
scope_notice: provenance-only
---
# Gap Analysis: CLI Implementation vs. Ontological Understanding

## What the CLI Currently Implements

| Capability | CLI Implementation | Ontology Correspondence |
|---|---|---|
| **Holon hierarchy** | S00–S80 scale codes, holon discovery, tree navigation | Doc 03 (Tetra-Axes Hierarchy) |
| **Octave scaffolding** | Causal, Subtle, Gross octaves (19 levels each) | Docs 12, 13, 14 |
| **Metabolic state machine** | Lesser/greater cycle phases, transitions | Docs 06, 07 |
| **Archetypal mind** | v5 schema with M·P·C·E·S·T·G·Ch | Docs 08, 08b |
| **Drives/shadows** | Dark/golden addictions and allergies | Doc 06 (§4, §7) |
| **QIM/Goldilocks zone** | Boundary depth, coupling coefficient | Doc 04 (§3) |
| **Bridges/motifs** | Cross-holon relationships | Docs 15, 16, 17 |
| **Timeline** | Temporal events, evolution tracking | No direct ontology doc |
| **KB/provenance** | Research state tracking | No direct ontology doc |
| **Validation/audit** | Structural validation, coverage | No direct ontology doc |
| **Migration** | v3→v4→v5 schema upgrades | No direct ontology doc |

## What the CLI Does NOT Implement (Ontology Gaps)

### Tier 1: Core Architecture (High Priority)

| Ontology Document | What It Describes | CLI Gap |
|---|---|---|
| **Doc 01: Primordial Architecture** | Three Primal Distortions, involution from Source | No representation. The CLI doesn't model the origin sequence. |
| **Doc 02: Tetra-Axes Coordinate System** | 4 axes × 19 levels, dual-use principle | Partially implemented (quadrants exist), but the 19-level depth and dual-use (inter/intra) are not modeled. |
| **Doc 04: Scalar Metric** | T(λ) function, VIBGYOR distribution, substrate function | Partially implemented (QIM/Goldilocks), but the full scalar metric is not computed. |
| **Doc 05: Intelligent Infinity Distribution** | How infinity distributes across 4 dimensions at each scale | Not implemented. No way to compute or query the distribution. |

### Tier 2: Metabolic Engine (Medium Priority)

| Ontology Document | What It Describes | CLI Gap |
|---|---|---|
| **Doc 10: Holonic Typology** | Periodic table of holons derived from metabolism | Partially implemented (type codes exist), but the derivation logic (metabolism → type) is not in the CLI. |
| **Doc 11: Significator Valence** | How deficits become valence → bonding demands | Not implemented. The Significator exists in the schema but valence computation is missing. |

### Tier 3: Specialization Mechanism (Medium Priority)

| Ontology Document | What It Describes | CLI Gap |
|---|---|---|
| **Doc 09d: Complexity Differentiation** | Why mind/body/spirit emerge from the lesser cycle | Not implemented. No mechanism to model differentiation events. |
| **Doc 09e: Intra-Holonic Specialization** | The general template: catalytic interference → membrane → sub-holons | Not implemented. The CLI can scaffold sub-holons, but doesn't model the specialization mechanism. |
| **Docs 09a-09c: Mind/Body/Spirit Complexes** | Domain-specific archetypal architecture | Not implemented. The archetypal mind exists but the complex differentiation is not modeled. |

### Tier 4: Octave Structure (High Priority for Octave Research)

| Ontology Document | What It Describes | CLI Gap |
|---|---|---|
| **Doc 15: Causal-to-Subtle Bridge** | How formless qualities hand off to archetypal forms | Not implemented. Bridges exist but not the realm-transition mechanism. |
| **Doc 16: Subtle-to-Subatomic Bridge** | How archetypal forms condense into quantum structure | Not implemented. |
| **Doc 17: Invariant Bridge** | Cross-octave invariant: same architecture at every depth | Not implemented. No way to verify invariance across scales. |

### Tier 5: Evolutionary Dynamics (Low Priority)

| Ontology Document | What It Describes | CLI Gap |
|---|---|---|
| **Doc 18: Involution Sequence** | Full-quadrant involution mapping: descent from Source | Not implemented. |
| **Doc 19: Evolutionary Protocol** | 8-step evolutionary protocol | Not implemented. The state machine has phases but not the full protocol. |

### Tier 6: Derived Knowledge (Low Priority)

| Ontology Document | What It Describes | CLI Gap |
|---|---|---|
| **Doc 09h: Biological Compartmentalization** | Genetic branching, speciation, non-carbon life | Not implemented. |
| **Doc 09i: Previous Octaves** | Previous octave structure, chain of transmission | Not implemented. The octave scaffolding exists but not the cross-octave research. |
| **Doc 09j: Applied Holonics** | Technology, medicine, physics applications | Not implemented. |

## What the CLI Implements That the Ontology Doesn't Cover

| CLI Feature | What It Does | Ontology Gap |
|---|---|---|
| **State machine phases** | Lesser/greater cycle phase transitions | No ontology doc describes the specific phases (dormant, catalyst-received, etc.) |
| **Drives/shadows dynamics** | Dark/golden addictions and allergies | The ontology mentions shadows but doesn't detail the addiction/allergy mechanism |
| **QIM/Goldilocks zone** | Boundary depth, coupling coefficient | The ontology mentions the scalar metric but doesn't detail QIM |
| **Bridges/motifs** | Cross-holon relationships | The ontology mentions bridges but doesn't detail the motif system |
| **Timeline** | Temporal events, evolution tracking | No ontology doc covers temporal dynamics |
| **KB/provenance** | Research state tracking | No ontology doc covers research methodology |

## The Implementation Priority

Based on the gap analysis, the CLI upgrade should prioritize:

### Phase 1: Core Architecture (Blocks everything else)
1. **Implement Doc 01 (Primordial Architecture)** — model the origin sequence
2. **Implement Doc 05 (Intelligent Infinity Distribution)** — compute the distribution
3. **Implement Doc 04 (Scalar Metric)** — compute T(λ) fully

### Phase 2: Octave Research (The orthogonal branch)
4. **Implement Doc 17 (Invariant Bridge)** — verify invariance across scales
5. **Implement Docs 15, 16 (Realm Bridges)** — model realm transitions
6. **Implement Doc 09i (Previous Octaves)** — cross-octave research tools

### Phase 3: Specialization Mechanism (The general template)
7. **Implement Doc 09e (Intra-Holonic Specialization)** — model the general template
8. **Implement Doc 09d (Complexity Differentiation)** — model differentiation events
9. **Implement Docs 09a-09c (Mind/Body/Spirit)** — domain-specific archetypal architecture

### Phase 4: Derived Knowledge (Applied research)
10. **Implement Doc 10 (Holonic Typology)** — derive types from metabolism
11. **Implement Doc 11 (Significator Valence)** — compute valence
12. **Implement Doc 19 (Evolutionary Protocol)** — full protocol

## Recommendations for the CLI Upgrade

1. **Add octave-aware scaffolding.** The current octave_scaffold.py only handles causal,
   subtle, and gross. It needs to handle the FULL octave (7 densities × 7 sub-densities).

2. **Add cross-octave querying.** The CLI should be able to query across octaves, not
   just within the current one.

3. **Add invariant verification.** A command that checks whether the same architecture
   recurs at every scale (the fractal nesting principle).

4. **Add the origin sequence.** A command that traces a holon's lineage back through
   the involution sequence to Source.

5. **Add the scalar metric computation.** A command that computes T(λ) for any holon
   and shows the VIBGYOR distribution.

6. **Add the specialization mechanism.** A command that models catalytic interference,
   membrane formation, and sub-holon emergence.

7. **Add the evolutionary protocol.** A command that walks through the 8-step protocol
   for any holon.

8. **Add previous-octave scaffolding.** Extend octave_scaffold.py to handle N-1 and N-2
   octaves with custom parameters.

9. **Add the Logos hierarchy.** A command that shows the Primary/Sub/Sub-Sub Logos
   structure and how it configures the spectrum.

10. **Add the harvest mechanism.** A command that models the D7 → next octave transition.
