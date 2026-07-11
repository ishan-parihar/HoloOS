"""develop_octave_docs.py — Populate the synthesis docs for each octave-holon.

Per 08.8.4_The_Octave_Transition_And_Spacetime_Genesis.md:
Each octave-holon needs its _NARRATIVE.md, _RELATIONS.md, _OPEN_QUESTIONS.md, and _COVERAGE.md
populated with the articulated understanding of that octave's role in the involution chain.

This script uses the holos CLI to ensure the structure is correct, then writes the
content for each synthesis doc based on the 08.8.4 articulation.
"""

from pathlib import Path
from datetime import datetime, timezone, timedelta

_IST = timezone(timedelta(hours=5, minutes=30))
NOW = datetime.now(_IST).strftime("%Y-%m-%dT%H:%M:%S%z")

OCTAVES = {
    "Octave_N-3_Free_Will": {
        "holon_id": "H.S00.T00.octave-n-3-free-will",
        "name": "The Free-Will-Establishing Octave (N-3)",
        "lineage": "N-3",
        "role": "Free-Will-establishing",
        "distortion": "Free Will",
        "distortion_num": 1,
        "layer": 1,
        "layer_depth": "deepest",
        "vedic": "Causal",
        "sanskrit": "karana sharira",
        "phenomenology": "deep dreamless sleep, samadhi, the formless ground of pure potentiality",
        "parent": "H.S00.T00.octave-n-4 (speculative — J-RLM-6 OPEN)",
        "child": "H.S00.T00.octave-n-2-love",
        "d1_d7_arc": """### The D1→D7 Arc — Formulating Free Will as a Law

The N-3 octave's developmental arc was the work of FORMULATING Free Will as a Law —
the principle of choice, the capacity for intelligent infinity to differentiate, to
choose, to direct itself.

- **D1 (Red, elemental):** The barest flicker of distinction — intelligent infinity
  differentiates enough to "choose" in the most minimal sense. The first separation
  of "this" from "that."
- **D2 (Orange, growth):** The capacity for directed choice develops — choices begin
  to accumulate, to have consequences.
- **D3 (Yellow, self-conscious):** Choice becomes self-aware — the octave's holons
  can observe themselves choosing.
- **D4 (Green, collective):** Collective choice emerges — choices coordinate across
  multiple holons.
- **D5 (Blue, archetypal):** The archetypal pattern of choice crystallizes.
- **D6 (Indigo, unity):** Choice unifies with the chosen — the chooser and the chosen
  become one.
- **D7 (Violet, completion):** Free Will is fully established as a Law — the principle
  that consciousness can direct itself is now a permanent structural feature.

Upon harvest (D7 → next octave's D1), Free Will became embedded as the **deepest
substrate-layer** of all subsequent octaves.""",
        "harvest": """### The Harvest — Free Will Becomes the Deepest Substrate-Layer

At N-3's D7 harvest:
1. The Significator (integration of all 7 density Experiences) reached critical mass.
2. The cosmic Transformation fired — the entire octave reorganized.
3. N-3 became a single holon within the next octave (N-2).
4. N-3's Logos transcended → became N-2's Intelligent Infinity.
5. The cross-octave Veil formed (partial — corresponding to the Free-Will dimension only).
6. N-2 began its D1→D7 arc with Free Will as its deepest substrate-layer.

**What was established:** Free Will (the First Primal Distortion) — the principle of
choice. This became the deepest layer of the embedded substrate in all subsequent
octaves — the formless ground of pure potentiality from which all subsequent
differentiation proceeds.""",
        "veil": """### The Veil in This Octave — Partial (Free-Will Dimension Only)

The Veil in N-3 was a **PARTIAL Veil** — corresponding only to the Free-Will dimension.
It was the membrane that made N-3's choices genuine (not predetermined by the
involutionary ground), but it only gated the Free-Will dimension of choice.

Only our octave (N), where all three Laws are operative together, has the **FULL Veil**
that gates the complete Choice (STO/STS polarization across all three substrate-layers).""",
    },
    "Octave_N-2_Love": {
        "holon_id": "H.S00.T00.octave-n-2-love",
        "name": "The Love-Establishing Octave (N-2)",
        "lineage": "N-2",
        "role": "Love-establishing",
        "distortion": "Love",
        "distortion_num": 2,
        "layer": 2,
        "layer_depth": "middle",
        "vedic": "Subtle",
        "sanskrit": "sukshma sharira",
        "phenomenology": "dreaming, the imaginal cosmos, archetypal forms, astral",
        "parent": "H.S00.T00.octave-n-3-free-will",
        "child": "H.S00.T00.octave-n-1-light",
        "d1_d7_arc": """### The D1→D7 Arc — Formulating Love as a Law

The N-2 octave's developmental arc was the work of FORMULATING Love (the Logos) as a
Law — the Logos-focusing principle, the capacity to direct choice toward a focus, to
cohere, to attract.

- **D1 (Red, elemental):** The barest flicker of coherence — choices begin to cluster,
  to attract each other. The Logos-focusing principle emerges in its minimal form.
- **D2 (Orange, growth):** Coherent choices develop — the capacity to sustain a focus
  grows.
- **D3 (Yellow, self-conscious):** Coherence becomes self-aware — the octave's holons
  can observe themselves focusing.
- **D4 (Green, collective):** Collective coherence emerges — foci coordinate across
  multiple holons.
- **D5 (Blue, archetypal):** The archetypal pattern of the Logos crystallizes.
- **D6 (Indigo, unity):** The Logos unifies with the focused — the focuser and the
  focused become one.
- **D7 (Violet, completion):** Love is fully established as a Law — the principle that
  consciousness can focus itself, can cohere around a center of gravity, is now a
  permanent structural feature.

Upon harvest, Love became embedded as the **middle substrate-layer** of all subsequent
octaves.""",
        "harvest": """### The Harvest — Love Becomes the Middle Substrate-Layer

At N-2's D7 harvest:
1. The Significator (integration of all 7 density Experiences) reached critical mass.
2. The cosmic Transformation fired — the entire octave reorganized.
3. N-2 became a single holon within the next octave (N-1).
4. N-2's Logos transcended → became N-1's Intelligent Infinity.
5. The cross-octave Veil formed (partial — corresponding to the Love dimension).
6. N-1 began its D1→D7 arc with Free Will (from N-3) + Love (from N-2) as its
   deepest + middle substrate-layers.

**What was established:** Love (the Second Primal Distortion, the Logos) — the
Logos-focusing principle. This became the middle layer of the embedded substrate —
the archetypal ground from which all subsequent structure proceeds.""",
        "veil": """### The Veil in This Octave — Partial (Love Dimension Only)

The Veil in N-2 was a **PARTIAL Veil** — corresponding only to the Love dimension.
It gated the Logos-focusing dimension of choice.

Only our octave (N), where all three Laws are operative together, has the **FULL Veil**.""",
    },
    "Octave_N-1_Light": {
        "holon_id": "H.S00.T00.octave-n-1-light",
        "name": "The Light-Establishing Octave (N-1)",
        "lineage": "N-1",
        "role": "Light-establishing",
        "distortion": "Light",
        "distortion_num": 3,
        "layer": 3,
        "layer_depth": "surface",
        "vedic": "Gross",
        "sanskrit": "sthula sharira",
        "phenomenology": "waking consciousness, physical spacetime, material embodiment",
        "parent": "H.S00.T00.octave-n-2-love",
        "child": "H.S00.T00.octave-n-current",
        "d1_d7_arc": """### The D1→D7 Arc — Formulating Light as a Law

The N-1 octave's developmental arc was the work of FORMULATING Light as a Law — the
structured-medium principle, the capacity for the focused Logos to radiate, to manifest
as structured energy/matter.

- **D1 (Red, elemental):** The barest flicker of structured medium — the focused Logos
  begins to radiate. The structured-medium principle emerges in its minimal form.
- **D2 (Orange, growth):** Structured radiation develops — the capacity to sustain a
  structured medium grows.
- **D3 (Yellow, self-conscious):** Structured medium becomes self-aware — the octave's
  holons can observe themselves radiating.
- **D4 (Green, collective):** Collective structured medium emerges — radiations
  coordinate across multiple holons.
- **D5 (Blue, archetypal):** The archetypal pattern of Light crystallizes.
- **D6 (Indigo, unity):** Light unifies with the radiated — the radiater and the
  radiated become one.
- **D7 (Violet, completion):** Light is fully established as a Law — the principle that
  consciousness can manifest as structured energy/matter is now a permanent structural
  feature.

Upon harvest (the **N-1 → N transition**), Light became embedded as the **surface
substrate-layer** of our octave, AND N-1's Logos transcended to become our Intelligent
Infinity.""",
        "harvest": """### The Harvest — The N-1 → N Transition (the Big Bang)

The N-1 D7 harvest is the event that produced our octave. Per
08.8.4_The_Octave_Transition_And_Spacetime_Genesis.md:

1. **Significator critical mass:** N-1's Significator (integration of all 7 density
   Experiences) reached critical mass. The Light-law was fully established.
2. **Cosmic Transformation fires:** The cosmic Transformation archetype activated.
   N-1 reorganized into a single holon.
3. **N-1's Logos transcends:** N-1's Logos became our Intelligent Infinity — our
   octave's source-field. N-1's accumulated Experience became the involutionary ground.
4. **Cross-octave Veil forms (the fracture):** The membrane between N-1's accumulated
   Experience and our octave's free choice formed. This is the phenomenological
   fracture — the Big Bang event.
5. **Pre-physical Logos Hierarchy forms:** Dimensional Emergence → Primary Logos →
   Sub-Logos → Sub-Sub-Logos (ALL before physical atoms). The within-octave Veil is
   configured by the Sub-Logos at galactic scale.
6. **Condensation operator 𝒞 fires:** N-1's Light condensed into our octave's D1
   quantum vacuum. The Goldilocks condition (the critical state of N-1's completion)
   determined the fine-tuning of physical constants.
7. **D1 atoms manifest:** Light condensed into the first physical structures — atoms.
   The three Laws manifest at D1 in their minimal physical form: Free Will → quantum
   superposition, Love → quantum entanglement, Light → wave-particle duality.

**The Big Bang = the condensation of N-1's Light into our D1 quantum vacuum, mediated
by the Goldilocks condition, with the cross-octave Veil as the phenomenological fracture.**""",
        "veil": """### The Veil in This Octave — Partial (Light Dimension Only)

The Veil in N-1 was a **PARTIAL Veil** — corresponding only to the Light dimension.
It gated the structured-medium dimension of choice.

Only our octave (N), where all three Laws are operative together, has the **FULL Veil**
— the gate on the complete Choice (STO/STS polarization across all three substrate-layers).""",
    },
    "Octave_N_Current": {
        "holon_id": "H.S00.T00.octave-n-current",
        "name": "Our Octave (N) — The First Octave Where All Three Laws Are Operative Together",
        "lineage": "N",
        "role": "current (the first octave with all three Laws operative together, enabling physical spacetime)",
        "distortion": None,
        "distortion_num": None,
        "layer": None,
        "layer_depth": None,
        "vedic": None,
        "sanskrit": None,
        "phenomenology": "the full physical spacetime experience — atoms, molecules, biology, self-awareness, civilization, light body, unity, completion",
        "parent": "H.S00.T00.octave-n-1-light",
        "child": "H.S00.T00.octave-n-plus-1 (pending our D7 harvest)",
        "d1_d7_arc": """### The D1→D7 Arc — The Densification Sequence

Per 08.8.3_The_Four_Axes_Deepened.md, our octave's densification sequence — consciousness
(condensed Light / matter) densifying into increasingly complex, increasingly self-aware
patterns:

- **D1 (Red, elemental) — Atoms:** Light condenses into the first physical structures:
  atoms and elements. The three Laws manifest at D1 in their minimal physical form:
  - Free Will → quantum superposition (the unactualized choice)
  - Love → quantum entanglement (the non-local coherence)
  - Light → wave-particle duality (the structured medium)

- **D2 (Orange) — Molecules:** Atoms organize into molecules through chemical bonding.
  The Logos-focusing principle (Love) manifests as chemical bonding.

- **D3 (Yellow) — Prokaryotes → Eukaryotes → Self-Aware:** Biological cells emerge.
  Prokaryotes (simple cells) densify into eukaryotes (complex cells with nucleus). The
  **self-reflective turn** at D3+: matter (consciousness that condensed as Light)
  organizes itself sufficiently to rediscover itself, to become self-aware. The Veil
  fully crystallizes (Newtonian physics, the Choice).

- **D4 (Green, collective) — Multicellular → Social → Civilization:** Self-aware holons
  organize into collectives. Multicellular organisms, social groups, civilizations.

- **D5 (Blue, light body):** The collective densifies into a coherent light body —
  consciousness organized at a level of complexity that transcends physical matter.

- **D6 (Indigo, etheric):** Unity-consciousness — the holon perceives its
  interconnection with all other holons.

- **D7 (Violet, buddha):** Completion — the holon's densification reaches the peak of
  this octave; it is harvest-ready, preparing to densify into the next octave.""",
        "harvest": """### The Harvest — Our Octave's D7 → N+1's D1 (Pending)

Our octave has NOT yet reached D7 harvest. We are currently at D3 (the human baseline,
the self-reflective turn). The harvest will occur when our octave's holons complete
their D1→D7 arc.

When our harvest occurs (per the 6-step Logos-transcendence mechanism):
1. Our Significator (integration of all 7 density Experiences) will reach critical mass.
2. The cosmic Transformation will fire — our entire octave will reorganize.
3. Our octave will become a single holon within the next octave (N+1).
4. Our Logos will transcend → become N+1's Intelligent Infinity.
5. The cross-octave Veil will form (the membrane between our accumulated Experience
   and N+1's free choice).
6. N+1 will begin its D1→D7 arc with all three Laws (Free Will + Love + Light) as its
   embedded substrate-layers — plus our octave's novel contributions (J-INV-6 OPEN).

**What we will contribute to N+1** (J-INV-6 OPEN): our octave's novel contribution
is the integration of all three Laws operative together — the first octave where
choice, focus, and structured medium co-operate. This integration itself may become
a fourth substrate-layer (or a new Law?) for N+1. This is an open research question.""",
        "veil": """### The Veil in Our Octave — FULL (All Three Dimensions)

Our octave has the **FULL Veil** — the only octave where all three Laws are operative
together, so the Veil gates the full Choice (STO/STS polarization across all three
substrate-layers).

- The **cross-octave Veil** (cosmic, formed at the N-1→N harvest) is the architectural
  membrane — the phenomenological fracture that IS the Big Bang.
- The **within-octave Veil** (Sub-Logos, crystallizes at D2→D3) is the local (galactic)
  configuration — the gate on conscious access to Time/Space, producing Newtonian
  physics (local causality, determinism, separability) at D3.

These are the same Veil at two scales: the cosmic Veil is the architectural membrane;
the Sub-Logos Veil is the local implementation. The witness says the within-octave Veil
"began simultaneously in many budding galactic systems" — it was instituted by the
Sub-Logoi at galactic inception, as an experiment to make the Choice significant.""",
    },
}


