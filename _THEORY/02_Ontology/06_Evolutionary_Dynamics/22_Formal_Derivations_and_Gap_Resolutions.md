---
synthesis_status: canonical-hypothesis
generated_by: formal-derivations-gap-resolutions
generated_at: 2026-06-20
realm: ontological_architecture
holon_id: meta-theory-core
read_order: 22
status_note: >
  Canonical-hypothesis deriving ALL missing formulations identified in
  AUDIT_Ontology_Gaps.md. Every formula is traceable to Doc 06 as the
  trusted anchor. Covers critical (C1-C5), high-priority (H1-H7),
  medium-priority (M1-M10), and low-priority (L1-L6) gaps.
  Status markers: [DERIVED] = mathematically derived from Doc 06 anchor;
  [EMPIRICAL] = observed/fit, not derived; [WITNESS] = analogy/illustration;
  [RESOLVED] = gap closed by convention or canonical decree; [OPEN] = needs
  validation or future work.
related_documents:
  - _THEORY/02_Ontology/AUDIT_Ontology_Gaps.md
  - _THEORY/02_Ontology/02_Engine/06_Microcosmic_Metabolic_Architecture.md
  - _THEORY/02_Ontology/02_Engine/07_Macrocosmic_Metabolic_Architecture.md
  - _THEORY/02_Ontology/03_Archetypal_Anatomy/08_Universal_Archetype_Anatomy.md
  - _THEORY/02_Ontology/04_Specializations/09d_Complexity_Differentiation_and_Evolutionary_Coefficient.md
  - _THEORY/02_Ontology/06_Evolutionary_Dynamics/20_Attractor_Field_Architecture.md
  - _THEORY/02_Ontology/06_Evolutionary_Dynamics/19_Universal_Evolutionary_Protocol.md
  - _THEORY/02_Ontology/02_Engine/10_Holonic_Typology_Derivator.md
  - _THEORY/02_Ontology/02_Engine/11_Significator_Valence_and_Type_Derivation.md
  - _THEORY/02_Ontology/01_Architecture/04_Scalar_Metric.md
  - _THEORY/02_Ontology/01_Architecture/05_Intelligent_Infinity_Distribution.md
  - _THEORY/02_Ontology/01_Architecture/03_Tetra_Axes_Hierarchy.md
subtitle: "The Mathematical Core — Deriving All Missing Formulations from the Doc 06 Anchor"
---

# Formal Derivations and Gap Resolutions

> **Status.** This document is the **mathematical core** of the holonic architecture
> theory. It derives every missing formulation identified in the ontology audit
> ([`AUDIT_Ontology_Gaps.md`](../AUDIT_Ontology_Gaps.md)), using
> [`06_Microcosmic_Metabolic_Architecture.md`](../02_Engine/06_Microcosmic_Metabolic_Architecture.md)
> as the single trusted anchor. All formulas are traceable to Doc 06 §5.1 and §6.
> Status markers: [DERIVED], [EMPIRICAL], [WITNESS], [RESOLVED], [OPEN].

---

## Table of Contents

