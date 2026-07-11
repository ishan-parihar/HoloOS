"""scaffold_octave_holons.py — Create the _meta.yaml and _PROFILE.md for each octave-holon.

Per 08.8.4_The_Octave_Transition_And_Spacetime_Genesis.md §4:
Octaves are first-class holons and deserve a holon-like directory structure in the KB.
"""

from pathlib import Path
import yaml

OCTAVES = [
    {
        "slug": "Octave_N-3_Free_Will",
        "holon_id": "H.Octave.N-3.FreeWill",
        "name": "The Free-Will-Establishing Octave (N-3)",
        "octave_lineage_position": "N-3",
        "octave_role": "Free-Will-establishing",
        "primal_distortion_established": "Free Will",
        "primal_distortion_number": 1,
        "substrate_layer_provided": 1,
        "substrate_layer_depth": "deepest",
        "established_law_function": "the principle of choice — the capacity for intelligent infinity to differentiate, to choose, to direct itself",
        "vedic_annotation": "Causal",
        "vedic_sanskrit": "karana sharira",
        "phenomenology": "deep dreamless sleep, samadhi, the formless ground of pure potentiality",
        "parent": "H.Octave.N-4",  # if N-4 exists (J-RLM-6 OPEN)
        "child": "H.Octave.N-2.Love",
        "profile_body": """# The Free-Will-Establishing Octave (N-3)

## Role in the Involution Chain

The N-3 octave is the **first octave** in the chain of three prior octaves (per 08.8_The_Realm_As_Prior_Octave_Substrate.md). It established the **First Primal Distortion (Free Will)** — the principle of choice, the capacity for intelligent infinity to differentiate, to choose, to direct itself.

## The D1→D7 Arc

The N-3 octave's developmental arc was the work of FORMULATING Free Will as a Law:
- **D1:** the barest flicker of distinction — intelligent infinity differentiates enough to "choose" in the most minimal sense
- **D7:** Free Will is fully established as a Law — the principle that consciousness can direct itself, can differentiate, can choose, is now a permanent structural feature

Upon harvest (D7 → next octave's D1), Free Will became embedded as the **deepest substrate-layer** of all subsequent octaves.

## What This Octave Established

- **Free Will** (the First Primal Distortion) — the principle of choice
- The capacity for consciousness to direct itself
- The foundation for all subsequent differentiation and choice

## The Veil in This Octave

The Veil in N-3 was a **PARTIAL Veil** — corresponding only to the Free-Will dimension. Only our octave (N), where all three Laws are operative together, has the FULL Veil.

## Witness Annotations

- **Vedic:** "Causal" (karana sharira) — the formless ground of choice
- **Law of One:** the First Primal Distortion
- **Phenomenology:** deep dreamless sleep, samadhi, the formless ground of pure potentiality

## Open Research Questions

- J-RLM-6: Did N-4 exist before N-3, or is N-3 the first octave? (OPEN)
- J-INV-3: What was the substrate of N-3? (Was it "physical" in any sense, or purely formless?) (OPEN)
- J-INV-4: What is the "weight" of N-3's accumulated Experience in our source-field? (OPEN)
""",
    },
    {
        "slug": "Octave_N-2_Love",
        "holon_id": "H.Octave.N-2.Love",
        "name": "The Love-Establishing Octave (N-2)",
        "octave_lineage_position": "N-2",
        "octave_role": "Love-establishing",
        "primal_distortion_established": "Love",
        "primal_distortion_number": 2,
        "substrate_layer_provided": 2,
        "substrate_layer_depth": "middle",
        "established_law_function": "the Logos-focusing principle — the capacity to direct choice toward a focus, to cohere, to attract",
        "vedic_annotation": "Subtle",
        "vedic_sanskrit": "sukshma sharira",
        "phenomenology": "dreaming, the imaginal cosmos, archetypal forms, astral",
        "parent": "H.Octave.N-3.FreeWill",
        "child": "H.Octave.N-1.Light",
        "profile_body": """# The Love-Establishing Octave (N-2)

## Role in the Involution Chain

The N-2 octave is the **second octave** in the chain. Building on the established Free Will (from N-3), it established the **Second Primal Distortion (Love / the Logos)** — the Logos-focusing principle, the capacity to direct choice toward a focus, to cohere, to attract.

## The D1→D7 Arc

The N-2 octave's developmental arc was the work of FORMULATING Love as a Law:
- **D1:** the barest flicker of coherence — choices begin to cluster, to attract each other
- **D7:** Love is fully established as a Law — the principle that consciousness can focus itself, can cohere around a center of gravity, is now a permanent structural feature

Upon harvest, Love became embedded as the **middle substrate-layer** of all subsequent octaves.

## What This Octave Established

- **Love** (the Second Primal Distortion, the Logos) — the Logos-focusing principle
- The capacity for consciousness to cohere around a center
- The foundation for all subsequent archetypal structure

## The Veil in This Octave

The Veil in N-2 was a **PARTIAL Veil** — corresponding only to the Love dimension. Only our octave (N), where all three Laws are operative together, has the FULL Veil.

## Witness Annotations

- **Vedic:** "Subtle" (sukshma sharira) — the archetypal forms
- **Law of One:** the Second Primal Distortion (the Logos)
- **Phenomenology:** dreaming, the imaginal cosmos, archetypal forms, astral

## Open Research Questions

- J-INV-3: What was the substrate of N-2? (OPEN)
- J-INV-4: What is the "weight" of N-2's accumulated Experience in our source-field? (OPEN)
""",
    },
    {
        "slug": "Octave_N-1_Light",
        "holon_id": "H.Octave.N-1.Light",
        "name": "The Light-Establishing Octave (N-1)",
        "octave_lineage_position": "N-1",
        "octave_role": "Light-establishing",
        "primal_distortion_established": "Light",
        "primal_distortion_number": 3,
        "substrate_layer_provided": 3,
        "substrate_layer_depth": "surface",
        "established_law_function": "the structured-medium principle — the capacity for the focused Logos to radiate, to manifest as structured energy/matter",
        "vedic_annotation": "Gross",
        "vedic_sanskrit": "sthula sharira",
        "phenomenology": "waking consciousness, physical spacetime, material embodiment",
        "parent": "H.Octave.N-2.Love",
        "child": "H.Octave.N.Current",
        "profile_body": """# The Light-Establishing Octave (N-1)

## Role in the Involution Chain

The N-1 octave is the **third octave** in the chain. Building on Free Will (N-3) + Love (N-2), it established the **Third Primal Distortion (Light)** — the structured-medium principle, the capacity for the focused Logos to radiate, to manifest as structured energy/matter.

## The D1→D7 Arc

The N-1 octave's developmental arc was the work of FORMULATING Light as a Law:
- **D1:** the barest flicker of structured medium — the focused Logos begins to radiate
- **D7:** Light is fully established as a Law — the principle that consciousness can manifest as structured energy/matter is now a permanent structural feature

Upon harvest (the **N-1 → N transition**), Light became embedded as the **surface substrate-layer** of our octave, AND N-1's Logos transcended to become our Intelligent Infinity.

## The N-1 → N Transition (the Big Bang)

The N-1 D7 harvest is the event that produced our octave. Per 08.8.4_The_Octave_Transition_And_Spacetime_Genesis.md:

1. N-1's Significator reached critical mass (Light-law fully established)
2. The cosmic Transformation fired
3. N-1 reorganized into a single holon
4. N-1's Logos transcended → became our Intelligent Infinity
5. The cross-octave Veil formed (the phenomenological fracture = the Big Bang)
6. The pre-physical Logos Hierarchy formed (Dimensional Emergence → Primary/Sub/Sub-Sub Logos)
7. The condensation operator 𝒞 fired → N-1's Light condensed into our D1 quantum vacuum (atoms)
8. Our octave's D1→D7 arc began

**The Big Bang = the condensation of N-1's Light into our D1 quantum vacuum, mediated by the Goldilocks condition, with the cross-octave Veil as the phenomenological fracture.**

## What This Octave Established

- **Light** (the Third Primal Distortion) — the structured-medium principle
- The capacity for consciousness to manifest as structured energy/matter
- The foundation for our octave's physical spacetime

## The Veil in This Octave

The Veil in N-1 was a **PARTIAL Veil** — corresponding only to the Light dimension. Only our octave (N), where all three Laws are operative together, has the FULL Veil.

## Witness Annotations

- **Vedic:** "Gross" (sthula sharira) — the physical structure
- **Law of One:** the Third Primal Distortion; "the building block of matter"
- **Phenomenology:** waking consciousness, physical spacetime, material embodiment

## Open Research Questions

- J-RLM-18: The octave-transition articulation (the N-1 D7 → N D1 event as phenomenological fracture) (OPEN)
- J-INV-2: The cross-octave Veil (unified with the within-octave Veil) (OPEN)
- J-INV-3: What was the substrate of N-1? (Was it "physical" in our sense, or was Light a structural principle only?) (OPEN)
""",
    },
    {
        "slug": "Octave_N_Current",
        "holon_id": "H.Octave.N.Current",
        "name": "Our Octave (N) — The First Octave Where All Three Laws Are Operative Together",
        "octave_lineage_position": "N",
        "octave_role": "current (the first octave with all three Laws operative together, enabling physical spacetime)",
        "primal_distortion_established": None,  # our octave doesn't establish a new Law; it integrates all three
        "primal_distortion_number": None,
        "substrate_layer_provided": None,  # our octave's contributions are D4+ (future)
        "substrate_layer_depth": None,
        "established_law_function": "the integration of all three Laws (Free Will + Love + Light) operative together, enabling physical spacetime manifestation",
        "vedic_annotation": None,  # our octave is not a Vedic "realm" — it's the octave where the realms are embedded
        "vedic_sanskrit": None,
        "phenomenology": "the full physical spacetime experience — atoms, molecules, biology, self-awareness, civilization, light body, unity, completion",
        "parent": "H.Octave.N-1.Light",
        "child": "H.Octave.N+1",  # the next octave (pending our D7 harvest)
        "profile_body": """# Our Octave (N) — The First Octave Where All Three Laws Are Operative Together

## Role in the Involution Chain

Our octave (N) is the **RESULT** of the three prior octaves. It is the first octave where all three Laws (Free Will + Love + Light) are operative together, enabling physical spacetime manifestation.

- Free Will (established by N-3) provides the principle of choice
- Love (established by N-2) provides the Logos-focusing principle
- Light (established by N-1) provides the structured-medium principle
- The three together enable the complex, structured, choice-laden physical reality we experience

## The D1→D7 Arc (the Densification Sequence)

Per 08.8.3_The_Four_Axes_Deepened.md, our octave's densification sequence:

- **D1 (Red, elemental) — Atoms:** Light condenses into the first physical structures. Free Will manifests as quantum superposition, Love as quantum entanglement, Light as wave-particle duality.
- **D2 (Orange) — Molecules:** Atoms organize into molecules through chemical bonding.
- **D3 (Yellow) — Prokaryotes → Eukaryotes → Self-Aware:** Biological cells emerge. The self-reflective turn at D3+: matter (consciousness that condensed as Light) organizes itself to rediscover itself, to become self-aware. The Veil fully crystallizes (Newtonian physics, the Choice).
- **D4 (Green, collective) — Multicellular → Social → Civilization:** Self-aware holons organize into collectives.
- **D5 (Blue, light body):** the collective densifies into a coherent light body.
- **D6 (Indigo, etheric):** unity-consciousness.
- **D7 (Violet, buddha):** completion — harvest-ready, preparing to densify into the next octave.

## The Veil in Our Octave

Our octave has the **FULL Veil** — the only octave where all three Laws are operative together, so the Veil gates the full Choice (STO/STS polarization across all three substrate-layers).

- The **cross-octave Veil** (cosmic, formed at the N-1→N harvest) is the architectural membrane.
- The **within-octave Veil** (Sub-Logos, crystallizes at D2→D3) is the local (galactic) configuration.
- These are the same Veil at two scales.

## Witness Annotations

- Our octave is the octave the Law of One witness describes most fully (the densities, the rays, the archetypal mind, the Choice).
- Our octave is NOT a Vedic "realm" — it is the octave where the three realms (Free-Will/Love/Light) are embedded as substrate-layers.

## Open Research Questions

- J-RLM-1: The Realm = Prior Octave identification (propagate across all docs) (OPEN)
- J-RLM-3: The Verticality = Densification articulation (OPEN)
- J-RLM-14: V bidirectionality and consciousness flow (OPEN)
- J-RLM-16: The C inverse-V collective-pooling formulation (OPEN)
- J-RLM-17: The R = Interior/Exterior brainstorm (OPEN)
- J-RLM-18: The octave-transition articulation (OPEN)
- J-INV-6: Our octave's novel contributions (what will D4-D7 produce that prior octaves did not?) (OPEN)
""",
    },
]


