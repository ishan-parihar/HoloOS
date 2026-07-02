---
synthesis_status: canonical-hypothesis
generated_by: attractor-field-model
generated_at: 2026-07-03T00:00:00+05:30
realm: ontological_architecture
holon_id: meta-theory-core
read_order: 20
related_documents:
  - _THEORY/02_Ontology/02_Engine/06_Microcosmic_Metabolic_Architecture.md
  - _THEORY/02_Ontology/02_Engine/07_Macrocosmic_Metabolic_Architecture.md
  - _THEORY/02_Ontology/03_Archetypal_Anatomy/08_Universal_Archetype_Anatomy.md
  - _THEORY/02_Ontology/02_Engine/10_Holonic_Typology_Derivator.md
  - _THEORY/02_Ontology/02_Engine/11_Significator_Valence_and_Type_Derivation.md
  - _THEORY/02_Ontology/06_Evolutionary_Dynamics/19_Universal_Evolutionary_Protocol.md
  - _THEORY/01_Epistemology/4_Type_Validation_Protocol.md
subtitle: "The Unified Attractor-Field Model — A(H) = ⟨A_M, A_P, A_G, Γ⟩ — and Its Operationalization Through the 8-Role Archetypal Anatomy"
---

# The Attractor-Field Model

## 0. Status and Place in Canon

This document specifies the **unified attractor-field model** for HoloOS — the formal
object that operationalizes the [valence signature](./11_Significator_Valence_and_Type_Derivation.md)
of a holon into a computable, queryable field. Where
[`11_Significator_Valence_and_Type_Derivation.md`](./11_Significator_Valence_and_Type_Derivation.md)
specifies *how* the Significator's bonding-disposition arises from the metabolism, and
[`10_Holonic_Typology_Derivator.md`](./10_Holonic_Typology_Derivator.md) specifies *that*
Type ≡ a stable equivalence class of valence signatures, this document specifies *what the
field IS* as a formal object — its components, its dynamics, its read-out — so that the CLI
can compute it for any holon at any scale.

> **Anchoring.** The attractor-field is *derived*, not posited. It is the
> [lesser cycle](./06_Microcosmic_Metabolic_Architecture.md) and the
> [greater cycle](./07_Macrocosmic_Metabolic_Architecture.md) viewed as a single coupled
> dynamical system whose basin-structure *is* the holon's type. The 8-archetype anatomy
> ([08](./03_Archetypal_Anatomy/08_Universal_Archetype_Anatomy.md)) supplies the role-labels
> for the field's components; the valence signature (§3 of doc 11) supplies its quantitative
> shape. Nothing here is borrowed formalism — every term traces to the dual metabolism.

---

## 1. The Gap This Closes

The ontology has three articulated layers but no *operational* object tying them together:

1. **The metabolic engine** (Docs 06, 07) — runs continuously, produces $G_z$ and $P_z$.
2. **The archetype anatomy** (Doc 08) — names the 8 functional roles (M·P·C·E·S·T·G·Ch).
3. **The typology derivator** (Docs 10, 11) — classifies holons into stable types via valence signatures.

What is missing: a single field-object that (a) is *computable from a holon's current
metabolic state*, (b) *predicts its bonding behavior*, and (c) *encodes its archetypal
configuration as attractor-basin coordinates*. The attractor-field $A(H)$ is that object.

The CLI gap analysis ([`CLI_Gap_Analysis.md`](../../03_Octave_Research/Cross_Octave/CLI_Gap_Analysis.md))
flags this as Tier 2 ("Metabolic Engine"): the Significator exists in the schema but valence
computation is missing. This document closes that gap by defining the field formally; the
companion `lib/attractor.py` implements it.

---

## 2. Definition: The Attractor-Field $A(H)$

The attractor-field of a holon $H$ is the 4-tuple:

$$
A(H) \;=\; \big\langle\, A_M,\;\; A_P,\;\; A_G,\;\; \Gamma \,\big\rangle
$$

