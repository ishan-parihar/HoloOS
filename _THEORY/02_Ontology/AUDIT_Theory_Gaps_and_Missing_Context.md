---
audit_type: comprehensive-gap-audit
generated_at: 2026-06-21
scope: All _THEORY documents — post-refactor state
purpose: >
  Identify missing theoretical foundations, incomplete specifications,
  and topics requiring new documents after the major _THEORY refactors.
  This audit is the authoritative gap register for the next development phase.
status_note: >
  This audit supersedes AUDIT_Ontology_Gaps.md (2026-06-20) for new gaps
  discovered after the 5-octave restructuring and Doc 22 formal derivations.
  Previous gaps C1-C5, H1-H7 are tracked in Doc 22's Open Joints Register.
---

# AUDIT: Theory Gaps and Missing Context

> **Purpose.** After the major refactors (5-octave cosmological structure,
> Doc 22 formal derivations, epistemological protocol suite), this audit
> identifies what is STILL missing: gaps that block the theory from being
> a complete, testable, computationally implementable framework.
>
> **Method.** Every document in `_THEORY/02_Ontology/` and
> `_THEORY/01_Epistemology/` was read and cross-referenced. Gaps are
> categorized by type and priority. Previously resolved gaps (C1-C5, H1-H7
> derivations in Doc 22) are noted but not re-listed unless new sub-gaps
> emerged.

---

## Table of Contents