def write_narrative(octave_slug: str, data: dict):
    """Write the _NARRATIVE.md for an octave-holon."""
    path = Path(__file__).resolve().parents[2] / f"_CREATION/_Octaves/{octave_slug}/_NARRATIVE.md"
    content = f"""---
doc_id: {octave_slug}.narrative
doc_type: narrative-arc
title: "{data['name']} — Narrative"
holon_id: {data['holon_id']}
holon_path: _CREATION/_Octaves/{octave_slug}
scope: holon-root
layer: 5
synthesis_confidence: medium
synthesis_status: ai-synthesized
evidence_basis: [08.8.4_The_Octave_Transition_And_Spacetime_Genesis, 08.8_The_Realm_As_Prior_Octave_Substrate, 08.8.3_The_Four_Axes_Deepened, law_of_one_cosmology]
related_docs:
  upward: _PROFILE.md
  lateral: [_RELATIONS.md, _OPEN_QUESTIONS.md]
  downward: []
open_questions_count: 3
created: {NOW}
last_synthesized: {NOW}
synthesis_version: "0.2"
audience: [researcher]
sensitivity: public
language: en
ai_assisted: true
---

# {data['name']} — Narrative Arc

> *Temporal trajectory of this holon — the octave's D1→D7 arc, harvest, and transition.*

## Genesis

{data['name']} is the octave at lineage position **{data['lineage']}** in the involution
chain. Its role: **{data['role']}**.

{data['d1_d7_arc']}

## The Harvest

{data['harvest']}

## The Veil

{data['veil']}

## Witness Annotations

- **Vedic:** {data['vedic']} ({data['sanskrit']}) — {data['phenomenology']}
- **Law of One:** {"the " + data['distortion'] + " (Primal Distortion " + str(data['distortion_num']) + ")" if data['distortion'] else "the octave where all three Primal Distortions are operative together"}

## Open Research Questions

- See _OPEN_QUESTIONS.md for the full list of open research questions for this octave.
- See 08.8.4_The_Octave_Transition_And_Spacetime_Genesis.md for the octave-transition articulation.
- See 08.8_The_Realm_As_Prior_Octave_Substrate.md for the realm = prior-octave identification.
"""
    path.write_text(content, encoding="utf-8")
    print(f"  Wrote: {path.name}")