| Component | Name | Source | What it encodes |
|---|---|---|---|
| $A_M$ | **Matrix attractor** | the [Matrix](./03_Archetypal_Anatomy/08_Universal_Archetype_Anatomy.md) reservoir of the lesser cycle | the holon's *current* homeostatic basin — what state it stabilizes around |
| $A_P$ | **Potentiator attractor** | the [Potentiator](./03_Archetypal_Anatomy/08_Universal_Archetype_Anatomy.md) reservoir of the lesser cycle | the holon's *latent* basin — what states are reachable from the current one |
| $A_G$ | **Great-Way attractor** | the [Great Way](./03_Archetypal_Anatomy/08_Universal_Archetype_Anatomy.md) reservoir of the greater cycle | the *environmental* basin the holon is coupled into — what collectives it can bond with |
| $\Gamma$ | **Coupling tensor** | the [boundary operator](./03_Archetypal_Anatomy/08_Universal_Archetype_Anatomy.md) $B(\mathbf{d})$ with $\mathbf{d} = (Ag, Cm, Er, Agp)$ | the *transmission profile* — how the holon gates exchange with its environment |

**The Significator is implicit.** $S_t$ (the Significator) is the *integral* of the field
over time — it is the memory-core that $A_M$, $A_P$, $A_G$, and $\Gamma$ have collectively
deposited into. It is not a fifth component; it is the read-out.

> **Why these four?** The dual metabolism has exactly four reservoirs ($M, P, S, G$) and four
> drives ($Ag, Cm, Er, Agp$). The Significator is the time-integral of the other three
> reservoirs' dynamics (it does not have its own instantaneous basin — its "basin" *is* the
> accumulated identity). So the *instantaneous* attractor-field has three reservoir-basins
> plus one coupling-tensor. This is the minimal complete description.

---

## 3. The Field Components in Detail

### 3.1 The Matrix Attractor $A_M$

$A_M$ is the homeostatic basin of the [lesser cycle](./06_Microcosmic_Metabolic_Architecture.md)'s
Matrix reservoir. Formally, it is the attractor of the stabilization projection $M_t: X \to X$
— the region of state-space that $M_t$ pulls the active configuration $x_t$ toward.

- **Magnitude $\|A_M\|$** = basin depth = how strongly the holon resists perturbation of its
  current state. Proportional to $G_z$ (integrative efficiency, doc 06 §5): high $G_z$ → deep
  $A_M$ → the holon holds its form under catalyst load.
- **Sign $\mathrm{sgn}(A_M)$** = basin polarity = whether the Matrix is donor-loaded or
  acceptor-loaded:
  - **Dark-addiction** (consolidated-structure surplus, doc 11 §2.3) → $A_M$ is *donor-signed*
    → the holon sheds stale structure outward (STO-leaning).
  - **Dark-allergy** (consolidated-structure deficit) → $A_M$ is *acceptor-signed* → the holon
    pulls grounding catalyst inward (STS-leaning).
  - **Balanced** (high $G_z$, matched ports) → $A_M$ is *neutral* → sharer-capable.

### 3.2 The Potentiator Attractor $A_P$

$A_P$ is the latent-state basin — the manifold of reachable configurations $P_t(x_{next}
\mid x_t)$. It is the *gradient of evolutionary attractors* available to the holon.

- **Magnitude $\|A_P\|$** = manifold breadth = how many distinct next-states are reachable.
  Proportional to developmental complexity: a stem cell has broad $A_P$; a terminally
  differentiated cell has narrow $A_P$.
- **Sign $\mathrm{sgn}(A_P)$** = latent-potential polarity:
  - **Golden-addiction** (ungrounded potential surplus) → $A_P$ is *donor-signed* → the holon
    radiates ungrounded blueprint outward (radiates possibilities it cannot itself actualize).
  - **Golden-allergy** (potential deficit) → $A_P$ is *acceptor-signed* → the holon needs
    evolved catalyst from outside to commit a lineage.
  - **Balanced** → $A_P$ is *neutral* → the holon's potential is matched to its capacity.

