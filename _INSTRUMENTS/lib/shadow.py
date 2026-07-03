"""shadow.py — Dark/golden addiction/allergy configuration and A_M/A_P sign mapping.

Implements the shadow→attractor-field sign mapping (Doc 08.5 §2). The shadows are the
digestive inefficiencies that determine the holon's valence signs (A_M sign from dark
shadow, A_P sign from golden shadow).

Shadow types (Doc 02.1 §4, Doc 02.4 §2.3):
  Dark addiction  = Matrix surplus (too-full)  → A_M sign = +1 (donor, STO-leaning)
  Dark allergy    = Matrix deficit (starved)   → A_M sign = -1 (acceptor, STS-leaning)
  Golden addiction = Potentiator surplus        → A_P sign = +1 (donor)
  Golden allergy   = Potentiator deficit        → A_P sign = -1 (acceptor)
  Balanced         = matched ports              → sign = 0 (neutral, sharer-capable)
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Optional
from datetime import datetime, timezone, timedelta

from .holon import Holon

_IST = timezone(timedelta(hours=5, minutes=30))


@dataclass
class ShadowConfig:
    """The shadow configuration of a holon and its A_M/A_P sign mapping (Doc 08.5 §2.2)."""
    # Dark shadow (Matrix-side)
    dark_addiction: float = 0.0     # 0-1, surplus of consolidated structure
    dark_allergy: float = 0.0       # 0-1, deficit of consolidated structure
    dark_sign: int = 0              # -1, 0, +1 (computed from addiction vs allergy)

    # Golden shadow (Potentiator-side)
    golden_addiction: float = 0.0   # 0-1, surplus of ungrounded potential
    golden_allergy: float = 0.0     # 0-1, deficit of potential
    golden_sign: int = 0            # -1, 0, +1

    # Derived
    a_m_sign: int = 0               # = dark_sign
    a_p_sign: int = 0               # = golden_sign
    valence_type: str = "sharer"    # donor | acceptor | sharer | noble (from sign composition)
    specialization_trigger: str = "none"  # none | low | moderate | high (how shadows drive interference)

    computed_at: str = ""
    synthesis_status: str = "canonical-hypothesis"

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "ShadowConfig":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


def compute_shadow(holon: Holon) -> ShadowConfig:
    """Compute the shadow configuration from the holon's metabolic state.

    Reads dark/golden addiction/allergy from _meta.yaml (drives_and_shadows block).
    Falls back to neutral defaults if absent.
    """
    meta = holon.meta

    # Read from drives_and_shadows or archetypal_mind
    ds = meta.get("drives_and_shadows", {}) or {}
    dark = ds.get("dark", {}) or {}
    golden = ds.get("golden", {}) or {}

    # Also check archetypal_mind (v5 schema)
    am = meta.get("archetypal_mind", {}) or {}
    if not dark and am:
        lc = am.get("lesser_cycle", {}) or {}
        shadows = lc.get("shadows", {}) or {}
        dark = shadows.get("dark_fractures", {}) or {}
        golden = shadows.get("golden_horizon", {}) or {}

    dark_addiction = float(dark.get("addiction", dark.get("surplus", 0.0)))
    dark_allergy = float(dark.get("allergy", dark.get("deficit", 0.0)))
    golden_addiction = float(golden.get("addiction", golden.get("surplus", 0.0)))
    golden_allergy = float(golden.get("allergy", golden.get("deficit", 0.0)))

    # Clamp to [0, 1]
    dark_addiction = max(0.0, min(1.0, dark_addiction))
    dark_allergy = max(0.0, min(1.0, dark_allergy))
    golden_addiction = max(0.0, min(1.0, golden_addiction))
    golden_allergy = max(0.0, min(1.0, golden_allergy))

    # Compute signs (Doc 08.5 §2.2)
    if dark_addiction > dark_allergy + 0.1:
        dark_sign = +1  # donor
    elif dark_allergy > dark_addiction + 0.1:
        dark_sign = -1  # acceptor
    else:
        dark_sign = 0  # balanced

    if golden_addiction > golden_allergy + 0.1:
        golden_sign = +1
    elif golden_allergy > golden_addiction + 0.1:
        golden_sign = -1
    else:
        golden_sign = 0

    # Valence type from sign composition
    total_sign = dark_sign + golden_sign
    if dark_sign == 0 and golden_sign == 0:
        valence_type = "sharer"
    elif total_sign >= 2:
        valence_type = "strong-donor"
    elif total_sign == 1:
        valence_type = "weak-donor"
    elif total_sign <= -2:
        valence_type = "strong-acceptor"
    elif total_sign == -1:
        valence_type = "weak-acceptor"
    else:
        valence_type = "sharer"

    # Specialization trigger level (how shadows drive catalytic interference)
    max_shadow = max(dark_addiction, dark_allergy, golden_addiction, golden_allergy)
    if max_shadow > 0.6:
        trigger = "high"
    elif max_shadow > 0.3:
        trigger = "moderate"
    elif max_shadow > 0.1:
        trigger = "low"
    else:
        trigger = "none"

    return ShadowConfig(
        dark_addiction=dark_addiction, dark_allergy=dark_allergy, dark_sign=dark_sign,
        golden_addiction=golden_addiction, golden_allergy=golden_allergy, golden_sign=golden_sign,
        a_m_sign=dark_sign, a_p_sign=golden_sign,
        valence_type=valence_type, specialization_trigger=trigger,
        computed_at=datetime.now(_IST).isoformat(timespec="seconds"),
        synthesis_status="canonical-hypothesis",
    )


def read_shadow_from_meta(holon: Holon) -> Optional[ShadowConfig]:
    """Read shadow config from _meta.yaml, or None if absent."""
    block = holon.meta.get("shadow_config")
    if not block:
        return None
    return ShadowConfig.from_dict(block)
