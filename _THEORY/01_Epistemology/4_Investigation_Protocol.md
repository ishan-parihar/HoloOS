---
synthesis_status: ai-draft
generated_by: epistemological-gap-fill
generated_at: 2026-06-21
realm: epistemology
holon_id: meta-theory-core
read_order: 4
related_documents:
  - _THEORY/01_Epistemology/0_Method_of_Holonic_Inquiry.md
  - _THEORY/01_Epistemology/1_Grounding_Discipline.md
  - _THEORY/01_Epistemology/2_Red_Team_Protocol.md
  - _THEORY/01_Epistemology/3_Derivation_Patterns.md
  - _THEORY/02_Ontology/02_Engine/06_Microcosmic_Metabolic_Architecture.md
  - _THEORY/02_Ontology/02_Engine/07_Macrocosmic_Metabolic_Architecture.md
  - _THEORY/02_Ontology/03_Archetypal_Anatomy/08_Universal_Archetype_Anatomy.md
  - _THEORY/02_Ontology/06_Evolutionary_Dynamics/22_Formal_Derivations_and_Gap_Resolutions.md
  - _THEORY/02_Ontology/06_Evolutionary_Dynamics/20_Attractor_Field_Architecture.md
  - _THEORY/11_System_Architecture/Creation_Architecture.md
  - _THEORY/11_System_Architecture/Plan_of_Action_Epistemological_Lens.md
subtitle: "The Complete R&D Workflow — From Question to Insight Using the Holonic Lens"
---

# The Investigation Protocol

> **Status.** This document is the **procedural apparatus** that turns the holonic
> architecture from a theoretical framework into an operational investigation tool. It
> specifies the step-by-step workflow for applying the holonic lens to any domain —
> from initial question through scaffolded holon, evidence ingestion, metric
> computation, and synthesis to recorded insight. It is the bridge between the
> epistemological method (Docs 00–03) and the ontological architecture (Docs 06–22).
>
> **Cosmological scope.** The protocol is domain-agnostic by design. The same
> procedure applies whether the investigation targets quantum phenomena, biological
> systems, psychological dynamics, social structures, or cosmological processes. The
> lens does not care about the domain; it cares about the structure.

---

## 1. The Investigation as a Holon

Every investigation is itself a holon. This is not a metaphor — it is a structural
claim with operational consequences:

```
INVESTIGATION HOLON
  ├─ Matrix (M): What is already known — the investigator's current knowledge state
  ├─ Potentiator (P): What could be known — the space of possible findings
  ├─ Catalyst (C): The question itself — the perturbation that initiates investigation
  ├─ Experience (E): The findings — integrated insights accumulated during inquiry
  ├─ Significator (S): The research identity — what this investigation IS about
  ├─ Transformation (T): The phase-change moment — when findings restructure understanding
  ├─ Great Way (G): The domain landscape — the existing body of knowledge
  └─ Choice (Ch): The directional commitment — the hypothesis or thesis being pursued
```

**The investigator is a holon investigating holons through holonic structure.**
This recursive embedding is why the same procedure works at every scale: the
investigation tool is made of the same stuff it investigates.

---

## 2. The Eight-Phase Workflow

The complete workflow from question to insight follows eight phases. Each phase
produces a specific artifact that feeds the next. The phases are NOT sequential
waterfall — they loop. Findings in later phases can reopen earlier ones.

```
Phase 1: QUESTION    →  Research Question (artifact: question_spec.md)
Phase 2: SCAFFOLD    →  Holon Scaffold     (artifact: _holon/ directory)
Phase 3: INGEST      →  Evidence Corpus    (artifact: _Evidence/ files)
Phase 4: GROUND      →  Archetype States   (artifact: *_state.yaml files)
Phase 5: COMPUTE     →  Holonic Metrics    (artifact: metrics_report.yaml)
Phase 6: ANALYZE     →  Shadow & Drive Analysis (artifact: analysis_report.md)
Phase 7: SYNTHESIZE  →  Cross-Holonic Insights (artifact: synthesis_report.md)
Phase 8: RECORD      →  Theory Update      (artifact: _THEORY/ or _CREATION/ files)
```

### 2.1 Phase 1 — QUESTION: Defining the Research Question

**Input:** A domain phenomenon, anomaly, or open question.
**Output:** A structured research question that the holonic lens can address.

**Procedure:**

