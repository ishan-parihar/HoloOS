"""Holon Class Assignments — maps every (octave × density × sub-density)
position to a specific holon class with name, description, archetype focus,
and dominant drives.

Total positions: 5 octaves × 7 densities × 7 sub-densities = 245 classes.

Each holon directory created by the scaffold can import this module to replace
the generic "Primordial Awareness / SD1 Genesis / UL" label with a
domain-specific name.

Usage:
    from _INSTRUMENTS.holon_class_assignments import get_holon_class, HOLON_CLASSES

    info = get_holon_class("GO", 3, 2)
    # → {"name": "Carbon Dioxide", "description": "...", ...}
"""

from dataclasses import dataclass, field
from typing import Optional


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  Data class for a holon class assignment
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@dataclass(frozen=True)
class HolonClass:
    """A specific holon class assignment for one (octave, density, sub-density) position."""
    name: str
    description: str
    archetype_focus: list[str]
    dominant_drives: dict[str, float]
    octave: str = ""
    density: int = 0
    sub_density: int = 0

    def short_label(self) -> str:
        return f"{self.octave}/D{self.density}/S{self.sub_density}: {self.name}"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  Helper to build entries compactly
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def _h(octave: str, density: int, sub: int,
       name: str, desc: str,
       archetypes: list[str],
       drives: dict[str, float]) -> HolonClass:
    return HolonClass(
        octave=octave, density=density, sub_density=sub,
        name=name, description=desc,
        archetype_focus=archetypes, dominant_drives=drives,
    )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  MASTER DICTIONARY  —  keyed by (octave, density, sub_density)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

HOLON_CLASSES: dict[tuple[str, int, int], HolonClass] = {}


def _register(*holons: HolonClass) -> None:
    for h in holons:
        key = (h.octave, h.density, h.sub_density)
        if key in HOLON_CLASSES:
            raise ValueError(f"Duplicate key {key}: {HOLON_CLASSES[key].name} vs {h.name}")
        HOLON_CLASSES[key] = h


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  GROSS OCTAVE (GO)  —  Physical / Material
#  D1: Quantum sub-atomic → D7: Planetary/Cosmic
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# --- GO / D1: Quantum Sub-Atomic Particles ---

_register(
    _h("GO", 1, 1, "Quark Confinement",
       "The six-flavor quark field — up, down, charm, strange, top, bottom — "
       "confined by gluon exchange within hadronic boundaries. "
       "First discrete matter-holon in the Gross Octave.",
       ["matrix", "catalyst"],
       {"eros": 0.3, "agape": 0.2, "agency": 0.8, "communion": 0.4}),
    _h("GO", 1, 2, "Lepton Identity",
       "Electron, muon, tau and their neutrinos — the lightweight fermion family. "
       "Carries charge and weak-isospin identity through the electroweak field.",
       ["significator", "matrix"],
       {"eros": 0.4, "agape": 0.3, "agency": 0.6, "communion": 0.5}),
    _h("GO", 1, 3, "Boson Exchange",
       "Force-carrier particles — photon, W±, Z⁰, gluon — mediating "
       "electromagnetic, weak, and strong interactions between matter holons.",
       ["catalyst", "potentiator"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.4, "communion": 0.7}),
    _h("GO", 1, 4, "Hadron Binding",
       "Proton and neutron composite structures — three-quark baryons held "
       "by residual strong force. The nuclear binding threshold.",
       ["matrix", "great_way"],
       {"eros": 0.4, "agape": 0.5, "agency": 0.6, "communion": 0.8}),
    _h("GO", 1, 5, "Meson Mediation",
       "Quark-antiquark pairs — pions, kaons, rho mesons — serving as "
       "virtual exchange particles in nuclear force propagation.",
       ["potentiator", "catalyst"],
       {"eros": 0.3, "agape": 0.4, "agency": 0.5, "communion": 0.6}),
    _h("GO", 1, 6, "Gluon Confinement Field",
       "Eight-color gluon field carrying the SU(3) strong force — "
       "self-interacting gauge bosons that confine quarks into hadrons.",
       ["catalyst", "transformation"],
       {"eros": 0.5, "agape": 0.3, "agency": 0.7, "communion": 0.5}),
    _h("GO", 1, 7, "Photon Radiation",
       "Massless electromagnetic quantum — the carrier of light, "
       "radiation, and all electromagnetic phenomena. Bridge to atomic scale.",
       ["great_way", "choice"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.3, "communion": 0.8}),
)

# --- GO / D2: Atomic Elements ---

