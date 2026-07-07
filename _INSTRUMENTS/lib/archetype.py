"""archetype.py — Archetype file generation and management for holons, plus the 8-role archetypal anatomy.

Each holon can have up to 8 archetype role files stored under
``{holon_path}/_Archetypes/{role}.md``, containing ray-tempered
descriptions drawn from ELEMENT_TEMPLATES in the ontology module.

⚠️ DEPRECATED (per 08.8.41): The 22-archetype registry functions are superseded by archetypes.py (the
ArchetypeRegistry). This module provides the ArchetypeRole / ArchetypalConfiguration
classes used by synthesis.py and agent_api.py for the metabolic-load computation, as well as
the archetype file generation capabilities used by the CLI.
"""

from __future__ import annotations
import os
from pathlib import Path
import yaml
from dataclasses import dataclass, field
from typing import Optional, Iterable, Dict, Any, List

from .ontology import ELEMENT_TEMPLATES
from .holon import Holon
from .attractor import ArchetypalLoads, CouplingTensor, AttractorField

# ── constants (from file generation) ───────────────────────────

ARCHETYPE_ROLES: list[str] = [
    "matrix",
    "potentiator",
    "catalyst",
    "experience",
    "significator",
    "transformation",
    "great_way",
    "choice",
]

ARCHETYPE_LABELS: dict[str, str] = {
    "matrix":         "Matrix (M)",
    "potentiator":    "Potentiator (P)",
    "catalyst":       "Catalyst (C)",
    "experience":     "Experience (E)",
    "significator":   "Significator (S)",
    "transformation": "Transformation (T)",
    "great_way":      "Great Way (G)",
    "choice":         "Choice (Ch)",
}

_RAYS = ["red", "orange", "yellow", "green", "blue", "indigo", "violet"]


# ── public API (file generation) ───────────────────────────────

def generate_archetype_file(role: str, holon_meta: dict) -> str:
    """Generate complete markdown content for a single archetype file.

    The content includes YAML frontmatter (role, label, holon_id,
    holon_name) followed by ray-tempered descriptions from
    ELEMENT_TEMPLATES.

    Args:
        role: One of ARCHETYPE_ROLES.
        holon_meta: The holon's ``_meta.yaml`` content as a dict.

    Returns:
        Complete file content as a string.
    """
    if role not in ARCHETYPE_LABELS:
        raise ValueError(f"Unknown archetype role: {role!r}. "
                         f"Valid roles: {', '.join(ARCHETYPE_ROLES)}")

    label = ARCHETYPE_LABELS[role]
    holon_id = holon_meta.get("holon_id", "H.unknown")
    holon_name = holon_meta.get("name", "Unknown Holon")

    lines = []
    lines.append("---")
    lines.append(f"role: {role}")
    lines.append(f"label: {label}")
    lines.append(f"holon_id: {holon_id}")
    lines.append(f"holon_name: {holon_name}")
    lines.append("synthesis_status: ai-draft")
    lines.append("---")
    lines.append("")
    lines.append(f"# {label}")
    lines.append("")
    lines.append(f"Archetype role for **{holon_name}** (`{holon_id}`).")
    lines.append("")

    # append templates if found
    for ray in _RAYS:
        key = f"{role}_{ray}"
        desc = ELEMENT_TEMPLATES.get(key)
        if desc:
            lines.append(f"## {ray.capitalize()} Ray")
            lines.append("")
            lines.append(desc.strip())
            lines.append("")

    return "\n".join(lines)


def write_archetype_files(holon_path: Path) -> int:
    """Create ``_Archetypes/`` directory and write all 8 archetype files.

    If files already exist, they are NOT overwritten.

    Args:
        holon_path: Path to the holon directory.

    Returns:
        Number of files written.
    """
    meta_path = holon_path / "_meta.yaml"
    if not meta_path.is_file():
        raise FileNotFoundError(f"Holon metadata not found at {meta_path}")

    with open(meta_path, "r", encoding="utf-8") as f:
        meta = yaml.safe_load(f) or {}

    arch_dir = holon_path / "_Archetypes"
    arch_dir.mkdir(exist_ok=True)

    written = 0
    for role in ARCHETYPE_ROLES:
        content = generate_archetype_file(role, meta)
        file_path = arch_dir / f"{role}.md"
        if not file_path.exists():
            file_path.write_text(content, encoding="utf-8")
            written += 1
    return written


