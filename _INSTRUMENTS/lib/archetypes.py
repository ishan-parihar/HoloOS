"""archetypes.py — The 22-Archetype Registry.

Loads the 22 archetype JSONs from the witness (03_Witnesses/01_law_of_one/_raw/archetypes/)
and merges them with the ontology's anchor-derived archetype data (from Docs 03.1, 03.2,
04.2.1-3, 08.8.26, 08.8.40). Provides query functions for the CLI/MCP.

Per 08.8.41 — the CLI operates on the UNION of the witness data and the ontology data,
clearly labeling which is which. The ONTOLOGY fields are the PRIMARY articulation
(anchor-derived); the WITNESS fields are the CORROBORATION (voice preserved).

Usage:
    from lib.archetypes import ArchetypeRegistry
    reg = ArchetypeRegistry()
    reg.load()
    arch = reg.get(1)  # Matrix of the Mind
    grid = reg.get_grid()
    vertical = reg.get_vertical("M")
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


# ─── Constants ────────────────────────────────────────────────

ROLES = ["M", "P", "C", "E", "S", "T", "G"]
ROLE_NAMES = {
    "M": "Matrix",
    "P": "Potentiator",
    "C": "Catalyst",
    "E": "Experience",
    "S": "Significator",
    "T": "Transformation",
    "G": "Great Way",
    "Ch": "Choice",
}
ROLE_FUNCTIONS = {
    "M": "Current-state organizer — the structured present configuration that preserves identity, classifies input, and converts perturbation into usable state-update.",
    "P": "Latent-state generator — the reachable possibility field that receives integrated state-update and returns refined future input.",
    "C": "Input perturbation — any unprocessed pressure that crosses, or attempts to cross, the holon's boundary.",
    "E": "Integrated state-update — the processed result of Catalyst digestion, stored as changed configuration and future response-bias.",
    "S": "Persistent identity-pattern — the continuity pattern accumulated from state-updates and exposed to macro-transition pressure.",
    "T": "Threshold restructuring event — a state-transition event that forces the identity-pattern to reorganize or fail.",
    "G": "Operating environment — the larger context that receives directional outputs and generates threshold pressures.",
    "Ch": "Directional commitment — the direction-setting output emitted by a transformed identity-pattern into its operating environment.",
}

COMPLEXES = ["Mind", "Body", "Spirit"]
COMPLEX_SUBSTRATES = {"Mind": "Subtle (cognitive)", "Body": "Gross (physical)", "Spirit": "Causal (existential)"}

# The 7×3 grid: archetype_number → (role, complex)
ARCHETYPE_MAP = {
    1: ("M", "Mind"), 2: ("P", "Mind"), 3: ("C", "Mind"), 4: ("E", "Mind"),
    5: ("S", "Mind"), 6: ("T", "Mind"), 7: ("G", "Mind"),
    8: ("M", "Body"), 9: ("P", "Body"), 10: ("C", "Body"), 11: ("E", "Body"),
    12: ("S", "Body"), 13: ("T", "Body"), 14: ("G", "Body"),
    15: ("M", "Spirit"), 16: ("P", "Spirit"), 17: ("C", "Spirit"), 18: ("E", "Spirit"),
    19: ("S", "Spirit"), 20: ("T", "Spirit"), 21: ("G", "Spirit"),
    22: ("Ch", "Choice"),
}

# The vertical variants (per 08.8.40 §1.2)
VERTICAL_VARIANTS = {
    "M": {"Mind": "ACTIVE (consciousness, will, the unmoved activator)",
           "Body": "ALWAYS-ACTIVE (balanced working, unrestricted motion)",
           "Spirit": "RECEPTIVE (night of the soul, primeval darkness, infinitely receptive)"},
    "P": {"Mind": "DEEP-SEA (the unconscious, gradual, deep)",
           "Body": "WISDOM (regulatory judgment)",
           "Spirit": "LIGHTNING (sudden awakening, illuminating)"},
    "C": {"Mind": "SENSORY INPUT (that which assaults the senses)",
           "Body": "OTHER-SELF INTERACTION (the energy web)",
           "Spirit": "HOPE/FAITH (the illumination that changes viewpoint)"},
    "E": {"Mind": "CONTINUING BIAS (stored material)",
           "Body": "PROCESSED CATALYST (the Enchantress, further seed)",
           "Spirit": "POLARITY INFLUENCE (working with the unhappy)"},
    "S": {"Mind": "THE HEART (the dynamic seeking entity)",
           "Body": "THE HARVEST (accumulated biases)",
           "Spirit": "THE FLUX (the power-rate)"},
    "T": {"Mind": "THE CHOICE-POINT (STO vs. STS)",
           "Body": "DEATH/REBIRTH (transformation to higher-vibration)",
           "Spirit": "THE SARCOPHAGUS (material transformed to infinite)"},
    "G": {"Mind": "THE FRAMEWORK (the Chariot)",
           "Body": "THE ALCHEMIST (the manifestation-instrument)",
           "Spirit": "INFINITY CONTACT (the World, intelligent infinity)"},
}

# The protocol-archetype correspondence (per 08.8.40 §2)
PROTOCOL_PHASES = {
    1: {"name": "Silence", "activation": "M→P (open the Matrix↔Potentiator coupling, thin the Veil)",
        "mind": (1, 2), "body": (8, 9), "spirit": (15, 16)},
    2: {"name": "Self-Acceptance", "activation": "C→E (the charge-balancing is the Catalyst→Experience processing)",
        "mind": (3, 4), "body": (10, 11), "spirit": (17, 18)},
    3: {"name": "Other-Examination", "activation": "E→S (the crystallization of the Significator)",
        "mind": (4, 5), "body": (11, 12), "spirit": (18, 19)},
    4: {"name": "Other-Acceptance", "activation": "S→T (the preparation for Transformation)",
        "mind": (5, 6), "body": (12, 13), "spirit": (19, 20)},
    5: {"name": "Geometrical-Overview", "activation": "T→G (the Great Way realization)",
        "mind": (6, 7), "body": (13, 14), "spirit": (20, 21)},
}

# The bidirectional couplings (per 08.8.40 §4.2)
BIDIRECTIONAL_COUPLINGS = [
    {"pair": "Mind↔Body", "direction": "Mind→Body", "edge": "Mind's E → Body's C",
     "description": "The Mind's accumulated Experience crystallizes into the Body's substrate as biological biases."},
    {"pair": "Mind↔Body", "direction": "Body→Mind", "edge": "Body's E → Mind's C",
     "description": "The Body's processed catalyst provides the signal-quality that the Mind interprets."},
    {"pair": "Mind↔Spirit", "direction": "Mind→Spirit", "edge": "Mind's S → Spirit's T",
     "description": "The Mind's crystallized Significator is the substrate on which the Spirit's Transformation operates."},
    {"pair": "Mind↔Spirit", "direction": "Spirit→Mind", "edge": "Spirit's E → Mind's C",
     "description": "The Spirit's experiential insight provides the Mind with catalyst it couldn't generate alone (only after Mind's S crystallizes)."},
    {"pair": "Body↔Spirit", "direction": "Body→Spirit", "edge": "Body's G → Spirit's shuttle",
     "description": "The Body's sacramental state (Great Way/Alchemist) provides the physical conduit for the Spirit's shuttle."},
    {"pair": "Body↔Spirit", "direction": "Spirit→Body", "edge": "Spirit's G → Body's conduit",
     "description": "The Spirit's contact with intelligent infinity (Great Way/World) is what the Body's sacramental state conduits."},
]


@dataclass
class Archetype:
    """A single archetype — the unified data model merging ontology + witness."""
    number: int
    name: str
    complex: str  # "Mind" | "Body" | "Spirit" | "Choice"
    role: str     # "M" | "P" | "C" | "E" | "S" | "T" | "G" | "Ch"
    tarot_card: str = ""

    # ONTOLOGY fields (anchor-derived)
    ontology_function: str = ""        # the invariant function (from Doc 08.8.26 §1)
    domain_anatomy: str = ""           # the complex-specific articulation (from Doc 04.2.x §4)
    ideal_balance: str = ""            # the balance condition (from Doc 04.2.x §4)
    vertical_variant: str = ""         # the vertical relationship (from Doc 08.8.40 §1.2)
    protocol_phase: int = 0           # which protocol phase activates this archetype
    protocol_phase_name: str = ""

    # WITNESS fields (corroborating — voice preserved)
    witness_core_concept: str = ""
    witness_characteristics: list = field(default_factory=list)
    before_veiling: str = ""
    after_veiling: str = ""
    symbolic_elements: dict = field(default_factory=dict)
    key_teachings: list = field(default_factory=list)
    synonyms: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "number": self.number,
            "name": self.name,
            "complex": self.complex,
            "role": self.role,
            "role_name": ROLE_NAMES.get(self.role, self.role),
            "tarot_card": self.tarot_card,
            "ontology_function": self.ontology_function,
            "domain_anatomy": self.domain_anatomy,
            "ideal_balance": self.ideal_balance,
            "vertical_variant": self.vertical_variant,
            "protocol_phase": self.protocol_phase,
            "protocol_phase_name": self.protocol_phase_name,
            "witness_core_concept": self.witness_core_concept,
            "witness_characteristics": self.witness_characteristics,
            "before_veiling": self.before_veiling,
            "after_veiling": self.after_veiling,
            "symbolic_elements": self.symbolic_elements,
            "key_teachings": self.key_teachings,
            "synonyms": self.synonyms,
        }


class ArchetypeRegistry:
    """The registry of all 22 archetypes — loads, indexes, and queries."""

    DEFAULT_ARCHETYPES_PATH = "_THEORY/03_Witnesses/01_law_of_one/_raw/archetypes"

    # The domain-specific anatomy from Docs 04.2.1-3 §4 (one paragraph per archetype)
    DOMAIN_ANATOMY = {
        1: "The unmoving activator of mind activity: the reference-frame that reaches toward experience.",
        2: "The deep resource or sea of potential into which consciousness dips to create, ideate, and become more self-aware.",
        3: "All unprocessed perception, thought, memory, dream, symbol, and relational meaning that comes before attention.",
        4: "Processed Catalyst stored in the unconscious as continuing bias that tunes future perception.",
        5: "The dynamic learner that absorbs, seeks, wills to know, and is acted upon by conscious/unconscious movement.",
        6: "The reorientation of mind when it must choose how to use deep-mind resources and why it seeks knowledge.",
        7: "The time/space framework within which the Mind archetypes move after veiling.",
        8: "Balanced working or even functioning — unrestricted motion, always active with no means of being inactive.",
        9: "That which, being informed, regulates activity — wisdom, for only through judgment can unceasing activities be experienced usefully.",
        10: "Interaction with other-selves — experiences entering the energy web and vibratory perceptions of the mind/body/spirit complex.",
        11: "Catalyst that has been processed — the Enchantress, producing further seed for growth.",
        12: "The harvest of biases of all previous incarnational experiences, offering biases to meet new experience.",
        13: "Death and rebirth — the body transformed to a higher-vibration body for additional learning.",
        14: "The Alchemist — the mirror image of the thrust of activity of mind; the body as instrument of manifestation.",
        15: "The Night of the Soul or Primeval Darkness — that which is not capable of movement or work; infinitely receptive.",
        16: "The most sudden awakening, illuminating, and generative influence — Lightning.",
        17: "Hope (preferably Faith) — the illumination that begins to cause changes in the adept's viewpoint.",
        18: "The Moon — the more manifest of influences upon the polarity of the adept; even unhappy experiences may be worked with.",
        19: "The Sun — the flux or flux-rate; the measure of the power of the adept.",
        20: "The Sarcophagus — the material world transformed by the spirit into that which is infinite and eternal.",
        21: "Contact with intelligent infinity and intelligent energy — the Universe or World; the energy of the Logos.",
        22: "The fundamental choice of polarity (STO or STS) — the unifying archetype that brings together Mind, Body, and Spirit.",
    }

    IDEAL_BALANCE = {
        1: "Silent enough to know itself; active enough to initiate attention.",
        2: "Accessible without flooding; veiled enough to preserve seeking; responsive enough to potentiate experience.",
        3: "Loaded enough to polarize; filtered enough to avoid overwhelm.",
        4: "Bias becomes wisdom rather than fixation or projection.",
        5: "Bounded enough to remain a coherent knower; plastic enough to learn.",
        6: "Deep-mind access is chosen consciously; the interior model does not get captured by its own projections.",
        7: "The mind sees the path, veil, limits, and possible movement of its own work.",
        8: "The body's unrestricted motion is channeled into useful modes by the Potentiator's wisdom.",
        9: "Judgment regulates without repressing; the body's activity is experienced in useful modes.",
        10: "Other-self catalyst is processed without distortion; the energy web is navigated coherently.",
        11: "Processed catalyst produces further seed for growth without creating fixation.",
        12: "Harvested biases meet new experience without projecting the past onto the present.",
        13: "Death/rebirth is accepted as each moment's transformation; the body ascends to higher vibration.",
        14: "The body's alchemical work mirrors the mind's thrust; manifestation serves the fruits of mind and spirit.",
        15: "The primeval darkness is accepted as the ground; the receptive matrix holds without acting.",
        16: "The lightning strikes when needed; the sudden awakening is integrated rather than overwhelming.",
        17: "Hope/faith changes the viewpoint without bypassing the catalyst; the illumination is grounded.",
        18: "Even the unhappy experiences are worked with until light descends; polarity is integrated.",
        19: "The flux-rate measures the adept's power; the Significator radiates or absorbs coherently.",
        20: "The material world is transformed to the infinite; the sarcophagus is the gateway.",
        21: "Contact with intelligent infinity is ordinary; the World is the natural state.",
        22: "The polarity commitment (STO/STS) is made consciously; the three complexes are unified.",
    }

    def __init__(self, repo_root: Optional[str] = None):
        if repo_root is None:
            current = Path(__file__).resolve().parent.parent.parent
            repo_root = str(current)
        self.repo_root = Path(repo_root)
        self.archetypes_path = self.repo_root / self.DEFAULT_ARCHETYPES_PATH
        self.archetypes: list[Archetype] = []
        self._by_number: dict[int, Archetype] = {}
        self._by_role: dict[str, list[Archetype]] = {}
        self._by_complex: dict[str, list[Archetype]] = {}

    def load(self) -> None:
        """Load all 22 archetypes from the witness JSONs and merge with ontology data."""
        self.archetypes = []
        # Load Mind (1-7), Body (8-14), Spirit (15-21)
        complex_dirs = {"Mind": "mind", "Body": "body", "Spirit": "spirit"}
        for complex_name, subdir in complex_dirs.items():
            complex_path = self.archetypes_path / subdir
            if not complex_path.exists():
                continue
            for json_file in sorted(complex_path.glob("*.json")):
                with open(json_file) as f:
                    data = json.load(f)
                arch_data = data.get("archetype", data)
                number = arch_data.get("number")
                if number is None:
                    continue
                arch = self._build_archetype(arch_data, number, complex_name)
                self.archetypes.append(arch)

        # Load the Choice (22)
        choice_path = self.archetypes_path / "archetype_22_the_choice.json"
        if choice_path.exists():
            with open(choice_path) as f:
                data = json.load(f)
            arch_data = data.get("archetype", data)
            arch = self._build_archetype(arch_data, 22, "Choice")
            self.archetypes.append(arch)

        self._rebuild_indexes()

    def _build_archetype(self, witness_data: dict, number: int, complex_name: str) -> Archetype:
        """Build an Archetype from the witness data + the ontology data."""
        role, _ = ARCHETYPE_MAP.get(number, ("?", complex_name))
        desc = witness_data.get("description", {})

        # Determine protocol phase
        protocol_phase = 0
        protocol_phase_name = ""
        for phase_num, phase_data in PROTOCOL_PHASES.items():
            for ckey in ("mind", "body", "spirit"):
                if number in phase_data.get(ckey, ()):
                    protocol_phase = phase_num
                    protocol_phase_name = phase_data["name"]
                    break

        return Archetype(
            number=number,
            name=witness_data.get("name", f"Archetype {number}"),
            complex=complex_name,
            role=role,
            tarot_card=witness_data.get("tarot_card", ""),
            ontology_function=ROLE_FUNCTIONS.get(role, ""),
            domain_anatomy=self.DOMAIN_ANATOMY.get(number, ""),
            ideal_balance=self.IDEAL_BALANCE.get(number, ""),
            vertical_variant=VERTICAL_VARIANTS.get(role, {}).get(complex_name, ""),
            protocol_phase=protocol_phase,
            protocol_phase_name=protocol_phase_name,
            witness_core_concept=desc.get("core_concept", "") if isinstance(desc, dict) else str(desc)[:200],
            witness_characteristics=desc.get("primary_characteristics", []) if isinstance(desc, dict) else [],
            before_veiling=str(witness_data.get("before_veiling", {}).get("nature", "")) if isinstance(witness_data.get("before_veiling"), dict) else str(witness_data.get("before_veiling", ""))[:200],
            after_veiling=str(witness_data.get("after_veiling", {}).get("effect", "")) if isinstance(witness_data.get("after_veiling"), dict) else str(witness_data.get("after_veiling", ""))[:200],
            symbolic_elements=witness_data.get("symbolic_elements", {}),
            key_teachings=witness_data.get("key_teachings", []),
            synonyms=witness_data.get("synonyms", []),
        )

    def _rebuild_indexes(self) -> None:
        self._by_number = {a.number: a for a in self.archetypes}
        self._by_role = {}
        self._by_complex = {}
        for a in self.archetypes:
            self._by_role.setdefault(a.role, []).append(a)
            self._by_complex.setdefault(a.complex, []).append(a)

    # ─── Queries ──────────────────────────────────────────────

    def get(self, number: int) -> Optional[Archetype]:
        return self._by_number.get(number)

    def get_vertical(self, role: str) -> list[Archetype]:
        """Get the 3 complex-specific variants for a role (e.g., "M" → [1, 8, 15])."""
        return self._by_role.get(role, [])

    def get_complex(self, complex_name: str) -> list[Archetype]:
        """Get all 7 archetypes in a complex."""
        return self._by_complex.get(complex_name, [])

    def get_grid(self) -> dict:
        """Get the full 7×3 grid + the Choice."""
        grid = {}
        for role in ROLES:
            grid[role] = {}
            for complex_name in COMPLEXES:
                archs = [a for a in self.archetypes if a.role == role and a.complex == complex_name]
                grid[role][complex_name] = archs[0].to_dict() if archs else None
        # Add the Choice
        choice = self._by_number.get(22)
        grid["Ch"] = choice.to_dict() if choice else None
        return grid

    def get_protocol_mapping(self) -> dict:
        """Get the 5-phase → archetype-activation mapping."""
        result = {}
        for phase_num, phase_data in PROTOCOL_PHASES.items():
            result[phase_num] = {
                "name": phase_data["name"],
                "activation": phase_data["activation"],
                "mind": [self.get(n).to_dict() for n in phase_data["mind"] if self.get(n)],
                "body": [self.get(n).to_dict() for n in phase_data["body"] if self.get(n)],
                "spirit": [self.get(n).to_dict() for n in phase_data["spirit"] if self.get(n)],
            }
        return result

    def get_couplings(self) -> list:
        """Get the bidirectional Mind↔Body↔Spirit coupling edges."""
        return BIDIRECTIONAL_COUPLINGS

    def list_all(self) -> list[Archetype]:
        return sorted(self.archetypes, key=lambda a: a.number)

    # ─── Formatting ───────────────────────────────────────────

    def format_grid(self) -> str:
        lines = [
            "📐 The 7×3 Archetype Grid + the Choice",
            "",
            f"         │ {'MIND (1-7)':<18} │ {'BODY (8-14)':<18} │ {'SPIRIT (15-21)':<20}",
            "─────────┼───────────────────┼───────────────────┼────────────────────",
        ]
        for role in ROLES:
            row = f"{role:<9}│"
            for complex_name in COMPLEXES:
                archs = [a for a in self.archetypes if a.role == role and a.complex == complex_name]
                if archs:
                    a = archs[0]
                    cell = f" {a.number}. {a.tarot_card:<14}"
                else:
                    cell = f" {'—':<18}"
                row += f"{cell}│"
            lines.append(row)
            # Vertical variant row
            row2 = f"{'':9}│"
            for complex_name in COMPLEXES:
                vv = VERTICAL_VARIANTS.get(role, {}).get(complex_name, "")
                short_vv = vv.split(" (")[0] if vv else ""
                row2 += f" {short_vv:<18}│"
            lines.append(row2)
            lines.append("─────────┼───────────────────┼───────────────────┼────────────────────")
        # The Choice
        choice = self._by_number.get(22)
        if choice:
            lines.append(f"Ch       │ 22. THE CHOICE — the directional commitment (STO/STS)")
            lines.append(f"         │ Activates at T-stage of each complex's cycle")
        lines.append("")
        return "\n".join(lines)

    def format_vertical(self, role: str) -> str:
        archs = self.get_vertical(role)
        if not archs:
            return f"No archetypes found for role: {role}"
        role_name = ROLE_NAMES.get(role, role)
        lines = [
            f"🔗 Vertical Variants for {role} ({role_name})",
            f"   Invariant function: {ROLE_FUNCTIONS.get(role, '?')[:150]}",
            "",
        ]
        for a in archs:
            lines.append(f"  ┌─ {a.complex} ({a.number}) — {a.tarot_card}")
            lines.append(f"  │  Variant: {a.vertical_variant}")
            lines.append(f"  │  Ontology: {a.domain_anatomy[:120]}")
            lines.append(f"  │  Balance: {a.ideal_balance[:120]}")
            lines.append(f"  │  Witness: \"{a.witness_core_concept[:120]}\"")
            if a.protocol_phase:
                lines.append(f"  │  Protocol: Phase {a.protocol_phase} ({a.protocol_phase_name})")
            lines.append(f"  └─")
            lines.append("")
        return "\n".join(lines)

    def format_complex(self, complex_name: str) -> str:
        archs = self.get_complex(complex_name)
        if not archs:
            return f"No archetypes found for complex: {complex_name}"
        substrate = COMPLEX_SUBSTRATES.get(complex_name, "?")
        lines = [
            f"🧩 {complex_name.upper()} COMPLEX — {substrate}",
            f"   {len(archs)} archetypes",
            "",
        ]
        for a in archs:
            lines.append(f"  {a.number}. {a.name} ({a.tarot_card})")
            lines.append(f"     Role: {a.role} ({ROLE_NAMES.get(a.role, '?')})")
            lines.append(f"     Ontology: {a.domain_anatomy[:150]}")
            lines.append(f"     Balance: {a.ideal_balance[:120]}")
            if a.protocol_phase:
                lines.append(f"     Protocol: Phase {a.protocol_phase} ({a.protocol_phase_name})")
            lines.append("")
        return "\n".join(lines)

    def format_protocol(self) -> str:
        lines = [
            "⚙️ The 5-Phase Protocol = The Archetype-Activation Sequence",
            "",
        ]
        for phase_num in sorted(PROTOCOL_PHASES.keys()):
            pd = PROTOCOL_PHASES[phase_num]
            lines.append(f"  Phase {phase_num} ({pd['name']})")
            lines.append(f"    Activation: {pd['activation']}")
            for ckey in ("mind", "body", "spirit"):
                nums = pd[ckey]
                arch_names = []
                for n in nums:
                    a = self.get(n)
                    if a:
                        arch_names.append(f"{n}.{a.tarot_card}")
                lines.append(f"    {ckey:<7}: {' → '.join(arch_names)}")
            lines.append("")
        lines.append("  + The Choice (22) activates at T-stage of each complex's cycle")
        lines.append("")
        return "\n".join(lines)

    def format_couplings(self) -> str:
        lines = [
            f"🔗 Bidirectional Couplings ({len(BIDIRECTIONAL_COUPLINGS)} edges)",
            "",
        ]
        for c in BIDIRECTIONAL_COUPLINGS:
            lines.append(f"  {c['pair']} ({c['direction']})")
            lines.append(f"    Edge: {c['edge']}")
            lines.append(f"    {c['description'][:150]}")
            lines.append("")
        return "\n".join(lines)

    def format_show(self, number: int) -> str:
        a = self.get(number)
        if not a:
            return f"Archetype not found: {number}"
        lines = [
            f"┌{'═' * 66}┐",
            f"│  ARCHETYPE {a.number}: {a.name}",
            f"│  Complex: {a.complex}  │  Role: {a.role} ({ROLE_NAMES.get(a.role, '?')})  │  Tarot: {a.tarot_card}",
            f"├{'─' * 66}┤",
            f"│",
            f"│  ┌── ONTOLOGY (anchor-derived) ──────────────────────────────┐",
            f"│  │ Invariant function: {a.ontology_function[:120]}",
            f"│  │ Domain anatomy: {a.domain_anatomy[:120]}",
            f"│  │ Ideal balance: {a.ideal_balance[:120]}",
            f"│  │ Vertical variant: {a.vertical_variant[:120]}",
            f"│  │ Protocol phase: Phase {a.protocol_phase} ({a.protocol_phase_name})" if a.protocol_phase else "",
            f"│  └──────────────────────────────────────────────────────────┘",
            f"│",
            f"│  ┌── WITNESS (corroborating — W-LOO-ARCHSYS) ───────────────┐",
            f"│  │ Core concept: \"{a.witness_core_concept[:120]}\"",
        ]
        if a.synonyms:
            lines.append(f"│  │ Synonyms: {', '.join(a.synonyms)}")
        if a.before_veiling:
            lines.append(f"│  │ Before veiling: {a.before_veiling[:120]}")
        if a.after_veiling:
            lines.append(f"│  │ After veiling: {a.after_veiling[:120]}")
        if a.key_teachings:
            for kt in a.key_teachings[:3]:
                lines.append(f"│  │ Teaching: \"{kt[:120]}\"")
        lines.append(f"│  └──────────────────────────────────────────────────────────┘")
        lines.append(f"│")
        lines.append(f"└{'═' * 66}┘")
        lines.append("")
        # Filter out empty strings from the conditional
        return "\n".join(l for l in lines if l)

    def format_list(self) -> str:
        lines = ["📋 All 22 Archetypes", ""]
        for a in self.list_all():
            lines.append(f"  {a.number:>2}. {a.name:<35} [{a.complex:<7}] {a.role:<2} ({a.tarot_card})")
        lines.append("")
        return "\n".join(lines)