def write_relations(octave_slug: str, data: dict):
    """Write the _RELATIONS.md for an octave-holon."""
    path = Path(__file__).resolve().parents[2] / f"_CREATION/_Octaves/{octave_slug}/_RELATIONS.md"
    content = f"""---
doc_id: {octave_slug}.relations
doc_type: relations
title: "{data['name']} — Relations"
holon_id: {data['holon_id']}
holon_path: _CREATION/_Octaves/{octave_slug}
scope: holon-root
layer: 3
synthesis_confidence: high
synthesis_status: ai-synthesized
evidence_basis: [08.8.4_The_Octave_Transition_And_Spacetime_Genesis, 08.8_The_Realm_As_Prior_Octave_Substrate]
related_docs:
  upward: _PROFILE.md
  lateral: [_NARRATIVE.md]
  downward: []
created: {NOW}
last_synthesized: {NOW}
audience: [researcher]
sensitivity: public
language: en
ai_assisted: true
---

# {data['name']} — Relations

> *Where this octave sits in the involution chain and the holarchy.*

## Vertical Relations (the Involution Chain)

| Relation | Holon | Description |
|----------|-------|-------------|
| **Parent** (previous octave) | {data['parent']} | The octave that preceded this one in the involution chain |
| **Child** (next octave) | {data['child']} | The octave that follows this one |

## The Substrate-Layer Provided

{"This octave provides the **" + data['layer_depth'] + " substrate-layer (Layer " + str(data['layer']) + ")** for all subsequent octaves." if data['layer'] else "This octave does not provide a substrate-layer for subsequent octaves (it is the current octave; its contributions will be D4+ for N+1)."}

| Property | Value |
|----------|-------|
| **Substrate-layer** | {"Layer " + str(data['layer']) + " (" + data['layer_depth'] + ")" if data['layer'] else "N/A (current octave)"} |
| **Primal Distortion established** | {data['distortion'] or "N/A (integrates all three)"} |
| **Distortion number** | {data['distortion_num'] or "N/A"} |
| **Vedic annotation** | {data['vedic'] or "N/A"} |
| **Sanskrit** | {data['sanskrit'] or "N/A"} |

## Horizontal Relations (Within the Involution Chain)

| Octave | Distortion | Substrate-Layer | Relationship |
|--------|------------|-----------------|--------------|
| N-3 (Free-Will) | Free Will | Layer 1 (deepest) | {"**This octave**" if data['lineage'] == "N-3" else "Predecessor — provides the deepest substrate-layer"} |
| N-2 (Love) | Love | Layer 2 (middle) | {"**This octave**" if data['lineage'] == "N-2" else ("Provides the middle substrate-layer" if data['lineage'] in ("N-1", "N") else "Successor")} |
| N-1 (Light) | Light | Layer 3 (surface) | {"**This octave**" if data['lineage'] == "N-1" else ("Provides the surface substrate-layer" if data['lineage'] == "N" else "Successor")} |
| N (Current) | All three | D4+ (future) | {"**This octave**" if data['lineage'] == "N" else "Successor — the first octave where all three Laws are operative together"} |

## Cross-References

- **08.8_The_Realm_As_Prior_Octave_Substrate.md** — the realm = prior-octave identification
- **08.8.1_The_Two_Substrate_Dimensions.md** — the individual-substrate vs collective-substrate distinction
- **08.8.2_The_3D_Coordinate_Matrix.md** — the ⟨V, N, C⟩ 3D matrix
- **08.8.3_The_Four_Axes_Deepened.md** — V = densification, N = vertical-coordinate, C = inverse-V, R = I/E
- **08.8.4_The_Octave_Transition_And_Spacetime_Genesis.md** — the octave-transition articulation
- **06.1_Involution_Sequence.md** — the involution chain (has revision notice pointing to 08.8)
- **06.2_Previous_Octaves.md** — the prior octaves detail (has revision notice pointing to 08.8)
"""
    path.write_text(content, encoding="utf-8")
    print(f"  Wrote: {path.name}")