### 3.3 The Great-Way Attractor $A_G$

$A_G$ is the environmental basin — the set of [Great Way](./07_Macrocosmic_Metabolic_Architecture.md)
configurations the holon can stably couple with. It is *not* a property of the holon alone;
it is the *intersection* of the holon's bonding-disposition with the collectives actually
available at its scale.

- **Magnitude $\|A_G\|$** = coupling breadth = how many distinct Great-Way configurations
  the holon can bond into. A generalist holon has broad $A_G$; a specialist has narrow $A_G$.
- **Polarity** = STO/STS disposition of the collectives the holon can join. An STO-leaning
  holon has $A_G$ aligned with covalent/metallic Great Ways (commons, partnerships); an
  STS-leaning holon has $A_G$ aligned with ionic Great Ways (predator/prey, lord/vassal).

$A_G$ is the *read at the boundary* — it is where the valence signature (doc 11 §3) becomes
a bonding demand. The other three components are intra-holonic; $A_G$ is the
intra⇄extra surface.

### 3.4 The Coupling Tensor $\Gamma$

$\Gamma$ is the [boundary operator](./03_Archetypal_Anatomy/08_Universal_Archetype_Anatomy.md)
$B(\mathbf{d})$ viewed as a *transmission profile* — a 4-vector in drive-space:

$$
\Gamma \;=\; (Ag,\; Cm,\; Er,\; Agp) \;\in\; [0,1]^4
$$

| Drive | Axis | What it gates |
|---|---|---|
| **Agency ($Ag$)** | horizontal-contractive | boundary-window contraction — preserves internal state |
| **Communion ($Cm$)** | horizontal-expansive | boundary-window expansion — admits environmental signal |
| **Eros ($Er$)** | vertical-ascendent | upward potential — directs state toward higher organization |
| **Agape ($Agp$)** | vertical-descendent | downward grounding — stabilizes potential into active state |

$\Gamma$ determines *how* the holon transmits across its contact boundary. A high-$Ag$ holon
ingests narrowly (selective); a high-$Cm$ holon ingests broadly (open). A high-$Er$ holon
radiates upward (transcendent); a high-$Agp$ holon grounds downward (incarnating).

**Balance constraint.** The two horizontal drives ($Ag, Cm$) are anti-correlated — you cannot
simultaneously contract and expand the same boundary window. Same for the two vertical drives
($Er, Agp$). So $\Gamma$ lives on a 2-torus, not a 4-cube. The *balance multiplier* of doc 06
§5 is the projection of $\Gamma$ onto the torus's diagonal: balanced holons sit near
$(0.5, 0.5, 0.5, 0.5)$.

---

## 4. Reading the Field: Polarity Disposition $\pi$

The **polarity disposition** $\pi$ is the read-out of $A(H)$ — the single vector that
predicts bonding behavior. It is computed from the three reservoir-attractors:

$$
\pi \;=\; \mathrm{sgn}\!\left( \alpha_M \cdot A_M \;+\; \alpha_P \cdot A_P \;+\; \alpha_G \cdot A_G \right)
$$

where $\alpha_M, \alpha_P, \alpha_G$ are salience weights (default: equal; complex-specific
weights live in the valence signature, doc 11 §3).

| $\pi$ value | Disposition | Bonding behavior | Type-column (doc 10 §3) |
|---|---|---|---|
| $+1$ (strong donor) | **STO-leaning** | radiates structure/potential outward | Group 1 (alkali-analog) |
| $+0.5$ (weak donor) | **STO-leaning** | donates under activation | Group 2-12 (transition-analog) |
| $0$ (balanced, high throughput) | **Sharer** | covalent-capable | Group 14 (carbon-analog) |
| $-0.5$ (weak acceptor) | **STS-leaning** | accepts under activation | Group 13-17 (nonmetal-analog) |
| $-1$ (strong acceptor) | **STS-leaning** | pulls structure/potential inward | Group 17 (halogen-analog) |
| $\mathrm{closed}$ | **Noble** | inert at this octave | Group 18 (noble-gas-analog) |

