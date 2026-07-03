---
synthesis_status: canonical-hypothesis
generated_by: cli-mcp-ontology-alignment-audit
generated_at: 2026-07-03 00:00:00+05:30
realm: instrumentation
subtitle: Audit of CLI/MCP Tools vs Latest Ontological Documents — Ensuring Full Coverage
  Before KB Population
scope_notice: canonical
---
# CLI/MCP vs Ontology Alignment Audit

> **Purpose:** Ensure the CLI/MCP tools fully reflect the latest ontological documents
> (00-08.6) before populating the KB. Any gap between the tools and the ontology would
> produce a fragmented, distorted, or partial research environment for AI-agents.

---

## 1. Ontological Concepts vs CLI/MCP Coverage

### 1.1 What the Ontology NOW Contains (docs 00-08.6)

| Concept | Ontology doc | Key articulation |
|---|---|---|
| Attractor field A(H) = ⟨A_M, A_P, A_G, Γ⟩ | 08.1 | The unified operational object |
| Vibrational frequency / VIBGYOR-octave correspondence | 08.2 | Frequency = metabolism rate; 7 rays = 7 densities |
| G_z as polarity-reconciliation (negation) | 08.3 §2 | G_z negates aspects not needed, stabilizes as latent |
| P_z as Choice-driven catalyst-trajectory | 08.3 §3 | Choice shapes Great Way → Potentiator → Catalyst → Matrix |
| Matrix↔Significator feedback loop | 08.3 §4 | Choice configures reconciliation; reconciliation reinforces Choice |
| Consciousness-as-building-block | 08.3 §1 | Matter is condensed consciousness; density = density of consciousness |
| Stage = density equivalence | 01.4 §2.5.1 | L_n ≡ D_n; L8 = D8 = octave-closure |
| Octave-closure: 8th = 1st of next | 01.4 §2.5.2 | D8 of octave N = D1 of octave N+1 |
| Holonic-density definition | 01.4 §2.5.3 | Density = count of substrate-layers integrated |
| 6-phase between-stage transmutation | 08.2 §2 | Crystallization → Saturation → Interference → Membrane → Transformation → New Crystallization |
| Within-stage sub-density pattern | 08.2 §4 | Each density = 7 sub-densities, same VIBGYOR pattern |
| Involution = 4 previous octaves | 06.1, 06.2 | Cross-octave chain, NOT realm-descent |
| 3rd-density substrate composition | 06.2 §5.4 | 3-layer composition: D1 (N-4), D2 (N-2), D3 (N-1) |
| Great Way full dynamics | 08.5 §1 | Choice-shaped Catalyst delivery; reconfiguration; parent-holon coupling |
| Shadow → specialization → attractor-field | 08.5 §2 | Shadow sign = A_M/A_P sign; shadows trigger catalytic interference |
| Drive → Γ configuration | 08.5 §3 | Ag/Cm = membrane permeability; Er/Agp = vertical direction |
| Consolidated extra-holonic flow | 08.5 §4 | Full cycle: Great Way → Catalyst → Γ-boundary → lesser cycle → Significator → Choice → Great Way |
| 5-gate validation | 08.4 (via lib/validation_gate.py) | Grounding + failure-mode + joint + scope + provenance |
| Specialization mechanism (5-step) | 04.2 | Catalytic interference → membrane → sub-holons → integration → spirit coherence |

### 1.2 What the CLI Currently Implements