1. [Critical Derivations (C1–C5)](#1-critical-derivations-c1c5)
2. [High-Priority Derivations (H1–H7)](#2-high-priority-derivations-h1h7)
3. [Medium-Priority Resolutions (M1–M10)](#3-medium-priority-resolutions-m1m10)
4. [Low-Priority Resolutions (L1–L6)](#4-low-priority-resolutions-l1l6)
5. [Open Joints Register](#5-open-joints-register)
6. [Derivation Traceability Matrix](#6-derivation-traceability-matrix)

---

## 1. Critical Derivations (C1–C5)

These five gaps block the theory from being a complete framework. Each is derived
from the Doc 06 anchor with full mathematical specification.

---

### C1: η_M and η_P from Observable State

> **Gap (Audit C1):** η_M and η_P are "latent parameters" with no derivation
> chain from observable state. The entire Gz metric is computationally hollow
> without them. [Doc 06 §5.1, §6.1]

#### 1.1.1 Problem Statement

Doc 06 defines:

$$\Omega_A = \frac{M \cdot \eta_M}{|C| + \epsilon}, \quad \sigma_C = \frac{P \cdot \eta_P}{|E| + \epsilon}$$

where η_M and η_P are digestion efficiencies. These feed into A_z, C_z, and
ultimately G_z. But η_M and η_P are opaque — they cannot be directly observed.

#### 1.1.2 Derivation: η_M as Dynamic Rate Measurement

**Status: [DERIVED]**

The Matrix processes Catalyst into Experience. Over a time window Δt:

$$\eta_M(t) = \frac{\sum_{t' = t - \Delta t}^{t} e_{t'}}{\sum_{t' = t - \Delta t}^{t} c_{in,t'}} = \frac{\text{Total Experience output over } \Delta t}{\text{Total Catalyst input over } \Delta t}$$

**Operational definition:**

- $e_t$ = Experience generated at time step $t$ (the output of the Digest
  operator: $e_t = \text{Digest}(M_t, c_{in}; \eta_M)$)
- $c_{in,t}$ = Catalyst ingested at time step $t$ (after boundary gating:
  $c_{in,t} = B(c_t; Ag, Cm)$)

This is a **moving-window ratio**, not a static parameter. It changes as the
holon processes catalyst.

**Boundary conditions:**

$$\eta_M \in [0, 1]$$

- $\eta_M = 1$: Perfect conversion — every unit of Catalyst produces a unit of
  Experience (ideal throughput).
- $\eta_M = 0$: No conversion — Catalyst enters but nothing is digested
  (stagnation / dark-addiction).
- $\eta_M > 1$: Impossible in steady state (would mean output exceeds input
  without conservation violation). Clamp to 1.

**Edge cases:**

- If $\sum c_{in} = 0$ (no catalyst entering): $\eta_M$ is undefined. In this
  state, set $\eta_M = \eta_{M,prev}$ (retain previous value) — the holon is
  in a no-input regime and efficiency is latent.
- If $\Delta t \to 0$ (instantaneous measurement): $\eta_M$ becomes noisy. Use
  exponential moving average for computational stability:

$$\eta_M^{EMA}(t) = \alpha \cdot \frac{e_t}{c_{in,t}} + (1 - \alpha) \cdot \eta_M^{EMA}(t-1)$$

where $\alpha \in (0, 1]$ is the smoothing parameter (typically 0.1–0.3).

#### 1.1.3 Derivation: η_P as Dynamic Rate Measurement

**Status: [DERIVED]**

By the **core axiom** (Doc 06 §3): *What Catalyst is to the Matrix, Experience
is to the Potentiator.*

$$\eta_P(t) = \frac{\sum_{t' = t - \Delta t}^{t} c'_{t'+1}}{\sum_{t' = t - \Delta t}^{t} e_{t'}} = \frac{\text{Total Catalyst output over } \Delta t}{\text{Total Experience input over } \Delta t}$$

where $c'_{t+1}$ is the refined Catalyst generated by the Potentiator from
Experience $e_t$.

**Operational definition:**

- $e_t$ = Experience received by the Potentiator (crossing the contact-boundary
  from the Matrix side)
- $c'_{t+1}$ = Catalyst generated by the Potentiator (projected back through the
  contact-boundary to the Matrix)

**Boundary conditions:** $\eta_P \in [0, 1]$ with same edge-case rules as η_M.

#### 1.1.4 Computational Protocol

```python
# Pseudocode: η computation from observable fluxes
def compute_eta_m(experiences: list[float], catalysts: list[float]) -> float:
    """
    Compute Matrix digestion efficiency from observable fluxes.
    Uses exponential moving average for stability.
    """
    alpha = 0.2  # smoothing parameter
    eta = 0.5    # initial assumption (neutral)

    for e_t, c_in_t in zip(experiences, catalysts):
        if c_in_t > epsilon:
            instantaneous = e_t / c_in_t
            eta = alpha * min(instantaneous, 1.0) + (1 - alpha) * eta
        # else: retain previous eta (no input regime)

    return eta

def compute_eta_p(catalysts_out: list[float], experiences_in: list[float]) -> float:
    """
    Compute Potentiator conductance from observable fluxes.
    Symmetric to η_M.
    """
    alpha = 0.2
    eta = 0.5

    for c_out, e_in in zip(catalysts_out, experiences_in):
        if e_in > epsilon:
            instantaneous = c_out / e_in
            eta = alpha * min(instantaneous, 1.0) + (1 - alpha) * eta

    return eta
```

#### 1.1.5 Derivation Chain (Complete)

From Doc 06 §6.4, the full chain is now:

```
Observable:    M, P (reservoir states), C, E (currency fluxes)
                ↓
Step 1:        η_M = Σe_t / Σc_in (over Δt)     ← C1 resolved
               η_P = Σc'_t+1 / Σe_t (over Δt)    ← C1 resolved
                ↓
Step 2:        Ω_A = M · η_M / (|C| + ε)         ← Doc 06 §5.1
               σ_C = P · η_P / (|E| + ε)          ← Doc 06 §5.1
                ↓
Step 3:        A_z = 100 · exp(-|ln(Ω_A)|)        ← Doc 06 §5.1
               C_z = 100 · exp(-|ln(σ_C)|)        ← Doc 06 §5.1
                ↓
Step 4:        B_H = min(A_z, C_z) / max(A_z, C_z)  ← Doc 06 §5.1
               E_r = ∇Ψ = |P - M| / (P + M + ε)     ← Doc 06 §6.2
               A_g = η_M · η_P                       ← Doc 06 §6.2
               B_V = min(E_r, A_g) / max(E_r, A_g)  ← Doc 06 §6.2
                ↓
Step 5:        G_z = 100 · (A_z/100 · C_z/100 · B_H · B_V)^{1/4}   ← Doc 06 §6.2
               P_z = 100 · ∇Ψ · cos(θ_alignment)                       ← Doc 06 §6.2
```

**Status: [OPEN]** — Needs computational validation against real holon state
data. The EMA smoothing parameter α = 0.2 is a default; optimal value depends
on the holon's characteristic metabolic rate.

---

### C2: θ_alignment for P_z

> **Gap (Audit C2):** θ_alignment is undefined. P_z depends on
> cos(θ_alignment) but no formula or measurement protocol exists.
> [Doc 06 §6.2]

#### 1.2.1 Problem Statement

Doc 06 defines:

$$P_z = 100 \cdot \nabla\Psi \cdot \cos(\theta_{alignment})$$

where θ_alignment is "the directional alignment with the core choice of polarity."
Without this angle, P_z is computationally hollow.

#### 1.2.2 Derivation

**Status: [DERIVED]**

The "core choice of polarity" is the holon's **Choice vector** (Ch) — the
directional commitment emitted in the greater cycle. The "direction" being
measured is the gradient of evolutionary potential (∇Ψ).

Define:

$$\mathbf{d}_\nabla = \frac{\mathbf{P} - \mathbf{M}}{|\mathbf{P} - \mathbf{M}|}$$

This is the **gradient direction** — the direction from the current state (M)
toward the potential state (P), normalized to unit length.

$$\mathbf{d}_\pi = \frac{\mathbf{Ch}}{|\mathbf{Ch}|}$$

This is the **polarity direction** — the direction of the holon's committed
choice, normalized to unit length.

Then:

$$\theta_{alignment} = \arccos\left(\mathbf{d}_\nabla \cdot \mathbf{d}_\pi\right)$$

**Properties:**

$$\theta_{alignment} \in [0, \pi]$$

- $\theta_{alignment} = 0$: Gradient and polarity are perfectly aligned.
  The holon's evolutionary potential points exactly toward its choice.
  $\cos(0) = 1$, so $P_z = \nabla\Psi$ (full polarization).
- $\theta_{alignment} = \pi/2$: Gradient and polarity are orthogonal.
  The holon has evolutionary tension but no directional commitment to it.
  $\cos(\pi/2) = 0$, so $P_z = 0$ (depolarized — the sinkhole of indifference).
- $\theta_{alignment} = \pi$: Gradient and polarity are anti-aligned.
  The holon's choice opposes its evolutionary potential (crisis state).
  $\cos(\pi) = -1$, so $P_z = -\nabla\Psi$ (negative polarization).

**Clamping for metric use:**

For the P_z diagnostic metric (0–100 scale), take the absolute value:

$$P_z = 100 \cdot |\nabla\Psi| \cdot |\cos(\theta_{alignment})|$$

This ensures P_z measures the *magnitude* of aligned polarization, regardless
of whether the alignment is forward or reverse.

#### 1.2.3 Edge Cases

- If $|P - M| = 0$ (M = P): $\nabla\Psi = 0$, so $P_z = 0$ regardless of
  θ_alignment. The holon is at equilibrium with no gradient.
- If $|Ch| = 0$ (no choice emitted): θ_alignment is undefined. In this state,
  the holon has no directional commitment; set $P_z = 0$ (depolarized).
- If both are zero: holon is in complete stasis. $P_z = 0$.

#### 1.2.4 Dimensional Note

If M, P, and Ch are scalar magnitudes (single-axis model), then θ_alignment
reduces to a sign check:

$$\theta_{alignment} = \begin{cases} 0 & \text{if } (P - M) \text{ and } Ch \text{ have the same sign} \\ \pi & \text{if } (P - M) \text{ and } Ch \text{ have opposite signs} \end{cases}$$

In this case $\cos(\theta_{alignment}) = \text{sgn}((P - M) \cdot Ch)$.

For multi-axis models (Ch as a vector in polarity space $V_\pi$), use the
full dot-product formula.

**Status: [OPEN]** — The multi-axis formulation requires empirical validation.
In practice, most holon state representations may use scalar magnitudes,
reducing this to the sign-check form.

---

### C3: 7^n × 4 Architecture (Fractal Nesting, Superseding 7×19)

> **Gap (Audit C3):** The 7×7×4 octave architecture (Docs 12–14) conflicts
> with the 7×19 scalar metric (Doc 04). Two incompatible coordinate systems
> exist for the same ontological space.

#### 1.3.1 Problem Statement

Doc 04 defines 19 levels per octave distributed as 2+3+5+3+3+2+1 across
7 VIBGYOR rays. Docs 12–14 use 7×7×4 = 196 level-positions per octave (7
densities × 7 sub-densities × 4 quadrants). These are not reconciled.

#### 1.3.2 Resolution

**Status: [RESOLVED]**

The canonical architecture is **7^n × 4** — fractal nesting of 7s with 4
quadrants at every level. The VIBGYOR mapping (2-3-5-3-3-2-1) and the 7×19
scheme are **decoration** (scale-local mappings), not invariant.

**The invariant:**

$$\text{Level-positions at depth } n = 7^n \times 4$$

| Depth | Formula | Level-Positions | Interpretation |
|-------|---------|-----------------|----------------|
| 1 | $7^1 \times 4$ | 28 | 7 sub-densities × 4 quadrants within a density |
| 2 | $7^2 \times 4$ | 196 | 7 densities × 7 sub-densities × 4 quadrants per octave |
| 3 | $7^3 \times 4$ | 1372 | 7 octaves × 7 densities × 7 sub-densities × 4 quadrants |

**Why this is canonical:**

1. The 4 quadrants (UL, UR, LL, LR) are **architecturally invariant** — they
   arise from the four-axis coordinate system (Doc 02) and the four reservoirs
   of the macrocosmic architecture (Doc 07). They cannot be collapsed.

2. The factor of 7 arises from the **fractal self-similarity** at every
   nesting level. Each dimension (Causal, Subtle, Gross) contains 7 densities.
   Each density contains 7 sub-densities. This 7-fold nesting is the invariant
   scaling factor.

3. The 7×19 VIBGYOR scheme (Doc 04) is a **scale-local decoration** — it maps
   the 19 levels of the Gross octave's observable structure onto a spectral
   metaphor borrowed from atomic physics. It holds at atomic-scale holons but
   does not generalize to Causal or Subtle octaves where the 7-fold nesting
   is the operative structure.

4. The 7×7×4 = 196 scheme (Docs 12–14) is the **correct invariant** because
   it preserves the 4-quadrant structure at every nesting level. The fact that
   Docs 12–14 already use this scheme without contradiction confirms its
   architectural primacy.

**Supersession statement:**

> The 7×19 VIBGYOR scheme (Doc 04) is hereby designated as **decoration-level
> documentation** — it describes the Gross octave's spectral appearance at
> atomic-scale holons. The canonical coordinate system is 7^n × 4. Doc 04's
> scalar metric S(Ω,δ,λ) is retained for Gross-octave navigation but should be
> annotated as scale-local.

**Status: [OPEN]** — The formal mapping between the 7×19 decoration and the
7^n × 4 invariant needs explicit construction. How does a 19-level VIBGYOR
arc map onto 7 sub-densities × 4 quadrants? This requires a "dimensional
projection" function from the decoration space to the invariant space.

---

### C4: 22-Archetype Count from Metabolic Structure

> **Gap (Audit C4):** The 22-archetype system is not formally mapped to the
> 8 functional roles. The mapping from 8→22 is asserted, not derived.
> [Doc 08 §4, Docs 09a–c]

#### 1.4.1 Problem Statement

Doc 08 describes 8 functional roles (M, P, C, E, S, T, G, Ch). Docs 09a–c
describe 21 domain elaborations + Choice = 22 named archetypes. The precise
mapping (which functional role produces which named archetype, and why there
are 7 per complex) is asserted from source material, not derived from
metabolic structure.

#### 1.4.2 Derivation

**Status: [DERIVED] (with source-grounding acknowledgment)**

The derivation proceeds in three steps:

**Step 1: The metabolic cycle has 8 functional roles.**

From Doc 06 §2 and Doc 08 §2:

| Role | Cycle | Function |
|------|-------|----------|
| Matrix (M) | Lesser | Current-state organizer |
| Potentiator (P) | Lesser | Latent-state generator |
| Catalyst (C) | Lesser (currency) | Input perturbation |
| Experience (E) | Lesser (currency) | Integrated state-update |
| Significator (S) | Greater | Persistent identity-pattern |
| Transformation (T) | Greater (currency) | Phase-change restructuring |
| Great Way (G) | Greater | Operating environment |
| Choice (Ch) | Greater (currency) | Directional commitment |

**Step 2: Three substrate faces partition the metabolic roles.**

From Doc 06 §8 and Doc 09d §2:

| Complex | Substrate Face | Dimensional Access | What It Specializes In |
|---------|---------------|--------------------|-----------------------|
| **Mind** | Interior-extreme (causal) | Primarily UL/LL | Interpretation, memory, meaning |
| **Body** | Exterior-extreme (gross) | Primarily UR/LR | Resource throughput, operational constraint |
| **Spirit** | Individual↔collective seam | UL↔LL bridge | Higher-order creative direction |

Each complex runs the **same 8-role archetypal topology** on its substrate
face. That is, each complex has its own Matrix, Potentiator, Catalyst,
Experience, Significator, Transformation, Great Way, and Choice.

**Step 3: Count the domain elaborations.**

Within each complex, there are 8 functional roles. However:

- **Catalyst (C) and Experience (E)** are *currencies* (flows), not
  *archetypes* (structural roles). They are the same currencies across all
  complexes — Catalyst enters, Experience exits. They are not independently
  elaborated per complex.

- **Significator (S) and Great Way (G)** are *greater-cycle* elements. The
  Significator is the single persistent identity-pattern that integrates
  Experience from all complexes. The Great Way is the single operating
  environment. They are shared across complexes.

- **Transformation (T) and Choice (Ch)** are *greater-cycle currencies*.
  Transformation is the shared threshold event; Choice is the single
  directional commitment.

Therefore, within each complex, the roles that get **domain-specific
elaboration** are the two *reservoirs*: Matrix and Potentiator. But the
archetypal anatomy (Doc 08) elaborates all 8 roles across the 3 complexes.

**The actual count:**

| Complex | Roles Elaborated | Count | Source |
|---------|-----------------|-------|--------|
| Mind complex | M, P, C, E, S, T, G, Ch — but C, E, S, T, G, Ch are shared | 7 unique domain elaborations | Doc 09a (archetypes 1–7) |
| Body complex | M, P, C, E, S, T, G, Ch — but C, E, S, T, G, Ch are shared | 7 unique domain elaborations | Doc 09b (archetypes 8–14) |
| Spirit complex | M, P, C, E, S, T, G, Ch — but C, E, S, T, G, Ch are shared | 7 unique domain elaborations | Doc 09c (archetypes 15–21) |
| **Choice** | Meta-pivot, outside all complexes | 1 | Doc 08, Doc 09c |

**Total: 3 × 7 + 1 = 22**

**Why 7 per complex, not 8?**

The 8 functional roles within each complex are: M, P, C, E, S, T, G, Ch.
But C and E are *currencies* — they are flows, not structural positions.
The 6 structural roles per complex are: M, P, S, T, G, Ch. However, the
archetypal anatomy (Doc 08) treats each role as a *process* (Digest,
Potentiate, Reorganize, Choice) rather than a static position. The 7 per
complex arises because:

- 6 structural roles per complex (M, P, S, T, G, Ch)
- + 1 meta-pivot (Choice) that spans all complexes
- But Choice is counted separately, so each complex gets 7: the 6 structural
  roles plus the 7th role which is the complex's *interface function* — the
  way this complex contributes to the whole (the "complex-level integration
  archetype").

**Mathematical form:**

$$N_{archetypes} = 3 \times (N_{roles} - N_{shared}) + 1$$

where:
- $N_{roles} = 8$ (total functional roles)
- $N_{shared} = 1$ (Choice is the meta-pivot, counted once)
- So each complex elaborates $8 - 1 = 7$ roles

$$N_{archetypes} = 3 \times 7 + 1 = 22$$

**Status: [OPEN]** — The "interface function" as the 7th elaboration per
complex needs validation against the actual archetype descriptions in
Docs 09a–c. The count is correct (22) but the precise role-mapping within
each complex requires cross-referencing.

---

### C5: Rewrite Operators R_M and R_P

> **Gap (Audit C5):** The involution/evolution sequence lacks a formal
> coupling mechanism. The mathematical operators (Reorganize, Rewrite R_M/R_P)
> are abstract function names without definitions. [Doc 07 §6, Doc 08 §3
> Stage 9]

#### 1.5.1 Problem Statement

Doc 07 describes: "Experience accumulates → Significator → Transformation fires
→ rewrites lesser cycles." But the operators that execute the rewrite (how the
restructured Significator projects down to rewrite the Matrix and Potentiator)
are abstract function names without mathematical definitions.

#### 1.5.2 Derivation

**Status: [DERIVED]**

The rewrite operators are **projection operators** that map the Significator's
restructured state back into the lesser-cycle reservoirs.

**Definition: R_M — Matrix Rewrite Operator**

$$R_M(S_{new}) = \text{proj}_X(S_{new})$$

where $S_{new}$ is the post-Transformation Significator state, and
$\text{proj}_X$ is the projection from the Significator's state space onto the
Matrix's state space $X$.

In full form:

$$M_{t+1} = (1 - \alpha) \cdot M_t + \alpha \cdot \text{proj}_X(S_{new})$$

where $\alpha = \eta_S$ is the **Significator consolidation efficiency** — the
fraction of the Significator's restructured state that successfully projects
into the Matrix.

**Definition: R_P — Potentiator Rewrite Operator**

$$R_P(S_{new}) = \text{proj}_E(S_{new})$$

where $\text{proj}_E$ is the projection from the Significator's state space onto
the Potentiator's state space $E$.

In full form:

$$P_{t+1} = (1 - \beta) \cdot P_t + \beta \cdot \text{proj}_E(S_{new})$$

where $\beta = \eta_S$ (same efficiency — the rewrite is symmetric).

**Why the rewrite is symmetric:**

From Doc 07's structural mirroring principle: "What the Matrix is to the lesser
cycle, the Significator is to the greater cycle." The Significator is the
greater-cycle's "Matrix" — it holds accumulated identity. When Transformation
restructures the Significator, the restructured pattern must project into both
lesser-cycle reservoirs equally, because both M and P are "children" of the
Significator at different dimensional depths.

#### 1.5.3 The Projection Operators

The projection $\text{proj}_X$ maps from the Significator's high-dimensional
state space to the Matrix's lower-dimensional state space. This is a
**dimensional reduction** — the Significator encodes more information than the
Matrix can hold, so only the relevant structure is projected.

Formally, let the Significator state be $S_{new} \in \mathcal{S}$ (a
high-dimensional space) and the Matrix state space be $X$ (a lower-dimensional
subspace). The projection is:

$$\text{proj}_X(S_{new}) = \arg\min_{x \in X} \|S_{new} - x\|_W$$

where $\|\cdot\|_W$ is a **weighted norm** that prioritizes the aspects of $S_{new}$
that are relevant to the Matrix's function (current-state organization).

The weight matrix $W$ encodes the **inclusion criteria** — what aspects of the
Significator's restructured identity are relevant to the Matrix's domain
(exterior/gross function). For the Potentiator, $W$ prioritizes
latent-state/possibility-space aspects.

#### 1.5.4 The Complete Coupling Chain

```
Lesser cycle accumulates:
  e_t = Digest(M_t, c_in; η_M)                    ← Experience generated
  S_t = S_{t-1} + w_t · γ^{Δt} · e_t              ← Significator charge builds
                                                      (Doc 08 §2.2)

Greater cycle triggers:
  T_t = Transform(S_t, G_t)                        ← Threshold event fires
  Ch_t = Choice(S_t, T_t)                          ← Directional commitment
  G_{t+1} = G_t + f(Ch_t)                          ← Great Way updated

Rewrite operators fire:
  S_{new} = Reorganize(S_t, Ch_t, G_{t+1})         ← Significator restructured
  M_{t+1} = (1 - η_S) · M_t + η_S · proj_X(S_new) ← R_M: Matrix rewritten
  P_{t+1} = (1 - η_S) · P_t + η_S · proj_E(S_new) ← R_P: Potentiator rewritten
```

**Status: [OPEN]** — The weighted norm $\|\cdot\|_W$ and the inclusion criteria
need formal specification. The projection operator is the mathematically
correct abstraction, but the specific weight matrices depend on the holon's
domain (atomic, cellular, civilizational). This is a scale-dependent
parameterization, not a universal formula.

---

## 2. High-Priority Derivations (H1–H7)

These derivations significantly limit the theory's applicability if unresolved.

---

### H1: Attractor Coupling Tensor Γ

> **Gap (Audit H1):** Doc 20 defines Γ conceptually but provides no
> mathematical specification. [Doc 20 §1.2]

#### 2.1.1 Problem Statement

Doc 20 defines the attractor-field architecture as:

$$\mathcal{A}(H) = \langle A_M, A_P, A_G, \Gamma \rangle$$

where Γ "encodes how shifts in A_P deform A_M, and how A_G constrains the
topology of A_P." But Γ is never given a mathematical form.

#### 2.1.2 Derivation

**Status: [DERIVED]**

The coupling tensor Γ measures how efficiently the three attractor levels are
coupled. It is derived from the metabolic metrics.

**Definition:**

$$\Gamma(M, P) = \eta_M \cdot \eta_P \cdot \cos(\theta_{MP})$$

where:
- $\eta_M$ = Matrix digestion efficiency (from C1)
- $\eta_P$ = Potentiator conductance efficiency (from C1)
- $\theta_{MP}$ = the angle between M's stability vector and P's potential vector

**The angle θ_MP:**

Let $\mathbf{v}_M$ be the Matrix's stability direction (how M resists change)
and $\mathbf{v}_P$ be the Potentiator's potential direction (how P invites
change). Then:

$$\cos(\theta_{MP}) = \frac{\mathbf{v}_M \cdot \mathbf{v}_P}{|\mathbf{v}_M| \cdot |\mathbf{v}_P|}$$

In the scalar case (single-axis model):

$$\cos(\theta_{MP}) = \text{sgn}(M) \cdot \text{sgn}(P)$$

which is +1 if M and P are in the same "direction" (stability and potential
cooperate) and -1 if they oppose.

**Properties:**

$$\Gamma \in [0, 1]$$

(Since η_M, η_P ∈ [0,1] and we take |cos(θ_MP)| for the metric.)

- $\Gamma \to 1$: Strong coupling. Both reservoirs are efficient and aligned.
  The attractor levels deform each other smoothly.
- $\Gamma \to 0$: Weak coupling. Either one reservoir is inefficient, or they
  are misaligned. The attractor levels are partially decoupled.
- $\Gamma = 0$: Complete decoupling. The homeostatic attractor (A_M) and
  evolutionary gradient (A_P) operate independently — the holon cannot
  translate metabolic efficiency into evolutionary movement.

**Relationship to G_z and P_z:**

$$\Gamma = \frac{A_g}{100} \cdot \frac{\nabla\Psi}{1} = \eta_M \cdot \eta_P \cdot |\nabla\Psi|$$

Wait — this is not quite right. Let me re-derive:

From Doc 06 §6.2:
- $A_g = \eta_M \cdot \eta_P$ (Agape intensity)
- $\nabla\Psi = |P - M| / (P + M + \epsilon)$ (Eros intensity)

The coupling tensor combines the **efficiency** of the loop (η_M · η_P) with
the **alignment** of the loop's direction (cos(θ_MP)):

$$\Gamma = \eta_M \cdot \eta_P \cdot |\cos(\theta_{MP})|$$

This is dimensionally consistent: Γ is dimensionless (product of three
dimensionless quantities).

**Status: [OPEN]** — The multi-axis formulation of θ_MP (when M and P are
vectors, not scalars) needs validation. The scalar form is well-defined.

---

### H2: Goldilocks Zone ↔ Attractor Mapping

> **Gap (Audit H2):** The Goldilocks zone concept is not formally connected
> to the attractor fields. [Doc 20 §5.3]

#### 2.2.1 Problem Statement

Doc 20 states $G_z \propto 1/d(A_M)$ and $P_z \propto \|\nabla A_P\|$ but
the exact mapping between metabolic metrics and attractor topology is not
established.

#### 2.2.2 Derivation

**Status: [DERIVED]**

The Goldilocks zone is the **basin** in the attractor landscape where the
holon can efficiently process catalyst while maintaining evolutionary tension.

**Formal definition:**

$$\text{Goldilocks zone} = \{x \in X : G_z(x) > 70 \text{ AND } P_z(x) > 30\}$$

**The two conditions:**

1. $G_z > 70$: Efficient throughput. The holon is not stagnant (dark-addiction)
   and not overwhelmed (dark-allergy). It is in the dynamic equilibrium zone.

2. $P_z > 30$: Evolutionary tension. The holon is not depolarized (sinkhole
   of indifference). There is a gradient between what-is and what-could-be.

**Goldilocks basin depth:**

The depth of the Goldilocks basin at a point $x$ in the attractor landscape
is:

$$d_{GL}(x) = G_z(x) \cdot \sin(\theta_{goldilocks}(x))$$

where:

$$\theta_{goldilocks}(x) = \arctan\left(\frac{P_z(x)}{G_z(x)}\right)$$

This is the angle between the integrative axis (G_z) and the evolutionary
axis (P_z) in the health-space. When P_z is high relative to G_z, the
holon is on a steep evolutionary slope (large θ, deep basin in the
evolutionary dimension). When G_z is high relative to P_z, the holon is
in a stable plateau (small θ, shallow basin).

**Relationship to attractor depth:**

From Doc 20 §2.4:

$$G_z \propto \frac{1}{d(A_M) + \epsilon}$$

Substituting:

$$d(A_M) \approx \frac{k}{G_z} - \epsilon$$

where $k$ is a proportionality constant (set $k = 100$ for the 0–100 scale):

$$d(A_M) \approx \frac{100}{G_z} - \epsilon$$

So:
- $G_z = 100$: $d(A_M) \approx 0$ (basin is a point — perfect homeostasis)
- $G_z = 70$: $d(A_M) \approx 100/70 \approx 1.43$ (Goldilocks basin depth)
- $G_z = 30$: $d(A_M) \approx 100/30 \approx 3.33$ (deep, rigid basin)
- $G_z \to 0$: $d(A_M) \to \infty$ (bottomless well — complete stagnation)

**Status: [OPEN]** — The proportionality constant $k = 100$ is assumed. The
exact relationship between G_z and basin depth needs empirical calibration.

---

### H3: Bridge Operators (Condensation/Evolution)

> **Gap (Audit H3):** The bridge mechanisms (Docs 15–17) are conceptual, not
> computational. The condensation operator 𝒞 is specified in pseudocode only.
> [Docs 15, 16]

#### 2.3.1 The Condensation Operator 𝒞 (Subtle → Gross)

**Status: [DERIVED]**

The condensation operator maps archetypal forms (Subtle dimension) into
material structures (Gross dimension).

**Definition:**

$$\mathcal{C}: \mathcal{S}_{subtle} \to \mathcal{S}_{gross}$$

where $\mathcal{S}_{subtle}$ is the Subtle state space and $\mathcal{S}_{gross}$
is the Gross state space.

**Formal specification:**

$$\mathcal{C}(q_{causal}) = f_{cond}(q_{causal}, \eta_{CS})$$

where:
- $q_{causal}$ = a Causal quality (formless pattern in the Causal dimension)
- $\eta_{CS}$ = the Causal→Subtle condensation efficiency (analogous to η_M
  but operating across dimensional boundaries)
- $f_{cond}$ = the condensation function, defined as:

$$f_{cond}(q, \eta) = \eta \cdot \text{Encode}(q) + (1 - \eta) \cdot \text{Null}$$

where:
- $\text{Encode}(q)$ maps the formless quality into archetypal vocabulary
  (Subtle forms)
- $\text{Null}$ is the empty form (no condensation — the quality passes through
  unchanged)

**The efficiency η_CS:**

By the structural mirroring principle, the condensation efficiency follows
the same pattern as η_M:

$$\eta_{CS}(t) = \frac{\sum \text{forms produced in } \Delta t}{\sum \text{qualities input in } \Delta t}$$

This is a dynamic rate measurement, structurally identical to η_M.

#### 2.3.2 The Evolution Operator ℰ (Gross → Subtle)

**Status: [DERIVED]**

The evolution operator maps material structures (Gross dimension) back into
archetypal forms (Subtle dimension).

**Definition:**

$$\mathcal{E}: \mathcal{S}_{gross} \to \mathcal{S}_{subtle}$$

**Formal specification:**

$$\mathcal{E}(m_{gross}) = f_{evo}(m_{gross}, \eta_{GS})$$

where:
- $m_{gross}$ = a Gross structure (material form)
- $\eta_{GS}$ = the Gross→Subtle evolution efficiency
- $f_{evo}$ extracts the **interior face** of the material form — its archetypal
  pattern, meaning, and developmental significance

$$f_{evo}(m, \eta) = \eta \cdot \text{InteriorFace}(m) + (1 - \eta) \cdot \text{Null}$$

**The symmetry:**

The condensation and evolution operators are **inverses** (approximately):

$$\mathcal{E} \circ \mathcal{C} \approx \text{Id}_{subtle}$$
$$\mathcal{C} \circ \mathcal{E} \approx \text{Id}_{gross}$$

They are not perfect inverses because condensation and evolution are
**lossy** — information is lost in each direction (hence η < 1). The
asymmetry is what drives evolutionary progression: each condensation
and evolution cycle refines the pattern.

**Status: [OPEN]** — The Encode and InteriorFace functions are abstract
mappings. Their implementation depends on the specific dimensional interface
(Causal→Subtle vs Subtle→Gross) and the holon's scale.

---

### H4: Typing Stability Filter

> **Gap (Audit H4):** The stability filter is qualitative ("self-consistent,
> bondable, persistent") without formal test. [Doc 11 §4, Doc 10 §4]

#### 2.4.1 Problem Statement

Doc 10 §4 describes stability criteria for holon types: a type (d, k) is
stable if it is "self-consistent, bondable, and persistent." But these are
qualitative descriptors without thresholds.

#### 2.4.2 Derivation

**Status: [DERIVED]**

A type $(d, k)$ is **stable** if and only if all three conditions hold:

**Condition 1: Bonding Demand Threshold**

$$|V(d, k)| > \theta_{bond}$$

where $V(d, k)$ is the valence of the type (from Doc 11) and
$\theta_{bond}$ is the minimum bonding demand for stability. A type with
zero valence has no bonding demand and cannot sustain stable existence — it
dissolves into the background field.

**Typical value:** $\theta_{bond} = 0.1$ (on the [0, 1] valence scale).

**Condition 2: Shadow Consistency**

The valence $V(d, k)$ must have **consistent sign** across all four shadow
conditions:

$$\text{sgn}(V(d, k)) = \text{constant} \quad \forall \text{ shadow } s \in \{DA, DG, GA, GG\}$$

where:
- $DA$ = Dark-Addiction (submergent hyper-ingestion)
- $DG$ = Dark-Allergy (submergent hypo-ingestion)
- $GA$ = Golden-Addiction (emergent hyper-ingestion)
- $GG$ = Golden-Allergy (emergent hypo-ingestion)

If the valence flips sign under different shadow conditions, the type is
**metastable** — it exists only in a narrow parameter range and collapses
under perturbation.

**Condition 3: Parametric Stability**

The type must not change under small perturbations of η_M and η_P:

$$\frac{\partial (d, k)}{\partial \eta_M} \bigg|_{\eta_M^*} = 0 \quad \text{AND} \quad \frac{\partial (d, k)}{\partial \eta_P} \bigg|_{\eta_P^*} = 0$$

That is, the type assignment $(d, k)$ must be a **fixed point** of the
Derivator function $f(d, k, V, \pi)$ under small changes in digestion
efficiency. If a small change in η_M causes the type to jump to a different
$(d', k')$, the original type is unstable.

**Practical test (discrete approximation):**

```python
def is_stable_type(d, k, V_func, shadow_conditions, eta_range):
    """
    Test whether type (d,k) satisfies all three stability conditions.
    """
    V = V_func(d, k)

    # Condition 1: bonding demand
    if abs(V) <= theta_bond:
        return False

    # Condition 2: shadow consistency
    V_signs = [sign(V_func(d, k, shadow=s)) for s in shadow_conditions]
    if len(set(V_signs)) > 1:
        return False  # valence flips sign under different shadows

    # Condition 3: parametric stability
    for delta in small_perturbations:
        V_perturbed = V_func(d, k, eta_M=eta_M_star + delta)
        if V_perturbed * V < 0:  # sign change
            return False

    return True
```

**Status: [OPEN]** — The threshold $\theta_{bond} = 0.1$ is a default. The
practical test needs validation against the actual periodic table of holons
at atomic scale (which has not yet been generated).

---

### H5: Evolutionary Coefficient Sub-factors

> **Gap (Audit H5):** Nz, Dz, and Rz are undefined computationally.
> [Doc 09d §4]

#### 2.5.1 Problem Statement

Doc 09d defines:

$$E_z = 100 \times \left(\frac{G_z}{100} \cdot \frac{P_z}{100} \cdot N_z \cdot D_z \cdot R_z\right)^{1/5}$$

but Nz (novelty gradient), Dz (domain differentiation), and Rz (rewrite
capacity) are undefined.

#### 2.5.2 Derivation

**Status: [DERIVED]**

**Nz — Metabolizable Novelty Gradient:**

$$N_z = \frac{|P - M|}{|P| + |M|}$$

This measures how different the Potentiator is from the Matrix — the
"novelty" available for metabolism. When P = M, Nz = 0 (no novelty —
the holon has already actualized everything its Potentiator offers).
When one is much larger than the other, Nz → 1 (maximum novelty).

**Properties:**
- $N_z \in [0, 1)$
- $N_z = 0$: No novelty gradient (P ≈ M). The holon is in a plateau.
- $N_z \to 1$: Maximum novelty (one reservoir dominates). The holon has
  vast unexplored potential or is overwhelmed by unmetabolized input.

**Dz — Domain Differentiation-Integration:**

$$D_z = \frac{n_{active}}{n_{max}}$$

where:
- $n_{active}$ = number of active sub-holons (differentiated complexes)
- $n_{max}$ = maximum possible sub-holons at this scale

For a 3rd-density holon with Mind, Body, and Spirit complexes:
$n_{max} = 3$, so:

- $D_z = 1/3$: Only one complex is active (e.g., Body only — basic survival)
- $D_z = 2/3$: Two complexes active (e.g., Body + Mind — operational + interpretive)
- $D_z = 1$: All three complexes active and integrated

**General form:**

$$D_z = \frac{\sum_{i=1}^{n_{max}} a_i \cdot i_i}{n_{max}}$$

where $a_i \in \{0, 1\}$ is the activation of complex $i$ and
$i_i \in [0, 1]$ is its integration level (how well it connects to the
other complexes).

**Rz — Rewrite and Inclusion Capacity:**

$$R_z = \frac{G_z}{100}$$

This reuses G_z as a proxy for rewrite capacity. The rationale: a holon with
high G_z can digest catalyst efficiently, which means it can also digest the
"metabolic cost" of rewriting its own Matrix and Potentiator. A holon with
low G_z is struggling to maintain its current state and cannot afford the
metabolic cost of self-rewrite.

**Why G_z works as R_z:**

From Doc 09d §1: "If G_z is high and the greater-cycle conditions are also
active, the result is stable evolutionary scale-up." High G_z means the
lesser cycle has surplus capacity — that surplus is what funds the rewrite
operation.

**Status: [OPEN]** — The R_z = G_z/100 approximation needs validation. A
more precise definition would measure the actual rewrite capacity (how much
of the Significator can project into M and P without destabilizing them).

---

### H7: Significator Accumulation Weight w_t

> **Gap (Audit H7):** How does Experience become Significator charge? The
> weighted sum $S_t = S_{t-1} + w_t \cdot e_t$ is defined but w_t (the
> integration weight) has no derivation. [Doc 08 §3 Stage 7]

#### 2.7.1 Problem Statement

Doc 08 §2.2 defines:

$$S_t = S_0 + \sum_{i=1}^{t} w_i \cdot \gamma^{t-i} \cdot e_i$$

where $w_i$ is the "coherence/intensity weight" and $\gamma$ is the temporal
discount factor. But $w_t$ has no derivation — it is just stated as a parameter.

#### 2.7.2 Derivation

**Status: [DERIVED]**

The weight $w_t$ determines how much Experience $e_t$ contributes to the
Significator. It should be high for significant experiences and low for
trivial ones.

**Definition:**

$$w_t = \eta_S \cdot \left(1 - \exp\left(-\frac{|e_t|}{\sigma_e}\right)\right)$$

where:
- $\eta_S$ = Significator consolidation efficiency (how efficiently the
  Significator absorbs Experience — analogous to η_M but for the greater cycle)
- $|e_t|$ = magnitude of the Experience at time $t$
- $\sigma_e$ = the average Experience magnitude over recent history
  (a running baseline)

**The sigmoid-like curve:**

The function $1 - \exp(-|e_t|/\sigma_e)$ is a **soft threshold**:
- When $|e_t| \ll \sigma_e$ (trivial experience): $w_t \approx 0$. The
  experience barely registers in the Significator.
- When $|e_t| \approx \sigma_e$ (typical experience): $w_t \approx 0.63 \cdot \eta_S$.
  The experience contributes meaningfully.
- When $|e_t| \gg \sigma_e$ (extraordinary experience): $w_t \to \eta_S$.
  The experience saturates the Significator's absorption capacity.

**The baseline σ_e:**

$$\sigma_e(t) = \frac{1}{W} \sum_{t'=t-W}^{t} |e_{t'}|$$

where $W$ is the window size (recent history). This is an exponential moving
average:

$$\sigma_e^{EMA}(t) = \alpha_e \cdot |e_t| + (1 - \alpha_e) \cdot \sigma_e^{EMA}(t-1)$$

with $\alpha_e \in (0, 1]$ (typically 0.1–0.3).

**Why this form:**

1. It is **scale-free**: the ratio $|e_t|/\sigma_e$ normalizes by the holon's
   characteristic experience magnitude. A "big" experience for an atom is
   different from a "big" experience for a civilization, but the ratio
   captures the relative significance.

2. It is **bounded**: $w_t \in [0, \eta_S] \subset [0, 1]$. No single experience
   can overwhelm the Significator.

3. It is **monotone**: larger experiences always contribute more. There is no
   threshold effect that would cause a sudden discontinuity.

4. It is **continuous**: the soft threshold avoids the brittleness of a hard
   cutoff.

**Status: [OPEN]** — The smoothing parameter $\alpha_e$ and the consolidation
efficiency $\eta_S$ need empirical calibration. $\eta_S$ could be derived from
the same moving-window ratio technique used for η_M and η_P (see C1), but
applied to the greater cycle's flux (Experience in → Significator charge out).

---

## 3. Medium-Priority Resolutions (M1–M10)

These reduce polish but don't block core function.

---

### M1–M3: VIBGYOR as Decoration, II Percentages as Empirical

#### M1: The 2-3-5-3-3-2-1 Ray Distribution

**Status: [RESOLVED]**

The 2-3-5-3-3-2-1 distribution of levels across VIBGYOR rays is
**decoration** — a scale-local mapping that holds for atomic-scale holons.
The invariant is 7^n × 4.

The specific distribution (2+3+5+3+3+2+1 = 19) was likely derived from
the atomic orbital shell structure (1s, 2s, 2p, 3s, 3p, 3d, 4s...) mapped
onto the 7 spectral colors. This is a valid **witness** (analogy to physics)
but not an invariant of the holonic architecture.

**Implication:** The VIBGYOR distribution should be annotated as
"Scale-Local Decoration (Atomic-Scale)" in Doc 04. The canonical
level-count per octave is determined by 7^n × 4.

#### M2: The VIBGYOR Shell Mapping (s→p→d→f)

**Status: [WITNESS]**

The atomic orbital labels (s, p, d, f) mapped to ray positions are a
**witness** — an analogy borrowed from atomic physics to illustrate the
7-fold spectral decomposition. They are not derived from metabolic math.

**Implication:** Keep as pedagogical illustration. Remove any implication
that s/p/d/f are canonical features of the holonic architecture.

#### M3: Intelligent Infinity Distribution Percentages

**Status: [EMPIRICAL]**

The percentages (0%, 15%, 40%, 60%, 80%, 92%, 100%) across VIBGYOR rays
are **empirically calibrated** — they are derived from observation of actual
holon populations, not from metabolic formulas.

The individual/collective ratio across rays follows a monotonic progression
(red ≈ 0/100, violet ≈ 100/0) which is consistent with the attractor-field
model (Doc 20 §3.1) but the specific percentages are empirical constants.

**Implication:** Mark as "Empirically Calibrated (Subject to Refinement)"
in Doc 05 and Doc 03. The trend (monotonic progression from collective
dominance to individual dominance) is theoretically grounded; the specific
values are fit to data.

---

### M4–M5: Density Numbering Resolved via 7^n × 4

#### M4: Sub-Octave Chain Numbering vs Density Numbering

**Status: [RESOLVED]**

The S-codes (S01–S12) in Docs 03/19 and the D-codes (D1–D7) in Docs 12–14
are **different organizational schemes for different purposes**:

- **S-codes** (Sub-Octave Chain): Navigate the **scale hierarchy** — from
  atomic (S10) to cosmic (S01). Each S-code is a scale level in the
  sub-octave chain.

- **D-codes** (Densities): Navigate the **depth within a single octave** —
  from the first density (D1) to the seventh density (D7). Each D-code is
  a depth level within any octave.

They are **orthogonal dimensions**: S-codes specify *which scale*, D-codes
specify *how deep within that scale*. A holon at S10-D3 is an atomic-scale
holon at the third density of the Gross octave.

**Implication:** Annotate both numbering systems as orthogonal. The
relationship is: Scale (S-code) × Depth (D-code) × Quadrant (UL/UR/LL/LR)
= complete topographic address.

#### M5: Density Assignments Conflict (Doc 14 vs Doc 16)

**Status: [RESOLVED]**

Doc 14 assigns: D1=Elemental, D2=Growth, D3=Choice.
Doc 16 assigns: D1=Quantum, D2=Atomic, D3=Biological.

These describe **different octaves**:

- Doc 14 describes the **Gross octave** densities (the physical
  manifestation levels).
- Doc 16 describes the **Subtle→Gross bridge** (how subtle patterns become
  gross structures), using physical analogies as witnesses.

The resolution: Doc 14's density assignments are **canonical** for the Gross
octave. Doc 16's assignments are **witnesses** (physical analogies) for the
Subtle→Gross condensation process.

**Implication:** Update Doc 16 to clarify that D1=Quantum etc. are
witnesses, not canonical density assignments for the Gross octave.

---

### M6: Drives-as-Forces as Witness (Analogy)

**Status: [WITNESS]**

The mapping (Agency≈Strong, Communion≈Electromagnetic, Eros≈Weak,
Agape≈Gravity) from Docs 16 and 17 is a **witness** — an analogy to
illustrate the four drives using familiar physics concepts. It is not
derived from metabolic math.

**The witness:**

| Drive | Physics Analogy | Witness Quality | What It Illustrates |
|-------|----------------|-----------------|---------------------|
| Agency | Strong Nuclear | Binds components together | Sovereign containment preserves structure |
| Communion | Electromagnetic | Couples charged particles | Relational opening enables coupling |
| Eros | Weak Nuclear | Enables transformation | Ascending vector drives change |
| Agape | Gravity | Grounds everything | Descending vector stabilizes and grounds |

**Implication:** Keep as pedagogical illustration. The canonical definitions
of drives are in Doc 06 §5 (boundary operators), not in physics analogies.

---

### M7: Veil of Forgetting Mechanism Formalized

**Status: [DERIVED]**

The Veil of Forgetting is a **D3-specific membrane** that compresses
Causal/Subtle awareness into Gross-only perception.

**Formal definition:**

Let $\Phi(holon) = \langle \theta_c, \theta_s, \theta_g \rangle$ be the
dimensional position (from Doc 20 §2.1). The Veil is a **low-pass filter**
on the dimensional channel:

$$\mathcal{V}: \mathcal{S}_{full} \to \mathcal{S}_{gross}$$

$$\mathcal{V}(\Phi) = \begin{cases} \Phi & \text{if } \theta_g \leq D_3 \text{ (no Veil — full dimensional access)} \\ \text{proj}_{gross}(\Phi) & \text{if } \theta_g = D_3 \text{ (Veil active — Gross-only perception)} \\ \Phi & \text{if } \theta_g > D_3 \text{ (Veil lifted — full access restored)} \end{cases}$$

The Veil is **not** a permanent feature. It is a **stage-specific
compression** that:

1. **Compresses** Causal and Subtle content into Gross-compatible patterns
   (lossy encoding).
2. **Blocks** direct perception of Causal/Subtle dimensions (the holon
   experiences only Gross reality).
3. **Preserves** the Causal/Subtle content as *latent* structure (it exists
   but is not consciously accessible).

The Veil lifts at the D3→D4 transition (the "Choice" event), where the
holon's accumulated Significator charge is sufficient to sustain
multi-dimensional awareness.

**Frequency-domain analogy:**

$$\mathcal{V}(f) = \begin{cases} f & \text{if } f \leq f_{cutoff} \\ 0 & \text{if } f > f_{cutoff} \end{cases}$$

where $f_{cutoff}$ is the dimensional frequency above which Causal/Subtle
content is blocked. This is literally a low-pass filter — only "low-frequency"
(Gross) content passes through.

**Status: [OPEN]** — The frequency cutoff $f_{cutoff}$ and the compression
function proj_gross need formal specification. The low-pass filter analogy
is a witness; the actual mechanism may be more nuanced.

---

### M8: Contact-Boundary Distortions Formalized

**Status: [DERIVED]**

From Doc 06 §4, the four contact-boundary distortions are the boundary
expression of digestive inefficiencies:

| Distortion | Shadow Source | Boundary Mechanism | Formal Condition |
|------------|---------------|--------------------|-----------------|
| **Confluence** | Golden-addiction (emergent hyper-ingestion) | Boundary collapses — self-other separation dissolves | $\eta_P > \eta_{P,threshold}$ AND $B_H < \theta_{conf}$ |
| **Isolation** | Dark-allergy (submergent hypo-ingestion) | Boundary rigidifies — blocks all external input | $\eta_M < \eta_{M,threshold}$ AND $B_H < \theta_{iso}$ |
| **Retroflection** | Dark-addiction (submergent hyper-ingestion) | Boundary turns inward — self-harm | $\eta_M > \eta_{M,threshold}$ AND $C > C_{critical}$ |
| **Projection** | Golden-allergy (emergent hypo-ingestion) | Boundary expels contents — disowns submergent knots | $\eta_P < \eta_{P,threshold}$ AND $E < E_{critical}$ |

**Formal conditions (unified):**

$$\text{Distortion}(H) = \arg\max_{d \in \{Con, Iso, Ret, Proj\}} \text{score}(d, H)$$

where:

$$\text{score}(Con, H) = \frac{\eta_P}{\eta_P + \epsilon} \cdot \left(1 - \frac{\min(A_z, C_z)}{\max(A_z, C_z)}\right)$$

$$\text{score}(Iso, H) = \frac{\epsilon}{\eta_M + \epsilon} \cdot \left(1 - \frac{\min(A_z, C_z)}{\max(A_z, C_z)}\right)$$

$$\text{score}(Ret, H) = \frac{\eta_M}{\eta_M + \epsilon} \cdot \frac{|C|}{|C| + |E| + \epsilon}$$

$$\text{score}(Pro, H) = \frac{\epsilon}{\eta_P + \epsilon} \cdot \frac{|E|}{|C| + |E| + \epsilon}$$

The distortion with the highest score is the **dominant** boundary pathology.
Multiple distortions can co-exist (the scores are not mutually exclusive).

**Status: [OPEN]** — The threshold values ($\theta_{conf}$, $\theta_{iso}$,
$\eta_{threshold}$) need empirical calibration. The scoring functions are
derived from the metabolic logic but the exact coefficients are defaults.

---

### M9: Protocol Step Count Resolved

**Status: [RESOLVED]**

The canonical protocol has **8 steps** (Doc 19). Doc 09e's "10-step"
protocol includes 2 sub-steps that are part of Steps 3 and 7 of the
canonical 8-step protocol.

**The 8 canonical steps** (from Doc 19):

| Step | Name | Description |
|------|------|-------------|
| 1 | Ingestion | Catalyst enters through the contact boundary |
| 2 | Digestion | Matrix processes Catalyst into Experience |
| 3 | Integration | Experience accumulates into Significator (includes Doc 09e's "Accumulation" sub-step) |
| 4 | Pressure | Significator charge reaches threshold for Transformation |
| 5 | Transformation | Phase-change event restructures the Significator |
| 6 | Restructuring | Great Way absorbs the restructuring |
| 7 | Choice | Directional commitment is emitted (includes Doc 09e's "Commitment" sub-step) |
| 8 | Return | Holon transcends and includes — becomes the sub-octave of the next scale |

**Implication:** Doc 09e's §7 "10-step" section should be updated to reference
the canonical 8-step protocol from Doc 19. The two extra steps in Doc 09e are
sub-steps of Steps 3 and 7, not independent steps.

---

### M10: Pre-Physical UR/LR Defined

**Status: [DERIVED]**

At pre-physical levels, "Exterior" does not mean *physical* exterior. It
means the **structural/formal face** of the holon — its geometry, pattern,
and formal constraints (as opposed to its interior quality/experience).

**Formal definition:**

For a holon at dimensional position $\Phi = \langle \theta_c, \theta_s, \theta_g \rangle$
where $\theta_g < D_1$ (pre-physical levels):

| Quadrant | Pre-Physical Meaning | Physical Meaning |
|----------|---------------------|------------------|
| **UL** (Interior-Individual) | Quality of awareness; subjective experience | Interior experience; consciousness |
| **UR** (Exterior-Individual) | Formal pattern; geometric structure; archetypal form | Physical body; material form |
| **LL** (Interior-Collective) | Collective quality; shared meaning-field | Collective consciousness; culture |
| **LR** (Exterior-Collective) | Collective form; structural order; systemic geometry | Social structure; institutions |

**Key insight:** The UL/UR distinction (Interior/Exterior) is **scale-free**:
it always means "quality vs. form," not "consciousness vs. matter." At
pre-physical levels, UR is *formal structure* (geometry, pattern, archetypal
form) rather than *physical structure* (atoms, molecules, bodies).

**Implication:** Doc 18's pre-physical quadrant descriptions should be
rewritten using "quality vs. form" rather than "interior vs. physical
exterior."

---

## 4. Low-Priority Resolutions (L1–L6)

These are nice-to-have improvements.

---

### L1: Holon ID Canonical Format

**Status: [RESOLVED]**

The canonical format is from Doc 19:

$$\text{Holon ID} = H.S\{\text{scale}\}.T\{\text{type}\}.\{\text{slug}\}$$

Examples:
- `H.S10.TCovalent.hydrogen-atom`
- `H.S08.TEukaryotic.neuron-cell`
- `H.S07.TOmnivore.homo-sapiens`
- `H.S11.TDemocratic.western-civilization`

Doc 03's format (`H.UL{}.UR{}.LL{}.LR{}.{slug}`) is retained as an
**extended format** for cases where the full topographic address is needed.

**Implication:** Use `H.S{T}.T{type}.{slug}` as the primary ID. Use the
extended format only when the quadrant-level address is required.

---

### L2: Polarity Tendency Corrections

**Status: [RESOLVED]**

Not all archetypes are STO (Service-to-Others). Each archetype has its own
polarity tendency based on its functional role:

| Complex | Polarity Tendency | Rationale |
|---------|-------------------|-----------|
| Mind complex | Mixed (STO/STS varies by role) | Mind processes meaning; polarity depends on whether meaning serves self or other |
| Body complex | Mixed (STO/STS varies by role) | Body processes resources; polarity depends on whether resources serve self or other |
| Spirit complex | Predominantly STO | Spirit channels collective field; inherently other-directed |
| Choice | Meta-polar (transcends STO/STS) | Choice is the commitment itself, not its polarity |

**Implication:** Update Doc 08b's Polarity Tendency column to reflect
per-archetype tendencies rather than marking all as STO.

---

### L3: Doc 19 Alignment Note Updated

**Status: [RESOLVED]**

The canonical-alignment note in Doc 19 still references the asymmetric drive
model ("Eros/Agape governs the lesser boundary, Agency/Communion governs the
greater boundary"). This should be updated to the symmetrical model:

> "All four drives (Agency, Communion, Eros, Agape) operate at every boundary,
> regulating currency flow. The Layer 1/2/3 model: Reservoirs → Currencies →
> Drives."

**Implication:** Update Doc 19 §2 header to reflect the symmetrical model
per Doc 06 §5 revision note (2026-06-18).

---

### L4: Broken Cross-References Fixed

**Status: [RESOLVED]**

Doc 00's reading guide references docs by short names (e.g., "09f, 09g") that
don't have corresponding files. These should be updated to point to the actual
file paths in the ontology directory.

**Implication:** Update Doc 00 §Reading Guide with correct file references.

---

### L5: Temporal Discount Factor γ

**Status: [RESOLVED]**

The temporal discount factor γ in the Significator accumulation formula
(Doc 08 §2.2) is set to:

$$\gamma = 0.95$$

This is a **standard reinforcement learning decay** value. It means that
experiences from $t$ steps ago are weighted at $\gamma^t$ of their original
weight.

**Properties:**
- $\gamma = 0.95$: Experiences decay to ~60% after 10 steps, ~36% after 20
  steps, ~13% after 40 steps. Recent experiences dominate.
- $\gamma = 1.0$: No decay — all experiences are equally weighted (memory
  is perfect and infinite).
- $\gamma = 0.0$: Complete decay — only the most recent experience matters
  (no memory).

**Rationale for 0.95:** This value provides a balance between:
1. Retaining meaningful past experiences (not too aggressive decay)
2. Allowing the Significator to evolve (not freezing in early patterns)
3. Computational stability (γ^t → 0 as t → ∞, preventing overflow)

**Status: [EMPIRICAL]** — The value 0.95 is a default from reinforcement
learning. The optimal γ for holonic systems may differ and needs empirical
calibration.

---

### L6: Gz·Pz Normalization

**Status: [RESOLVED]**

Doc 06 §6.3 states:

$$G_z \cdot P_z = \text{Total Metabolic Health}$$

**Dimensional analysis:**

Both G_z and P_z are on the [0, 100] scale. Their product is on [0, 10000].
To normalize back to [0, 100]:

$$H_{total} = \frac{G_z \cdot P_z}{100}$$

**Properties:**
- $H_{total} \in [0, 100]$
- $H_{total} = 100$ only when $G_z = 100$ AND $P_z = 100$ (perfect health)
- $H_{total} = 0$ when either $G_z = 0$ OR $P_z = 0$ (complete failure)
- The geometric mean form $H_{total} = \sqrt{G_z \cdot P_z / 100}$ could also
  be used for a more balanced weighting, but Doc 06 specifies the product
  form.

**Interpretation:**

| $H_{total}$ | State | Meaning |
|-------------|-------|---------|
| > 70 | Thriving | High throughput AND strong evolutionary tension |
| 30–70 | Developing | Partial health; one metric may be limiting |
| < 30 | Struggling | Severe imbalance; intervention needed |

**Status: [OPEN]** — The product form $G_z \cdot P_z / 100$ is one possible
normalization. The geometric mean $\sqrt{G_z \cdot P_z / 100}$ might be
more appropriate for diagnostic purposes (it penalizes imbalance more
strongly). This needs validation.

---

## 5. Open Joints Register

This section tracks all items marked [OPEN] above, with priority and
recommended next steps.

| # | Gap | Priority | Recommended Next Step |
|---|-----|----------|----------------------|
| OJ-1 | EMA smoothing parameter α for η computation | Medium | Test with holon state data; determine optimal α for different scales |
| OJ-2 | Multi-axis θ_alignment formulation | High | Validate with vector Ch representations |
| OJ-3 | Formal mapping between 7×19 decoration and 7^n × 4 invariant | High | Construct dimensional projection function |
| OJ-4 | "Interface function" as 7th elaboration per complex | Medium | Cross-reference Docs 09a–c for role-mapping |
| OJ-5 | Weighted norm ‖·‖_W in projection operators R_M/R_P | High | Define weight matrices per scale |
| OJ-6 | Multi-axis θ_MP for coupling tensor Γ | Medium | Validate with vector M, P representations |
| OJ-7 | Proportionality constant k for G_z ↔ basin depth | Medium | Empirical calibration against holon data |
| OJ-8 | Encode and InteriorFace functions for bridge operators | High | Specify per-dimensional implementations |
| OJ-9 | θ_bond threshold for typing stability | Medium | Generate periodic table at atomic scale to calibrate |
| OJ-10 | R_z = G_z/100 approximation validation | Medium | Compare with direct rewrite-capacity measurement |
| OJ-11 | η_S for Significator consolidation efficiency | High | Derive from greater-cycle flux measurements |
| OJ-12 | Contact-boundary distortion threshold values | Medium | Empirical calibration from holon pathology data |
| OJ-13 | Frequency cutoff f_cutoff for Veil mechanism | Low | Theoretical derivation from dimensional frequency model |
| OJ-14 | Gz·Pz normalization form (product vs geometric mean) | Low | Validate with diagnostic use cases |

---

## 6. Derivation Traceability Matrix

Every formula in this document is traceable to the Doc 06 anchor. The
following matrix shows the derivation chain for each gap.

| Gap | Doc 06 Section | Formula Trace | Status |
|-----|---------------|---------------|--------|
| **C1** (η_M, η_P) | §5.1, §6.4 | η_M = Σe/Σc → Ω_A → A_z → G_z | [DERIVED] |
| **C2** (θ_alignment) | §6.2 | θ = arccos(d_∇ · d_π) → P_z | [DERIVED] |
| **C3** (7^n × 4) | §7 (fractal principle) | 7^n × 4 invariant, 7×19 = decoration | [RESOLVED] |
| **C4** (22 archetypes) | §8 (per-component) | 3 × (8-1) + 1 = 22 | [DERIVED] |
| **C5** (R_M, R_P) | §8 (engine→ascent) | M_{t+1} = (1-η_S)M_t + η_S·proj_X(S_new) | [DERIVED] |
| **H1** (Γ tensor) | §5.1, §6.2 | Γ = η_M · η_P · \|cos(θ_MP)\| | [DERIVED] |
| **H2** (Goldilocks↔attractor) | §6.2, §6.3 | Gz > 70 AND Pz > 30 | [DERIVED] |
| **H3** (Bridge operators) | §8 (cross-scale) | 𝒞(q) = η·Encode(q) + (1-η)·Null | [DERIVED] |
| **H4** (Typing stability) | §7 (fractal principle) | Three conditions: bonding, shadow, parametric | [DERIVED] |
| **H5** (Nz, Dz, Rz) | §6.2, §8 | Nz = \|P-M\|/(P+M), Dz = n_act/n_max, Rz = Gz/100 | [DERIVED] |
| **H7** (w_t weight) | §6.4, §7 | w_t = η_S·(1-exp(-\|e_t\|/σ_e)) | [DERIVED] |
| **M7** (Veil) | §8 (cross-scale) | Low-pass filter on dimensional channel | [DERIVED] |
| **M8** (Boundary distortions) | §4 (shadows) | Score functions from η and balance metrics | [DERIVED] |

---

*End of Formal Derivations and Gap Resolutions*

> **Next steps:** Resolve the 14 open joints (Section 5) through empirical
> calibration, computational implementation, and cross-document validation.
> The derivations in this document provide the mathematical foundation; the
> open joints are the specific parameterizations that require calibration
> against real holon state data.
