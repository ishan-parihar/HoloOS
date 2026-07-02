"""specialization.py — The General Holonic Template (Doc 09e).

Implements the 5-step specialization-and-ascension mechanism specified in
_THEORY/02_Ontology/04_Specializations/09e_Intra_Holonic_Specialization_and_Ascension_Mechanism.md.

This is the central research question of HoloOS: "What is the general evolutionary
pattern of holonic reorganization enabled by the holonic architecture?"

The 5-step mechanism (scale-invariant, fractal):
  1. Catalytic Interference — incompatible catalyst classes trigger a G_z deficit
  2. Membrane Formation — functional boundaries separate incompatible pathways
  3. Sub-Holonic Lesser-Cycles — each compartment runs its own M·P·C·E
  4. Parent Greater-Cycle Integration — sub-holon Experience feeds parent Significator
  5. Spirit Coherence — intelligent infinity maintains unity across sub-holons

The mechanism is FRACTAL: it operates at every resolution level (R) and nests
recursively. The architecture is INVARIANT (same topology at all R) but its
EXPRESSION scales with R (lipid bilayers at R≈10, institutional boundaries at
R≈19, chakra boundaries in the subtle realm, guna-field boundaries in the causal).

Status: This module implements the ai-draft Doc 09e. All outputs carry
synthesis_status = "ai-draft" until the doc is elevated to canonical-hypothesis.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Optional
from datetime import datetime, timezone, timedelta

from .holon import Holon

_IST = timezone(timedelta(hours=5, minutes=30))

# ─── Resolution Parameter (R) ranges (Doc 09e §2.1) ──────────────────────

RESOLUTION_RANGES = {
    "subatomic": (1, 6),      # R ≈ 1-6: compressed, field boundaries
    "molecular_cellular": (7, 10),  # R ≈ 7-10: lipid bilayers, protein complexes
    "organismic": (11, 15),   # R ≈ 16-19: tissue boundaries, organ capsules
    "social_civilizational": (16, 19),  # R ≈ 16-19: institutional boundaries
    "subtle": (None, None),   # archetypal: chakra/nadi boundaries
    "causal": (None, None),   # qualitative: guna-field boundaries
}

# Membrane types by substrate (Doc 09e §1 Step 2)
MEMBRANE_TYPES = {
    "gross": "physical boundary (lipid bilayer, tissue, institutional)",
    "subtle": "archetypal boundary (chakra/nadi)",
    "causal": "quality-field boundary (guna field)",
}

# The 5 steps
SPECIALIZATION_STEPS = [
    "catalytic_interference",
    "membrane_formation",
    "sub_holonic_lesser_cycles",
    "parent_greater_cycle_integration",
    "spirit_coherence",
]


# ─── Dataclasses ──────────────────────────────────────────────────────────

@dataclass
class CatalyticInterference:
    """Step 1: Detection of incompatible catalyst classes causing a G_z deficit."""
    detected: bool = False
    catalyst_classes: list[str] = field(default_factory=list)  # e.g. ["resource_acquisition", "self_replication"]
    interference_pairs: list[tuple[str, str]] = field(default_factory=list)
    gz_deficit: float = 0.0  # how far G_z is below the healthy threshold
    substrate_contamination: float = 0.0  # 0-1, how contaminated the shared substrate is

    def to_dict(self) -> dict:
        return {
            "detected": self.detected,
            "catalyst_classes": self.catalyst_classes,
            "interference_pairs": [list(p) for p in self.interference_pairs],
            "gz_deficit": round(self.gz_deficit, 4),
            "substrate_contamination": round(self.substrate_contamination, 4),
        }


@dataclass
class Membrane:
    """Step 2: A functional boundary separating incompatible pathways."""
    membrane_type: str = "gross"  # gross | subtle | causal
    selective_permeability: float = 0.5  # 0-1, how selective
    compartmentalized_pathways: list[str] = field(default_factory=list)
    pathway_isolation: float = 0.5  # 0-1, how well isolated

    def to_dict(self) -> dict:
        return {
            "membrane_type": self.membrane_type,
            "selective_permeability": round(self.selective_permeability, 4),
            "compartmentalized_pathways": self.compartmentalized_pathways,
            "pathway_isolation": round(self.pathway_isolation, 4),
        }


@dataclass
class SubHolon:
    """Step 3: A compartment running its own M·P·C·E lesser cycle."""
    name: str = ""
    substrate_class: str = ""
    matrix: float = 0.5        # M
    potentiator: float = 0.5   # P
    catalyst: float = 0.5      # C
    experience: float = 0.5    # E
    has_lesser_cycle: bool = True
    has_existential_independence: bool = False  # sub-holons are dependent

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "substrate_class": self.substrate_class,
            "M": round(self.matrix, 4),
            "P": round(self.potentiator, 4),
            "C": round(self.catalyst, 4),
            "E": round(self.experience, 4),
            "has_lesser_cycle": self.has_lesser_cycle,
            "has_existential_independence": self.has_existential_independence,
        }


@dataclass
class ParentIntegration:
    """Step 4: Parent greater-cycle integrating sub-holon Experiences."""
    significator_mass: float = 0.0  # accumulated identity
    transformation_threshold: float = 0.7  # critical mass for Transformation
    transformation_fired: bool = False
    integrated_sub_holons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "significator_mass": round(self.significator_mass, 4),
            "transformation_threshold": round(self.transformation_threshold, 4),
            "transformation_fired": self.transformation_fired,
            "integrated_sub_holons": self.integrated_sub_holons,
        }


@dataclass
class SpiritCoherence:
    """Step 5: Spirit complex maintaining unity across sub-holons."""
    coherence_level: float = 0.5  # 0-1, how coherent
    fragmentation_risk: float = 0.0  # 0-1, risk of fragmentation
    channeled_source: str = "intelligent_infinity"
    coordination_signal: str = ""  # e.g. "cell_signaling", "neural_network", "shared_culture"

    def to_dict(self) -> dict:
        return {
            "coherence_level": round(self.coherence_level, 4),
            "fragmentation_risk": round(self.fragmentation_risk, 4),
            "channeled_source": self.channeled_source,
            "coordination_signal": self.coordination_signal,
        }


@dataclass
class SpecializationCycle:
    """The full 5-step specialization cycle for a holon (Doc 09e)."""
    holon_id: str = ""
    resolution_R: int = 10  # default to molecular/cellular
    substrate_type: str = "gross"  # gross | subtle | causal

    step1_interference: CatalyticInterference = field(default_factory=CatalyticInterference)
    step2_membranes: list[Membrane] = field(default_factory=list)
    step3_sub_holons: list[SubHolon] = field(default_factory=list)
    step4_parent_integration: ParentIntegration = field(default_factory=ParentIntegration)
    step5_spirit_coherence: SpiritCoherence = field(default_factory=SpiritCoherence)

    computed_at: str = ""
    synthesis_status: str = "ai-draft"  # Doc 09e is ai-draft

    def to_dict(self) -> dict:
        return {
            "holon_id": self.holon_id,
            "resolution_R": self.resolution_R,
            "substrate_type": self.substrate_type,
            "step1_interference": self.step1_interference.to_dict(),
            "step2_membranes": [m.to_dict() for m in self.step2_membranes],
            "step3_sub_holons": [s.to_dict() for s in self.step3_sub_holons],
            "step4_parent_integration": self.step4_parent_integration.to_dict(),
            "step5_spirit_coherence": self.step5_spirit_coherence.to_dict(),
            "computed_at": self.computed_at,
            "synthesis_status": self.synthesis_status,
        }


# ─── Computation ──────────────────────────────────────────────────────────

def detect_catalytic_interference(holon: Holon) -> CatalyticInterference:
    """Step 1: Detect incompatible catalyst classes causing a G_z deficit.

    Reads the holon's health metrics and metabolic state. If G_z is below
    the healthy threshold (70), interference is likely. The catalyst classes
    are inferred from the holon's type and metabolic_dynamics.
    """
    from .health import compute_health
    health = compute_health(holon)

    # G_z deficit = how far below the optimal threshold
    gz_deficit = max(0.0, 70.0 - health.G_z)

    # Infer catalyst classes from holon type and metabolic state
    htype = holon.holon_type
    catalyst_classes = []
    interference_pairs = []

    # Heuristic: complex holons have multiple competing catalyst classes
    if htype in ("civilization", "organization", "person"):
        catalyst_classes = ["resource_acquisition", "self_replication", "error_correction"]
        interference_pairs = [
            ("resource_acquisition", "self_replication"),
            ("resource_acquisition", "error_correction"),
            ("self_replication", "error_correction"),
        ]
    elif htype in ("cell", "eukaryotic_cell", "prokaryotic_cell", "multicellular_organism"):
        catalyst_classes = ["metabolism", "replication", "signaling"]
        interference_pairs = [("metabolism", "replication"), ("metabolism", "signaling")]
    elif htype in ("atom", "molecule"):
        catalyst_classes = ["bonding", "excitation"]
        interference_pairs = [("bonding", "excitation")]
    else:
        catalyst_classes = ["primary"]
        interference_pairs = []

    # Substrate contamination scales with G_z deficit
    contamination = min(1.0, gz_deficit / 70.0)

    return CatalyticInterference(
        detected=gz_deficit > 10.0,
        catalyst_classes=catalyst_classes,
        interference_pairs=interference_pairs,
        gz_deficit=gz_deficit,
        substrate_contamination=contamination,
    )


def form_membranes(interference: CatalyticInterference, substrate_type: str = "gross") -> list[Membrane]:
    """Step 2: Form membranes to separate incompatible pathways.

    For each interference pair, a membrane is formed. The membrane type depends
    on the substrate (gross=subtle=causal).
    """
    if not interference.detected:
        return []

    membranes = []
    for i, (class_a, class_b) in enumerate(interference.interference_pairs):
        # Selective permeability and isolation depend on substrate contamination
        perm = max(0.3, 1.0 - interference.substrate_contamination * 0.5)
        isolation = min(0.9, 0.5 + interference.gz_deficit / 140.0)
        membranes.append(Membrane(
            membrane_type=substrate_type,
            selective_permeability=perm,
            compartmentalized_pathways=[class_a, class_b],
            pathway_isolation=isolation,
        ))
    return membranes


def spawn_sub_holons(membranes: list[Membrane], holon: Holon) -> list[SubHolon]:
    """Step 3: Each compartment runs its own M·P·C·E lesser cycle.

    For each membrane, a sub-holon is created. The M·P·C·E values are derived
    from the parent holon's metabolic state (each sub-holon inherits a portion).
    """
    from .meta_compat import matrix_state, potentiator_access, catalyst_ingestion_rate, experience_processing

    def _to_float(val, default=0.5):
        if val is None:
            return default
        if isinstance(val, (int, float)):
            return float(val)
        s = str(val).strip().lower()
        if s in ("undetermined", "none", "", "unknown", "null"):
            return default
        try:
            return float(s)
        except (ValueError, TypeError):
            return default

    meta = holon.meta
    M = _to_float(matrix_state(meta))
    P = _to_float(potentiator_access(meta))
    C = _to_float(catalyst_ingestion_rate(meta))
    E = _to_float(experience_processing(meta))

    sub_holons = []
    for mem in membranes:
        for pathway in mem.compartmentalized_pathways:
            # Each sub-holon gets a portion of the parent's metabolic capacity
            # proportional to the membrane's selectivity
            factor = mem.selective_permeability
            sub_holons.append(SubHolon(
                name=f"{pathway}_compartment",
                substrate_class=pathway,
                matrix=M * factor,
                potentiator=P * factor,
                catalyst=C * factor,
                experience=E * factor,
                has_lesser_cycle=True,
                has_existential_independence=False,
            ))
    return sub_holons


def integrate_into_parent(sub_holons: list[SubHolon],
                            parent_significator: float = 0.5) -> ParentIntegration:
    """Step 4: Parent greater-cycle integrates sub-holon Experiences.

    Sub-holon Experience → parent Catalyst at higher order → parent Experience.
    When the parent's Significator reaches critical mass, Transformation fires.
    """
    # Sum sub-holon experiences into the parent's significator
    total_experience = sum(s.experience for s in sub_holons)
    # Normalize by sub-holon count
    avg_experience = total_experience / max(1, len(sub_holons))
    # Significator grows by integrating experiences
    new_significator = parent_significator + avg_experience * 0.3
    new_significator = min(1.0, new_significator)

    threshold = 0.7
    fired = new_significator >= threshold

    return ParentIntegration(
        significator_mass=new_significator,
        transformation_threshold=threshold,
        transformation_fired=fired,
        integrated_sub_holons=[s.name for s in sub_holons],
    )


def assess_spirit_coherence(sub_holons: list[SubHolon],
                              holon: Holon) -> SpiritCoherence:
    """Step 5: Spirit complex maintains coherence across sub-holons.

    Coherence depends on: number of sub-holons (more = harder), their alignment,
    and the holon's density (higher density = better spirit access).
    """
    n = len(sub_holons)
    if n == 0:
        return SpiritCoherence(coherence_level=1.0, fragmentation_risk=0.0)

    # Coherence decreases with sub-holon count (more fragmentation risk)
    base_coherence = 1.0 - (n * 0.1)
    # But increases if sub-holons are aligned (similar experience values)
    if n > 1:
        exps = [s.experience for s in sub_holons]
        avg_exp = sum(exps) / n
        variance = sum((e - avg_exp) ** 2 for e in exps) / n
        alignment = 1.0 - min(1.0, variance * 4)
        coherence = max(0.0, base_coherence * 0.5 + alignment * 0.5)
    else:
        coherence = max(0.0, base_coherence)

    fragmentation_risk = 1.0 - coherence

    # Determine coordination signal by holon type
    htype = holon.holon_type
    if htype in ("cell", "eukaryotic_cell", "prokaryotic_cell"):
        signal = "cell_signaling"
    elif htype in ("multicellular_organism", "person"):
        signal = "neural_immune_endocrine"
    elif htype in ("civilization", "organization"):
        signal = "shared_culture_institutions"
    elif htype in ("galaxy", "stellar_system", "planet"):
        signal = "gravitational_field"
    else:
        signal = "archetypal_unity"

    return SpiritCoherence(
        coherence_level=coherence,
        fragmentation_risk=fragmentation_risk,
        channeled_source="intelligent_infinity",
        coordination_signal=signal,
    )


# ─── The full cycle ───────────────────────────────────────────────────────

def compute_specialization(holon: Holon) -> SpecializationCycle:
    """Compute the full 5-step specialization cycle for a holon (Doc 09e).

    This is the canonical entry point — `holos specialize <holon_id>` calls this.
    """
    # Determine substrate type from octave_id
    octave_id = holon.meta.get("octave_id", "gross")
    substrate_type = octave_id if octave_id in ("gross", "subtle", "causal") else "gross"

    # Determine resolution R from scale_code
    scale = holon.scale_code
    R = 10  # default
    if scale and scale.startswith("S"):
        try:
            num = int(scale[1:3])
            # Map S-codes to R values (approximate)
            if num <= 6:
                R = num
            elif num <= 10:
                R = 7 + (num - 7)
            elif num <= 15:
                R = 11 + (num - 11)
            else:
                R = min(19, 16 + (num - 16))
        except (ValueError, IndexError):
            pass

    # Step 1: Detect catalytic interference
    interference = detect_catalytic_interference(holon)

    # Step 2: Form membranes
    membranes = form_membranes(interference, substrate_type)

    # Step 3: Spawn sub-holons
    sub_holons = spawn_sub_holons(membranes, holon)

    # Step 4: Integrate into parent greater-cycle
    parent_sig = float(holon.meta.get("archetypal_mind", {})
                       .get("greater_cycle", {})
                       .get("significator", {})
                       .get("mass", 0.5))
    integration = integrate_into_parent(sub_holons, parent_sig)

    # Step 5: Assess spirit coherence
    coherence = assess_spirit_coherence(sub_holons, holon)

    return SpecializationCycle(
        holon_id=holon.holon_id or holon.path.name,
        resolution_R=R,
        substrate_type=substrate_type,
        step1_interference=interference,
        step2_membranes=membranes,
        step3_sub_holons=sub_holons,
        step4_parent_integration=integration,
        step5_spirit_coherence=coherence,
        computed_at=datetime.now(_IST).isoformat(timespec="seconds"),
        synthesis_status="ai-draft",  # Doc 09e is ai-draft
    )


def write_specialization_to_meta(holon: Holon, cycle: Optional[SpecializationCycle] = None,
                                  *, agent: str = "holos-cli") -> SpecializationCycle:
    """Compute (if needed) and write specialization cycle to _meta.yaml.

    Emits a provenance event.
    """
    from .holon import write_meta_with_provenance
    if cycle is None:
        cycle = compute_specialization(holon)
    holon.meta["specialization"] = cycle.to_dict()
    write_meta_with_provenance(holon.path, holon.meta, agent=agent,
                                action="specialization-computed", target="specialization",
                                status=cycle.synthesis_status,
                                sub_holon_count=len(cycle.step3_sub_holons),
                                transformation_fired=cycle.step4_parent_integration.transformation_fired)
    return cycle


def read_specialization_from_meta(holon: Holon) -> Optional[SpecializationCycle]:
    """Read specialization cycle from _meta.yaml, or None if absent."""
    block = holon.meta.get("specialization")
    if not block:
        return None
    # Reconstruct from dict
    return SpecializationCycle(
        holon_id=block.get("holon_id", ""),
        resolution_R=block.get("resolution_R", 10),
        substrate_type=block.get("substrate_type", "gross"),
        step1_interference=CatalyticInterference(
            detected=block.get("step1_interference", {}).get("detected", False),
            catalyst_classes=block.get("step1_interference", {}).get("catalyst_classes", []),
            interference_pairs=[tuple(p) for p in block.get("step1_interference", {}).get("interference_pairs", [])],
            gz_deficit=block.get("step1_interference", {}).get("gz_deficit", 0.0),
            substrate_contamination=block.get("step1_interference", {}).get("substrate_contamination", 0.0),
        ),
        step2_membranes=[Membrane(**m) for m in block.get("step2_membranes", [])],
        step3_sub_holons=[SubHolon(**s) for s in block.get("step3_sub_holons", [])],
        step4_parent_integration=ParentIntegration(**block.get("step4_parent_integration", {})),
        step5_spirit_coherence=SpiritCoherence(**block.get("step5_spirit_coherence", {})),
        computed_at=block.get("computed_at", ""),
        synthesis_status=block.get("synthesis_status", "ai-draft"),
    )