def read_archetype(holon_path: Path, role: str) -> dict:
    """Read a single archetype file and return parsed frontmatter + content.

    Args:
        holon_path: Path to the holon directory.
        role: One of ARCHETYPE_ROLES.

    Returns:
        Dict with "frontmatter" (dict) and "body" (str).
    """
    if role not in ARCHETYPE_ROLES:
        raise ValueError(f"Unknown archetype role: {role!r}")

    file_path = holon_path / "_Archetypes" / f"{role}.md"
    if not file_path.is_file():
        raise FileNotFoundError(f"Archetype file not found: {file_path}")

    text = file_path.read_text(encoding="utf-8")
    parts = text.split("---")
    if len(parts) >= 3:
        fm = yaml.safe_load(parts[1]) or {}
        body = "---".join(parts[2:]).strip()
    else:
        fm = {}
        body = text.strip()

    return {"frontmatter": fm, "body": body}


def list_archetypes(holon_path: Path) -> list[str]:
    """List which archetype role files exist for a holon.

    Args:
        holon_path: Path to the holon directory.

    Returns:
        Sorted list of role names whose ``.md`` files exist under
        ``_Archetypes/``.
    """
    arch_dir = holon_path / "_Archetypes"
    if not arch_dir.is_dir():
        return []

    existing: list[str] = []
    for role in ARCHETYPE_ROLES:
        if (arch_dir / f"{role}.md").is_file():
            existing.append(role)
    return existing


# ─── Role definitions (from metabolic computation) ─────────────────────────

# The 8 functional roles in canonical order (Loop A then Loop B)
ROLES = ("M", "P", "C", "E", "S", "T", "G", "Ch")

# Loop membership
LOOP_A_ROLES = ("M", "C", "P", "E")  # Lesser Cycle (note: canonical digestion order)
LOOP_B_ROLES = ("S", "T", "G", "Ch")  # Greater Cycle

# Role metadata: full name, loop, reservoir/currency, what it reads
ROLE_METADATA = {
    "M":  {"name": "Matrix",         "loop": "A", "kind": "reservoir",  "reads": "A_M magnitude"},
    "P":  {"name": "Potentiator",    "loop": "A", "kind": "reservoir",  "reads": "A_P magnitude"},
    "C":  {"name": "Catalyst",       "loop": "A", "kind": "currency",   "reads": "|c_in| (ingested perturbation)"},
    "E":  {"name": "Experience",     "loop": "A", "kind": "currency",   "reads": "|e_t| (generated state-update)"},
    "S":  {"name": "Significator",   "loop": "B", "kind": "reservoir",  "reads": "||S_t|| (identity-pattern mass)"},
    "T":  {"name": "Transformation", "loop": "B", "kind": "currency",   "reads": "|T_t| (threshold pressure)"},
    "G":  {"name": "Great Way",      "loop": "B", "kind": "reservoir",  "reads": "A_G magnitude"},
    "Ch": {"name": "Choice",         "loop": "B", "kind": "currency",   "reads": "||Ch_t|| (commitment magnitude)"},
}

# The 22 named archetypes (Doc 08b) mapped to their functional role + complex.
# Mind complex: archetypes 1-7 → all map to functional roles within the Mind LC
# Body complex: archetypes 8-14 → Body LC
# Spirit complex: archetypes 15-21 → Spirit LC
# Choice: archetype 22 → the meta-pivot (Ch role, valence-free)
NAMED_ARCHETYPES = {
    # Mind complex (interior model)
    1:  {"name": "The Magician",            "complex": "Mind",   "role": "M"},
    2:  {"name": "The High Priestess",      "complex": "Mind",   "role": "P"},
    3:  {"name": "The Empress",             "complex": "Mind",   "role": "C"},
    4:  {"name": "The Emperor",             "complex": "Mind",   "role": "E"},
    5:  {"name": "The Hierophant",          "complex": "Mind",   "role": "S"},
    6:  {"name": "The Lovers",              "complex": "Mind",   "role": "T"},
    7:  {"name": "The Chariot",             "complex": "Mind",   "role": "G"},
    # Body complex (operational substrate)
    8:  {"name": "Strength",                "complex": "Body",   "role": "M"},
    9:  {"name": "The Hermit",              "complex": "Body",   "role": "P"},
    10: {"name": "Wheel of Fortune",        "complex": "Body",   "role": "C"},
    11: {"name": "Justice",                 "complex": "Body",   "role": "E"},
    12: {"name": "The Hanged Man",          "complex": "Body",   "role": "S"},
    13: {"name": "Death",                   "complex": "Body",   "role": "T"},
    14: {"name": "Temperance",              "complex": "Body",   "role": "G"},
    # Spirit complex (emergent channel)
    15: {"name": "The Devil",               "complex": "Spirit", "role": "M"},
    16: {"name": "The Tower",               "complex": "Spirit", "role": "P"},
    17: {"name": "The Star",                "complex": "Spirit", "role": "C"},
    18: {"name": "The Moon",                "complex": "Spirit", "role": "E"},
    19: {"name": "The Sun",                 "complex": "Spirit", "role": "S"},
    20: {"name": "Judgement",               "complex": "Spirit", "role": "T"},
    21: {"name": "The World",               "complex": "Spirit", "role": "G"},
    # The Choice (meta-pivot, valence-free)
    22: {"name": "The Fool",                "complex": "Choice", "role": "Ch"},
}

