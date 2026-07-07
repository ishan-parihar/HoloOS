"""attractor.py — The unified attractor-field model A(H) = ⟨A_M, A_P, A_G, Γ⟩.

Implements the attractor-field formalism specified in
_THEORY/02_Ontology/08.1_Attractor_Field_Model.md.

The attractor-field is the operational object tying together:
  - the metabolic engine (Docs 06, 07) — produces Gz and Pz
  - the archetype anatomy (Doc 08) — names the 8 functional roles
  - the typology derivator (Docs 10, 11) — classifies holons into stable types

Components
----------
A_M : Matrix attractor     — the holon's current homeostatic basin
A_P : Potentiator attractor — the holon's latent-state basin (reachable configs)
A_G : Great-Way attractor  — the environmental basin the holon can couple with
Γ   : Coupling tensor       — the boundary-operator drive-vector (Ag, Cm, Er, Agp)

The Significator is implicit (it is the time-integral of the other three reservoirs).

The 8-role archetypal load vector ℓ⃗ = (ℓ_M, ℓ_P, ℓ_C, ℓ_E, ℓ_S, ℓ_T, ℓ_G, ℓ_Ch)
is the instantaneous read-out of the field. See lib/archetype.py for role logic.

Storage
-------
The field is stored in the holon's _meta.yaml under the `attractor_field` key
(schema v5.0). See holon_meta.schema.json for the JSON Schema definition.
"""

from __future__ import annotations
import yaml
from pathlib import Path
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone, timedelta
from typing import Optional, Iterable, Dict, Any, List

from .holon import Holon, load_meta


# ─── Constants ─────────────────────────────────────────────────────────────

# IST timezone for timestamps (matches the project convention)
_IST = timezone(timedelta(hours=5, minutes=30))

# Polarity disposition π values (Doc 20 §4)
PI_STRONG_DONOR = 1.0       # Group 1 (alkali-analog)
PI_WEAK_DONOR = 0.5         # Group 2-12 (transition-analog)
PI_SHARER = 0.0             # Group 14 (carbon-analog) — balanced, high throughput
PI_WEAK_ACCEPTOR = -0.5     # Group 13-17 (nonmetal-analog)
PI_STRONG_ACCEPTOR = -1.0   # Group 17 (halogen-analog)
PI_NOBLE = None             # Group 18 (noble-gas-analog) — closed valence

# Choice flag values (Doc 20 §4, §6)
CHOICE_NONE = None          # Not noble — valence is open
CHOICE_GRADUATED = "graduated"   # Polarized closure (high Pz) — transcend-and-include
CHOICE_SINKHOLE = "sinkhole"    # Depolarized closure (Pz → 0) — stagnant
CHOICE_REOPENED = "reopened"    # Choice re-opened a sinkhole

# Drive-pair anti-correlation: (Ag, Cm) and (Er, Agp) are torus-axes, not cube-axes.
# Each pair sums to ≤ 1.0 (you cannot fully contract AND fully expand the same window).
HORIZONTAL_PAIR = ("Ag", "Cm")
VERTICAL_PAIR = ("Er", "Agp")


# ─── Dataclasses ───────────────────────────────────────────────────────────

@dataclass
class ReservoirAttractor:
    """A single reservoir-attractor (A_M, A_P, or A_G).

    magnitude : basin depth/breadth ∈ [0, 1]
    sign      : polarity sign ∈ {-1, 0, +1} (acceptor / balanced / donor)
                For A_G, use `polarity` instead ("STO" / "STS" / "neutral").
    polarity  : only for A_G — "STO", "STS", or "neutral"
    """
    magnitude: float = 0.0
    sign: int = 0          # -1, 0, +1
    polarity: Optional[str] = None  # only set for A_G

    def to_dict(self) -> dict:
        d = {"magnitude": round(self.magnitude, 4), "sign": self.sign}
        if self.polarity is not None:
            d["polarity"] = self.polarity
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "ReservoirAttractor":
        return cls(
            magnitude=float(d.get("magnitude", 0.0)),
            sign=int(d.get("sign", 0)),
            polarity=d.get("polarity"),
        )