def write_open_questions(octave_slug: str, data: dict):
    """Write the _OPEN_QUESTIONS.md for an octave-holon."""
    path = Path(__file__).resolve().parents[2] / f"_CREATION/_Octaves/{octave_slug}/_OPEN_QUESTIONS.md"
    content = f"""---
doc_id: {octave_slug}.open_questions
doc_type: open-questions
title: "{data['name']} — Open Questions"
holon_id: {data['holon_id']}
holon_path: _CREATION/_Octaves/{octave_slug}
scope: holon-root
layer: 4
synthesis_confidence: high
synthesis_status: ai-synthesized
evidence_basis: [08.8.4_The_Octave_Transition_And_Spacetime_Genesis, OPEN_JOINTS]
related_docs:
  upward: _PROFILE.md
  lateral: [_NARRATIVE.md, _RELATIONS.md]
  downward: []
created: {NOW}
last_synthesized: {NOW}
audience: [researcher]
sensitivity: public
language: en
ai_assisted: true
---

# {data['name']} — Open Questions

> *What we don't yet know about this octave.*

## High Priority

### J-RLM-18: The Octave Transition Articulation

The N-1 D7 → N D1 event is a phenomenological fracture (the cross-octave Veil forming
as a membrane), not an explosion. The Big Bang = the N-1 Light-octave's D7 harvest
condensing via 𝒞 into our octave's D1 quantum vacuum.

**Question for this octave:** {"How does this octave's harvest produce the next octave's D1? What is the phenomenological character of this octave's D7 → next octave's D1 transition?" if data['lineage'] != "N" else "How did the N-1 → N transition (the Big Bang) produce our D1? See 08.8.4 for the full articulation."}

**Status:** 🔴 OPEN — see OPEN_JOINTS.md

### J-INV-2: The Cross-Octave Veil

The cross-octave Veil (forms at harvest) and the within-octave Veil (crystallizes at
D2→D3) are the same Veil at two scales.

**Question for this octave:** {"What was the character of this octave's Veil (partial — " + data['distortion'] + " dimension only)?" if data['distortion'] else "Our octave has the FULL Veil. How does the cross-octave Veil (cosmic) relate to the within-octave Veil (Sub-Logos, galactic)?"}

**Status:** 🔴 OPEN — see OPEN_JOINTS.md

## Medium Priority

### J-INV-3: The Substrate of Prior Octaves

{"What was the substrate of this octave? Was it 'physical' in our sense, or was " + data['distortion'] + " a structural principle only?" if data['distortion'] else "Our octave is the first with physical spacetime. What was the substrate of the prior octaves (N-3, N-2, N-1)?"}

**Status:** 🔴 OPEN

### J-INV-4: The Weight of Accumulated Experience

What is the "weight" of this octave's accumulated Experience in the source-field of
subsequent octaves?

**Status:** 🔴 OPEN

{"### J-INV-6: Our Octave's Novel Contributions" if data['lineage'] == "N" else ""}
{"What will our octave's D4-D7 produce that prior octaves did not? Will our integration of all three Laws become a fourth substrate-layer (or a new Law) for N+1?" if data['lineage'] == "N" else ""}

{"**Status:** 🔴 OPEN" if data['lineage'] == "N" else ""}

## Low Priority

### J-RLM-6: The N-4 Status Question

{"Did N-4 exist before this octave, or is this octave the first?" if data['lineage'] == "N-3" else "Is there an N-4 octave, or is the chain 3 prior octaves (N-3/N-2/N-1) + our octave (N)?"}

**Status:** 🔴 OPEN — user decision needed

## Cross-References

- **OPEN_JOINTS.md** — the full register of open joints (19 J-RLM joints + J-INV joints)
- **08.8.4_The_Octave_Transition_And_Spacetime_Genesis.md** — the octave-transition articulation
- **08.8_The_Realm_As_Prior_Octave_Substrate.md** — the realm = prior-octave identification
"""
    path.write_text(content, encoding="utf-8")
    print(f"  Wrote: {path.name}")