# Density → active complexes mapping (Doc 10 §3, Doc 11 §3)
# k=2 (body+mind) for D1-D2; k=3 (+spirit) for D3+
DENSITY_COMPLEXES = {
    1: ("body",),
    2: ("body", "mind"),
    3: ("body", "mind", "spirit"),
    4: ("body", "mind", "spirit"),
    5: ("body", "mind", "spirit"),
    6: ("body", "mind", "spirit"),
    7: ("body", "mind", "spirit"),
}


# ─── Dataclasses (from metabolic computation) ──────────────────────────────

@dataclass
class ArchetypeRole:
    """A single archetype role with its current load and metadata."""
    code: str           # "M", "P", "C", "E", "S", "T", "G", "Ch"
    name: str           # "Matrix", "Potentiator", ...
    loop: str           # "A" or "B"
    kind: str           # "reservoir" or "currency"
    load: float         # ∈ [0, 1]

    def to_dict(self) -> dict:
        return {"code": self.code, "name": self.name, "loop": self.loop,
                "kind": self.kind, "load": round(self.load, 4)}


@dataclass
class ArchetypalConfiguration:
    """The full 8-role archetypal configuration for a holon.

    Wraps the ArchetypalLoads dataclass with role metadata and loop views.
    """
    loads: ArchetypalLoads
    roles: list[ArchetypeRole] = field(default_factory=list)

    def __post_init__(self):
        if not self.roles:
            self.roles = [
                ArchetypeRole(code=code, name=ROLE_METADATA[code]["name"],
                              loop=ROLE_METADATA[code]["loop"],
                              kind=ROLE_METADATA[code]["kind"],
                              load=getattr(self.loads, code))
                for code in ROLES
            ]

    @property
    def loop_a(self) -> list[ArchetypeRole]:
        """Loop A roles in digestion order: M → C → P → E."""
        return [r for r in self.roles if r.loop == "A"]
        # Note: roles are stored in canonical M,P,C,E,S,T,G,Ch order;
        # digestion order is M,C,P,E (doc 08 §3)

    @property
    def loop_b(self) -> list[ArchetypeRole]:
        """Loop B roles: S, T, G, Ch."""
        return [r for r in self.roles if r.loop == "B"]

    @property
    def loop_a_throughput(self) -> float:
        """Mean load of Loop A — the metabolic throughput."""
        return self.loads.loop_a_throughput

    @property
    def loop_b_pressure(self) -> float:
        """Mean load of Loop B — the evolutionary pressure."""
        return self.loads.loop_b_pressure

    @property
    def dominant_role(self) -> ArchetypeRole:
        """The role with the highest load — the holon's current primary archetype."""
        return max(self.roles, key=lambda r: r.load)

    @property
    def weakest_role(self) -> ArchetypeRole:
        """The role with the lowest load — the holon's current deficit."""
        return min(self.roles, key=lambda r: r.load)

    def to_dict(self) -> dict:
        return {"loads": self.loads.to_dict(),
                "roles": [r.to_dict() for r in self.roles],
                "loop_a_throughput": round(self.loop_a_throughput, 4),
                "loop_b_pressure": round(self.loop_b_pressure, 4),
                "dominant_role": self.dominant_role.code,
                "weakest_role": self.weakest_role.code}

    @classmethod
    def from_loads(cls, loads: ArchetypalLoads) -> "ArchetypalConfiguration":
        return cls(loads=loads)


# ─── Generation / Computation (from metabolic computation) ─────────────────