1. [Mathematical Gaps](#1-mathematical-gaps)
2. [Structural Gaps — Missing Octave Documents](#2-structural-gaps--missing-octave-documents)
3. [Bridge Gaps — Inter-Octave Specifications](#3-bridge-gaps--inter-octave-specifications)
4. [Empirical Gaps — Untested Predictions](#4-empirical-gaps--untested-predictions)
5. [Domain Gaps — Incomplete Mappings](#5-domain-gaps--incomplete-mappings)
6. [Process Gaps — Unimplemented Dynamics](#6-process-gaps--unimplemented-dynamics)
7. [Archetype Gaps — Incomplete Specifications](#7-archetype-gaps--incomplete-specifications)
8. [Cross-Reference and Consistency Gaps](#8-cross-reference-and-consistency-gaps)
9. [Priority Matrix](#9-priority-matrix)
10. [Recommended New Documents](#10-recommended-new-documents)

---

## 1. Mathematical Gaps

These are formulas, parameters, or derivations that remain incomplete
after Doc 22's resolutions. Each is an **OPEN** joint from the Open
Joints Register.

### MG-1: EMA Smoothing Parameter α (Doc 22 OJ-1)

**Status:** [OPEN] — Medium priority
**Location:** Doc 22 §1.1.4

The exponential moving average smoothing parameter α = 0.2 is a default.
No derivation or empirical calibration exists for:
- Optimal α per holonic scale (atomic vs. biological vs. civilizational)
- Whether α should be scale-dependent or universal
- Stability conditions on α given different metabolic rates

**What's needed:** A calibration protocol or derivation of α from
metabolic characteristics.

### MG-2: Multi-Axis θ_alignment (Doc 22 OJ-2)

**Status:** [OPEN] — High priority
**Location:** Doc 22 §1.2

The scalar form of θ_alignment (sign check) is resolved. But the
multi-axis formulation — when M, P, and Ch are vectors in a
multi-dimensional state space — requires:
- A defined polarity vector space V_π
- A method to extract d_∇ and d_π from multi-dimensional holon state
- Validation that the dot-product formula converges

**What's needed:** A formal specification of the polarity vector space
and the projection from multi-dimensional state to alignment angle.

### MG-3: Projection Operator Weight Matrices (Doc 22 OJ-5)

**Status:** [OPEN] — High priority
**Location:** Doc 22 §1.5.3

The rewrite operators R_M and R_P use a weighted norm ‖·‖_W for
dimensional reduction from Significator state space to Matrix/Potentiator
state spaces. The weight matrices W are described as "encoding inclusion
criteria" but are not specified.

**What's needed:** Formal definition of W_M and W_E — which aspects of
the Significator's restructured state are relevant to each lesser-cycle
reservoir. This is scale-dependent; a universal specification may not
exist.

### MG-4: Projection from 7×19 Decoration to 7^n × 4 Invariant (Doc 22 OJ-3)

**Status:** [OPEN] — High priority
**Location:** Doc 22 §1.3

The 7×19 VIBGYOR distribution is designated "decoration" but no formal
mapping exists from decoration space to invariant space. How does a
19-level VIBGYOR arc project onto 7 sub-densities × 4 quadrants?

**What's needed:** A dimensional projection function P: Decoration →
Invariant that preserves the 4-quadrant structure.

### MG-5: Significator Consolidation Efficiency η_S (Doc 22 OJ-11)

**Status:** [OPEN] — High priority
**Location:** Doc 22 §2.7

η_S appears in the rewrite operators (R_M, R_P) and the weight function
w_t but has no derivation from observable state. Unlike η_M and η_P
(which derive from lesser-cycle fluxes), η_S would require greater-cycle
flux measurements (Experience in → Significator charge out).

**What's needed:** A derivation protocol for η_S from observable
greater-cycle dynamics, analogous to Doc 22 §1.1 for η_M and η_P.

### MG-6: Goldilocks Basin Depth Proportionality Constant (Doc 22 OJ-7)

**Status:** [OPEN] — Medium priority
**Location:** Doc 22 §2.2

The relationship d(A_M) ≈ 100/G_z uses an assumed constant k = 100.
This needs empirical calibration against actual holon state data.

**What's needed:** At minimum, a derivation of k from the metric scale
(0-100), or an empirical measurement of basin depth vs. G_z.

### MG-7: H_total Normalization Form (Doc 22 OJ-14)

**Status:** [OPEN] — Low priority
**Location:** Doc 22 §L6

The product G_z · P_z / 100 is one normalization. The geometric mean
√(G_z · P_z / 100) may be more appropriate for diagnostics. No
validation exists for either form.

**What's needed:** Comparison of both forms against diagnostic use cases.

### MG-8: Contact-Boundary Distortion Thresholds (Doc 22 OJ-12)

**Status:** [OPEN] — Medium priority
**Location:** Doc 22 §M8

The formal conditions for Confluence, Isolation, Retroflection, and
Projection use threshold parameters (η_threshold, θ_conf, θ_iso,
C_critical, E_critical) that are defaults without calibration.

**What's needed:** Empirical calibration of all six threshold parameters
from holon pathology data.

---

## 2. Structural Gaps — Missing Octave Documents

The 5-octave model (CO/LO/LiO/SO/GO) from Doc 04a is the canonical
architecture, but the document set has NOT been updated to match.

### SG-1: LO (Love Octave) Document — DOES NOT EXIST

**Status:** CRITICAL — No document exists
**Reference:** Doc 04a §9.1 states "LO (Love Octave) — must be created"

The Love Octave (containing the Logos, the Second Distortion) is a full
ontological octave with 7 densities, 196 level-positions, and its own
quadrant structure. No dedicated document exists for it.

**What's needed:** A complete octave document following the template of
Docs 12/14, specifying:
- 7 densities of progressive love-realization
- Per-density quadrant expressions (UL/UR/LL/LR per Doc 04a §5.2)
- Key archetypes within LO (M, P, Ch per Doc 04a §2.2)
- Integration with the 7^n × 4 invariant

### SG-2: LiO (Light Octave) Document — DOES NOT EXIST

**Status:** CRITICAL — No document exists
**Reference:** Doc 04a §9.1 states "LiO (Light Octave) — extracted from old 13"

The Light Octave (containing the Third Distortion — Light as structured
information) is a full octave. It must be extracted from the old Doc 13
(Subtle Realm) which conflated Light and Dimensions.

**What's needed:** A complete octave document for LiO, containing:
- 7 densities of progressive light-structuring
- Per-density quadrant expressions (UL/UR/LL/LR per Doc 04a §5.3)
- Key archetypes within LiO (C, E, S, T, G per Doc 04a §2.3)
- Separation from the old Doc 13 content

### SG-3: SO (Subtle/Dimensions Octave) — EXISTS BUT NEEDS SPLITTING

**Status:** HIGH — Doc 13 conflates LiO and SO
**Reference:** Doc 04a §7

The existing Doc 13 (Subtle Realm Octave) contains BOTH the Light Octave
(LiO) and the Subtle/Dimensions Octave (SO) content. It must be split
into two separate documents.

**What's needed:**
- Extract LiO content (archetypal patterns, Light as medium) into new doc
- Retain SO content (dimensional framework, Space/Time spectrum) in Doc 13
- Update all cross-references

### SG-4: Doc 04 (Scalar Metric) Needs Octave Parameter Update

**Status:** MEDIUM
**Reference:** Doc 04a §9.4

Doc 04's octave parameter Ω is set to `{causal, subtle, gross, trans-gross, ...}`
but should be updated to `{CO, LO, LiO, SO, GO}`.

**What's needed:** Update Doc 04 §2 to use the canonical 5-octave notation.

---

## 3. Bridge Gaps — Inter-Octave Specifications

The 5-octave model requires 4 inter-octave bridges. Only 2 exist
(from the old 3-octave model), and they reference the wrong octave names.

### BG-1: CO → LO Bridge — DOES NOT EXIST

**Status:** CRITICAL — No document exists
**Reference:** Doc 04a §6, Doc 04a §9.2

The bridge from the Causal Octave (Free Will) to the Love Octave (Love)
is the first inter-octave seam. It is where choice focuses into creative
intention — the Logos emerges. No document exists.

**What's needed:** A bridge document specifying:
- The ontological transition from Free Will to Love
- The condensation/evolution operators for this seam
- Bridge holon structure (containing CO completion + LO initiation)
- Quadrant-level coupling dynamics

### BG-2: LO → LiO Bridge — DOES NOT EXIST

**Status:** CRITICAL — No document exists
**Reference:** Doc 04a §6, Doc 04a §9.2

The bridge from the Love Octave to the Light Octave is where creative
intention becomes structured information — love made visible. No document
exists.

**What's needed:** A bridge document specifying:
- The ontological transition from Love to Light
- The radiating mechanism (how the Logos expresses)
- Bridge holon structure
- Quadrant-level coupling dynamics

### BG-3: LiO → SO Bridge — EXISTS BUT NEEDS RENAMING

**Status:** MEDIUM
**Reference:** Doc 15 (current: "Causal to Subtle Bridge")

The existing Doc 15 describes the Causal→Subtle bridge. In the 5-octave
model, this maps to the LiO→SO bridge (Light → Dimensions). The document
needs:
- Renaming from "Causal to Subtle" to "Light to Subtle/Dimensions"
- Updated octave references (old "Causal" = new CO, old "Subtle" = new SO)
- Updated content to reflect the new octave definitions

### BG-4: SO → GO Bridge — EXISTS BUT NEEDS RENAMING

**Status:** MEDIUM
**Reference:** Doc 16 (current: "Subtle to Subatomic Bridge")

The existing Doc 16 describes the Subtle→Gross bridge. In the 5-octave
model, this maps to the SO→GO bridge (Dimensions → Matter). The document
needs:
- Renaming from "Subtle to Subatomic" to "Subtle to Gross"
- Updated octave references
- Content reconciliation (Doc 16 uses D1=Quantum, D2=Atomic, D3=Biological
  which conflicts with Doc 14's canonical density assignments)

### BG-5: Invariant Bridge (Doc 17) Needs Major Revision

**Status:** HIGH
**Reference:** Doc 17

Doc 17 asserts cross-octave invariance but:
- Contains legacy shadow taxonomy (5 static types, not 4 digestive
  inefficiencies from Doc 06)
- Uses the old Goldilocks framing (external fine-tuning, not metric-derived)
- References 3 octaves, not 5
- The document's own alignment note acknowledges these issues

**What's needed:** Complete revision to:
- Reference the 5-octave architecture (CO/LO/LiO/SO/GO)
- Use canonical shadow taxonomy (4 digestive inefficiencies)
- Use canonical drive model (all four at all boundaries)
- Show invariance across all 5 octaves, not just 3

---

## 4. Empirical Gaps — Untested Predictions

Doc 06 (Falsification Criteria) specifies 15 testable predictions
(P1-P15). NONE have been tested. The investigation protocol (Doc 04)
exists but has not been applied to any domain.

### EG-1: No Domain Has Been Fully Mapped

**Status:** CRITICAL
**Reference:** Doc 06 (Falsification Criteria), Doc 05 (Domain Mapping)

No holon has been fully scaffolded, populated with evidence, and had
G_z/P_z metrics computed. The entire metric apparatus is theoretical.

**What's needed:** At least ONE complete end-to-end application:
- Scaffold a holon in a well-instrumented domain
- Populate archetype states from evidence
- Compute all metrics (η_M, η_P, A_z, C_z, G_z, P_z, Γ)
- Validate against domain health indicators
- Record the full investigation report

### EG-2: Quantum-Scale Predictions (P1-P3) — No Test Protocol

**Status:** HIGH
**Reference:** Doc 06 §3.1

Three quantum-scale predictions exist:
- P1: η_M measurable from measurement statistics
- P2: G_z/P_z complementarity predicts uncertainty-like trade-off
- P3: Decoherence rate correlates with Catalyst flux

None have a specific test protocol (what experiment, what data, what
analysis).

**What's needed:** For each prediction:
- Specific experimental design or observational dataset
- Computation protocol (how to extract M, P, C, E from quantum data)
- Statistical test for falsification
- Sample size requirements

### EG-3: Biological-Scale Predictions (P4-P6) — No Test Protocol

**Status:** HIGH
**Reference:** Doc 06 §3.2

Three biological predictions exist but none have been operationalized.
The G_z proxy computation from metabolic rate data needs specification.

**What's needed:** A biological holon case study with:
- A specific organism or system (e.g., immune system, gut microbiome)
- Observable proxy variables for M, P, C, E
- G_z computation and comparison with fitness/homeostasis metrics
- Shadow classification validated against disease categories

### EG-4: Psychological-Scale Predictions (P7-P9) — No Test Protocol

**Status:** HIGH
**Reference:** Doc 06 §3.3

**What's needed:** A psychological case study with:
- Specific operationalization of P_z-relevant behaviors
- Longitudinal tracking protocol
- Shadow classification compared against clinical diagnosis
- Contact-Boundary distortion mapping validated against defense mechanisms

### EG-5: Social-Scale Predictions (P10-P12) — No Test Protocol

**Status:** HIGH
**Reference:** Doc 06 §3.4

**What's needed:** A social-system case study with:
- Specific organizational data sources (financial reports, surveys)
- G_z proxy computation methodology
- Pre-crisis G_z/P_z signature validation
- Drive classification of institutional decisions

### EG-6: Cosmological-Scale Predictions (P13-P15) — No Test Protocol

**Status:** LOW (most speculative)
**Reference:** Doc 06 §3.5

---

## 5. Domain Gaps — Incomplete Mappings

The Domain Mapping Methodology (Doc 05) provides scaffolding for 5
domains but NO completed mappings exist.

### DM-1: Quantum Mechanics — Scaffolding Only

**Status:** HIGH
**Reference:** Doc 05 §5.1

The mapping methodology identifies candidates:
- Wave function → Potentiator
- Measurement → Contact Boundary
- Superposition → undifferentiated P-state
- Collapse → Matrix consolidation

But these are hypotheses, not validated mappings. Common pitfalls are
identified but not tested.

**What's needed:** Complete the 8-step translation procedure for a
specific quantum system (e.g., a two-level system / qubit).

### DM-2: Biology — Scaffolding Only

**Status:** HIGH
**Reference:** Doc 05 §5.2

Candidate mappings exist but no complete holon has been scaffolded.
The genome→Significator mapping is particularly promising but unvalidated.

**What's needed:** Complete translation for a well-characterized
biological system (e.g., cellular differentiation, immune response).

### DM-3: Psychology — Scaffolding Only

**Status:** HIGH
**Reference:** Doc 05 §5.3

The ego→Matrix, unconscious→Potentiator mapping is intuitive but
unvalidated. The shadow↔defense mechanism correspondence is proposed
but not tested.

**What's needed:** Complete translation for a psychological process
(e.g., individuation, therapeutic change, cognitive development).

### DM-4: Social Systems — Scaffolding Only

**Status:** HIGH
**Reference:** Doc 05 §5.4

Candidate mappings exist but no organizational holon has been fully
scaffolded with computed metrics.

**What's needed:** Complete translation for an organization undergoing
measurable change.

### DM-5: Cosmology — Scaffolding Only

**Status:** MEDIUM
**Reference:** Doc 05 §5.5

The cosmological mapping is the most speculative. Gravity as integration
dynamics and cosmic expansion as Potentiator gradient are interesting
hypotheses but very hard to test.

**What's needed:** Even a qualitative walkthrough of a stellar evolution
holon mapped through the 8-step procedure.

---

## 6. Process Gaps — Unimplemented Dynamics

These are processes described qualitatively in the architecture but
lacking computational or mathematical implementation.

### PG-1: Transformation Trigger Condition

**Status:** HIGH
**Reference:** Doc 08 Stage 8, Doc 07 §6

The Transformation trigger is described as:
"g_push · p_pull > θ_elastic"

But g_push and p_pull are not defined computationally. What are these
vectors? How are they extracted from holon state? What is θ_elastic
and how is it determined?

**What's needed:** Formal definitions of g_push(G_t, S_t) and
p_pull(P_t, S_t) as functions of observable holon state.

### PG-2: The Condensation Operator 𝒞 (Cross-Dimensional)

**Status:** MEDIUM
**Reference:** Doc 22 §2.3

The condensation operator (Subtle→Gross) is defined as:
𝒞(q) = η · Encode(q) + (1-η) · Null

But Encode() and Null() are abstract mappings without implementation.
This applies to ALL four bridge seams (CO→LO, LO→LiO, LiO→SO, SO→GO).

**What's needed:** Scale-specific implementations of Encode() and
InteriorFace() for each dimensional interface.

### PG-3: Evolution Operator ℰ (Reverse Cross-Dimensional)

**Status:** MEDIUM
**Reference:** Doc 22 §2.3

The evolution operator (Gross→Subtle) is defined but uses the same
abstract InteriorFace() function.

### PG-4: The Veil of Forgetting Mechanism

**Status:** MEDIUM
**Reference:** Doc 22 §M7, Doc 01 Part VIII

The Veil is formalized as a low-pass filter on dimensional channels,
but:
- The frequency cutoff f_cutoff is undefined
- The compression function proj_gross needs specification
- The transition dynamics (how the Veil thins/lifts) are qualitative

**What's needed:** Mathematical specification of the low-pass filter
parameters and the lifting mechanism at D3→D4.

### PG-5: Cross-Octave Encompassment Dynamics

**Status:** MEDIUM
**Reference:** Doc 20 §3.5, Doc 04a §3

The holonic overlap principle (each octave CONTAINS all previous) is
asserted but the mechanism of containment is not specified. How does
GO "contain" SO? What is the computational/structural representation
of nested containment?

**What's needed:** A formal model of holonic containment — either as
recursive state spaces, nested attractor basins, or a computational
data structure.

### PG-6: Holonic Cascade (Parent Evolution Affects Children)

**Status:** MEDIUM
**Reference:** Doc 05 §4.4

The "holonic cascade" describes how a parent holon's evolution affects
its sub-holons, but no formal mechanism exists.

**What's needed:** A propagation function: when Significator S of
parent P undergoes Transformation, how does this project into the
Matrix/Potentiator of child sub-holons?

---

## 7. Archetype Gaps — Incomplete Specifications

The 22 named archetypes are indexed (Doc 08b) and each complex is
documented (Docs 09a-c), but several specification gaps remain.

### AG-1: Per-Archetype Drive Manifestation

**Status:** HIGH
**Reference:** Doc 21 J1-J4

All four drives operate at every archetype boundary (symmetrical model),
but HOW each drive manifests differently per archetype is not specified.
For example, how does Agency manifest differently in the Matrix of Mind
(#1) vs. the Matrix of Body (#8)?

**What's needed:** A drive × archetype manifestation matrix showing the
domain-specific expression of each drive at each archetype boundary.

### AG-2: Per-Archetype Shadow Specificity

**Status:** HIGH
**Reference:** Doc 21

The 4 shadows (Dark-Addiction, Dark-Allergy, Golden-Addiction,
Golden-Allergy) are universal, but their domain-specific expressions
differ per archetype. The shadow in Matrix of Mind (#1) manifests
differently than in Matrix of Body (#8).

**What's needed:** Shadow × archetype specificity — how each shadow
presents in each of the 22 archetypes.

### AG-3: Polarity Tendency Per Archetype

**Status:** MEDIUM
**Reference:** Doc 08b §2, Doc 22 §L2

Currently all 21 numbered archetypes are marked "STO" in the polarity
tendency column. Doc 22 §L2 resolves this as a default but notes that
actual polarity varies by role:
- Mind complex: Mixed (STO/STS varies by role)
- Body complex: Mixed (STO/STS varies by role)
- Spirit complex: Predominantly STO
- Choice: Meta-polar (transcends STO/STS)

But the per-archetype tendencies within each complex are not specified.

**What's needed:** Individual polarity tendency for each of the 22
archetypes, derived from their functional role and complex.

### AG-4: Spirit Complex Quadrant Assignment

**Status:** MEDIUM
**Reference:** Doc 08b §5.1

The Spirit complex is assigned "UL+LL" as its substrate layer, but
this is ambiguous. Options:
- LL only (interior-collective)
- UL+LL (interior-individual + interior-collective)
- "Emergent" (no single quadrant)

**What's needed:** Definitive quadrant assignment with justification
from the metabolic architecture.

### AG-5: Choice Substrate Assignment

**Status:** MEDIUM
**Reference:** Doc 08b §5.3

Choice is assigned "UR+LR" (exterior-individual + exterior-collective),
but Choice originates from the Significator (UL) and operates through
the Great Way (LR). The correct substrate is unclear.

**What's needed:** Definitive substrate assignment for the Choice
archetype.

### AG-6: The "Interface Function" as 7th Elaboration Per Complex

**Status:** MEDIUM
**Reference:** Doc 22 OJ-4, Doc 22 §1.4

Doc 22 derives 3 × 7 + 1 = 22, where 7 = 8 functional roles - 1
(Choice as meta-pivot). But the "7th elaboration" per complex is
described as "the complex's interface function" without cross-referencing
the actual archetype descriptions in Docs 09a-c.

**What's needed:** Verification that each complex's 7 archetypes in
Docs 09a-c match the functional role assignments from Doc 22 §1.4.

---

## 8. Cross-Reference and Consistency Gaps

### CR-1: Doc 00 Reading Guide References Non-Existent Files

**Status:** LOW
**Reference:** Doc 00 §Reading Guide

Doc 00 references "09f, 09g" and "12-18, 20-21" but:
- 09f and 09g do not exist as files
- The file numbering uses subdirectory structure, not flat numbering

**What's needed:** Update all cross-references in Doc 00 to match
actual file paths.

### CR-2: Doc 00 Diagram Labels Cycle B as "C in, E out"

**Status:** LOW
**Reference:** Doc 00 §1

The diagram shows both cycles with "C in, E out" labels, but the
greater cycle uses "T in, Ch out." The text clarifies this is about
"the same bridges at different scales" but the diagram is misleading.

**What's needed:** Fix the diagram to correctly label greater-cycle
currencies as T in, Ch out.

### CR-3: Doc 08 §2.4 Table — Old Asymmetric Drive Model

**Status:** RESOLVED (as of 2026-06-21)
**Reference:** Doc 08

The alignment note in Doc 08 indicates this was fixed in Rev 2026-06-21.
All boundary operator descriptions now reference all four drives.

### CR-4: Doc 19 Canonical-Alignment Note — Old Asymmetric Model

**Status:** LOW
**Reference:** Doc 22 §L3

Doc 19's header still references the asymmetric model. Doc 22 §L3
resolves this but the update may not have been applied.

**What's needed:** Verify Doc 19 header is updated to symmetrical model.

### CR-5: Doc 17 Contains Legacy Shadow Taxonomy

**Status:** HIGH
**Reference:** Doc 17 §2.5

Doc 17 uses 5 static shadow types (Submergent Structural Fractures, etc.)
which are pre-canonical. The canonical model (Doc 06) uses 4 digestive
inefficiencies.

**What's needed:** Complete revision of Doc 17's shadow references.

---

## 9. Priority Matrix

### CRITICAL — Blocks the theory from being testable

| # | Gap | Category | Impact |
|---|-----|----------|--------|
| SG-1 | LO (Love Octave) document missing | Structural | 5-octave model incomplete |
| SG-2 | LiO (Light Octave) document missing | Structural | 5-octave model incomplete |
| BG-1 | CO→LO bridge document missing | Bridge | No inter-octave coupling spec |
| BG-2 | LO→LiO bridge document missing | Bridge | No inter-octave coupling spec |
| EG-1 | No domain has been fully mapped | Empirical | Theory is untested |

### HIGH — Significantly limits applicability

| # | Gap | Category | Impact |
|---|-----|----------|--------|
| MG-2 | Multi-axis θ_alignment | Mathematical | P_z limited to scalar model |
| MG-3 | Projection operator weight matrices | Mathematical | Rewrite operators uncomputable |
| MG-4 | 7×19 → 7^n × 4 projection | Mathematical | Two coordinate systems coexist |
| MG-5 | η_S derivation | Mathematical | Rewrite efficiency unknown |
| BG-3 | Doc 15 needs renaming/update | Bridge | Wrong octave names |
| BG-4 | Doc 16 needs renaming/update | Bridge | Wrong octave names, density conflicts |
| BG-5 | Doc 17 needs major revision | Bridge | Legacy contradictions |
| EG-2 | Quantum predictions — no test protocol | Empirical | 3 predictions untested |
| EG-3 | Biological predictions — no test protocol | Empirical | 3 predictions untested |
| EG-4 | Psychological predictions — no test protocol | Empirical | 3 predictions untested |
| EG-5 | Social predictions — no test protocol | Empirical | 3 predictions untested |
| DM-1-5 | All domain mappings — scaffolding only | Domain | No completed translations |
| PG-1 | Transformation trigger condition | Process | Core dynamic unimplemented |
| AG-1 | Per-archetype drive manifestation | Archetype | Drive dynamics unspecified |
| AG-2 | Per-archetype shadow specificity | Archetype | Shadow model incomplete |

### MEDIUM — Reduces polish

| # | Gap | Category | Impact |
|---|-----|----------|--------|
| MG-1 | EMA smoothing parameter α | Mathematical | Default may be suboptimal |
| MG-6 | Goldilocks basin depth constant | Mathematical | Calibration needed |
| MG-8 | Contact-boundary distortion thresholds | Mathematical | Pathology model uncalibrated |
| SG-3 | Doc 13 needs splitting | Structural | Two octaves conflated |
| SG-4 | Doc 04 octave parameter update | Structural | Old notation persists |
| PG-2 | Condensation operator implementation | Process | Bridge operators abstract |
| PG-4 | Veil mechanism formalization | Process | Central concept underspecified |
| PG-5 | Cross-octave containment dynamics | Process | Holonic overlap unmodeled |
| PG-6 | Holonic cascade mechanism | Process | Parent→child propagation unknown |
| AG-3 | Per-archetype polarity tendency | Archetype | All marked STO (incorrect) |
| AG-4 | Spirit complex quadrant assignment | Archetype | Ambiguous |
| AG-5 | Choice substrate assignment | Archetype | Ambiguous |
| AG-6 | "Interface function" verification | Archetype | 7-per-complex derivation unverified |

### LOW — Nice-to-have

| # | Gap | Category | Impact |
|---|-----|----------|--------|
| MG-7 | H_total normalization form | Mathematical | Product vs geometric mean |
| CR-1 | Doc 00 broken cross-references | Consistency | Navigation friction |
| CR-2 | Doc 00 diagram labeling | Consistency | Misleading |
| CR-4 | Doc 19 alignment note | Consistency | May already be fixed |
| CR-5 | Doc 17 legacy shadows | Consistency | Will be fixed with BG-5 |
| EG-6 | Cosmological predictions — no test | Empirical | Most speculative |

---

## 10. Recommended New Documents

Based on the gaps identified above, the following new documents should
be created, in priority order:

### Tier 1: Critical (blocks theory completeness)

1. **`05_Octave_Structure/12a_Love_Octave.md`** — Complete octave document
   for LO (Love Octave), following the template of Docs 12/14. Contains:
   - 7 densities of love-realization
   - Per-density quadrant expressions
   - Key archetypes (M, P, Ch)
   - Integration with 7^n × 4 invariant

2. **`05_Octave_Structure/12b_Light_Octave.md`** — Complete octave document
   for LiO (Light Octave), extracted from old Doc 13. Contains:
   - 7 densities of light-structuring
   - Per-density quadrant expressions
   - Key archetypes (C, E, S, T, G)
   - Separation from Subtle/Dimensions content

3. **`05_Octave_Structure/18_Causal_to_Love_Bridge.md`** — Bridge document
   for CO→LO seam. Specifies:
   - Transition from Free Will to Love
   - Condensation operators for this seam
   - Bridge holon structure

4. **`05_Octave_Structure/19_Love_to_Light_Bridge.md`** — Bridge document
   for LO→LiO seam. Specifies:
   - Transition from Love to Light
   - The radiating mechanism
   - Bridge holon structure

### Tier 2: High priority (enables testing)

5. **`01_Epistemology/7_Domain_Application_Canonical.md`** — At least ONE
   complete end-to-end domain application. Recommended: a simple biological
   system (e.g., immune response holon) or a psychological process (e.g.,
   therapeutic change holon). Must include:
   - Full scaffold from Phase 1-2 of Investigation Protocol
   - Evidence ingestion and archetype state population
   - Complete metric computation (η_M, η_P, A_z, C_z, G_z, P_z, Γ)
   - Domain health validation
   - Shadow classification

6. **`06_Evolutionary_Dynamics/23_Test_Protocol_Specifications.md`** —
   Specific test protocols for predictions P1-P12. For each prediction:
   - Experimental design or observational dataset
   - Computation protocol for holon state extraction
   - Statistical test for falsification
   - Sample size and power analysis

### Tier 3: Medium priority (completes the architecture)

7. **`03_Archetypal_Anatomy/08c_Archetype_Drive_Shadow_Matrix.md`** —
   Complete drive × archetype manifestation matrix and shadow × archetype
   specificity table for all 22 archetypes.

8. **`02_Ontology/AUDIT_Cross_Reference_Guide.md`** — Updated master
   cross-reference guide replacing Doc 00's broken references with actual
   file paths, correct diagram labels, and the 5-octave document map.

9. **`06_Evolutionary_Dynamics/24_Holonic_Cascade_Specification.md`** —
   Formal specification of how parent holon Transformation projects into
   child sub-holon Matrix/Potentiator states.

---

## Appendix: Previously Resolved Gaps (For Reference)

The following gaps from AUDIT_Ontology_Gaps.md (2026-06-20) have been
resolved by Doc 22 (2026-06-20):

| Gap | Resolution | Status |
|-----|-----------|--------|
| C1: η_M, η_P undefined | Derived as moving-window ratios from observable fluxes | [DERIVED] but α needs calibration |
| C2: θ_alignment undefined | Derived as arccos(d_∇ · d_π) | [DERIVED] but multi-axis form needs validation |
| C3: 7×7×4 vs 7×19 conflict | 7^n × 4 is canonical; 7×19 is decoration | [RESOLVED] but projection function needed |
| C4: 22-archetype count | Derived: 3 × (8-1) + 1 = 22 | [DERIVED] but interface function needs verification |
| C5: R_M, R_P undefined | Derived as projection operators | [DERIVED] but weight matrices needed |
| H1: Γ tensor undefined | Derived: η_M · η_P · |cos(θ_MP)| | [DERIVED] |
| H2: Goldilocks↔attractor | Derived: G_z > 70 AND P_z > 30 | [DERIVED] but calibration needed |
| H3: Bridge operators | Derived: 𝒞(q) = η·Encode(q) + (1-η)·Null | [DERIVED] but Encode/InteriorFace need impl |
| H4: Typing stability | Derived: 3 conditions (bonding, shadow, parametric) | [DERIVED] but needs validation |
| H5: Nz, Dz, Rz | Derived from metabolic state | [DERIVED] |
| H7: w_t weight | Derived: η_S·(1-exp(-|e_t|/σ_e)) | [DERIVED] but η_S needs calibration |
| M7: Veil mechanism | Derived as low-pass filter | [DERIVED] but f_cutoff undefined |
| M8: Boundary distortions | Derived with score functions | [DERIVED] but thresholds need calibration |
| M9: Protocol step count | Resolved to canonical 8-step | [RESOLVED] |
| M10: Pre-physical UR/LR | Derived as "quality vs. form" | [DERIVED] |
| L1-L6 | Various resolutions | [RESOLVED] |

---

*End of Theory Gaps and Missing Context Audit*
*Generated: 2026-06-21 | Next review: after Tier 1 documents created*