| CLI command | What it does | Ontology doc covered |
|---|---|---|
| `holos attractor {show,compute,compare,basin,list}` | A(H) computation + resonance + basin | 08.1 ✓ |
| `holos archetype {show,loop,balance,named,coupling}` | 8-role loads + Loop A/B + drive balance | 03.1, 08.3 ✓ |
| `holos health <id> [--compute]` | G_z + P_z computation | 02.1, 08.3 ✓ |
| `holos context <id> [--scope] [--depth]` | ContextPack aggregation | 08.3, 08.5 (partial) ⚠️ |
| `holos specialize <id> [--compute]` | 5-step specialization cycle | 04.2 ✓ |
| `holos subgraph --from <id> [--hops]` | Typed hop-limited graph query | 08.1 (partial) ✓ |
| `holos submit-synthesis` / `holos validate` / `holos elevate` | 5-gate validation | 08.4 ✓ |
| `holos create-holon` / `holos apply` | Holon scaffolding | 02.3, 04.2 ✓ |
| `holos state` / `holos transition` / `holos timeline` | Metabolic state machine | 02.1, 02.2 ✓ |
| `holos goldilocks` | QIM + environmental coupling | 01.4 ✓ |
| `holos bridge` / `holos motif` | Inter-holonic bridges + motifs | 05.4, 05.5 ✓ |
| `holos kb` / `holos provenance` | Provenance event log | Epistemology ✓ |
| `holos query` / `holos search` / `holos find` | Discovery | — ✓ |
| `holos synthesize` / `holos readiness` / `holos agenda` | Synthesis pipeline | — ✓ |

### 1.3 What the CLI is MISSING (Gaps)