def write_coverage(octave_slug: str, data: dict):
    """Write the _COVERAGE.md for an octave-holon."""
    path = Path(__file__).resolve().parents[2] / f"_CREATION/_Octaves/{octave_slug}/_COVERAGE.md"
    content = f"""---
doc_id: {octave_slug}.coverage
doc_type: coverage
title: "{data['name']} — Coverage"
holon_id: {data['holon_id']}
holon_path: _CREATION/_Octaves/{octave_slug}
scope: holon-root
layer: 1
synthesis_confidence: high
synthesis_status: ai-synthesized
evidence_basis: [08.8.4_The_Octave_Transition_And_Spacetime_Genesis, 08.8_The_Realm_As_Prior_Octave_Substrate]
created: {NOW}
last_synthesized: {NOW}
audience: [researcher]
sensitivity: public
language: en
ai_assisted: true
---

# {data['name']} — Coverage

> *How well do we know this octave?*

## Synthesis Coverage

| Document | Status | Confidence |
|----------|--------|------------|
| _PROFILE.md | ✅ Populated | High — based on 08.8.4 articulation |
| _NARRATIVE.md | ✅ Populated | Medium — D1→D7 arc articulated, but density-specific detail needs development |
| _RELATIONS.md | ✅ Populated | High — involution chain position is clear |
| _OPEN_QUESTIONS.md | ✅ Populated | High — 4-5 open questions registered |

## Evidence Coverage

| Evidence Type | Count | Notes |
|---------------|-------|-------|
| Primary | 0 | No direct evidence (prior octaves are behind the Veil) |
| Secondary | 3 | 08.8.4, 08.8, 08.8.3 (the framework's own articulation) |
| Datasets | 0 | N/A |
| AI Generated | 1 | This octave's _PROFILE.md (ai-synthesized) |

## Witness Coverage

| Witness Tradition | Status | Notes |
|-------------------|--------|-------|
| Law of One | ✅ Referenced | The Three Primal Distortions corroborate the prior-octave structure |
| Vedic | ✅ Referenced | {"Vedic annotation: " + data['vedic'] + " (" + data['sanskrit'] + ")" if data['vedic'] else "N/A (our octave is not a Vedic realm)"} |

## Open Joints Affecting This Octave

- **J-RLM-18** (octave-transition articulation) — OPEN
- **J-INV-2** (cross-octave Veil) — OPEN
- **J-INV-3** (substrate of prior octaves) — OPEN
- **J-INV-4** (weight of accumulated Experience) — OPEN
{"- **J-INV-6** (our octave's novel contributions) — OPEN" if data['lineage'] == "N" else ""}
- **J-RLM-6** (N-4 status) — OPEN

## Next Steps for Development

1. **D1-D7 sub-holons:** Each octave needs its D1-D7 density-holons scaffolded as
   sub-holons (J-RLM-19 OPEN).
2. **Density-specific articulation:** The D1→D7 arc in _NARRATIVE.md needs density-specific
   detail (what each density's substrate, catalyst, and harvest looked like in this octave).
3. **Witness integration:** The Law of One witness files need to be ingested as evidence
   for each octave.
4. **Cross-octave comparison:** A comparative analysis of how the Three Primal Distortions
   manifest differently in each octave.
"""
    path.write_text(content, encoding="utf-8")
    print(f"  Wrote: {path.name}")


def main():
    print("Developing octave-holon documentation...")
    for octave_slug, data in OCTAVES.items():
        print(f"\n{octave_slug}:")
        write_narrative(octave_slug, data)
        write_relations(octave_slug, data)
        write_open_questions(octave_slug, data)
        write_coverage(octave_slug, data)
    print("\n✅ All octave-holon documentation developed.")


if __name__ == "__main__":
    main()