@dataclass
class CouplingTensor:
    """The coupling tensor Γ = (Ag, Cm, Er, Agp) ∈ [0,1]^4.

    Lives on a 2-torus (horizontal pair Ag/Cm anti-correlated, vertical pair
    Er/Agp anti-correlated). See Doc 20 §3.4.
    """
    Ag: float = 0.5   # Agency — boundary contraction
    Cm: float = 0.5   # Communion — boundary expansion
    Er: float = 0.5   # Eros — upward ascent
    Agp: float = 0.5  # Agape — downward grounding

    def __post_init__(self):
        # Clamp to [0, 1]
        for f in ("Ag", "Cm", "Er", "Agp"):
            v = getattr(self, f)
            setattr(self, f, max(0.0, min(1.0, float(v))))

    @property
    def horizontal_balance(self) -> float:
        """Balance of the horizontal pair ∈ [0, 1]. 0.5 = perfectly balanced."""
        return self.Ag - self.Cm + 0.5  # 0.5 when Ag==Cm

    @property
    def vertical_balance(self) -> float:
        """Balance of the vertical pair ∈ [0, 1]. 0.5 = perfectly balanced."""
        return self.Er - self.Agp + 0.5

    @property
    def balance_multiplier(self) -> float:
        """Overall balance ∈ [0, 1]. 1.0 = perfectly balanced (all drives at 0.5).
        Computed as 1 - mean(abs(deviation from 0.5))."""
        deviations = [abs(self.Ag - 0.5), abs(self.Cm - 0.5),
                      abs(self.Er - 0.5), abs(self.Agp - 0.5)]
        return 1.0 - (sum(deviations) / 4.0)

    @property
    def ray_center(self) -> str:
        """The dominant ray-center activation (Doc 20 §9, J3 hypothesis).
        Returns the density (D1-D7) whose Γ-activation pattern this tensor
        most closely matches."""
        # Reference patterns from Doc 20 §9
        patterns = {
            "D1": (1.0, 0.0, 0.0, 1.0),  # Red — boundary-sealed survival
            "D2": (0.0, 1.0, 0.0, 1.0),  # Orange — growth, boundary opens
            "D3": (1.0, 1.0, 0.0, 1.0),  # Yellow — self-conscious choice
            "D4": (0.0, 0.0, 1.0, 1.0),  # Green — love/understanding
            "D5": (1.0, 0.0, 1.0, 0.0),  # Blue — wisdom/light
            "D6": (0.0, 0.0, 1.0, 0.0),  # Indigo — unity
            "D7": (0.5, 0.5, 0.5, 0.5),  # Violet — total expression
        }
        vec = (self.Ag, self.Cm, self.Er, self.Agp)
        best, best_dist = "D3", float("inf")
        for density, pat in patterns.items():
            dist = sum((a - b) ** 2 for a, b in zip(vec, pat))
            if dist < best_dist:
                best, best_dist = density, dist
        return best

    def to_dict(self) -> dict:
        return {"Ag": round(self.Ag, 4), "Cm": round(self.Cm, 4),
                "Er": round(self.Er, 4), "Agp": round(self.Agp, 4)}

    @classmethod
    def from_dict(cls, d: dict) -> "CouplingTensor":
        return cls(Ag=float(d.get("Ag", 0.5)), Cm=float(d.get("Cm", 0.5)),
                   Er=float(d.get("Er", 0.5)), Agp=float(d.get("Agp", 0.5)))