def generate_configuration(holon: Holon) -> ArchetypalConfiguration:
    """Generate the archetypal configuration for a holon.

    If the holon has an existing AttractorField (in _meta.yaml), read its loads.
    Otherwise, compute the AttractorField and extract the loads.

    This is the canonical entry point — `holos archetype show` calls this.
    """
    # Try to read an existing attractor_field
    field = AttractorField.read_from_meta(holon)
    if field is None:
        field = AttractorField.compute(holon)
    return ArchetypalConfiguration.from_loads(field.archetypal_loads)


def generate_for_density(density: int, loads_dict: Optional[dict] = None) -> ArchetypalConfiguration:
    """Generate a template archetypal configuration for a given density.

    Useful for scaffolding new holons. The `loads_dict` can override defaults.
    """
    if density not in DENSITY_COMPLEXES:
        raise ValueError(f"Invalid density {density}; must be 1-7")
    # Default loads: balanced metabolism, low transformation pressure
    defaults = {"M": 0.5, "P": 0.5, "C": 0.4, "E": 0.4,
                "S": 0.5, "T": 0.2, "G": 0.5, "Ch": 0.0}
    if loads_dict:
        defaults.update(loads_dict)
    return ArchetypalConfiguration.from_loads(ArchetypalLoads(**defaults))


def loop_a_status(config: ArchetypalConfiguration) -> dict:
    """Return a status summary for Loop A (Lesser Cycle).

    Indicates whether the loop is balanced, donor-loaded, or acceptor-loaded.
    """
    m, c, p, e = config.loads.M, config.loads.C, config.loads.P, config.loads.E
    throughput = config.loop_a_throughput
    # Intake/output balance
    io_balance = c - e  # positive = ingesting more than outputting (acceptor-like)
    if io_balance > 0.2:
        status = "acceptor-loaded"  # ingesting more than integrating
    elif io_balance < -0.2:
        status = "donor-loaded"     # outputting more than ingesting
    else:
        status = "balanced"
    return {
        "loads": {"M": round(m, 4), "C": round(c, 4), "P": round(p, 4), "E": round(e, 4)},
        "throughput": round(throughput, 4),
        "intake_output_balance": round(io_balance, 4),
        "status": status,
        "dominant_role": max([("M", m), ("C", c), ("P", p), ("E", e)], key=lambda x: x[1])[0],
    }


def loop_b_status(config: ArchetypalConfiguration) -> dict:
    """Return a status summary for Loop B (Greater Cycle).

    Indicates whether the loop is dormant, building, or firing.
    """
    s, t, g, ch = config.loads.S, config.loads.T, config.loads.G, config.loads.Ch
    pressure = config.loop_b_pressure
    # Transformation threshold (Doc 20 §6.1)
    theta_T = 0.7
    if t < 0.3:
        status = "dormant"          # no transformation pressure
    elif t < theta_T:
        status = "building"         # pressure accumulating
    else:
        status = "firing"           # transformation event triggered
    # Polarity commitment
    if ch > 0.5:
        polarity = "committed"
    elif ch > 0.1:
        polarity = "polarizing"
    else:
        polarity = "uncommitted"
    return {
        "loads": {"S": round(s, 4), "T": round(t, 4), "G": round(g, 4), "Ch": round(ch, 4)},
        "pressure": round(pressure, 4),
        "transformation_status": status,
        "polarity_commitment": polarity,
        "significator_mass": round(s, 4),
    }


def drive_balance(config: ArchetypalConfiguration, gamma: CouplingTensor) -> dict:
    """Return the drive-balance summary on the 2-torus (Doc 20 §3.4).

    The 4 drives (Ag, Cm, Er, Agp) live on a 2-torus: (Ag,Cm) and (Er,Agp)
    are anti-correlated pairs. Balance = proximity to (0.5, 0.5, 0.5, 0.5).
    """
    return {
        "Gamma": gamma.to_dict(),
        "horizontal_balance": round(gamma.horizontal_balance, 4),
        "vertical_balance": round(gamma.vertical_balance, 4),
        "balance_multiplier": round(gamma.balance_multiplier, 4),
        "ray_center": gamma.ray_center,
        "diagnosis": _diagnose_balance(gamma),
    }


def _diagnose_balance(gamma: CouplingTensor) -> str:
    """Diagnose the drive-balance state."""
    b = gamma.balance_multiplier
    if b > 0.85:
        return "balanced (violet-ray proximal)"
    if gamma.Ag > 0.7 and gamma.Cm < 0.3:
        return "agency-dominant (boundary-sealed)"
    if gamma.Cm > 0.7 and gamma.Ag < 0.3:
        return "communion-dominant (boundary-open)"
    if gamma.Er > 0.7 and gamma.Agp < 0.3:
        return "eros-dominant (transcendent)"
    if gamma.Agp > 0.7 and gamma.Er < 0.3:
        return "agape-dominant (grounding)"
    return "transitional"