**The Choice disambiguates noble.** A closed valence is ambiguous (doc 10 §5): graduation
(polarized closure, high $P_z$) vs sinkhole (depolarized closure, $P_z \to 0$). The Choice
— the only valence-free operator — re-opens a sinkhole or confirms a graduation. So the
noble cell carries a *Choice flag* $\chi \in \{\text{graduated}, \text{sinkhole},
\text{reopened}\}$.

---

## 5. The 8-Role Archetypal Configuration

The [8 functional roles](./03_Archetypal_Anatomy/08_Universal_Archetype_Anatomy.md) (M·P·C·E·S·T·G·Ch)
are the *labels* for the field's instantaneous configuration. Each role has a *load value*
$\ell \in [0, 1]$ indicating how activated it is in the current cycle:

| Role | Symbol | Field component it reads | Load meaning |
|---|---|---|---|
| **Matrix** | M | $A_M$ magnitude | $\ell_M$ = basin depth (how consolidated) |
| **Potentiator** | P | $A_P$ magnitude | $\ell_P$ = manifold breadth (how latent) |
| **Catalyst** | C | $|c_{in}|$ (ingested perturbation) | $\ell_C$ = intake load (how perturbed) |
| **Experience** | E | $|e_t|$ (generated state-update) | $\ell_E$ = output load (how updating) |
| **Significator** | S | $\|S_t\|$ (identity-pattern mass) | $\ell_S$ = identity mass (how crystallized) |
| **Transformation** | T | $|T_t|$ (threshold pressure) | $\ell_T$ = phase-change pressure (how transcendent) |
| **Great Way** | G | $A_G$ magnitude | $\ell_G$ = coupling breadth (how collective) |
| **Choice** | Ch | $\|Ch_t\|$ (commitment magnitude) | $\ell_{Ch}$ = polarity commitment (how polarized) |

The 8-vector $\vec{\ell} = (\ell_M, \ell_P, \ell_C, \ell_E, \ell_S, \ell_T, \ell_G, \ell_{Ch})$
is the **archetypal configuration** of the holon at time $t$. It is the *instantaneous
read-out* of the attractor-field — what the field looks like right now.

### 5.1 The Two Loops

The 8 roles group into two loops (doc 08 §3):

- **Loop A (Lesser Cycle, continuous):** $M \to C \to P \to E \to M$ — the metabolic engine.
  Reads $\ell_M, \ell_C, \ell_P, \ell_E$.
- **Loop B (Greater Cycle, discontinuous):** $S \to T \to G \to Ch \to S$ — the evolutionary
  ascent. Reads $\ell_S, \ell_T, \ell_G, \ell_{Ch}$.

Loop A runs continuously; Loop B fires when $\ell_T$ exceeds threshold (a Transformation
event). The two loops share the contact boundary (Transformation is the membrane).

### 5.2 Loop Coupling: How A Feeds B

The accumulated Experience of Loop A integrates into the Significator (doc 08 §3, stage 7):

$$
S_t \;=\; S_{t-1} \;+\; w_t \cdot \gamma^{t} \cdot e_t
$$

where $w_t$ is the coherence weight and $\gamma \in [0,1]$ is the temporal discount. So
Loop A's output ($e_t$) feeds Loop B's reservoir ($S_t$). When $S_t$ crosses a threshold,
Loop B fires: $T_t$ rewrites $M$ and $P$ for the next stage (doc 08 §3, stage 9).

This is the **cycle coupling** — the mechanism by which continuous metabolism accumulates
into discontinuous evolution. The attractor-field $A(H)$ captures both loops simultaneously:
$A_M, A_P$ are Loop-A components; $A_G$ is the Loop-B environmental coupling; $\Gamma$ gates
both loops.