@dataclass
class ArchetypalLoads:
    """The 8-role archetypal load vector ℓ⃗ (Doc 20 §5).

    Each load ∈ [0, 1]. Group into Loop A (M·C·P·E) and Loop B (S·T·G·Ch).
    """
    M: float = 0.0    # Matrix — basin depth (Loop A)
    P: float = 0.0    # Potentiator — manifold breadth (Loop A)
    C: float = 0.0    # Catalyst — intake load (Loop A)
    E: float = 0.0    # Experience — output load (Loop A)
    S: float = 0.0    # Significator — identity mass (Loop B)
    T: float = 0.0    # Transformation — phase-change pressure (Loop B)
    G: float = 0.0    # Great Way — coupling breadth (Loop B)
    Ch: float = 0.0   # Choice — polarity commitment (Loop B)

    def __post_init__(self):
        for f in ("M", "P", "C", "E", "S", "T", "G", "Ch"):
            v = getattr(self, f)
            setattr(self, f, max(0.0, min(1.0, float(v))))

    @property
    def loop_a(self) -> dict:
        """Loop A (Lesser Cycle) loads: M, C, P, E."""
        return {"M": self.M, "C": self.C, "P": self.P, "E": self.E}

    @property
    def loop_b(self) -> dict:
        """Loop B (Greater Cycle) loads: S, T, G, Ch."""
        return {"S": self.S, "T": self.T, "G": self.G, "Ch": self.Ch}

    @property
    def loop_a_throughput(self) -> float:
        """Lesser-cycle throughput = mean of Loop A loads."""
        return (self.M + self.C + self.P + self.E) / 4.0

    @property
    def loop_b_pressure(self) -> float:
        """Greater-cycle pressure = mean of Loop B loads."""
        return (self.S + self.T + self.G + self.Ch) / 4.0

    def to_dict(self) -> dict:
        return {k: round(getattr(self, k), 4)
                for k in ("M", "P", "C", "E", "S", "T", "G", "Ch")}

    @classmethod
    def from_dict(cls, d: dict) -> "ArchetypalLoads":
        return cls(**{k: float(d.get(k, 0.0)) for k in ("M", "P", "C", "E", "S", "T", "G", "Ch")})


@dataclass
class StabilityFilter:
    """The three stability conditions (Doc 20 §6, doc 11 §4).

    A configuration is a stable type iff all three are true.
    """
    self_consistent: bool = False   # sits at fixed point (ℓ_T < θ_T, ℓ_Ch stable)
    bondable: bool = False          # A_G intersects available Great-Way configs
    persistent: bool = False        # invariant under Stage excitation

    @property
    def is_stable_type(self) -> bool:
        return self.self_consistent and self.bondable and self.persistent

    def to_dict(self) -> dict:
        return {"self_consistent": self.self_consistent,
                "bondable": self.bondable,
                "persistent": self.persistent}

    @classmethod
    def from_dict(cls, d: dict) -> "StabilityFilter":
        return cls(self_consistent=bool(d.get("self_consistent", False)),
                   bondable=bool(d.get("bondable", False)),
                   persistent=bool(d.get("persistent", False)))