1. **State the phenomenon.** What is observed, measured, or reported?
   Write it in domain-neutral language (no jargon from the target domain).

2. **State the gap.** What is not understood, predicted, or explained by
   existing domain theory?

3. **Translate to holonic language.** The question must be expressible in
   terms of the 8 functional roles, 4 drives, or 2 metabolic cycles.
   If it cannot be translated, it may be outside the lens's scope
   (mark it and move on — do not force a mapping).

4. **Define the scale.** What is the holonic scale of the phenomenon?
   (Use Doc 19's sub-octave chain: S01–S12, or the 7^n × 4 coordinate.)

5. **Formulate the hypothesis.** What does the holonic architecture
   predict about this phenomenon? A hypothesis is a specific, testable
   claim that the metrics (Gz, Pz, Az, Cz) will show a particular
   pattern when applied to this domain.

**The translation filter:** A question qualifies for holonic investigation if and only
if it can be framed as one of:
- How does this system **process** input? (→ metabolic cycle analysis)
- What **boundary dynamics** govern this system's interaction with its environment?
  (→ drive analysis: Agency, Communion, Eros, Agape)
- What is this system's **positional health** in its possibility-space?
  (→ Gz/Pz metric computation)
- What **shadows** (digestive inefficiencies) does this system exhibit?
  (→ 2×2 shadow matrix)
- What is this system's **evolutionary trajectory**? (→ greater-cycle dynamics)

If the question cannot be framed this way, it is not a holonic question.
This is a feature, not a limitation — it defines the lens's scope honestly.

---

### 2.2 Phase 2 — SCAFFOLD: Creating the Holon

**Input:** The research question from Phase 1.
**Output:** A complete holon directory with all structural files.

**Procedure:**

1. **Assign the holon an ID.** Use the taxonomy from
   `11_System_Architecture/Holonic_ID_Taxonomy.md`:
   ```
   HOLON_ID = <domain_prefix>_<scale_level>_<descriptive_name>
   ```
   Examples:
   - `QM_S11_quantum_measurement` (quantum mechanics, sub-atomic scale)
   - `BIO_S08_cellular_differentiation` (biology, cellular scale)
   - `PSY_S07_cognitive_development` (psychology, organismal scale)
   - `SOC_S06_institutional_evolution` (social systems, population scale)

2. **Create the directory structure.** Following the canonical template
   from `11_System_Architecture/Creation_Architecture.md`:
   ```
   _CREATION/<holon_id>/
   ├── _meta.yaml              ← holon metadata (ID, scale, domain, created_at)
   ├── _Evidence/              ← raw evidence files (papers, observations, data)
   ├── _Analysis/              ← analysis reports and metric computations
   ├── _Synthesis/             ← cross-holonic insights
   ├── matrix_state.yaml       ← Matrix (M) archetype state
   ├── potentiator_state.yaml  ← Potentiator (P) archetype state
   ├── catalyst_state.yaml     ← Catalyst (C) state (input tracking)
   ├── experience_state.yaml   ← Experience (E) state (output tracking)
   ├── significator_state.yaml ← Significator (S) state (identity pattern)
   ├── transformation_state.yaml ← Transformation (T) state (threshold events)
   ├── greatway_state.yaml     ← Great Way (G) state (environment config)
   └── choice_state.yaml       ← Choice (Ch) state (directional commitment)
   ```

3. **Populate `_meta.yaml`** with initial state:
   ```yaml
   holon_id: <id>
   domain: <domain_name>
   scale_level: <S01-S12>
   octaves: <causal/subtle/gross>
   created_at: <timestamp>
   research_question: <the question>
   hypothesis: <the prediction>
   status: scaffolding
   ```

4. **Initialize archetype states** with domain-appropriate defaults.
   The initial state should reflect the investigator's *current understanding*
   of the phenomenon — the Matrix holds what is known, the Potentiator
   holds what is hypothesized.

**The scaffold is NOT a conclusion.** It is a structured workspace. Every
state file begins with uncertainty. The investigation fills it.

---

### 2.3 Phase 3 — INGEST: Collecting Evidence

**Input:** The scaffolded holon from Phase 2.
**Output:** An evidence corpus in `_Evidence/`.

**Procedure:**

1. **Gather evidence from the domain.** This includes:
   - Published papers (peer-reviewed preferred)
   - Experimental data (quantitative preferred)
   - Observational reports (structured preferred)
   - Expert testimony (attributed preferred)
   - Existing domain models (formal preferred)

2. **Classify each evidence item** by which functional role it pertains to:

   | Evidence type | Maps to | Why |
   |---|---|---|
   | Current system state/measurement | Matrix (M) | What the system IS right now |
   | Potential/predicted behavior | Potentiator (P) | What the system COULD become |
   | External perturbation/forcing | Catalyst (C) | What enters the system as input |
   | System response/adaptation | Experience (E) | What the system produces as output |
   | Identity/pattern persistence | Significator (S) | What the system RETAINS across cycles |
   | Phase transitions/critical events | Transformation (T) | When the system RESTRUCTURES |
   | Environmental context/constraints | Great Way (G) | What surrounds the system |
   | Directional trends/trajectories | Choice (Ch) | Where the system is HEADING |

3. **Store evidence** in `_Evidence/` with metadata:
   ```yaml
   evidence_id: <id>
   source: <citation or description>
   type: [state|potential|perturbation|response|identity|transition|context|trajectory]
   target_archetype: <M|P|C|E|S|T|G|Ch>
   confidence: [high|medium|low]
   content: <summary or data>
   raw_file: <path to original>
   ```

4. **Apply the red-team filter** (Doc 02). Each evidence item is checked:
   - Is the source credible? (attribution, reproducibility)
   - Is the evidence contaminated by domain-specific assumptions that
     don't transfer to holonic language?
   - Does the evidence describe an invariant or a decoration?

**The evidence does not determine the mapping.** The mapping is determined
by the holonic architecture. The evidence populates the states, not the structure.

---

### 2.4 Phase 4 — GROUND: Computing Archetype States

**Input:** Evidence corpus from Phase 3.
**Output:** Populated `*_state.yaml` files with quantitative state values.

**Procedure:**

This is the most critical phase. It translates qualitative evidence into
the quantitative state variables that the metrics can compute.

1. **For each evidence item, extract the state contribution:**

   The 8 functional roles have distinct state representations:

   **Reservoirs (accumulators):**
   ```yaml
   # Matrix state
   matrix_state:
     value: <0.0 - 1.0>           # current-state strength
     consolidation: <0.0 - 1.0>   # how well the Matrix is organized
     capacity: <positive float>    # maximum catalyst it can hold

   # Potentiator state
   potentiator_state:
     value: <0.0 - 1.0>           # latent-potential magnitude
     reachability: <0.0 - 1.0>    # how many reachable states exist
     gradient: <float>             # direction toward possibilities
   ```

   **Currencies (flows):**
   ```yaml
   # Catalyst state (input tracking)
   catalyst_state:
     flux_in: <positive float>    # rate of catalyst entering the system
     flux_out: <positive float>   # rate of catalyst leaving (unprocessed)
     quality: <0.0 - 1.0>        # relevance of catalyst to the holon

   # Experience state (output tracking)
   experience_state:
     flux_generated: <positive float>  # rate of Experience produced
     flux_integrated: <positive float> # rate absorbed into Significator
     coherence: <0.0 - 1.0>           # internal consistency of Experience
   ```

   **Greater-cycle elements:**
   ```yaml
   # Significator state
   significator_state:
     charge: <positive float>     # accumulated Experience weight
     coherence: <0.0 - 1.0>      # identity-pattern clarity
     depth: <positive int>       # octave depth (d)

   # Great Way state
   greatway_state:
     complexity: <positive float> # environmental complexity
     support: <0.0 - 1.0>       # how well environment supports holon
     constraint: <0.0 - 1.0>    # environmental restriction level
   ```

   **Greater-cycle currencies:**
   ```yaml
   # Transformation state
   transformation_state:
     frequency: <positive float>  # rate of phase-change events
     magnitude: <0.0 - 1.0>      # intensity of restructuring pressure
     readiness: <0.0 - 1.0>      # proximity to threshold

   # Choice state
   choice_state:
     commitment: <0.0 - 1.0>     # strength of directional commitment
     alignment: <angle in radians> # alignment with evolutionary gradient
     vector: [float, ...]        # polarity direction (if multi-axis)
   ```

2. **Aggregate evidence into state values.** For each archetype state:
   - Collect all evidence items targeting that archetype
   - Weight by confidence (high=1.0, medium=0.5, low=0.2)
   - Compute the weighted average
   - Clamp to valid range [0, 1] for dimensionless quantities

3. **Initialize efficiency parameters:**
   ```yaml
   # Digestion efficiencies (initial estimates)
   eta_M: 0.5   # Matrix digestion efficiency (start at neutral)
   eta_P: 0.5   # Potentiator conductance efficiency (start at neutral)
   # These will be refined in Phase 5 as evidence accumulates
   ```

4. **Record the derivation chain.** For each state value, record:
   - Which evidence items contributed
   - What confidence weights were applied
   - What assumptions were made
   - What the alternative readings would be

---

### 2.5 Phase 5 — COMPUTE: Deriving Holonic Metrics

**Input:** Populated archetype states from Phase 4.
**Output:** Complete metrics report.

**Procedure:**

Follow the derivation chain from Doc 06 §6.4 and Doc 22 §1.1:

```
Step 1: Compute efficiency parameters from observable fluxes
        η_M = Σ(e_t) / Σ(c_in_t) over window Δt     [Doc 22 §1.1]
        η_P = Σ(c'_{t+1}) / Σ(e_t) over window Δt   [Doc 22 §1.1]
        (If no flux history: use initial estimates from Phase 4)

Step 2: Compute horizontal drive metrics
        Ω_A = M · η_M / (|C| + ε)                    [Doc 06 §5.1]
        σ_C = P · η_P / (|E| + ε)                    [Doc 06 §5.1]
        A_z = 100 · exp(-|ln(Ω_A)|)                  [Doc 06 §5.1]
        C_z = 100 · exp(-|ln(σ_C)|)                  [Doc 06 §5.1]

Step 3: Compute balance terms
        B_H = min(A_z, C_z) / max(A_z, C_z)         [Doc 06 §6.2]
        E_r = ∇Ψ = |P - M| / (P + M + ε)            [Doc 06 §6.2]
        A_g = η_M · η_P                               [Doc 06 §6.2]
        B_V = min(E_r, A_g) / max(E_r, A_g)          [Doc 06 §6.2]

Step 4: Compute vertical drive metrics
        G_z = 100 · (A_z/100 · C_z/100 · B_H · B_V)^{1/4}  [Doc 06 §6.2]
        P_z = 100 · ∇Ψ · |cos(θ_alignment)|                  [Doc 06 §6.2]

Step 5: Compute coupling tensor
        Γ = η_M · η_P · |cos(θ_MP)|                  [Doc 22 §H1]

Step 6: Classify holonic health
        ┌─────────────┬─────────────┬─────────────┐
        │  G_z > 70   │  30 < G_z   │  G_z < 30   │
        │  Optimal    │  < 70 Sub-  │  Collapse   │
        │             │  optimal    │             │
        ├─────────────┼─────────────┼─────────────┤
        │  P_z > 50   │  Stagnation │  Stagnation │
        │  Active     │  (low       │  (low       │
        │  evolution  │  tension)   │  tension)   │
        ├─────────────┼─────────────┼─────────────┤
        │  P_z < 50   │  Indifference│  Indifference│
        │  Clean      │  (no drive) │  (no drive) │
        │  throughput │             │             │
        └─────────────┴─────────────┴─────────────┘
```

**Output the metrics report:**
```yaml
metrics_report:
  holon_id: <id>
  computed_at: <timestamp>
  inputs:
    M: <value>
    P: <value>
    C: <value>
    E: <value>
    eta_M: <value>
    eta_P: <value>
  derived:
    Omega_A: <value>
    sigma_C: <value>
    A_z: <value>
    C_z: <value>
    B_H: <value>
    E_r: <value>
    A_g: <value>
    B_V: <value>
    G_z: <value>
    P_z: <value>
    Gamma: <value>
  classification:
    throughput: [optimal|suboptimal|collapse]
    evolution: [active|stagnant|indifferent]
    total_health: <G_z * P_z>
```

---

### 2.6 Phase 6 — ANALYZE: Shadow and Drive Analysis

**Input:** Metrics report from Phase 5 and archetype states from Phase 4.
**Output:** Analysis report identifying shadows, drive imbalances, and boundary distortions.

**Procedure:**

1. **Identify shadows** using the 2×2 shadow matrix (Doc 06 §4):

   | Shadow | Condition | Domain Signature |
   |---|---|---|
   | **Dark-Addiction** | High C, Low η_M (excess Catalyst in Matrix) | Old response patterns repeat; perturbations accumulate; boundary rigidifies |
   | **Dark-Allergy** | Low C, High η_M (deficient Catalyst) | Necessary friction excluded; fragile configuration |
   | **Golden-Addiction** | High E, Low η_P (excess Experience in Potentiator) | Premature expansion; state-only inflation |
   | **Golden-Allergy** | Low E, High η_P (deficient Experience) | Active refusal of emergence; Potentiator cannot generate evolved Catalyst |

2. **Identify boundary distortions:**
   - **Confluence** (boundary collapse ← golden-addiction)
   - **Isolation** (boundary rigidity ← dark-allergy)
   - **Retroflection** (boundary turns inward ← dark-addiction)
   - **Projection** (boundary expels contents ← golden-allergy)

3. **Assess drive balance:**
   - Agency vs. Communion: Is the holon too closed (isolation) or too open (confluence)?
   - Eros vs. Agape: Is the holon trying to ascend without grounding (inflation) or
     grounding without ascending (stagnation)?

4. **Map findings to the domain.** For each shadow or distortion identified,
   translate back into domain-specific language. This is where the holonic
   insight becomes actionable understanding of the domain phenomenon.

**The analysis must be specific.** "The holon exhibits dark-addiction" is
insufficient. The analysis must say: "In this domain, dark-addiction manifests
as [specific observable pattern]. The evidence for this is [specific evidence].
The intervention would be [specific action to increase η_M]."

---

### 2.7 Phase 7 — SYNTHESIZE: Cross-Holonic Pattern Detection

**Input:** Analysis reports from Phase 6 (potentially across multiple holons).
**Output:** Cross-holonic insights and patterns.

**Procedure:**

1. **Compare metrics across holons** in the same domain:
   - Do holons at the same scale show similar Gz/Pz patterns?
   - Are there characteristic profiles for "healthy" vs. "pathological" holons?
   - What drive configurations predict successful evolution?

2. **Compare metrics across scales:**
   - Does the Gz/Pz profile at the quantum scale predict behavior at the
     biological scale? (This is the cosmological-scope test.)
   - Are the shadow patterns self-similar across scales?

3. **Identify cross-domain patterns:**
   - Do quantum measurement holons and psychological perception holons
     show the same structural dynamics? (The measurement-problem hypothesis.)
   - Do cellular differentiation and social institutional evolution share
     the same Transformation patterns?

4. **Test the hypothesis from Phase 1:**
   - Did the metrics confirm the prediction?
   - If not, what does the discrepancy reveal?
   - Is the discrepancy evidence against the theory, or against the mapping?

5. **Record the synthesis.** A synthesis report must contain:
   - Pattern description (what was observed across holons)
   - Structural explanation (which holonic mechanisms produce this pattern)
   - Predictive claim (what this pattern predicts for unobserved holons)
   - Falsification condition (what would disprove this pattern)

---

### 2.8 Phase 8 — RECORD: Updating Theory and Knowledge

**Input:** Synthesis report from Phase 7.
**Output:** Updated theory documents, created holons, or revised understanding.

**Procedure:**

1. **If the finding supports the theory:** Record it as corroborating evidence.
   - Add to the relevant domain's evidence base
   - Update the holon's state with new evidence
   - Optionally: draft a domain-application document for `_THEORY/`

2. **If the finding challenges the theory:** Invoke the red-team protocol (Doc 02).
   - Is the challenge at the level of the mapping (the domain translation is wrong)?
   - Is the challenge at the level of the metrics (the computation is wrong)?
   - Is the challenge at the level of the ontology (the architecture itself is wrong)?
   - Only the third case triggers a full re-derivation.

3. **If the finding reveals a new pattern:** Propose it as a canonical-hypothesis.
   - Show the derivation chain
   - Identify the validation joints
   - Submit for red-teaming

4. **Update the provenance record.** Every finding that alters understanding
   must be traceable. Add to `01_Epistemology/provenance/` if the finding
   affects ontological structure.

---

## 3. The Evidence-to-Metric Pipeline

The core technical challenge is translating qualitative domain evidence into
quantitative archetype states. This section specifies the translation rules.

### 3.1 The Observation Function

For any observable domain phenomenon $o$, define the observation function:

$$\text{Obs}(o) = \langle \text{target}, \text{magnitude}, \text{confidence}, \text{type} \rangle$$

Where:
- `target` ∈ {M, P, C, E, S, T, G, Ch} — which archetype the observation pertains to
- `magnitude` ∈ [0, 1] — the normalized strength of the observation
- `confidence` ∈ [0, 1] — the reliability of the observation
- `type` ∈ {state, flow, event, pattern} — the nature of the observation

### 3.2 The Aggregation Function

For all observations targeting the same archetype $r$:

$$\text{State}_r = \frac{\sum_{i=1}^{n} w_i \cdot m_i}{\sum_{i=1}^{n} w_i}$$

Where:
- $w_i = \text{confidence}_i$ — the weight of observation $i$
- $m_i = \text{magnitude}_i$ — the magnitude of observation $i$
- $n$ — the number of observations targeting archetype $r$

This is the simplest aggregation. More sophisticated approaches (Bayesian updating,
exponential decay for temporal evidence, etc.) can be used as the system matures.

### 3.3 The Boundary Operator Computation

The four drives are computed from the state variables:

**Agency (A_z):**
$$\Omega_A = \frac{M \cdot \eta_M}{|C| + \epsilon}, \quad A_z = 100 \cdot \exp(-|\ln(\Omega_A)|)$$

**Communion (C_z):**
$$\sigma_C = \frac{P \cdot \eta_P}{|E| + \epsilon}, \quad C_z = 100 \cdot \exp(-|\ln(\sigma_C)|)$$

**Eros (P_z):**
$$\nabla\Psi = \frac{|P - M|}{P + M + \epsilon}, \quad P_z = 100 \cdot \nabla\Psi \cdot |\cos(\theta_{alignment})|$$

**Agape (G_z):**
$$G_z = 100 \cdot \left(\frac{A_z}{100} \cdot \frac{C_z}{100} \cdot B_H \cdot B_V\right)^{1/4}$$

### 3.4 The Efficiency Parameter Bootstrapping Problem

$\eta_M$ and $\eta_P$ are dynamic rate measurements that require historical flux
data. In a new investigation with no history, they must be bootstrapped:

1. **Initial estimate:** $\eta_M = \eta_P = 0.5$ (neutral assumption)
2. **Update rule:** As evidence accumulates, replace the estimate with:
   $$\eta_M^{new} = \alpha \cdot \frac{e_t}{c_{in,t}} + (1-\alpha) \cdot \eta_M^{old}$$
   where $\alpha \in [0.1, 0.3]$ is the learning rate.
3. **Convergence:** After sufficient evidence ($n > 20$ observations), the
   efficiency parameters converge to their empirical values.

This bootstrapping is explicitly marked as provisional in the metrics report
until convergence is achieved.

---

## 4. The Loop Structure: When to Iterate

The eight phases are not linear. They form a loop with three re-entry points:

### 4.1 The Finding Loop (Phase 6 → Phase 3)
When analysis reveals gaps in evidence, return to Phase 3 to collect more.
This is the most common loop: "I need more data to complete the analysis."

### 4.2 The Hypothesis Loop (Phase 7 → Phase 1)
When synthesis reveals the original question was wrong or incomplete,
return to Phase 1 to reformulate. This is the productive failure:
"The question I asked was not the question I should have asked."

### 4.3 The Theory Loop (Phase 8 → Phase 1 or Phase 2)
When recording reveals the theory itself needs updating, return to Phase 1
(for ontological revision) or Phase 2 (for a new investigation).
This is the rarest loop: "The lens itself needs adjustment."

### 4.4 Termination Conditions

An investigation terminates (provisionally) when:
- The metrics stabilize (Gz, Pz change < 5% across iterations)
- The shadow analysis is complete (all four shadows assessed)
- The synthesis produces a testable prediction
- The red-team protocol finds no outstanding fabrication risks

**Termination is always provisional.** New evidence can reopen any investigation.

---

## 5. The Quality Gates

Before any finding is admitted to the knowledge base, it passes through
three gates (derived from the three acts of inquiry in Doc 00 §3):

### Gate 1 — Grounding Gate
- [ ] The finding traces to specific evidence (not speculation)
- [ ] The archetype state values are derived, not assumed
- [ ] The efficiency parameters are either bootstrapped or empirically measured
- [ ] The derivation chain is documented

### Gate 2 — Construction Gate
- [ ] The mapping follows the domain-mapping methodology (Doc 05)
- [ ] The invariant/decoration distinction is maintained
- [ ] The finding holds at the stated scale
- [ ] The cosmological-scope test is applied (stated for atom AND civilization)

### Gate 3 — Validation Gate
- [ ] The five failure-modes checklist (Doc 02 §2) is passed
- [ ] The finding is specific enough to be falsified (Doc 06)
- [ ] The red-team protocol has been invoked (or explicitly waived with justification)
- [ ] The provenance record is updated

---

## 6. Worked Example: Quantum Measurement Investigation

To illustrate the protocol, here is a condensed example of investigating
the quantum measurement problem through the holonic lens.

### Phase 1: Question
- **Phenomenon:** A quantum system exists in superposition until measured,
  at which point it collapses to a definite state.
- **Gap:** No consensus explanation for why measurement causes collapse.
- **Holonic translation:** How does a holon's Potentiator (P — possibility-space)
  interact with its Matrix (M — current-state organizer) through the
  Contact Boundary to produce a definite state?
- **Scale:** S11 (sub-atomic)
- **Hypothesis:** Measurement is the Contact Boundary operator acting on P,
  selecting one configuration from the possibility manifold. The "collapse"
  is the Matrix stabilizing around the selected configuration. Gz should be
  high during superposition (efficient throughput of possibilities) and drop
  during collapse (selection reduces the possibility space).

### Phase 2: Scaffold
- **Holon ID:** QM_S11_quantum_measurement
- **Scale level:** S11 (sub-atomic)
- **Initial state:** Matrix=0.5 (undetermined), Potentiator=0.8 (rich
  superposition), Catalyst=0 (no measurement yet), Experience=0

### Phase 3: Ingest
- Evidence from quantum optics experiments (which-path information)
- Evidence from decoherence theory (environment-induced superselection)
- Evidence from QBism (observer-dependent reality)
- Each item classified by target archetype

### Phase 4: Ground
- Matrix state: populated from decoherence evidence (rapid decoherence →
  high M consolidation)
- Potentiator state: populated from superposition evidence (rich P until
  measurement)
- Contact Boundary: populated from measurement-interaction evidence

### Phase 5: Compute
- Pre-measurement: High P, moderate M → high P_z (strong evolutionary
  tension in possibility space)
- Post-measurement: P drops (possibility collapses), M rises (state
  consolidates) → P_z drops, G_z may spike (sudden efficient digestion)

### Phase 6: Analyze
- The "measurement problem" maps to the Potentiator-to-Matrix transition
  through the Contact Boundary
- The "wave function" is the Potentiator's state
- "Collapse" is the Matrix's consolidation event
- This reframes the problem: the question is not "why does measurement
  cause collapse?" but "what triggers the Contact Boundary operator?"

### Phase 7: Synthesize
- Compare with psychological perception (observation = measurement of
  internal state → same structural dynamic)
- Compare with social observation (media = measurement of social state →
  same structural dynamic)
- Pattern: Observation is always a Contact Boundary operation that
  converts Potentiator-state into Matrix-state

### Phase 8: Record
- Draft domain-application document
- Record as canonical-hypothesis pending experimental validation
- Identify specific testable predictions (see Doc 06)

---

## 7. Standing Obligations on the Investigator

Any agent or person using this protocol must adhere to:

1. **Domain humility.** The holonic lens is a tool, not a truth. Domain experts
   may know things the lens cannot see. Use the lens to complement, not replace,
   domain expertise.

2. **Specificity.** Every claim must name the archetype, the metric, and the
   evidence. "The system is imbalanced" is not an analysis. "A_z = 23, C_z = 87,
   indicating dark-addiction shadow, evidenced by [specific observation]" is.

3. **Provisionality.** Every finding is marked `ai-draft` or `canonical-hypothesis`
   until it passes the three quality gates. No finding is "true" — it is
   "validated under current evidence."

4. **Traceability.** Every metric computation must be reproducible from the
   state files. If someone cannot recompute G_z from the archetype states,
   the investigation has failed a quality gate.

5. **Cosmological scope.** Every finding must be stated for at least two scales
   (one micro, one macro) to test scale-invariance. If it only holds at one
   scale, it is decoration, not ontology.

---

*The protocol earns the right to investigate. The investigation earns the right
to claim insight. The insight earns the right to update theory. No step may
be skipped.*