# ─── Named-archetype cross-reference ──────────────────────────────────────

def named_archetypes_for_role(role_code: str) -> list[dict]:
    """Return all 22 named archetypes that elaborate a given functional role.

    E.g., role_code="M" returns archetypes 1 (Mind/Magician), 8 (Body/Strength),
    15 (Spirit/Devil) — the three domain-elaborations of the Matrix role.
    """
    return [{"number": n, **info} for n, info in NAMED_ARCHETYPES.items()
            if info["role"] == role_code]


def named_archetypes_for_complex(complex_name: str) -> list[dict]:
    """Return all named archetypes for a given complex (Mind/Body/Spirit/Choice)."""
    return [{"number": n, **info} for n, info in NAMED_ARCHETYPES.items()
            if info["complex"] == complex_name]


def complex_loads(config: ArchetypalConfiguration, density: int) -> dict:
    """Return per-complex load summaries for a holon at a given density.

    Aggregates the 8 role-loads into the active complexes (DENSITY_COMPLEXES).
    Each complex runs its own lesser cycle (Mind LC, Body LC, Spirit LC) —
    each with its own M·P·C·E. The Significator (S), Great Way (G), Transformation
    (T), and Choice (Ch) are shared across complexes (they're the greater-cycle
    roles, not per-complex).
    """
    if density not in DENSITY_COMPLEXES:
        raise ValueError(f"Invalid density {density}; must be 1-7")
    active_complexes = DENSITY_COMPLEXES[density]
    out = {}
    # Map role → complex (each complex has its own M, P, C, E)
    # For simplicity, we use the same load values for each complex's roles
    # (in a full implementation, each complex would have independent loads)
    for cx in active_complexes:
        out[cx] = {
            "M": round(config.loads.M, 4),
            "P": round(config.loads.P, 4),
            "C": round(config.loads.C, 4),
            "E": round(config.loads.E, 4),
            "named_archetypes": named_archetypes_for_complex(cx),
        }
    # Shared greater-cycle roles
    out["_shared"] = {
        "S": round(config.loads.S, 4),
        "T": round(config.loads.T, 4),
        "G": round(config.loads.G, 4),
        "Ch": round(config.loads.Ch, 4),
    }
    return out


# ─── Cycle coupling (Doc 08 §3, stages 7-9) ───────────────────────────────

def significator_accumulation(prev_S: float, e_t: float,
                                weight: float = 1.0, gamma: float = 0.9,
                                t: int = 1) -> float:
    """Compute the Significator accumulation (Doc 08 §3, stage 7).

    S_t = S_{t-1} + w_t * γ^t * e_t

    Parameters
    ----------
    prev_S : previous Significator mass
    e_t    : current Experience output
    weight : coherence/intensity weight ∈ [0, 1]
    gamma  : temporal discount factor ∈ [0, 1]
    t      : time-step exponent (default 1 for single-step; pass actual t for multi-step)
    """
    return prev_S + weight * (gamma ** t) * e_t


def transformation_threshold_check(S: float, P: float, G: float,
                                     theta: float = 0.7) -> bool:
    """Check whether the Transformation threshold is crossed (Doc 08 §3, stage 8).

    f(G_t, P_t, S_t) > θ_T → trigger Transformation

    Simple threshold model: S * P * G > θ_T (identity mass × potential ×
    coupling exceeds threshold).
    """
    return (S * P * G) > theta


def cycle_coupling_summary(config: ArchetypalConfiguration) -> dict:
    """Summarize the Loop A → Loop B coupling state.

    Indicates whether Experience is accumulating into the Significator and
    whether a Transformation is imminent.
    """
    s = config.loads.S
    t = config.loads.T
    e = config.loads.E
    # Projected next-significator (one step of accumulation)
    s_next = significator_accumulation(s, e)
    # Threshold check
    will_transform = transformation_threshold_check(s_next, config.loads.P, config.loads.G)
    return {
        "current_significator": round(s, 4),
        "current_experience": round(e, 4),
        "projected_next_significator": round(s_next, 4),
        "transformation_load": round(t, 4),
        "transformation_threshold": 0.7,
        "will_transform": will_transform,
        "coupling_state": "imminent-transformation" if will_transform else "accumulating",
    }