@dataclass
class AttractorField:
    """The unified attractor-field A(H) = ⟨A_M, A_P, A_G, Γ⟩ (Doc 20 §2).

    Plus the read-outs: polarity disposition π, type class, choice flag,
    archetypal loads, and stability filter.
    """
    A_M: ReservoirAttractor = field(default_factory=ReservoirAttractor)
    A_P: ReservoirAttractor = field(default_factory=ReservoirAttractor)
    A_G: ReservoirAttractor = field(default_factory=ReservoirAttractor)
    Gamma: CouplingTensor = field(default_factory=CouplingTensor)
    pi: Optional[float] = None                 # polarity disposition ∈ [-1, +1] or None (noble)
    type_class: str = ""                       # stable type label, e.g. "sharer-sto"
    choice_flag: Optional[str] = None          # None | "graduated" | "sinkhole" | "reopened"
    archetypal_loads: ArchetypalLoads = field(default_factory=ArchetypalLoads)
    stability: StabilityFilter = field(default_factory=StabilityFilter)
    computed_at: str = ""

    def __post_init__(self):
        if not self.computed_at:
            self.computed_at = datetime.now(_IST).isoformat(timespec="seconds")

    # ── Computation ──

    @classmethod
    def compute(cls, holon: Holon, metabolic_state: Optional[dict] = None) -> "AttractorField":
        """Compute the attractor-field from a holon's metabolic state.

        If `metabolic_state` is None, reads from the holon's _meta.yaml
        (metabolic_dynamics, drives_and_shadows, evolutionary_dynamics blocks).
        Falls back to neutral defaults if the holon has no metabolic data yet.

        This is the canonical entry point — `holos attractor compute` calls this.
        """
        meta = holon.meta if metabolic_state is None else metabolic_state

        # Read metabolic blocks (v4/v5 schema)
        metabolic = meta.get("metabolic_dynamics", {}) or {}
        drives_shadows = meta.get("drives_and_shadows", {}) or {}
        evolutionary = meta.get("evolutionary_dynamics", {}) or {}

        # ── A_M: Matrix attractor ──
        # magnitude from Gz (integrative efficiency), sign from dark addiction/allergy
        gz = float(metabolic.get("Gz", metabolic.get("gz", 0.5)))
        dark = drives_shadows.get("dark", {}) or {}
        dark_addiction = float(dark.get("addiction", 0.0))
        dark_allergy = float(dark.get("allergy", 0.0))
        if dark_addiction > dark_allergy:
            a_m_sign = +1  # donor
        elif dark_allergy > dark_addiction:
            a_m_sign = -1  # acceptor
        else:
            a_m_sign = 0   # balanced
        a_m = ReservoirAttractor(magnitude=max(0.0, min(1.0, gz)), sign=a_m_sign)

        # ── A_P: Potentiator attractor ──
        # magnitude from developmental complexity, sign from golden addiction/allergy
        dev_complexity = float(meta.get("stage_of_complexity_index",
                                         evolutionary.get("complexity_coefficient", 0.5)))
        golden = drives_shadows.get("golden", {}) or {}
        golden_addiction = float(golden.get("addiction", 0.0))
        golden_allergy = float(golden.get("allergy", 0.0))
        if golden_addiction > golden_allergy:
            a_p_sign = +1
        elif golden_allergy > golden_addiction:
            a_p_sign = -1
        else:
            a_p_sign = 0
        a_p = ReservoirAttractor(magnitude=max(0.0, min(1.0, dev_complexity)), sign=a_p_sign)

        # ── A_G: Great-Way attractor ──
        # magnitude from coupling breadth, polarity from net π
        pz = float(evolutionary.get("Pz", evolutionary.get("pz", 0.0)))
        coupling_breadth = float(metabolic.get("coupling_breadth", 0.5))
        if pz > 0.1:
            a_g_polarity = "STO"
        elif pz < -0.1:
            a_g_polarity = "STS"
        else:
            a_g_polarity = "neutral"
        a_g = ReservoirAttractor(magnitude=max(0.0, min(1.0, coupling_breadth)),
                                  sign=0, polarity=a_g_polarity)

        # ── Γ: Coupling tensor ──
        # Read from drives block (Ag, Cm, Er, Agp) or default to balanced
        drives = drives_shadows.get("drives", {}) or metabolic.get("drives", {}) or {}
        gamma = CouplingTensor(
            Ag=float(drives.get("agency", drives.get("Ag", 0.5))),
            Cm=float(drives.get("communion", drives.get("Cm", 0.5))),
            Er=float(drives.get("eros", drives.get("Er", 0.5))),
            Agp=float(drives.get("agape", drives.get("Agp", 0.5))),
        )

        # ── π: Polarity disposition ──
        # Equal-weight composition of the three reservoir signs (Doc 20 §4)
        # J4 (open): composition rule is placeholder — equal weights.
        pi_val = (a_m.sign + a_p.sign + (1 if a_g_polarity == "STO" else (-1 if a_g_polarity == "STS" else 0))) / 3.0
        # If all reservoirs are closed/balanced, check for noble
        is_noble = (a_m.sign == 0 and a_p.sign == 0 and a_g_polarity == "neutral"
                    and abs(pz) < 0.05)
        if is_noble:
            pi_val = None
            choice_flag = CHOICE_GRADUATED if gz > 0.7 else CHOICE_SINKHOLE
        else:
            choice_flag = CHOICE_NONE

        # ── Archetypal loads ──
        # Read from archetypal_mind block if present, else derive from field components
        arch_block = meta.get("archetypal_mind", meta.get("archetypal_loads", {})) or {}
        loads = ArchetypalLoads(
            M=arch_block.get("M", a_m.magnitude),
            P=arch_block.get("P", a_p.magnitude),
            C=arch_block.get("C", float(metabolic.get("catalyst_load", 0.5))),
            E=arch_block.get("E", float(metabolic.get("experience_load", 0.5))),
            S=arch_block.get("S", float(evolutionary.get("significator_mass", 0.5))),
            T=arch_block.get("T", float(evolutionary.get("transformation_pressure", 0.3))),
            G=arch_block.get("G", a_g.magnitude),
            Ch=arch_block.get("Ch", abs(pz) if pz is not None else 0.0),
        )

        # ── Stability filter ──
        # Self-consistent: ℓ_T below threshold AND π is stable
        theta_T = 0.7  # Transformation threshold (Doc 20 §6.1)
        self_consistent = loads.T < theta_T
        # Bondable: A_G has non-zero magnitude (can couple)
        bondable = a_g.magnitude > 0.1
        # Persistent: Type ⊥ Stage — assume persistent unless metabolic state is highly excited
        persistent = abs(loads.C - loads.E) < 0.5  # intake/output not wildly imbalanced
        stability = StabilityFilter(self_consistent=self_consistent,
                                     bondable=bondable, persistent=persistent)

        # ── Type class label ──
        type_class = _classify_type(pi_val, a_g_polarity, stability.is_stable_type, choice_flag)

        return cls(A_M=a_m, A_P=a_p, A_G=a_g, Gamma=gamma,
                   pi=pi_val, type_class=type_class, choice_flag=choice_flag,
                   archetypal_loads=loads, stability=stability)

    # ── Serialization ──

    def to_dict(self) -> dict:
        return {
            "computed_at": self.computed_at,
            "A_M": self.A_M.to_dict(),
            "A_P": self.A_P.to_dict(),
            "A_G": self.A_G.to_dict(),
            "Gamma": self.Gamma.to_dict(),
            "pi": round(self.pi, 4) if self.pi is not None else None,
            "type_class": self.type_class,
            "choice_flag": self.choice_flag,
            "archetypal_loads": self.archetypal_loads.to_dict(),
            "stability": self.stability.to_dict(),
        }

    @classmethod
    def from_dict(cls, d: dict) -> "AttractorField":
        return cls(
            A_M=ReservoirAttractor.from_dict(d.get("A_M", {})),
            A_P=ReservoirAttractor.from_dict(d.get("A_P", {})),
            A_G=ReservoirAttractor.from_dict(d.get("A_G", {})),
            Gamma=CouplingTensor.from_dict(d.get("Gamma", {})),
            pi=d.get("pi"),
            type_class=d.get("type_class", ""),
            choice_flag=d.get("choice_flag"),
            archetypal_loads=ArchetypalLoads.from_dict(d.get("archetypal_loads", {})),
            stability=StabilityFilter.from_dict(d.get("stability", {})),
            computed_at=d.get("computed_at", ""),
        )

    # ── Persistence ──

    def write_to_meta(self, holon: Holon, *, agent: str = "holos-cli") -> None:
        """Write the attractor-field into the holon's _meta.yaml under `attractor_field`.

        Emits a provenance event to _kb_events.jsonl (Phase 0 fix: wire kb.append_event).
        """
        from .holon import write_meta
        from .kb import append_event
        holon.meta["attractor_field"] = self.to_dict()
        write_meta(holon, holon.meta)
        # Provenance: record that the attractor field was computed/written
        append_event(holon.path, agent=agent, action="attractor-field-computed",
                     target="attractor_field", status=self.type_class,
                     pi=self.pi, choice_flag=self.choice_flag)

    @classmethod
    def read_from_meta(cls, holon: Holon) -> Optional["AttractorField"]:
        """Read the attractor-field from a holon's _meta.yaml, or None if absent."""
        block = holon.meta.get("attractor_field")
        if not block:
            return None
        return cls.from_dict(block)