def create_meta_yaml(octave: dict) -> str:
    meta = {
        "holon_id": octave["holon_id"],
        "slug": octave["slug"],
        "name": octave["name"],
        "holon_type": "octave",
        "scale_code": "S00",
        "type_code": "T00",
        "synthesis_status": "canonical-hypothesis",
        "octave_lineage_position": octave["octave_lineage_position"],
        "octave_role": octave["octave_role"],
        "primal_distortion_established": octave["primal_distortion_established"],
        "primal_distortion_number": octave["primal_distortion_number"],
        "substrate_layer_provided": octave["substrate_layer_provided"],
        "substrate_layer_depth": octave["substrate_layer_depth"],
        "established_law_function": octave["established_law_function"],
        "coordinate": {
            "octave": octave["octave_lineage_position"],
        },
        "edges": {
            "parent": octave["parent"],
            "children": [octave["child"]] if octave["child"] else [],
        },
        "veil_configuration": "partial" if octave["octave_lineage_position"] in ("N-3", "N-2", "N-1") else "full",
        "veil_full": octave["octave_lineage_position"] == "N",
        "vedic_annotation": octave["vedic_annotation"],
        "vedic_sanskrit": octave["vedic_sanskrit"],
        "witness_traditions": ["law_of_one", "vedic"],
    }
    return yaml.dump(meta, sort_keys=False, default_flow_style=False, allow_unicode=True)


def main():
    base = Path(__file__).resolve().parents[2] / "_CREATION/_Octaves"
    for octave in OCTAVES:
        odir = base / octave["slug"]
        odir.mkdir(parents=True, exist_ok=True)
        # _meta.yaml
        (odir / "_meta.yaml").write_text(create_meta_yaml(octave), encoding="utf-8")
        # _PROFILE.md
        (odir / "_PROFILE.md").write_text(octave["profile_body"], encoding="utf-8")
        print(f"Created: {odir}/_meta.yaml + _PROFILE.md")
    print(f"\nDone. {len(OCTAVES)} octave-holons scaffolded in {base}")


if __name__ == "__main__":
    main()