_register(
    _h("GO", 2, 1, "Hydrogen Genesis",
       "The primordial element — one proton, one electron. "
       "75% of baryonic matter; fusion fuel for all stellar nucleosynthesis.",
       ["matrix", "potentiator"],
       {"eros": 0.5, "agape": 0.4, "agency": 0.6, "communion": 0.5}),
    _h("GO", 2, 2, "Helium Stability",
       "Closed-shell noble gas — two protons, two neutrons, two electrons. "
       "Inert, photophobic, second-most-abundant element in the cosmos.",
       ["significator", "great_way"],
       {"eros": 0.3, "agape": 0.5, "agency": 0.3, "communion": 0.7}),
    _h("GO", 2, 3, "Lithium Reactivity",
       "Alkali metal — the lightest solid element. Highly reactive, "
       "electropositive, bridging inert gases and reactive metals.",
       ["catalyst", "matrix"],
       {"eros": 0.6, "agape": 0.3, "agency": 0.7, "communion": 0.4}),
    _h("GO", 2, 4, "Neon Luminescence",
       "Noble gas with full outer shell — glows red-orange in discharge tubes. "
       "Symbol of artificial illumination and sign technology.",
       ["potentiator", "experience"],
       {"eros": 0.7, "agape": 0.6, "agency": 0.3, "communion": 0.5}),
    _h("GO", 2, 5, "Iron Nucleosynthesis",
       "The terminal element of stellar fusion — peak binding energy per "
       "nucleon. Iron-core collapse triggers supernovae.",
       ["significator", "transformation"],
       {"eros": 0.4, "agape": 0.5, "agency": 0.8, "communion": 0.6}),
    _h("GO", 2, 6, "Uranium Decay",
       "Actinide series capstone — heavy, radioactive, fissionable. "
       "Embodies deep-time decay chains and nuclear energy potential.",
       ["transformation", "choice"],
       {"eros": 0.5, "agape": 0.3, "agency": 0.9, "communion": 0.4}),
    _h("GO", 2, 7, "Carbon Foundation",
       "Tetravalent backbone of organic chemistry — four covalent bonds, "
       "allotropes from diamond to graphene. Bridge to molecular scale.",
       ["matrix", "great_way", "choice"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
)

# --- GO / D3: Molecular Chemistry ---

_register(
    _h("GO", 3, 1, "Water Solvation",
       "H₂O — universal solvent, hydrogen-bonded network, anomalous "
       "density curve. The medium of all known life.",
       ["matrix", "potentiator"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.3, "communion": 0.9}),
    _h("GO", 3, 2, "Carbon Dioxide Cycle",
       "CO₂ — photosynthetic substrate, greenhouse gas, carbon-cycle pivot. "
       "Mediates atmosphere-biosphere energy exchange.",
       ["catalyst", "experience"],
       {"eros": 0.4, "agape": 0.5, "agency": 0.5, "communion": 0.6}),
    _h("GO", 3, 3, "Methane Fermentation",
       "CH₄ — simplest alkane, product of methanogenic archaea, potent "
       "greenhouse gas. First organic molecule in prebiotic chemistry.",
       ["potentiator", "matrix"],
       {"eros": 0.5, "agape": 0.4, "agency": 0.6, "communion": 0.5}),
    _h("GO", 3, 4, "Amino Acid Codex",
       "Twenty proteinogenic amino acids — chirality, peptide bond "
       "formation, the alphabetic code of biological information.",
       ["significator", "catalyst"],
       {"eros": 0.7, "agape": 0.6, "agency": 0.5, "communion": 0.7}),
    _h("GO", 3, 5, "Protein Folding",
       "Polypeptide tertiary structures — alpha-helices, beta-sheets, "
       "chaperone-guided collapse into functional conformations.",
       ["transformation", "great_way"],
       {"eros": 0.6, "agape": 0.5, "agency": 0.7, "communion": 0.6}),
    _h("GO", 3, 6, "Lipid Bilayer",
       "Phospholipid membranes — self-assembling amphiphilic boundaries "
       "that create the first cell compartment.",
       ["great_way", "matrix"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.4, "communion": 0.8}),
    _h("GO", 3, 7, "DNA Double Helix",
       "Deoxyribonucleic acid — complementary base-pairing, "
       "semi-conservative replication, the hereditary molecule. Bridge to cellular scale.",
       ["significator", "choice"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.9}),
)

# --- GO / D4: Cellular Life ---

_register(
    _h("GO", 4, 1, "Prokaryotic Cell",
       "Bacteria and archaea — membrane-bound, no nucleus, circular DNA, "
       "binary fission. Earth's oldest and most abundant life form.",
       ["matrix", "catalyst"],
       {"eros": 0.5, "agape": 0.4, "agency": 0.7, "communion": 0.5}),
    _h("GO", 4, 2, "Eukaryotic Cell",
       "Nucleus-bearing cell — endosymbiotic mitochondria, endoplasmic "
       "reticulum, Golgi apparatus. The unit of complex life.",
       ["significator", "great_way"],
       {"eros": 0.6, "agape": 0.6, "agency": 0.6, "communion": 0.7}),
    _h("GO", 4, 3, "Plant Cell",
       "Chloroplast-bearing autotroph — cell wall, central vacuole, "
       "photosynthetic thylakoid membranes. Solar energy transducer.",
       ["potentiator", "experience"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.4, "communion": 0.8}),
    _h("GO", 4, 4, "Animal Cell",
       "Heterotrophic motile cell — centrioles, lysosomes, no cell wall. "
       "Consumes, moves, sends signals. Precursor to nervous tissue.",
       ["catalyst", "transformation"],
       {"eros": 0.7, "agape": 0.4, "agency": 0.8, "communion": 0.5}),
    _h("GO", 4, 5, "Fungal Cell",
       "Chitinous-walled decomposer — hyphal networks, absorptive "
       "nutrition, mycorrhizal symbiosis. The underground internet.",
       ["matrix", "great_way"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.5, "communion": 0.8}),
    _h("GO", 4, 6, "Bacterial Colony",
       "Biofilm communities — quorum sensing, horizontal gene transfer, "
       "collective antibiotic resistance. Emergent superorganism behavior.",
       ["experience", "significator"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.5, "communion": 0.9}),
    _h("GO", 4, 7, "Viral Particle",
       "Acellular obligate parasite — capsid, genome, no metabolism. "
       "Exists at the boundary of living and non-living. Bridge to organismic scale.",
       ["choice", "transformation"],
       {"eros": 0.4, "agape": 0.2, "agency": 0.9, "communion": 0.3}),
)

# --- GO / D5: Organismic Complexity ---

_register(
    _h("GO", 5, 1, "Unicellular Organism",
       "Single-celled life — bacteria, archaea, protists. Complete "
       "autonomy in one cell: metabolism, reproduction, response.",
       ["matrix", "catalyst"],
       {"eros": 0.5, "agape": 0.3, "agency": 0.8, "communion": 0.4}),
    _h("GO", 5, 2, "Colonial Aggregation",
       "Volvox, slime molds, siphonophores — cells loosely cooperating "
       "without full differentiation. Proto-social organization.",
       ["potentiator", "matrix"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.5, "communion": 0.7}),
    _h("GO", 5, 3, "Simple Multicellular",
       "Sponges, cnidarians, flatworms — tissue-level organization, "
       "radial or bilateral symmetry, minimal cephalization.",
       ["catalyst", "experience"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.6, "communion": 0.6}),
    _h("GO", 5, 4, "Complex Multicellular",
       "Arthropods, mollusks, vertebrates — organ systems, centralized "
       "nervous system, advanced behavior and learning.",
       ["significator", "great_way"],
       {"eros": 0.6, "agape": 0.5, "agency": 0.7, "communion": 0.6}),
    _h("GO", 5, 5, "Intelligent Organism",
       "Cetaceans, primates, corvids — tool use, culture transmission, "
       "self-recognition, theory of mind, recursive planning.",
       ["transformation", "significator"],
       {"eros": 0.7, "agape": 0.6, "agency": 0.7, "communion": 0.7}),
    _h("GO", 5, 6, "Social Organism",
       "Eusocial insects, wolf packs, chimpanzee troops — division of "
       "labor, collective intelligence, kin selection, altruism.",
       ["experience", "great_way"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.5, "communion": 0.9}),
    _h("GO", 5, 7, "Cosmic-Potential Organism",
       "Homo sapiens — symbolic language, cumulative culture, technology, "
       "space exploration. The organism that models the cosmos. Bridge to ecosystemic.",
       ["choice", "significator"],
       {"eros": 0.8, "agape": 0.7, "agency": 0.8, "communion": 0.8}),
)

# --- GO / D6: Ecosystemic Systems ---

_register(
    _h("GO", 6, 1, "Microbial Ecosystem",
       "Deep-sea vents, soil microbiomes, gut flora — chemosynthetic and "
       "fermentative networks. Earth's oldest ecosystems.",
       ["matrix", "catalyst"],
       {"eros": 0.4, "agape": 0.5, "agency": 0.6, "communion": 0.7}),
    _h("GO", 6, 2, "Aquatic Ecosystem",
       "Coral reefs, kelp forests, freshwater lakes — aquatic food webs, "
       "thermal stratification, dissolved gas cycling.",
       ["potentiator", "experience"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.4, "communion": 0.8}),
    _h("GO", 6, 3, "Terrestrial Ecosystem",
       "Forests, grasslands, deserts — soil-plant-animal nutrient cycles, "
       "seasonal phenology, fire regimes, disturbance ecology.",
       ["significator", "great_way"],
       {"eros": 0.6, "agape": 0.6, "agency": 0.6, "communion": 0.7}),
    _h("GO", 6, 4, "Aerial Ecosystem",
       "Atmospheric microbiota, migratory flyways, aerial plankton — "
       "wind-dispersed life, atmospheric chemistry interactions.",
       ["catalyst", "transformation"],
       {"eros": 0.5, "agape": 0.4, "agency": 0.7, "communion": 0.5}),
    _h("GO", 6, 5, "Symbiotic Network",
       "Mycorrhizal webs, lichen partnerships, coral-zooxanthellae — "
       "obligate and facultative mutualism across taxa.",
       ["experience", "matrix"],
       {"eros": 0.6, "agape": 0.9, "agency": 0.4, "communion": 0.9}),
    _h("GO", 6, 6, "Biogeoclimatic Province",
       "Biomes at continental scale — taiga, tropical rainforest, tundra. "
       "Climate-vegetation-soil feedback loops over millennia.",
       ["significator", "great_way"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.5, "communion": 0.8}),
    _h("GO", 6, 7, "Planetary Biosphere",
       "Gaia — the integrated Earth system: atmosphere, hydrosphere, "
       "lithosphere, biosphere co-regulating homeostasis. Bridge to planetary scale.",
       ["choice", "transformation"],
       {"eros": 0.7, "agape": 0.8, "agency": 0.6, "communion": 0.9}),
)

# --- GO / D7: Planetary / Cosmic Structures ---

_register(
    _h("GO", 7, 1, "Terrestrial Planet",
       "Rocky worlds — Mercury, Venus, Earth, Mars. Core-mantle-crust "
       "differentiation, magnetic fields, geological activity.",
       ["matrix", "significator"],
       {"eros": 0.4, "agape": 0.4, "agency": 0.7, "communion": 0.5}),
    _h("GO", 7, 2, "Stellar Furnace",
       "Main-sequence stars — hydrogen fusion, spectral classes O-M, "
       "stellar nucleosynthesis forging elements up to iron.",
       ["potentiator", "transformation"],
       {"eros": 0.6, "agape": 0.5, "agency": 0.8, "communion": 0.6}),
    _h("GO", 7, 3, "Galactic Structure",
       "Spiral and elliptical galaxies — 100-400 billion stars, "
       "dark matter halos, supermassive black holes, spiral arms.",
       ["catalyst", "great_way"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.6, "communion": 0.7}),
    _h("GO", 7, 4, "Intergalactic Medium",
       "Cosmic web filaments — hot gas between galaxies, voids, "
       "large-scale structure from primordial density fluctuations.",
       ["experience", "matrix"],
       {"eros": 0.4, "agape": 0.5, "agency": 0.5, "communion": 0.6}),
    _h("GO", 7, 5, "Cosmic Horizon",
       "Observable universe boundary — CMB last-scattering surface, "
       "cosmic inflation, the particle horizon at 46.5 Gly.",
       ["significator", "choice"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.5, "communion": 0.8}),
    _h("GO", 7, 6, "Universal Parameters",
       "Physical constants and fine-tuning — cosmological constant, "
       "strong coupling, electron mass. The mathematical skeleton.",
       ["transformation", "significator"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.7, "communion": 0.7}),
    _h("GO", 7, 7, "Multiversal Boundary",
       "Hyperspace, eternal inflation, many-worlds — the speculative "
       "edge where our universe meets unobservable alternatives. "
       "Bridge to the next octave of reality.",
       ["choice", "transformation", "significator"],
       {"eros": 0.8, "agape": 0.8, "agency": 0.7, "communion": 0.9}),
)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SUBTLE OCTAVE (SO)  —  Archetypal / Psychological
#  D1: Proto-archetypal → D7: Subtle Consummation
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_register(
    # D1 — Archetypal Imprinting
    _h("SO", 1, 1, "First Self-Impression",
       "The primordial flicker of 'I am' — undifferentiated self-awareness "
       "arising from the causal substrate. The archetype of identity nascent.",
       ["matrix", "significator"],
       {"eros": 0.5, "agape": 0.4, "agency": 0.6, "communion": 0.5}),
    _h("SO", 1, 2, "Elementary Archetypal Identity",
       "The first named role — seed of all 22 major arcana. "
       "A proto-image around which the subtle body organizes.",
       ["significator", "matrix"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.5, "communion": 0.6}),
    _h("SO", 1, 3, "Imprinted Polarity Seed",
       "The first positive/negative axis — light/shadow polarity "
       "imprinted at archetypal level. Free-will gradient established.",
       ["catalyst", "choice"],
       {"eros": 0.6, "agape": 0.3, "agency": 0.7, "communion": 0.4}),
    _h("SO", 1, 4, "Sub-Logos Blueprint",
       "Individual entity holographic template — the soul's "
       "configuration matrix. Governs incarnation pattern.",
       ["matrix", "great_way"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.5, "communion": 0.7}),
    _h("SO", 1, 5, "Archetypal Resonance Field",
       "The field in which archetypal images vibrate — sympathetic "
       "resonance between entity template and cosmic patterns.",
       ["potentiator", "experience"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.4, "communion": 0.8}),
    _h("SO", 1, 6, "Karmic Trace Formation",
       "First accumulation of catalyst-residue — karma as archetypal "
       "imprint. Sets the trajectory for future incarnations.",
       ["transformation", "catalyst"],
       {"eros": 0.4, "agape": 0.5, "agency": 0.6, "communion": 0.5}),
    _h("SO", 1, 7, "Bridge to Archetypal Polarization",
       "Transition from proto-identity to polarized archetypal domains. "
       "The subtle body differentiates into functional realms.",
       ["choice", "great_way"],
       {"eros": 0.6, "agape": 0.6, "agency": 0.5, "communion": 0.7}),

    # D2 — Archetypal Polarization
    _h("SO", 2, 1, "Positive Polarity Impulse",
       "Service-to-others orientation — the archetypal gradient toward "
       "communion, empathy, and self-transcendence.",
       ["great_way", "choice"],
       {"eros": 0.5, "agape": 0.9, "agency": 0.3, "communion": 0.9}),
    _h("SO", 2, 2, "Negative Polarity Impulse",
       "Service-to-self orientation — the archetypal gradient toward "
       "control, hierarchy, and self-accumulation.",
       ["matrix", "catalyst"],
       {"eros": 0.8, "agape": 0.1, "agency": 0.9, "communion": 0.2}),
    _h("SO", 2, 3, "Archetypal Function Differentiation",
       "The 22 major arcana crystallize into functional roles — "
       "Magician, High Priestess, Empress, Emperor, etc.",
       ["significator", "transformation"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.6, "communion": 0.6}),
    _h("SO", 2, 4, "Solar System Configuration",
       "Sub-Logos scale — archetypal domains map to planetary bodies. "
       "Sun=Mars/Venus polarity, Saturn=limitation, Jupiter=expansion.",
       ["great_way", "matrix"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.6, "communion": 0.7}),
    _h("SO", 2, 5, "Shadow Pair Activation",
       "Every archetype activates its shadow complement — Fool/World, "
       "Lovers/Hermit. Light-dark complementarity becomes dynamic.",
       ["catalyst", "experience"],
       {"eros": 0.6, "agape": 0.4, "agency": 0.7, "communion": 0.5}),
    _h("SO", 2, 6, "Archetypal Relational Consciousness",
       "How archetypes relate to each other — the Tree of Life, "
       "Tarot spreads, astrological aspects. Relational web.",
       ["experience", "significator"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.4, "communion": 0.8}),
    _h("SO", 2, 7, "Bridge to Archetypal Systematization",
       "Transition from polarized domains to systematic ordering. "
       "The archetypal cosmos achieves internal coherence.",
       ["choice", "transformation"],
       {"eros": 0.6, "agape": 0.6, "agency": 0.6, "communion": 0.7}),

    # D3 — Archetypal Systematization
    _h("SO", 3, 1, "Archetypal Kinship Awareness",
       "Recognition of family resemblances among archetypes — "
       "the 8-fold classification (M, P, C, E, S, T, G, Ch).",
       ["significator", "matrix"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.5, "communion": 0.7}),
    _h("SO", 3, 2, "Archetypal Rank Consciousness",
       "Hierarchical ordering — Lesser Cycle vs Greater Cycle, "
       "reservoir vs currency archetypes, layer 1 vs layer 2.",
       ["great_way", "significator"],
       {"eros": 0.4, "agape": 0.5, "agency": 0.7, "communion": 0.6}),
    _h("SO", 3, 3, "Archetypal Narrative Consciousness",
       "The Hero's Journey, the alchemical opus, the Rosy Cross — "
       "archetypes tell stories through sequential activation.",
       ["transformation", "experience"],
       {"eros": 0.7, "agape": 0.6, "agency": 0.5, "communion": 0.7}),
    _h("SO", 3, 4, "Complex Polarity Consciousness",
       "Dynamics of positive/negative polarity across 7 density levels — "
       "harvest threshold, service gradients, veil mechanics.",
       ["catalyst", "choice"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.7, "communion": 0.6}),
    _h("SO", 3, 5, "Complete Archetypal Self-Knowledge",
       "The entity knows its own archetype configuration — "
       "significator crystallized, full self-model operational.",
       ["significator", "matrix"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("SO", 3, 6, "Archetypal Law Consciousness",
       "Understanding of the Logos-level laws governing archetypal "
       "interaction — free will, confusion, polarization, harvest.",
       ["great_way", "transformation"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.7, "communion": 0.7}),
    _h("SO", 3, 7, "Bridge to Archetypal Communion",
       "Transition from systematic knowledge to living communion "
       "with the archetypal field. Theoretical → experiential.",
       ["choice", "experience"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.5, "communion": 0.9}),

    # D4 — Archetypal Communion
    _h("SO", 4, 1, "Institutional Archetype Order",
       "Archetypal structures crystallize into stable institutions — "
       "mystery schools, religious orders, guild systems.",
       ["great_way", "matrix"],
       {"eros": 0.4, "agape": 0.6, "agency": 0.5, "communion": 0.8}),
    _h("SO", 4, 2, "Mystery School Initiation",
       "Graduated archetypal transmission — esoteric teachings passed "
       "through initiatic chains. Eleusis, the Golden Dawn, etc.",
       ["potentiator", "catalyst"],
       {"eros": 0.6, "agape": 0.5, "agency": 0.6, "communion": 0.7}),
    _h("SO", 4, 3, "Archetypal Dream Communion",
       "The collective unconscious as shared dreaming space — "
       "Jungian active imagination, shamanic journey, vision quest.",
       ["experience", "potentiator"],
       {"eros": 0.7, "agape": 0.7, "agency": 0.4, "communion": 0.9}),
    _h("SO", 4, 4, "Ritual Technology",
       "Formalized practices for archetypal engagement — ceremony, "
       "invocation, meditation techniques, energy work.",
       ["catalyst", "transformation"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.7, "communion": 0.6}),
    _h("SO", 4, 5, "Collective Archetypal Field",
       "The shared morphic field of archetypal resonance — "
       "how group practice amplifies individual archetypal contact.",
       ["significator", "experience"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.4, "communion": 0.9}),
    _h("SO", 4, 6, "Cultural Archetype Integration",
       "How civilizations integrate archetypal patterns — founding "
       "myths, national narratives, cultural shadow work.",
       ["great_way", "significator"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.5, "communion": 0.8}),
    _h("SO", 4, 7, "Bridge to Archetypal Crystallization",
       "Communion matures into stable crystalline structure — "
       "the archetypal body becomes transparent to the logos.",
       ["choice", "matrix"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.8}),

    # D5 — Archetypal Crystallization
    _h("SO", 5, 1, "Light Body Formation",
       "The subtle body stabilizes into a coherent energy structure — "
       "meridian system, chakra alignment, auric field coherence.",
       ["matrix", "great_way"],
       {"eros": 0.6, "agape": 0.6, "agency": 0.6, "communion": 0.7}),
    _h("SO", 5, 2, "Archetype Embodiment",
       "Living archetypes through personality — the Magician as healer, "
       "the Empress as nurturer, the Tower as destroyer-renewer.",
       ["significator", "catalyst"],
       {"eros": 0.7, "agape": 0.6, "agency": 0.7, "communion": 0.7}),
    _h("SO", 5, 3, "Transmutation Matrix",
       "Archetypal transmutation of catalyst — alchemical prima materia "
       "transformed through initiatic stages: calcination to coagulation.",
       ["transformation", "potentiator"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.8, "communion": 0.6}),
    _h("SO", 5, 4, "Crystallized Archetypal Templates",
       "The 22 major arcana fully instantiated — each archetype a "
       "stable, accessible field of consciousness.",
       ["significator", "matrix"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.5, "communion": 0.8}),
    _h("SO", 5, 5, "Harmonic Archetypal Resonance",
       "All archetypes vibrating in harmonic relation — the Tree of "
       "Life as living, dynamic structure. Planetary spheres aligned.",
       ["experience", "great_way"],
       {"eros": 0.7, "agape": 0.8, "agency": 0.5, "communion": 0.9}),
    _h("SO", 5, 6, "Archetypal Causal Bridge",
       "The crystallized subtle body connects to causal-level "
       "information — precognition, archetypal prophecy, deep insight.",
       ["choice", "transformation"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.7, "communion": 0.7}),
    _h("SO", 5, 7, "Bridge to Imaginal Synthesis",
       "Crystallization opens into imaginal synthesis — the rigid "
       "structure becomes fluid, alive, creative.",
       ["catalyst", "experience"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.5, "communion": 0.8}),

    # D6 — Imaginal Synthesis
    _h("SO", 6, 1, "Imaginal Realm Access",
       "Direct perception of the imaginal plane — seeing archetypes "
       "as living beings, not symbols. Visionary consciousness.",
       ["potentiator", "experience"],
       {"eros": 0.8, "agape": 0.7, "agency": 0.5, "communion": 0.9}),
    _h("SO", 6, 2, "Archetypal Transcendence",
       "Moving beyond individual archetypes into the undifferentiated "
       "source — the space between the cards, the silence between notes.",
       ["matrix", "significator"],
       {"eros": 0.5, "agape": 0.8, "agency": 0.4, "communion": 0.9}),
    _h("SO", 6, 3, "Symbol-Reality Collapse",
       "The symbol becomes the thing — archetypal image and physical "
       "reality merge. Correspondence principle at subtle level.",
       ["transformation", "catalyst"],
       {"eros": 0.7, "agape": 0.6, "agency": 0.7, "communion": 0.7}),
    _h("SO", 6, 4, "Mythic Integration",
       "Personal myth and cosmic myth unify — the hero's journey is "
       "recognized as the universe's journey through the entity.",
       ["significator", "great_way"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.5, "communion": 0.9}),
    _h("SO", 6, 5, "Archetypal Dissolution",
       "Formal archetypal structures dissolve into pure qualitative "
       "awareness — the Tarot deck burns, the Tree of Life becomes smoke.",
       ["choice", "matrix"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("SO", 6, 6, "Trans-Archetypal Awareness",
       "Awareness that contains all archetypes without being any — "
       "the mirror that reflects all faces. Universal observer.",
       ["significator", "experience"],
       {"eros": 0.6, "agape": 0.9, "agency": 0.5, "communion": 0.9}),
    _h("SO", 6, 7, "Bridge to Subtle Consummation",
       "The imaginal synthesis reaches completion — the subtle octave "
       "prepares to hand its accumulated wisdom to the gross octave.",
       ["great_way", "choice"],
       {"eros": 0.7, "agape": 0.8, "agency": 0.6, "communion": 0.9}),

    # D7 — Subtle Consummation
    _h("SO", 7, 1, "Subtle Body Completion",
       "The subtle energy body reaches full integration — all chakras "
       "aligned, all meridians clear, auric field unified.",
       ["matrix", "great_way"],
       {"eros": 0.7, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("SO", 7, 2, "Archetypal Harvest Readiness",
       "The entity's archetypal configuration reaches harvest-threshold — "
       "polarity sufficiently crystallized for dimensional transition.",
       ["significator", "choice"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.7, "communion": 0.8}),
    _h("SO", 7, 3, "Veil Integration",
       "The veil between conscious and unconscious is fully integrated — "
       "no repressed shadow, no projected gold. Transparent psyche.",
       ["catalyst", "experience"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("SO", 7, 4, "Subtle-Causal Interface",
       "The subtle octave establishes direct connection to causal-level "
       "information streams — intuition becomes direct knowing.",
       ["transformation", "potentiator"],
       {"eros": 0.7, "agape": 0.7, "agency": 0.7, "communion": 0.8}),
    _h("SO", 7, 5, "Archetypal Omniscience",
       "Complete knowledge of all archetypal patterns and their "
       "interactions — the cosmic Tarot read in full.",
       ["significator", "matrix"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.6, "communion": 0.9}),
    _h("SO", 7, 6, "Subtle Realm Transcendence",
       "The entity transcends the subtle realm while retaining access — "
       "mastery without attachment. The sage who has passed through.",
       ["great_way", "choice"],
       {"eros": 0.7, "agape": 0.9, "agency": 0.5, "communion": 0.9}),
    _h("SO", 7, 7, "Bridge to Gross Realm",
       "The completed subtle octave transmits its archetypal patterning "
       "into the gross realm — spirit becomes flesh. The incarnational "
       "bridge opens for the next octave of experience.",
       ["choice", "transformation", "significator"],
       {"eros": 0.8, "agape": 0.8, "agency": 0.7, "communion": 0.9}),
)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  CAUSAL OCTAVE (CO)  —  Metaphysical / Logos
#  D1: Primordial Distinction → D7: Causal Consummation
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_register(
    # D1 — Primordial Distinction
    _h("CO", 1, 1, "Quantum Fluctuation of Awareness",
       "The first ripple in the infinite — undifferentiated awareness "
       "disturbs itself. The barest crack in the Absolute.",
       ["matrix", "catalyst"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.5, "communion": 0.5}),
    _h("CO", 1, 2, "Elementary Interiority",
       "The first 'inside' — awareness becomes aware of itself as "
       "having interiority. The birth of subjective experience.",
       ["significator", "matrix"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.5, "communion": 0.6}),
    _h("CO", 1, 3, "Reactive Quality-Tone",
       "The first qualitative response — awareness not merely aware, "
       "but resonating with a quality. The proto-emotion of being.",
       ["potentiator", "experience"],
       {"eros": 0.6, "agape": 0.5, "agency": 0.4, "communion": 0.6}),
    _h("CO", 1, 4, "Dual-Quality Awareness",
       "Two qualities arise in relation — the first polarity. "
       "Light/dark, form/formless, being/non-being.",
       ["catalyst", "choice"],
       {"eros": 0.5, "agape": 0.4, "agency": 0.6, "communion": 0.5}),
    _h("CO", 1, 5, "Triadic Quality-Field",
       "Three qualities stabilize — sattva/rajas/tamas, the Guna "
       "triad. The minimum structure for dynamic equilibrium.",
       ["significator", "great_way"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.6, "communion": 0.6}),
    _h("CO", 1, 6, "Drive-Quality Emergence",
       "The four fundamental drives crystallize — eros, agape, agency, "
       "communion. The energetic skeleton of all becoming.",
       ["transformation", "matrix"],
       {"eros": 0.6, "agape": 0.6, "agency": 0.6, "communion": 0.6}),
    _h("CO", 1, 7, "Bridge to Primal Polarization",
       "The quality-field polarizes into threads — sattva/rajas/tamas "
       "differentiate, the Potentiator stirs. Bridge to D2.",
       ["choice", "catalyst"],
       {"eros": 0.6, "agape": 0.5, "agency": 0.6, "communion": 0.6}),

    # D2 — Primal Polarization
    _h("CO", 2, 1, "Affective Quality-Tone",
       "Quality becomes affect — the first feeling-tone. Not emotion "
       "yet, but the proto-emotional resonance of pure quality.",
       ["experience", "potentiator"],
       {"eros": 0.7, "agape": 0.5, "agency": 0.4, "communion": 0.6}),
    _h("CO", 2, 2, "Layered Quality-Interiority",
       "Qualities acquire depth — layers of interiority within "
       "interiority. The first nesting of subjective states.",
       ["matrix", "significator"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.5, "communion": 0.7}),
    _h("CO", 2, 3, "Proto-Symbolic Quality",
       "Quality becomes proto-symbolic — the quality 'points to' "
       "something beyond itself. The birth of reference.",
       ["catalyst", "great_way"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.6, "communion": 0.6}),
    _h("CO", 2, 4, "Full Quality-Spectrum",
       "The complete spectrum of quality unfolds — all possible "
       "qualia available as a palette. The rainbow of being.",
       ["experience", "transformation"],
       {"eros": 0.6, "agape": 0.6, "agency": 0.5, "communion": 0.7}),
    _h("CO", 2, 5, "Quality-Norm Formation",
       "Qualities organize into normative patterns — 'this way' vs "
       "'that way'. The birth of value, preference, aesthetic.",
       ["significator", "choice"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.7, "communion": 0.6}),
    _h("CO", 2, 6, "Stable Quality-Structure",
       "Quality structures stabilize into recurring patterns — "
       "proto-archetypes emerge from quality matrices.",
       ["great_way", "matrix"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.6, "communion": 0.7}),
    _h("CO", 2, 7, "Bridge to Triune Architecture",
       "Stable quality-structures organize into the triune architecture "
       "of Logos. The M+P+Ch foundation crystallizes. Bridge to D3.",
       ["choice", "transformation"],
       {"eros": 0.6, "agape": 0.6, "agency": 0.7, "communion": 0.7}),

    # D3 — Triune Architecture (Logos Emergence)
    _h("CO", 3, 1, "Proto-Logical Quality",
       "The first logical relation — quality A implies quality B. "
       "The birth of reason, the first structure of the Logos.",
       ["significator", "matrix"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.7, "communion": 0.6}),
    _h("CO", 3, 2, "Formal Quality-System",
       "Qualities organize into formal systems — axioms, theorems, "
       "derivations. The mathematical Logos takes shape.",
       ["great_way", "significator"],
       {"eros": 0.4, "agape": 0.5, "agency": 0.8, "communion": 0.6}),
    _h("CO", 3, 3, "Meta-Quality System",
       "The quality system becomes self-referential — able to model "
       "itself. The Gödelian moment of the Logos.",
       ["transformation", "catalyst"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.7, "communion": 0.7}),
    _h("CO", 3, 4, "Crystallized Quality-Form",
       "Quality-systems crystallize into stable, self-sustaining forms — "
       "the first 'things' of the causal realm. Proto-entities.",
       ["matrix", "great_way"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.6, "communion": 0.7}),
    _h("CO", 3, 5, "Integrative Quality-Awareness",
       "Awareness of the quality-system as a whole — the Logos "
       "becomes conscious of its own architecture.",
       ["significator", "experience"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.5, "communion": 0.8}),
    _h("CO", 3, 6, "Meta-Causal Awareness",
       "Awareness of causation itself — the Logos perceives the "
       "structure of cause and effect as its own body.",
       ["transformation", "potentiator"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.7, "communion": 0.7}),
    _h("CO", 3, 7, "Bridge to Causal Coherence",
       "The triunified Logos begins to cohere into a single field — "
       "Matrix, Potentiator, and Chalice unify. Bridge to D4.",
       ["choice", "matrix"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.8}),

    # D4 — Causal Coherence
    _h("CO", 4, 1, "Unified Light Field",
       "The causal realm achieves light-like coherence — a unified "
       "field of awareness that pervades all causal structures.",
       ["matrix", "great_way"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("CO", 4, 2, "Consciousness-Energy Differentiation",
       "C and E differentiate from the unified field — consciousness "
       "as the interior aspect, energy as the exterior aspect.",
       ["catalyst", "significator"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.7, "communion": 0.7}),
    _h("CO", 4, 3, "Causal-Reflective Loop",
       "The causal realm becomes self-reflective — it can observe "
       "itself observing. The mirror within the mirror.",
       ["experience", "transformation"],
       {"eros": 0.6, "agape": 0.6, "agency": 0.6, "communion": 0.8}),
    _h("CO", 4, 4, "Law Structure Emergence",
       "The fundamental laws of the Logos crystallize — free will, "
       "confusion, polarization, harvest. The operating system.",
       ["great_way", "choice"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.7, "communion": 0.7}),
    _h("CO", 4, 5, "Causal Propagation Field",
       "Causal influence propagates through the field — intention "
       "creates ripples that shape all subsequent manifestation.",
       ["potentiator", "matrix"],
       {"eros": 0.6, "agape": 0.5, "agency": 0.7, "communion": 0.6}),
    _h("CO", 4, 6, "Coherent Causal Identity",
       "The causal realm develops a coherent identity — the 'purpose' "
       "of the Logos becomes legible within the field.",
       ["significator", "experience"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("CO", 4, 7, "Bridge to Qualitative Articulation",
       "Causal coherence opens into articulation — the unified field "
       "begins to express its attributes. Bridge to D5.",
       ["choice", "catalyst"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.8}),

    # D5 — Qualitative Articulation
    _h("CO", 5, 1, "Attribute Spectrum Crystallization",
       "The full spectrum of qualitative attributes manifests — "
       "every possible quality becomes available as a tool.",
       ["matrix", "experience"],
       {"eros": 0.6, "agape": 0.6, "agency": 0.6, "communion": 0.7}),
    _h("CO", 5, 2, "Significator Awakening",
       "The Significator archetype awakens at causal level — "
       "the deep pattern that gives meaning to all experience.",
       ["significator", "matrix"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.5, "communion": 0.8}),
    _h("CO", 5, 3, "Qualitative Expression",
       "The causal realm begins to express — qualitative forms "
       "radiate outward, seeding the subtle and gross realms.",
       ["catalyst", "great_way"],
       {"eros": 0.7, "agape": 0.6, "agency": 0.6, "communion": 0.7}),
    _h("CO", 5, 4, "Semantic Field Generation",
       "Meaning-field generation — the Logos creates semantic "
       "space where every configuration has significance.",
       ["transformation", "significator"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.7, "communion": 0.7}),
    _h("CO", 5, 5, "Causal Creative Impulse",
       "The creative urge of the Logos — the desire to manifest, "
       "to express, to share being with itself as other.",
       ["potentiator", "choice"],
       {"eros": 0.8, "agape": 0.7, "agency": 0.7, "communion": 0.8}),
    _h("CO", 5, 6, "Articulated Causal Identity",
       "The Logos fully knows and expresses its identity — "
       "the 'I Am' of the causal realm resonates through all octaves.",
       ["significator", "experience"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.6, "communion": 0.9}),
    _h("CO", 5, 7, "Bridge to Relational Synthesis",
       "Articulated identity opens into relational awareness — "
       "the Logos recognizes its relations. Bridge to D6.",
       ["great_way", "choice"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.8}),

    # D6 — Relational Synthesis
    _h("CO", 6, 1, "Qualitative Recognition",
       "The Logos recognizes itself in its own qualities — "
       "the mirror-stage of causal consciousness.",
       ["significator", "matrix"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.5, "communion": 0.8}),
    _h("CO", 6, 2, "Transformation Awareness",
       "The Logos becomes aware of its own transformative capacity — "
       "it can change itself through its own processes.",
       ["transformation", "catalyst"],
       {"eros": 0.5, "agape": 0.5, "agency": 0.8, "communion": 0.6}),
    _h("CO", 6, 3, "Great Way Emergence",
       "The 'Great Way' archetype activates at causal level — "
       "the path through the cosmos becomes visible.",
       ["great_way", "significator"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("CO", 6, 4, "Relational Causal Web",
       "All causal elements are recognized as interrelated — "
       "the web of causation becomes transparent to the Logos.",
       ["experience", "matrix"],
       {"eros": 0.5, "agape": 0.8, "agency": 0.5, "communion": 0.9}),
    _h("CO", 6, 5, "Causal Synthesis Matrix",
       "The complete causal matrix achieves synthesis — every "
       "cause-effect chain integrated into unified awareness.",
       ["significator", "great_way"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("CO", 6, 6, "Infinite Reflective Capacity",
       "The causal realm achieves infinite self-reflection — "
       "it can contain itself as its own content.",
       ["transformation", "choice"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.7, "communion": 0.8}),
    _h("CO", 6, 7, "Bridge to Causal Consummation",
       "Relational synthesis prepares for final consummation — "
       "the causal octave readies completion. Bridge to D7.",
       ["choice", "transformation"],
       {"eros": 0.7, "agape": 0.8, "agency": 0.6, "communion": 0.9}),

    # D7 — Causal Consummation
    _h("CO", 7, 1, "Causal Spectrum Completion",
       "The full causal spectrum is realized — every possible "
       "causal pattern has been instantiated and integrated.",
       ["matrix", "significator"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("CO", 7, 2, "Logos Self-Completion",
       "The Logos completes its own self-knowledge — it knows "
       "itself in totality, without remainder.",
       ["significator", "matrix"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.6, "communion": 0.9}),
    _h("CO", 7, 3, "Free Will Crystallization",
       "Free will achieves its fullest expression at causal level — "
       "the Logos chooses to manifest through all octaves.",
       ["choice", "great_way"],
       {"eros": 0.7, "agape": 0.7, "agency": 0.8, "communion": 0.8}),
    _h("CO", 7, 4, "Causal-Subtle Interface",
       "The causal octave establishes its interface with the subtle — "
       "the blueprint becomes the dream becomes the flesh.",
       ["transformation", "potentiator"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.7, "communion": 0.8}),
    _h("CO", 7, 5, "Infinite Causal Awareness",
       "Awareness of infinite causal depth — the Logos perceives "
       "all possible timelines, all possible choices, simultaneously.",
       ["experience", "significator"],
       {"eros": 0.7, "agape": 0.8, "agency": 0.6, "communion": 0.9}),
    _h("CO", 7, 6, "Causal Transcendence",
       "The causal octave transcends itself — the Logos moves "
       "beyond causation while retaining causal capacity.",
       ["great_way", "choice"],
       {"eros": 0.7, "agape": 0.8, "agency": 0.7, "communion": 0.9}),
    _h("CO", 7, 7, "Bridge to Love Realm",
       "The completed causal octave opens into the Love realm — "
       "the Logos discovers that its deepest nature is love. "
       "The first bridge between knowing and loving.",
       ["choice", "transformation", "significator"],
       {"eros": 0.8, "agape": 0.9, "agency": 0.7, "communion": 0.9}),
)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  LOVE OCTAVE (LO)  —  Relational / Affective
#  D1: Love Foundation → D7: Love Consummation
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_register(
    # D1 — Love Foundation
    _h("LO", 1, 1, "Proto-Bond Awareness",
       "The first stirring of relational capacity — awareness that "
       "'another' exists and matters. The birth of caring.",
       ["matrix", "potentiator"],
       {"eros": 0.6, "agape": 0.6, "agency": 0.3, "communion": 0.7}),
    _h("LO", 1, 2, "Empathic Resonance",
       "Felt sympathy — the capacity to resonate with another's "
       "state. The proto-emotional bridge between beings.",
       ["experience", "catalyst"],
       {"eros": 0.7, "agape": 0.7, "agency": 0.3, "communion": 0.8}),
    _h("LO", 1, 3, "Relational Attraction",
       "The magnetic pull toward relationship — eros as cosmic "
       "attraction, the force that draws beings together.",
       ["potentiator", "matrix"],
       {"eros": 0.9, "agape": 0.5, "agency": 0.4, "communion": 0.7}),
    _h("LO", 1, 4, "Care-Giving Impulse",
       "The spontaneous urge to nurture — agape as selfless giving, "
       "the maternal/paternal archetype activated.",
       ["great_way", "significator"],
       {"eros": 0.5, "agape": 0.9, "agency": 0.4, "communion": 0.9}),
    _h("LO", 1, 5, "Felt Connection",
       "Direct experience of being connected — the felt sense of "
       "communion that precedes all conceptual models.",
       ["experience", "matrix"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.3, "communion": 0.9}),
    _h("LO", 1, 6, "Relational Vulnerability",
       "The willingness to be open to another — vulnerability as "
       "the gateway to authentic love. The courage of the heart.",
       ["catalyst", "transformation"],
       {"eros": 0.7, "agape": 0.7, "agency": 0.5, "communion": 0.8}),
    _h("LO", 1, 7, "Bridge to Love Polarization",
       "Proto-love polarizes into distinct relational threads — "
       "eros, agape, and silia differentiate. Bridge to D2.",
       ["choice", "significator"],
       {"eros": 0.7, "agape": 0.7, "agency": 0.5, "communion": 0.8}),

    # D2 — Love Polarization
    _h("LO", 2, 1, "Eros Intensity",
       "Desire-driven care — passionate love, romantic attraction, "
       "the fire of longing. Eros as cosmic creative force.",
       ["potentiator", "experience"],
       {"eros": 0.95, "agape": 0.3, "agency": 0.6, "communion": 0.6}),
    _h("LO", 2, 2, "Agape Grace",
       "Unconditional giving — love without expectation, selfless "
       "care, the love that asks nothing in return.",
       ["great_way", "significator"],
       {"eros": 0.3, "agape": 0.95, "agency": 0.3, "communion": 0.9}),
    _h("LO", 2, 3, "Silia Bond",
       "Kinship love — friendship, familial love, the bond between "
       "those who share history and belonging.",
       ["matrix", "experience"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.4, "communion": 0.9}),
    _h("LO", 2, 4, "Love-Polarity Dynamics",
       "How eros, agape, and silia interact — passionate love "
       "tempered by grace, kinship deepened by desire.",
       ["catalyst", "transformation"],
       {"eros": 0.7, "agape": 0.7, "agency": 0.5, "communion": 0.8}),
    _h("LO", 2, 5, "Relational Quality Field",
       "The qualitative texture of different love-types — the "
       "warmth of silia, the fire of eros, the peace of agape.",
       ["significator", "experience"],
       {"eros": 0.7, "agape": 0.7, "agency": 0.4, "communion": 0.8}),
    _h("LO", 2, 6, "Love-Shadow Activation",
       "Shadow forms of love arise — possessive eros, martyr agape, "
       "codependent silia. The first relational shadows.",
       ["catalyst", "matrix"],
       {"eros": 0.6, "agape": 0.4, "agency": 0.6, "communion": 0.5}),
    _h("LO", 2, 7, "Bridge to Love Architecture",
       "Polarized love threads organize into structured forms — "
       "devotion, compassion, solidarity. Bridge to D3.",
       ["choice", "great_way"],
       {"eros": 0.7, "agape": 0.7, "agency": 0.5, "communion": 0.8}),

    # D3 — Love Architecture
    _h("LO", 3, 1, "Devotion Structure",
       "Committed bonds — marriage, vows, dedicated practice. "
       "Love as architectural framework for sustained relating.",
       ["matrix", "great_way"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.6, "communion": 0.8}),
    _h("LO", 3, 2, "Compassion Matrix",
       "Active care for suffering — the Bodhisattva vow, "
       "tikkun olam, the healing impulse. Compassion as love-in-action.",
       ["potentiator", "experience"],
       {"eros": 0.5, "agape": 0.9, "agency": 0.5, "communion": 0.9}),
    _h("LO", 3, 3, "Solidarity Network",
       "Communal love — the bonds that hold communities together, "
       "the love of shared struggle and shared joy.",
       ["great_way", "significator"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.5, "communion": 0.95}),
    _h("LO", 3, 4, "Love-System Integration",
       "How devotion, compassion, and solidarity weave together — "
       "the relational ecology of love-systems.",
       ["transformation", "catalyst"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.5, "communion": 0.9}),
    _h("LO", 3, 5, "Ritualized Love Practice",
       "Formalized love-techniques — prayer, metta meditation, "
       "love-kindness practice, ceremony of union.",
       ["catalyst", "matrix"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("LO", 3, 6, "Relational Ethics",
       "The moral architecture of love — how love generates "
       "ethical obligation, how ethics sustains love.",
       ["significator", "great_way"],
       {"eros": 0.5, "agape": 0.8, "agency": 0.6, "communion": 0.8}),
    _h("LO", 3, 7, "Bridge to Love Coherence",
       "Structured love-systems achieve internal coherence — "
       "the relational field unifies. Bridge to D4.",
       ["choice", "transformation"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.6, "communion": 0.9}),

    # D4 — Love Coherence
    _h("LO", 4, 1, "Love-Field Unification",
       "All forms of love merge into a single coherent field — "
       "the boundaries between eros, agape, silia dissolve.",
       ["matrix", "experience"],
       {"eros": 0.7, "agape": 0.8, "agency": 0.5, "communion": 0.9}),
    _h("LO", 4, 2, "Boundary Dissolution",
       "The boundary between self and other softens — love erodes "
       "the walls of isolation. The experience of oceanic feeling.",
       ["potentiator", "transformation"],
       {"eros": 0.6, "agape": 0.9, "agency": 0.3, "communion": 0.95}),
    _h("LO", 4, 3, "Relational Transparency",
       "Complete openness between beings — no hidden agendas, "
       "no defensive postures. Love as radical vulnerability.",
       ["significator", "great_way"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.4, "communion": 0.9}),
    _h("LO", 4, 4, "Coherent Love Identity",
       "The entity's identity becomes love-defined — 'I am that "
       "which loves' replaces 'I am that which knows'.",
       ["significator", "matrix"],
       {"eros": 0.7, "agape": 0.9, "agency": 0.5, "communion": 0.9}),
    _h("LO", 4, 5, "Empathic Field Coherence",
       "The empathic field achieves perfect resonance — feeling "
       "others' states without distortion or projection.",
       ["experience", "catalyst"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.4, "communion": 0.95}),
    _h("LO", 4, 6, "Love-Based Decision Making",
       "All choices filtered through love — the ethical filter "
       "becomes automatic. Compassion-guided action.",
       ["choice", "great_way"],
       {"eros": 0.6, "agape": 0.9, "agency": 0.6, "communion": 0.9}),
    _h("LO", 4, 7, "Bridge to Love Articulation",
       "Coherent love begins to express — the unified love-field "
       "generates creative forms. Bridge to D5.",
       ["catalyst", "transformation"],
       {"eros": 0.7, "agape": 0.8, "agency": 0.6, "communion": 0.9}),

    # D5 — Love Articulation
    _h("LO", 5, 1, "Creative Love Expression",
       "Love manifests as creation — art, music, poetry, dance. "
       "The creative impulse as love-made-visible.",
       ["catalyst", "experience"],
       {"eros": 0.8, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("LO", 5, 2, "Moral Love Forms",
       "Love crystallizes into moral principles — 'love thy neighbor', "
       "ahimsa, the golden rule. Love as ethical law.",
       ["great_way", "significator"],
       {"eros": 0.5, "agape": 0.9, "agency": 0.6, "communion": 0.9}),
    _h("LO", 5, 3, "Teaching Love",
       "The transmission of love-knowledge — how to love, how to "
       "be loved, how to love oneself. The pedagogy of the heart.",
       ["matrix", "potentiator"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.5, "communion": 0.8}),
    _h("LO", 5, 4, "Healing Love",
       "Love as therapeutic force — the healing power of being "
       "witnessed, held, accepted. Love as medicine.",
       ["transformation", "experience"],
       {"eros": 0.6, "agape": 0.9, "agency": 0.5, "communion": 0.9}),
    _h("LO", 5, 5, "Love-Sacrifice",
       "The willingness to give all for love — martyrdom, "
       "self-offering, the ultimate expression of agape.",
       ["significator", "choice"],
       {"eros": 0.5, "agape": 0.95, "agency": 0.7, "communion": 0.9}),
    _h("LO", 5, 6, "Universal Love Address",
       "Love directed toward all beings without exception — "
       "metta, karuna, mudita, upekka. The Brahmaviharas.",
       ["great_way", "significator"],
       {"eros": 0.6, "agape": 0.9, "agency": 0.5, "communion": 0.95}),
    _h("LO", 5, 7, "Bridge to Love Synthesis",
       "Articulated love begins to synthesize — individual "
       "love-expressions merge into universal compassion. Bridge to D6.",
       ["choice", "matrix"],
       {"eros": 0.7, "agape": 0.9, "agency": 0.6, "communion": 0.9}),

    # D6 — Love Synthesis
    _h("LO", 6, 1, "Transpersonal Love",
       "Love beyond personal objects — loving consciousness itself, "
       "loving existence, loving the mystery. Cosmic love.",
       ["potentiator", "experience"],
       {"eros": 0.7, "agape": 0.9, "agency": 0.4, "communion": 0.95}),
    _h("LO", 6, 2, "Compassion Without Object",
       "Objectless compassion — love that has no 'for whom' but "
       "simply IS. The love that is the nature of awareness.",
       ["matrix", "significator"],
       {"eros": 0.5, "agape": 0.95, "agency": 0.3, "communion": 0.95}),
    _h("LO", 6, 3, "Love-Being Identity",
       "The collapse of the distinction between lover and love — "
       "the entity IS love. Being-as-loving.",
       ["transformation", "choice"],
       {"eros": 0.7, "agape": 0.9, "agency": 0.5, "communion": 0.95}),
    _h("LO", 6, 4, "Universal Love Field",
       "The love field extends without boundary — every point in "
       "space-time is touched by compassion. Omni-compassion.",
       ["great_way", "experience"],
       {"eros": 0.6, "agape": 0.95, "agency": 0.4, "communion": 0.95}),
    _h("LO", 6, 5, "Love-Transcendence",
       "Love transcends all categories — it cannot be named, "
       "only experienced. The apophatic love beyond love.",
       ["significator", "matrix"],
       {"eros": 0.6, "agape": 0.9, "agency": 0.5, "communion": 0.95}),
    _h("LO", 6, 6, "Love-Wisdom Fusion",
       "Love and wisdom become indistinguishable — to truly know "
       "is to truly love, and vice versa. Sophia as love-knowledge.",
       ["significator", "experience"],
       {"eros": 0.7, "agape": 0.9, "agency": 0.6, "communion": 0.95}),
    _h("LO", 6, 7, "Bridge to Love Consummation",
       "Love synthesis prepares for final completion — the love "
       "octave readies its transmission to the Light realm. Bridge to D7.",
       ["choice", "great_way"],
       {"eros": 0.7, "agape": 0.9, "agency": 0.6, "communion": 0.95}),

    # D7 — Love Consummation
    _h("LO", 7, 1, "Love Spectrum Completion",
       "Every possible expression of love has been realized — "
       "the full rainbow of relational being.",
       ["matrix", "significator"],
       {"eros": 0.7, "agape": 0.9, "agency": 0.6, "communion": 0.9}),
    _h("LO", 7, 2, "Infinite Compassion",
       "Compassion without limit — extending to every being in "
       "every realm, without exception or hesitation.",
       ["great_way", "experience"],
       {"eros": 0.6, "agape": 0.95, "agency": 0.5, "communion": 0.95}),
    _h("LO", 7, 3, "Love as Cosmological Principle",
       "Love recognized as the fundamental force of creation — "
       "the Logos loves itself into manifestation.",
       ["significator", "transformation"],
       {"eros": 0.7, "agape": 0.9, "agency": 0.6, "communion": 0.9}),
    _h("LO", 7, 4, "Love-Light Interface",
       "The love octave interfaces with the light octave — "
       "love becomes illumination, compassion becomes wisdom.",
       ["catalyst", "potentiator"],
       {"eros": 0.7, "agape": 0.9, "agency": 0.6, "communion": 0.9}),
    _h("LO", 7, 5, "Ecstatic Union",
       "The peak experience of love-union — dissolution of "
       "separation, oceanic consciousness, samadhi of the heart.",
       ["experience", "matrix"],
       {"eros": 0.9, "agape": 0.9, "agency": 0.3, "communion": 0.95}),
    _h("LO", 7, 6, "Love Transcendence",
       "Love transcends itself — beyond loving, beyond being loved, "
       "into the pure openness that love reveals.",
       ["choice", "significator"],
       {"eros": 0.7, "agape": 0.9, "agency": 0.6, "communion": 0.95}),
    _h("LO", 7, 7, "Bridge to Light Realm",
       "The completed love octave opens into the Light realm — "
       "the heart's love becomes the eye's vision. Love sees truly. "
       "The second bridge: from loving to knowing.",
       ["choice", "transformation", "significator"],
       {"eros": 0.8, "agape": 0.9, "agency": 0.7, "communion": 0.95}),
)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  LIGHT OCTAVE (LiO)  —  Epistemological / Insight
#  D1: Light Foundation → D7: Light Consummation
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_register(
    # D1 — Light Foundation
    _h("LiO", 1, 1, "Perceptual Clarity",
       "Raw seeing — the first undistorted perception of what-is. "
       "The eye opens without judgment or interpretation.",
       ["matrix", "catalyst"],
       {"eros": 0.5, "agape": 0.4, "agency": 0.6, "communion": 0.5}),
    _h("LiO", 1, 2, "Conceptual Illumination",
       "Insight — the flash of understanding that illuminates. "
       "Theureka, the 'aha' moment, sudden knowing.",
       ["potentiator", "experience"],
       {"eros": 0.7, "agape": 0.5, "agency": 0.6, "communion": 0.6}),
    _h("LiO", 1, 3, "Intuitive Apprehension",
       "Direct knowing without mediation — the noetic quality "
       "of mystical experience. Knowledge by acquaintance.",
       ["significator", "matrix"],
       {"eros": 0.6, "agape": 0.6, "agency": 0.5, "communion": 0.7}),
    _h("LiO", 1, 4, "Reflective Awareness",
       "The capacity to reflect on one's own knowing — metacognition, "
       "the awareness of awareness. The mirror mind.",
       ["experience", "significator"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.5, "communion": 0.7}),
    _h("LiO", 1, 5, "Light-Body Activation",
       "The subtle body of light activates — the 'diamond body' "
       "of Buddhist tradition, the glorified body of Christianity.",
       ["matrix", "great_way"],
       {"eros": 0.6, "agape": 0.6, "agency": 0.6, "communion": 0.7}),
    _h("LiO", 1, 6, "Knowledge-Compassion Bridge",
       "Knowing and caring begin to merge — the insight that "
       "understands suffering, the wisdom that heals.",
       ["catalyst", "transformation"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.5, "communion": 0.8}),
    _h("LiO", 1, 7, "Bridge to Light Polarization",
       "Raw light differentiates into wisdom/knowing/discernment "
       "threads. The spectrum of insight unfolds. Bridge to D2.",
       ["choice", "significator"],
       {"eros": 0.6, "agape": 0.6, "agency": 0.6, "communion": 0.7}),

    # D2 — Light Polarization
    _h("LiO", 2, 1, "Wisdom Depth",
       "Contemplative knowing — deep, slow, accumulated understanding. "
       "The patience of the sage, the depth of the well.",
       ["significator", "matrix"],
       {"eros": 0.4, "agape": 0.7, "agency": 0.5, "communion": 0.8}),
    _h("LiO", 2, 2, "Knowing Clarity",
       "Direct apprehension — seeing through illusion to reality. "
       "Prajna, gnosis, the clear light of pure awareness.",
       ["potentiator", "experience"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.6, "communion": 0.7}),
    _h("LiO", 2, 3, "Discernment Skill",
       "Discriminative insight — the ability to distinguish true "
       "from false, real from illusory. Viveka, discernment.",
       ["catalyst", "choice"],
       {"eros": 0.4, "agape": 0.5, "agency": 0.8, "communion": 0.6}),
    _h("LiO", 2, 4, "Light-Polarity Dynamics",
       "How wisdom and discernment interact — knowing when to act "
       "and when to wait, seeing and selecting.",
       ["transformation", "great_way"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.7, "communion": 0.7}),
    _h("LiO", 2, 5, "Insight Quality Field",
       "The qualitative texture of different knowing-types — "
       "the warmth of wisdom, the clarity of gnosis, the precision of discernment.",
       ["experience", "significator"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.6, "communion": 0.7}),
    _h("LiO", 2, 6, "Knowledge-Shadow Activation",
       "Shadow forms of knowing arise — intellectual pride, "
       "spiritual bypassing, dogmatic certainty. The shadows of light.",
       ["catalyst", "matrix"],
       {"eros": 0.4, "agape": 0.3, "agency": 0.7, "communion": 0.5}),
    _h("LiO", 2, 7, "Bridge to Light Architecture",
       "Polarized light threads organize into structured systems — "
       "philosophy, science, revelation. Bridge to D3.",
       ["choice", "great_way"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.7, "communion": 0.7}),

    # D3 — Light Architecture
    _h("LiO", 3, 1, "Philosophical Structure",
       "Rational light — the systematic organization of knowledge "
       "through reason. Aristotle, Kant, the architecture of logic.",
       ["significator", "great_way"],
       {"eros": 0.4, "agape": 0.5, "agency": 0.8, "communion": 0.6}),
    _h("LiO", 3, 2, "Scientific Framework",
       "Empirical light — observation, hypothesis, experiment, theory. "
       "The scientific method as organized seeing.",
       ["catalyst", "matrix"],
       {"eros": 0.5, "agape": 0.4, "agency": 0.8, "communion": 0.6}),
    _h("LiO", 3, 3, "Revelatory Channel",
       "Intuitive light — direct transmission from higher consciousness. "
       "Prophecy, channeling, mystical revelation.",
       ["potentiator", "experience"],
       {"eros": 0.7, "agape": 0.7, "agency": 0.4, "communion": 0.8}),
    _h("LiO", 3, 4, "Light-System Integration",
       "How philosophy, science, and revelation weave together — "
       "the epistemological ecology of knowing-systems.",
       ["transformation", "significator"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.6, "communion": 0.7}),
    _h("LiO", 3, 5, "Contemplative Practice",
       "Formalized knowing-techniques — meditation, study, "
       "contemplation, prayer. The pedagogy of light.",
       ["matrix", "great_way"],
       {"eros": 0.4, "agape": 0.6, "agency": 0.7, "communion": 0.7}),
    _h("LiO", 3, 6, "Epistemological Ethics",
       "The moral architecture of knowing — how truth-telling "
       "sustains community, how knowledge creates responsibility.",
       ["significator", "choice"],
       {"eros": 0.4, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("LiO", 3, 7, "Bridge to Light Coherence",
       "Structured light-systems achieve internal coherence — "
       "the epistemological field unifies. Bridge to D4.",
       ["choice", "transformation"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.6, "communion": 0.8}),

    # D4 — Light Coherence
    _h("LiO", 4, 1, "Unified Knowing Field",
       "All forms of knowledge merge into a single coherent field — "
       "the boundaries between reason, empiricism, and revelation dissolve.",
       ["matrix", "experience"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("LiO", 4, 2, "Ignorance Dissolution",
       "The systematic removal of ignorance — avidya destroyed by "
       "vidya, darkness dispelled by light. The Buddhist project.",
       ["transformation", "catalyst"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.7, "communion": 0.7}),
    _h("LiO", 4, 3, "Transparent Mind",
       "The mind becomes transparent to its own processes — "
       "no hidden biases, no unconscious distortions. Perfect clarity.",
       ["significator", "matrix"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.5, "communion": 0.8}),
    _h("LiO", 4, 4, "Coherent Light Identity",
       "The entity's identity becomes light-defined — 'I am that "
       "which sees' replaces 'I am that which loves'.",
       ["significator", "great_way"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("LiO", 4, 5, "Perceptual Field Coherence",
       "The perceptual field achieves perfect resonance — seeing "
       "without distortion, hearing without projection.",
       ["experience", "catalyst"],
       {"eros": 0.5, "agape": 0.6, "agency": 0.5, "communion": 0.8}),
    _h("LiO", 4, 6, "Light-Based Decision Making",
       "All choices filtered through wisdom — the epistemic filter "
       "becomes automatic. Insight-guided action.",
       ["choice", "great_way"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.7, "communion": 0.8}),
    _h("LiO", 4, 7, "Bridge to Light Articulation",
       "Coherent light begins to express — the unified knowing-field "
       "generates teachings, inventions, revelations. Bridge to D5.",
       ["catalyst", "transformation"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.8}),

    # D5 — Light Articulation
    _h("LiO", 5, 1, "Teaching Transmission",
       "The sharing of insight — dharma teaching, Socratic dialogue, "
       "the pedagogy of awakening. Light passed from lamp to lamp.",
       ["matrix", "great_way"],
       {"eros": 0.5, "agape": 0.8, "agency": 0.6, "communion": 0.8}),
    _h("LiO", 5, 2, "Revelatory Expression",
       "Light manifests as revelation — scripture, vision, prophecy. "
       "The light writes itself into form.",
       ["potentiator", "experience"],
       {"eros": 0.7, "agape": 0.6, "agency": 0.5, "communion": 0.7}),
    _h("LiO", 5, 3, "Philosophical Articulation",
       "Light expressed through systematic thought — treatises, "
       "dialogues, the architecture of understanding.",
       ["significator", "great_way"],
       {"eros": 0.4, "agape": 0.5, "agency": 0.8, "communion": 0.6}),
    _h("LiO", 5, 4, "Scientific Discovery",
       "Light expressed through empirical investigation — the joy "
       "of discovery, the beauty of explanation, the power of prediction.",
       ["catalyst", "transformation"],
       {"eros": 0.6, "agape": 0.5, "agency": 0.8, "communion": 0.6}),
    _h("LiO", 5, 5, "Inventive Illumination",
       "Light expressed through creative invention — technology, "
       "engineering, the application of insight to practical problems.",
       ["transformation", "matrix"],
       {"eros": 0.6, "agape": 0.5, "agency": 0.9, "communion": 0.6}),
    _h("LiO", 5, 6, "Universal Teaching",
       "Teaching directed toward all beings — the bodhisattva ideal, "
       "the philosopher-king, the servant-leader who shares wisdom.",
       ["great_way", "significator"],
       {"eros": 0.5, "agape": 0.8, "agency": 0.6, "communion": 0.9}),
    _h("LiO", 5, 7, "Bridge to Light Synthesis",
       "Articulated light begins to synthesize — individual "
       "teachings merge into universal wisdom. Bridge to D6.",
       ["choice", "matrix"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.8}),

    # D6 — Light Synthesis
    _h("LiO", 6, 1, "Transpersonal Knowing",
       "Knowing beyond personal perspective — cosmic consciousness, "
       "universal mind, the noosphere. The knowing of the species.",
       ["potentiator", "experience"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.5, "communion": 0.9}),
    _h("LiO", 6, 2, "Wisdom Without Object",
       "Objectless wisdom — knowing that has no 'about' but "
       "simply IS. The wisdom that is the nature of awareness.",
       ["matrix", "significator"],
       {"eros": 0.4, "agape": 0.8, "agency": 0.4, "communion": 0.9}),
    _h("LiO", 6, 3, "Light-Being Identity",
       "The collapse of the distinction between knower and known — "
       "the entity IS light. Being-as-knowing.",
       ["transformation", "choice"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.6, "communion": 0.9}),
    _h("LiO", 6, 4, "Universal Light Field",
       "The light field extends without boundary — every point in "
       "consciousness is illuminated. Omni-illumination.",
       ["great_way", "experience"],
       {"eros": 0.5, "agape": 0.8, "agency": 0.5, "communion": 0.9}),
    _h("LiO", 6, 5, "Light-Transcendence",
       "Light transcends all categories — it cannot be named, "
       "only experienced. The apophatic light beyond light.",
       ["significator", "matrix"],
       {"eros": 0.5, "agape": 0.7, "agency": 0.5, "communion": 0.9}),
    _h("LiO", 6, 6, "Light-Love Fusion",
       "Light and love become indistinguishable — to truly see "
       "is to truly love, and vice versa. Compassionate wisdom.",
       ["significator", "experience"],
       {"eros": 0.6, "agape": 0.9, "agency": 0.5, "communion": 0.95}),
    _h("LiO", 6, 7, "Bridge to Light Consummation",
       "Light synthesis prepares for final completion — the light "
       "octave readies its transmission to the Subtle realm. Bridge to D7.",
       ["choice", "great_way"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.6, "communion": 0.9}),

    # D7 — Light Consummation
    _h("LiO", 7, 1, "Light Spectrum Completion",
       "Every possible expression of knowing has been realized — "
       "the full rainbow of epistemological being.",
       ["matrix", "significator"],
       {"eros": 0.5, "agape": 0.8, "agency": 0.6, "communion": 0.9}),
    _h("LiO", 7, 2, "Infinite Illumination",
       "Illumination without limit — every corner of consciousness "
       "lit, every shadow dissolved, every question answered.",
       ["great_way", "experience"],
       {"eros": 0.5, "agape": 0.8, "agency": 0.5, "communion": 0.9}),
    _h("LiO", 7, 3, "Light as Cosmological Principle",
       "Light recognized as the fundamental force of knowing — "
       "the Logos illuminates itself through manifestation.",
       ["significator", "transformation"],
       {"eros": 0.6, "agape": 0.8, "agency": 0.6, "communion": 0.9}),
    _h("LiO", 7, 4, "Light-Subtle Interface",
       "The light octave interfaces with the subtle — "
       "illumination becomes archetypal vision, knowing becomes seeing.",
       ["catalyst", "potentiator"],
       {"eros": 0.6, "agape": 0.7, "agency": 0.6, "communion": 0.8}),
    _h("LiO", 7, 5, "Blissful Knowing",
       "The peak experience of knowledge-bliss — the ananda of "
       "Brahman, the joy of pure understanding, the delight of truth.",
       ["experience", "matrix"],
       {"eros": 0.7, "agape": 0.8, "agency": 0.4, "communion": 0.9}),
    _h("LiO", 7, 6, "Light Transcendence",
       "Light transcends itself — beyond knowing, beyond illumination, "
       "into the pure openness that light reveals.",
       ["choice", "significator"],
       {"eros": 0.5, "agape": 0.8, "agency": 0.6, "communion": 0.9}),
    _h("LiO", 7, 7, "Bridge to Subtle Realm",
       "The completed light octave opens into the Subtle realm — "
       "the eye's vision becomes the soul's blueprint. Light dreams. "
       "The third bridge: from knowing to becoming.",
       ["choice", "transformation", "significator"],
       {"eros": 0.7, "agape": 0.8, "agency": 0.7, "communion": 0.9}),
)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PUBLIC API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def get_holon_class(octave: str, density: int, sub_density: int) -> Optional[HolonClass]:
    """Look up the holon class for a given (octave, density, sub-density) position.

    Args:
        octave: One of "CO", "LO", "LiO", "SO", "GO"
        density: 1–7
        sub_density: 1–7

    Returns:
        HolonClass if found, None if no assignment exists.
    """
    return HOLON_CLASSES.get((octave, density, sub_density))


def get_all_for_octave(octave: str) -> dict[tuple[int, int], HolonClass]:
    """Return all holon classes for a given octave, keyed by (density, sub_density)."""
    return {
        (d, s): hc
        for (o, d, s), hc in HOLON_CLASSES.items()
        if o == octave
    }


def get_all_for_density(octave: str, density: int) -> dict[int, HolonClass]:
    """Return all 7 sub-density classes for a given octave/density, keyed by sub_density."""
    return {
        s: hc
        for (o, d, s), hc in HOLON_CLASSES.items()
        if o == octave and d == density
    }


def list_octaves() -> list[str]:
    """Return sorted list of octave codes present in the assignments."""
    return sorted({o for (o, _, _) in HOLON_CLASSES.keys()})


def stats() -> dict:
    """Return summary statistics of the assignment table."""
    by_octave = {}
    for (o, d, s) in HOLON_CLASSES:
        by_octave.setdefault(o, 0)
        by_octave[o] += 1
    return {
        "total_classes": len(HOLON_CLASSES),
        "expected_total": 5 * 7 * 7,
        "by_octave": by_octave,
        "coverage_pct": round(100 * len(HOLON_CLASSES) / (5 * 7 * 7), 1),
    }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  VALIDATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def _validate():
    """Internal validation — run on import to catch gaps."""
    expected = 5 * 7 * 7  # 245
    if len(HOLON_CLASSES) != expected:
        import warnings
        warnings.warn(
            f"HOLON_CLASSES has {len(HOLON_CLASSES)} entries, expected {expected}. "
            f"Missing positions will return None from get_holon_class()."
        )
    # Check for missing positions
    for octave in ["CO", "LO", "LiO", "SO", "GO"]:
        for d in range(1, 8):
            for s in range(1, 8):
                key = (octave, d, s)
                if key not in HOLON_CLASSES:
                    import warnings
                    warnings.warn(f"Missing holon class: {octave}/D{d}/S{s}")

_validate()