# ─── Type classification ──────────────────────────────────────────────────

def _classify_type(pi: Optional[float], a_g_polarity: str,
                    is_stable: bool, choice_flag: Optional[str]) -> str:
    """Classify the holon's type from its π value and A_G polarity (Doc 20 §4)."""
    if not is_stable:
        return "transient"
    if pi is None:
        # Noble
        if choice_flag == CHOICE_GRADUATED:
            return "noble-graduated"
        elif choice_flag == CHOICE_SINKHOLE:
            return "noble-sinkhole"
        elif choice_flag == CHOICE_REOPENED:
            return "noble-reopened"
        return "noble"
    # Map π to disposition prefix
    if pi >= 0.7:
        prefix = "strong-donor"
    elif pi >= 0.3:
        prefix = "weak-donor"
    elif pi <= -0.7:
        prefix = "strong-acceptor"
    elif pi <= -0.3:
        prefix = "weak-acceptor"
    else:
        prefix = "sharer"
    # Append A_G polarity
    if a_g_polarity == "STO":
        return f"{prefix}-sto"
    elif a_g_polarity == "STS":
        return f"{prefix}-sts"
    return prefix


# ─── Resonance (Doc 20 §8, J2 hypothesis) ─────────────────────────────────

def resonance(h1: AttractorField, h2: AttractorField) -> float:
    """Compute the resonance strength R(H1, H2) ∈ [0, 1] (Doc 20 §8, J2).

    Three conditions (each ∈ [0, 1], multiplied):
      1. Register complementarity — donor↔acceptor, sharer↔sharer
      2. Coupling-tensor compatibility — Γ vectors not orthogonal on the torus
      3. Great-Way intersection — A_G polarities compatible

    Returns 0.0 if either field is a transient (not a stable type).
    """
    # Transients don't resonate (they're not stable types)
    if not h1.stability.is_stable_type or not h2.stability.is_stable_type:
        return 0.0

    # 1. Register complementarity
    # donor (+) ↔ acceptor (-), sharer (0) ↔ sharer (0), noble (None) ↔ nothing
    pi1, pi2 = h1.pi, h2.pi
    if pi1 is None or pi2 is None:
        # Noble holons don't bond (until Choice reopens them)
        comp = 0.0
    elif (pi1 > 0 and pi2 < 0) or (pi1 < 0 and pi2 > 0):
        # donor-acceptor pair
        comp = min(abs(pi1), abs(pi2))
    elif abs(pi1 - pi2) < 0.2:
        # sharer-sharer or same-disposition
        comp = 1.0 - abs(pi1 - pi2)
    else:
        comp = 0.3  # weak compatibility

    # 2. Coupling-tensor compatibility (cosine similarity on the 4-vector)
    g1 = (h1.Gamma.Ag, h1.Gamma.Cm, h1.Gamma.Er, h1.Gamma.Agp)
    g2 = (h2.Gamma.Ag, h2.Gamma.Cm, h2.Gamma.Er, h2.Gamma.Agp)
    dot = sum(a * b for a, b in zip(g1, g2))
    norm1 = sum(a * a for a in g1) ** 0.5
    norm2 = sum(b * b for b in g2) ** 0.5
    gamma_compat = dot / (norm1 * norm2) if norm1 > 0 and norm2 > 0 else 0.0
    gamma_compat = max(0.0, gamma_compat)  # clamp negative (orthogonal) to 0

    # 3. Great-Way intersection
    p1, p2 = h1.A_G.polarity, h2.A_G.polarity
    if p1 == p2:
        gw = 1.0
    elif "neutral" in (p1, p2):
        gw = 0.6  # neutral can bond with either
    elif (p1 == "STO" and p2 == "STS") or (p1 == "STS" and p2 == "STO"):
        gw = 0.2  # STO-STS can bond ionically but weakly
    else:
        gw = 0.3

    return round(comp * gamma_compat * gw, 4)