| # | Missing command | What it would do | Ontology doc requiring it | Severity |
|---|---|---|---|---|
| **G1** | `holos involution <id>` | Trace the cross-octave chain of 4 previous octaves; show the involutionary ground (which prior octaves contributed to this holon's substrate) | 06.1, 06.2, 08.6 | **CRITICAL** |
| **G2** | `holos ray <id>` | Show the holon's current ray-center (vibrational frequency), crystallization state, and position in the 6-phase transmutation cycle | 08.2 | **CRITICAL** |
| **G3** | `holos shadow <id>` | Show the dark/golden addiction/allergy configuration and its mapping to A_M/A_P signs | 08.5 §2 | **HIGH** |
| **G4** | `holos substrate <id>` | Show the substrate composition (3-layer for D3, with prior-octave recapitulation) | 06.2 §5.4 | **HIGH** |
| **G5** | `holos aggregate` (CLI) | Aggregate holons by type-class/scale/stage — MCP has this but CLI doesn't (parity gap) | 08.1, 08.6 | **HIGH** |
| **G6** | `holos origin <id>` | Trace lineage back to Source through the primordial architecture | 01.1 | MEDIUM |
| **G7** | `--octave` flag on `holos query` | Cross-dimensional query (filter by causal/subtle/gross octave) | 05.1-05.3 | MEDIUM |
| **G8** | `holos density <id>` | Show the holon's holonic-density (count of integrated substrate-layers) and stage=density equivalence | 01.4 §2.5 | MEDIUM |

### 1.4 What the MCP is MISSING (Gaps)

| # | Missing MCP tool | CLI equivalent | Severity |
|---|---|---|---|
| **M1** | `holos_involution` | (doesn't exist yet — G1) | **CRITICAL** |
| **M2** | `holos_ray` | (doesn't exist yet — G2) | **CRITICAL** |
| **M3** | `holos_shadow` | (doesn't exist yet — G3) | **HIGH** |
| **M4** | `holos_substrate` | (doesn't exist yet — G4) | **HIGH** |
| **M5** | `holos_specialize` | `holos specialize` ✓ | Already exists ✓ |
| **M6** | (MCP has `holos_aggregate` but CLI doesn't) | CLI needs `holos aggregate` (G5) | **HIGH** (parity) |
| **M7** | (MCP has `holos_parents` / `holos_children` but CLI doesn't) | CLI needs `holos parents` / `holos children` | MEDIUM (parity) |

### 1.5 ContextPack Gaps

The ContextPack (`lib/agent_api.py` ContextPack dataclass) currently includes:

| Section | What it has | What it's MISSING |
|---|---|---|
| **intra** | attractor_field, health, archetypal_loads, drives_and_shadows, stage | ❌ **shadow configuration** (dark/golden addiction/allergy → A_M/A_P signs) |
| | | ❌ **specialization state** (5-step cycle: interference/membranes/sub-holons/integration/coherence) |
| | | ❌ **ray-center** (current vibrational frequency, crystallization state, 6-phase transmutation position) |
| | | ❌ **density** (holonic-density = count of integrated substrate-layers; stage=density equivalence) |
| **inter** | bonds, bridges, motif_instances, resonances | ✅ Adequate |
| **extra** | parent_chain, sub_holons, great_way (basic) | ❌ **Great Way dynamics** (Choice-shaped Catalyst delivery surface, coupling to parent's Potentiator, A_G permeability) |
| | | ❌ **involution_ground** (which prior octaves contributed to this holon's substrate; the 4-octave weight) |
| | | ❌ **substrate_composition** (3-layer composition with prior-octave recapitulation, per 06.2 §5.4) |
| **analogues** | cross-domain same type_class | ✅ Adequate |
| **provenance** | last_events, evidence_count, open_joints | ✅ Adequate |
| **grounding** | anchor_docs, hypothesis_docs, epistemology_status | ✅ Adequate |

---

## 2. CLI/MCP Parity Audit

| CLI command | MCP tool | Parity status |
|---|---|---|
| `holos info` / `holos get` | `holos_get` | ✅ |
| `holos find` / `holos query` | `holos_find` | ✅ |
| `holos context` | `holos_fetch_context` | ✅ |
| (MISSING) | `holos_aggregate` | ⚠️ MCP-only — add `holos aggregate` CLI |
| `holos attractor show` | `holos_attractor` | ✅ |
| `holos health` | `holos_health` | ✅ |
| `holos attractor compare` | `holos_resonance` | ✅ |
| `holos attractor list` | `holos_basin` | ✅ |
| `holos subgraph` | `holos_neighbors` | ✅ |
| `holos tree` | `holos_tree` | ✅ |
| (MISSING) | `holos_parents` | ⚠️ MCP-only — add `holos parents` CLI |
| (MISSING) | `holos_children` | ⚠️ MCP-only — add `holos children` CLI |
| `holos provenance` | `holos_provenance` | ✅ |
| `holos submit-synthesis` | `holos_submit_synthesis` | ✅ |
| `holos validate` | `holos_validate` | ✅ |
| `holos elevate` | `holos_elevate` | ✅ |
| `holos specialize` | `holos_specialize` | ✅ |
| (MISSING — G1) | (MISSING — M1) | ❌ Both need `holos involution` / `holos_involution` |
| (MISSING — G2) | (MISSING — M2) | ❌ Both need `holos ray` / `holos_ray` |
| (MISSING — G3) | (MISSING — M3) | ❌ Both need `holos shadow` / `holos_shadow` |
| (MISSING — G4) | (MISSING — M4) | ❌ Both need `holos substrate` / `holos_substrate` |

---

## 3. The Upgrade Plan

### Phase 1: New lib modules (the computational foundation)

| Module | What it implements | Ontology doc |
|---|---|---|
| `lib/involution.py` | Trace the 4-octave chain; compute involution_ground; substrate_composition | 06.1, 06.2, 08.6 |
| `lib/ray_center.py` | Compute ray-center (vibrational frequency), crystallization state, 6-phase position | 08.2 |
| `lib/shadow.py` | Compute dark/golden addiction/allergy; map to A_M/A_P signs | 08.5 §2 |

### Phase 2: Extend existing modules

| Module | What to add | Ontology doc |
|---|---|---|
| `lib/agent_api.py` | Add methods: `involution(id)`, `ray_center(id)`, `shadow(id)`, `substrate(id)`, `aggregate()` (CLI-exposed) | 08.5, 08.6 |
| `lib/agent_api.py` ContextPack | Add to intra: shadow_config, specialization_state, ray_center, density; Add to extra: great_way_dynamics, involution_ground, substrate_composition | 08.5 §4 |
| `lib/health.py` | Add shadow-driven G_z mechanism (negation of aspects not needed); add Choice-driven P_z trajectory | 08.3 §2-3 |
| `lib/attractor.py` | Add shadow→sign mapping; add drive→Γ configuration detail | 08.5 §2-3 |

### Phase 3: New CLI commands (with MCP parity)

| CLI command | MCP tool | What it does |
|---|---|---|
| `holos involution <id>` | `holos_involution` | Trace the 4-octave chain; show involution_ground |
| `holos ray <id>` | `holos_ray` | Show ray-center, crystallization, 6-phase position |
| `holos shadow <id>` | `holos_shadow` | Show dark/golden shadows → A_M/A_P sign mapping |
| `holos substrate <id>` | `holos_substrate` | Show substrate composition (3-layer with prior-octave recapitulation) |
| `holos aggregate` | (already exists) | CLI parity with MCP `holos_aggregate` |
| `holos parents <id>` | (already exists) | CLI parity with MCP `holos_parents` |
| `holos children <id>` | (already exists) | CLI parity with MCP `holos_children` |

### Phase 4: Extend existing CLI commands

| Command | What to add | Ontology doc |
|---|---|---|
| `holos context <id>` | Include shadow_config, specialization_state, ray_center, density in intra; include great_way_dynamics, involution_ground, substrate_composition in extra | 08.5 §4 |
| `holos query` | Add `--octave` flag for cross-dimensional queries | 05.1-05.3 |
| `holos health <id>` | Show the deepened G_z (negation mechanism) and P_z (Choice-driven trajectory) breakdown | 08.3 |
| `holos attractor show <id>` | Include shadow→sign mapping in the output | 08.5 §2 |

### Phase 5: Tests

Write tests for all new modules and extended functionality.

---

## 4. Priority Order

| Priority | What | Why |
|---|---|---|
| **1 (CRITICAL)** | `lib/involution.py` + `holos involution` + `holos_involution` MCP | Without this, AI-agents cannot trace the embedded unconscious (the prior octaves) |
| **2 (CRITICAL)** | `lib/ray_center.py` + `holos ray` + `holos_ray` MCP | Without this, AI-agents cannot determine a holon's vibrational frequency or transmutation phase |
| **3 (HIGH)** | `lib/shadow.py` + `holos shadow` + `holos_shadow` MCP | Without this, the shadow→A_M/A_P sign mapping (the core of type-classification) is invisible |
| **4 (HIGH)** | ContextPack extension (intra: shadow, specialization, ray, density; extra: great_way, involution, substrate) | Without this, the ContextPack doesn't reflect the full ontology |
| **5 (HIGH)** | `holos aggregate` CLI + `holos parents` / `holos children` CLI (parity fixes) | Without this, CLI and MCP have asymmetry |
| **6 (MEDIUM)** | `holos substrate <id>` + `holos_substrate` MCP | Without this, the 3-layer composition is not queryable |
| **7 (MEDIUM)** | `--octave` flag on `holos query` | Without this, cross-dimensional queries are impossible |
| **8 (MEDIUM)** | `holos origin <id>` + `holos_density <id>` | Nice-to-have for completeness |

---

## 5. The KB Population Gating

> **The KB must NOT be populated until this upgrade is complete.** The user's constraint:
> "We would populate the KB, only after the foundational epistemology of the KB is finalized,
> which would be based on the Theoretical Ontology."

The "foundational epistemology of the KB" = the CLI/MCP tools that implement the ontology.
If the tools don't cover the full ontology, the KB will be populated with incomplete data
(missing shadow configs, missing ray-centers, missing involution grounds, missing substrate
compositions). This would produce a fragmented KB that cannot support the full research
methodology (08.6).

**The gating sequence:**
1. ✅ Ontology docs finalized (00-08.6) — DONE
2. ⬜ CLI/MCP upgraded to match ontology — THIS AUDIT'S SUBJECT
3. ⬜ KB populated with real holons — AFTER UPGRADE
4. ⬜ Research begins (5-phase loop, 08.6) — AFTER POPULATION

---

## 6. Summary

The CLI/MCP currently covers ~70% of the latest ontology. The critical gaps are:

1. **No involution tracing** (G1/M1) — AI-agents cannot research the embedded unconscious
2. **No ray-center/vibrational-frequency** (G2/M2) — AI-agents cannot determine a holon's density or transmutation phase
3. **No shadow→sign mapping** (G3/M3) — The core of type-classification is invisible
4. **ContextPack missing 7 fields** — The extra-holonic dimension (08.5) is not reflected
5. **CLI/MCP parity gaps** — 3 MCP tools have no CLI equivalent

The upgrade plan (5 phases) would close all gaps and bring the CLI/MCP to 100% ontology
coverage. The upgrade must be completed before KB population.