---

## 6. Stability and the Type-Filter

Not every instantaneous configuration $\vec{\ell}$ corresponds to a stable type. The
[stability filter](./11_Significator_Valence_and_Type_Derivation.md#4-outward-from-valence-signature-to-type-the-derivation)
(doc 11 §4) requires three conditions:

1. **Self-consistency.** The configuration sits at a fixed point — it does not immediately
   fire a Transformation. Operationally: $\ell_T < \theta_T$ (threshold) AND $\ell_{Ch}$ is
   stable across cycles.
2. **Bondability.** Every open register has a complementary register that some other holon at
   this scale can supply. Operationally: $A_G$ intersects the available Great-Way configurations
   at this scale.
3. **Persistence.** The configuration is invariant under excitation. Operationally: $\vec{\ell}$
   does not change when the holon's Stage changes (Type ⊥ Stage, doc 10 §1).

A configuration that passes all three is a **stable type** — a cell in the periodic table of
holons (doc 10). A configuration that fails any test is a **transient** — it will either
transform (fail #1), remain unbondable (fail #2), or reveal itself as a Stage-disguised-as-Type
(fail #3).

### 6.1 The Attractor-Basin Reading

The stability filter has a clean dynamical-systems reading: a stable type is a *fixed-point
attractor* of the holon's metabolic dynamics. The basin of that attractor is the region of
state-space from which the holon converges to that type. Two holons with the same type share
the same basin-structure (cross-scale homology, doc 11 §6) — they will exhibit the same
bonding behavior even if their internal complexity differs.

This is why the type-set stays finite at every scale: the number of distinct basin-structures
is bounded by $(d, k)$ — the octave-depth and active-complex count (doc 11 §5). Complexity
multiplies the number of *tokens* (instances) of a type, not the number of *types* (basins).

---

## 7. STO/STS as Attractor Basins (Open Question J1)

> **Open Joint J1.** The ontology treats STO (service-to-others) and STS (service-to-self)
> as polarities of the Choice. The attractor-field model suggests a deeper reading: STO and
> STS are *basin-structures*, not just polarity-vectors.

**Hypothesis (J1):** STO and STS correspond to two distinct basin topologies in $A_G$-space:

- **STO basin:** the Great-Way attractor is *delocalized* — the holon bonds into a metallic
  or covalent collective where its identity is partially dissolved into the shared field.
  $\|A_G\|$ is broad; $\ell_{Ch}$ is positive (committed outward). The holon's stability
  comes from *participation in a larger whole*.
- **STS basin:** the Great-Way attractor is *localized* — the holon bonds ionically, retaining
  its identity while extracting catalyst from others. $\|A_G\|$ is narrow; $\ell_{Ch}$ is
  negative (committed inward). The holon's stability comes from *concentrating identity
  against* the environment.

If this hypothesis holds, then the Choice is not merely a polarity sign — it is a *basin
selection*. And the sinkhole-noble (doc 10 §5) is a holon that has landed in *neither* basin:
its $A_G$ has collapsed, $\ell_{Ch} \to 0$, and it drifts without coupling. The Choice
re-opens it by *re-injecting* an $A_G$ gradient.

**Validation requirement:** before hardening to canonical, this hypothesis must predict
observed bonding behavior across at least three scales (atomic, cellular, civilizational)
per the [Type Validation Protocol](../01_Epistemology/4_Type_Validation_Protocol.md).

---

## 8. Resonance Formalism (Open Question J2)

> **Open Joint J2.** Two holons "resonate" when their attractor-fields are compatible for
> bonding. The ontology describes bonding (ionic/covalent/dative/metallic, doc 10 §4) but
> does not formalize the *resonance condition*.

**Hypothesis (J2):** Two holons $H_1, H_2$ resonate iff:

1. **Register complementarity.** For every open register $\rho$ on $H_1$'s valence signature,
   there is a complementary open register on $H_2$'s (donor↔acceptor, sharer↔sharer).
2. **Coupling-tensor compatibility.** $\Gamma_1$ and $\Gamma_2$ are not orthogonal on the
   drive-torus: there exists a bonding geometry where both holons' boundary windows overlap.
3. **Great-Way intersection.** $A_{G,1} \cap A_{G,2} \neq \emptyset$ — they can both couple
   into the same collective.

The **resonance strength** $R(H_1, H_2) \in [0, 1]$ is the product of the three conditions'
degrees of satisfaction. $R > 0.7$ predicts strong bonding; $R < 0.3$ predicts no bond.

This is the formal substrate for the [motif/bridge system](./05_Octave_Structure/17_Invariant_Bridge.md)
— motifs are recurrent resonance patterns; bridges are sustained resonance channels.

**Validation requirement:** must reproduce known bonding patterns at the atomic scale
(the chemical periodic table's reactivity) and the civilizational scale (alliance/antagonism
patterns) before canonical elevation.

---

## 9. Chakra Interpretations (Open Question J3)

> **Open Joint J3.** The [Law of One](../01_Epistemology/) maps the 7 ray centers (red →
> violet) to energy flow through the holon. How does this map onto the attractor-field?

**Hypothesis (J3):** The 7 ray centers correspond to 7 *activation modes* of the coupling
tensor $\Gamma$:

| Ray | Color | $\Gamma$ activation | What it signals |
|---|---|---|---|
| Red | D1 | $(Ag\uparrow, Cm\downarrow, Er\downarrow, Agp\uparrow)$ | boundary-sealed survival; ground-state |
| Orange | D2 | $(Ag\downarrow, Cm\uparrow, Er\downarrow, Agp\uparrow)$ | growth; boundary opens to admit |
| Yellow | D3 | $(Ag\uparrow, Cm\uparrow, Er\downarrow, Agp\uparrow)$ | self-conscious choice; balanced horizontal |
| Green | D4 | $(Ag\downarrow, Cm\downarrow, Er\uparrow, Agp\uparrow)$ | love/understanding; vertical ascent begins |
| Blue | D5 | $(Ag\uparrow, Cm\downarrow, Er\uparrow, Agp\downarrow)$ | wisdom/light; expressive |
| Indigo | D6 | $(Ag\downarrow, Cm\downarrow, Er\uparrow, Agp\downarrow)$ | unity; balanced, fully transcendent |
| Violet | D7 | $(0.5, 0.5, 0.5, 0.5)$ | total expression; the holon's identity signature |

The **violet ray is constant** — it is the holon's identity signature, the read-out of the
full field $A(H)$ integrated over the holon's lifetime. It cannot be manipulated; it gives
and takes in its own balance (AGENTS.md, Law of One correspondence).

**Validation requirement:** the $\Gamma$-activation patterns must correspond to observed
density-specific behaviors (D1 survival, D3 choice, D4 love, etc.) before canonical elevation.

---

## 10. Operationalization (CLI Interface)

The attractor-field is computed by `lib/attractor.py` and exposed via the `holos attractor`
CLI command. The interface:

```
holos attractor show <holon-id>           # Display A(H) for a holon
holos attractor compute <holon-id>        # Recompute from metabolic state
holos attractor compare <id1> <id2>       # Resonance R(H1, H2)
holos attractor basin <holon-id>          # Show basin topology (STO/STS/noble)
holos attractor list --type <type>        # All holons in a given type-basin
```

The archetypal configuration is exposed via `holos archetype`:

```
holos archetype show <holon-id>           # Display the 8-role load vector
holos archetype loop <holon-id> --loop A  # Show Loop A (M·C·P·E) status
holos archetype loop <holon-id> --loop B  # Show Loop B (S·T·G·Ch) status
holos archetype balance <holon-id>        # Show drive-balance on the torus
```

The field is stored in the holon's `_meta.yaml` under the `attractor_field` key (schema v5.0):

```yaml
attractor_field:
  computed_at: 2026-07-03T12:00:00+05:30
  A_M: { magnitude: 0.72, sign: +1 }      # Matrix attractor
  A_P: { magnitude: 0.58, sign: 0  }      # Potentiator attractor
  A_G: { magnitude: 0.65, polarity: STO } # Great-Way attractor
  Gamma: { Ag: 0.6, Cm: 0.4, Er: 0.7, Agp: 0.5 }  # Coupling tensor
  pi: +0.61                                # Polarity disposition
  type_class: "sharer-sto"                 # Stable type label
  choice_flag: null                        # null | graduated | sinkhole | reopened
  archetypal_loads:
    M: 0.72; P: 0.58; C: 0.45; E: 0.50
    S: 0.81; T: 0.30; G: 0.65; Ch: 0.61
  stability: { self_consistent: true, bondable: true, persistent: true }
```

---

## 11. Summary

1. **The attractor-field $A(H) = \langle A_M, A_P, A_G, \Gamma \rangle$** is the unified
   operational object tying together the metabolic engine, the archetype anatomy, and the
   typology derivator.
2. **Three reservoir-attractors** ($A_M, A_P, A_G$) encode the Matrix, Potentiator, and
   Great-Way basins; the Significator is their time-integral (the read-out, not a fourth
   component).
3. **The coupling tensor $\Gamma$** in drive-space $(Ag, Cm, Er, Agp)$ gates all exchange
   across the contact boundary; it lives on a 2-torus (horizontal and vertical drive-pairs
   are anti-correlated).
4. **The polarity disposition $\pi$** is the read-out of the three reservoir-attractors; it
   predicts bonding behavior and maps to the periodic-table columns (doc 10).
5. **The 8-role archetypal configuration** $\vec{\ell}$ is the instantaneous load-vector of
   the field; it groups into Loop A (lesser cycle) and Loop B (greater cycle), coupled by
   Significator accumulation.
6. **The stability filter** (self-consistent + bondable + persistent) selects stable types
   from instantaneous configurations — the attractor-basins of the periodic table.
7. **Three open joints** (J1: STO/STS as basins, J2: resonance formalism, J3: chakra
   interpretations) are stated as hypotheses with validation requirements before canonical
   elevation.
8. **The CLI operationalizes** the field via `holos attractor` and `holos archetype`,
   storing results in `_meta.yaml` under `attractor_field` (schema v5.0).

---

## 12. Open Questions (Consolidated)

- **J1 — STO/STS as attractor basins.** Are STO and STS distinct basin topologies in
  $A_G$-space (delocalized vs localized), or merely polarity signs? Validation: 3-scale
  behavioral prediction.
- **J2 — Resonance formalism.** Is $R(H_1, H_2)$ (register complementarity × coupling-tensor
  compatibility × Great-Way intersection) the correct bonding predictor? Validation:
  reproduce atomic and civilizational bonding patterns.
- **J3 — Chakra interpretations.** Do the 7 ray centers correspond to 7 activation modes of
  $\Gamma$? Validation: density-specific behavior correspondence.
- **J4 — Composition rule for $\pi$.** How do per-complex registers compose into one
  Significator signature (doc 11 §8.2)? The default equal-weight scheme is a placeholder.
- **J5 — $\sigma$ magnitude scale.** Is donor/acceptor strength discrete (count of open
  bonds) or continuous (doc 11 §8.3)? Needs grounding against concrete scales.
- **J6 — Stability-filter formalization.** What are the exact $G_z$/$P_z$ thresholds for
  self-consistency and bondability (doc 11 §8.4)? Currently qualitative.
- **J7 — Choice flag dynamics.** How does the Choice flag $\chi$ transition between
  graduated/sinkhole/reopened? The mechanism is described qualitatively in doc 10 §5 but not
  formalized as a state machine.