# ─── Basin topology (Doc 20 §7, J1 hypothesis) ────────────────────────────

def basin_topology(field: AttractorField) -> str:
    """Return the basin topology label (Doc 20 §7, J1 hypothesis).

    Returns one of: "sto-delocalized", "sts-localized", "noble-collapsed", "transient".
    """
    if not field.stability.is_stable_type:
        return "transient"
    if field.pi is None:
        return "noble-collapsed"
    if field.A_G.polarity == "STO":
        return "sto-delocalized"
    if field.A_G.polarity == "STS":
        return "sts-localized"
    return "transient"


# ─── Batch operations ─────────────────────────────────────────────────────

def compute_all(holons: Iterable[Holon]) -> dict[str, AttractorField]:
    """Compute the attractor-field for every holon. Returns {holon_id: field}."""
    out = {}
    for h in holons:
        try:
            f = AttractorField.compute(h)
            out[h.holon_id or h.path.name] = f
        except Exception:
            continue
    return out


def find_by_type(holons: Iterable[Holon], type_class: str) -> list[str]:
    """Return holon_ids whose computed type_class matches."""
    matches = []
    for h in holons:
        f = AttractorField.read_from_meta(h) or AttractorField.compute(h)
        if f.type_class == type_class:
            matches.append(h.holon_id or h.path.name)
    return matches


# ─── Topographic position computation (from local HEAD) ───────────────────

def _load_yaml_file(path: Path) -> dict:
    """Safely load a YAML file, returning empty dict on failure."""
    if not path.exists():
        return {}
    try:
        with open(path) as f:
            return yaml.safe_load(f) or {}
    except Exception:
        return {}


def compute_topographic_position(holon_path: Path) -> dict:
    """Compute topographic position from Matrix and Potentiator state files.

    Reads ``matrix_state.yaml`` and ``potentiator_state.yaml`` and computes
    the topographic position: the holon's place in ontological space based
    on its actualized and potentiated content.

    Args:
        holon_path: Path to the holon directory.

    Returns:
        Dict with keys:
        - ``matrix_state``: Matrix state string
        - ``potentiator_state``: Potentiator state string
        - ``actualized_ratio``: Fraction of potential actualized (0.0-1.0)
        - ``gradient``: Gradient magnitude nabla-Psi
        - ``topographic_label``: Human-readable position label
    """
    from .paths import archetype_state_path

    m_data = _load_yaml_file(archetype_state_path(holon_path, "matrix"))
    p_data = _load_yaml_file(archetype_state_path(holon_path, "potentiator"))

    _STATE_MAP = {
        "undetermined": 50.0,
        "hijacked": 10.0,
        "conditioned": 25.0,
        "clarified": 75.0,
        "blocked": 15.0,
        "partial": 50.0,
        "open": 90.0,
        "dissolved": 95.0,
    }

    m_str = m_data.get("state", "undetermined")
    p_str = p_data.get("state", "undetermined")
    M = _STATE_MAP.get(m_str, 50.0)
    P = _STATE_MAP.get(p_str, 50.0)

    actualized_ratio = M / (M + P + 1e-6)
    gradient = abs(P - M) / (P + M + 1e-6)

    if actualized_ratio > 0.7:
        topo_label = "actualized-dominant"
    elif actualized_ratio < 0.3:
        topo_label = "potentiated-dominant"
    else:
        topo_label = "balanced"

    return {
        "matrix_state": m_str,
        "potentiator_state": p_str,
        "actualized_ratio": round(actualized_ratio, 4),
        "gradient": round(gradient, 4),
        "topographic_label": topo_label,
    }


def compute_actualized_potentiated_ratio(holon_path: Path) -> dict:
    """Compute the actualized/potentiated ratio for a holon.

    This is the core metric from the topographic position analysis:
    how much of the holon's total potential has been actualized
    vs. remains potentiated.

    Args:
        holon_path: Path to the holon directory.

    Returns:
        Dict with keys:
        - ``actualized``: Actualized value (0.0-100.0)
        - ``potentiated``: Potentiated value (0.0-100.0)
        - ``ratio``: actualized / potentiated (0.0-infinity, 1.0 = balanced)
        - ``total``: Sum of actualized + potentiated
    """
    from .paths import archetype_state_path

    m_data = _load_yaml_file(archetype_state_path(holon_path, "matrix"))
    p_data = _load_yaml_file(archetype_state_path(holon_path, "potentiator"))

    _STATE_MAP = {
        "undetermined": 50.0,
        "hijacked": 10.0,
        "conditioned": 25.0,
        "clarified": 75.0,
        "blocked": 15.0,
        "partial": 50.0,
        "open": 90.0,
        "dissolved": 95.0,
    }

    M = _STATE_MAP.get(m_data.get("state", "undetermined"), 50.0)
    P = _STATE_MAP.get(p_data.get("state", "undetermined"), 50.0)

    total = M + P
    ratio = M / (P + 1e-6) if P > 0 else float("inf")

    return {
        "actualized": M,
        "potentiated": P,
        "ratio": round(ratio, 4),
        "total": round(total, 2),
    }
