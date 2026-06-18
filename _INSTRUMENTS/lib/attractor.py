"""Attractor-field data model and operations for holons.

Every holon has an attractor-field that describes its position in
ontological space: what content it has actualized (traversed) and
what content it is moving toward (potentiated).  The field is stored
as ``_attractor.yaml`` inside the holon directory.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from pathlib import Path

import yaml


# ── default factories ─────────────────────────────────────────

def _default_depth() -> dict[str, int]:
    return {"causal": 1, "subtle": 1, "gross": 1}


def _default_drives() -> dict[str, float]:
    return {"eros": 0.5, "agape": 0.5, "agency": 0.5, "communion": 0.5}


# ── dataclass ──────────────────────────────────────────────────

@dataclass
class AttractorField:
    """Ontological attractor-field for a single holon.

    Attributes:
        holon_id: Canonical holon identifier.
        attractor_basin: Current position label, e.g. ``"D3-S2-UL"``.
        resonance_strength: Overall resonance 0.0-1.0 (computed).
        actualized_depth: Per-dimension depth already traversed
            (causal, subtle, gross).
        potentiated_target: Next position the holon is moving toward.
        drives: Normalised drive strengths (0.0-1.0) for the four
            universal drives: eros, agape, agency, communion.
    """

    holon_id: str = ""
    attractor_basin: str = "D1-S1-UL"
    resonance_strength: float = 0.5
    actualized_depth: dict[str, int] = field(default_factory=_default_depth)
    potentiated_target: str = ""
    drives: dict[str, float] = field(default_factory=_default_drives)


# ── file I/O ──────────────────────────────────────────────────

def load_attractor(holon_path: Path) -> AttractorField | None:
    """Load an attractor field from ``_attractor.yaml``.

    Args:
        holon_path: Path to the holon directory.

    Returns:
        Populated ``AttractorField`` or ``None`` if the file is
        missing or unreadable.
    """
    path = holon_path / "_attractor.yaml"
    if not path.exists():
        return None
    try:
        with open(path) as f:
            data = yaml.safe_load(f) or {}
        return AttractorField(
            holon_id=data.get("holon_id", ""),
            attractor_basin=data.get("attractor_basin", "D1-S1-UL"),
            resonance_strength=float(data.get("resonance_strength", 0.5)),
            actualized_depth=data.get("actualized_depth", _default_depth()),
            potentiated_target=data.get("potentiated_target", ""),
            drives=data.get("drives", _default_drives()),
        )
    except (yaml.YAMLError, TypeError, ValueError):
        return None


def save_attractor(holon_path: Path, field: AttractorField) -> None:
    """Save an attractor field to ``_attractor.yaml``.

    Args:
        holon_path: Path to the holon directory.
        field: The ``AttractorField`` to persist.
    """
    data = asdict(field)
    path = holon_path / "_attractor.yaml"
    with open(path, "w") as f:
        yaml.safe_dump(data, f, sort_keys=False, default_flow_style=False, allow_unicode=True)


# ── computation ────────────────────────────────────────────────

def compute_resonance(field: AttractorField) -> float:
    """Compute overall resonance strength from drives and actualized depth.

    Resonance is the average of:
    - Mean drive strength (four drives averaged).
    - Mean actualized depth fraction (each dimension / 19, then averaged).

    Returns:
        Float 0.0-1.0.
    """
    drives = field.drives or {}
    drive_mean = sum(drives.get(k, 0.5) for k in ("eros", "agape", "agency", "communion")) / 4.0

    depth = field.actualized_depth or {}
    depth_max = 19.0
    depth_mean = sum(
        min(max(float(depth.get(dim, 1)), 1.0), depth_max) / depth_max
        for dim in ("causal", "subtle", "gross")
    ) / 3.0

    resonance = (drive_mean * 0.6) + (depth_mean * 0.4)
    return max(0.0, min(resonance, 1.0))


def default_attractor_from_meta(meta: dict) -> AttractorField:
    """Generate a default attractor field from ``_meta.yaml`` data.

    Uses metadata fields such as ``octave_id``, ``octave_level``,
    ``tetra_coordinates``, and drive information to build sensible
    defaults.

    Args:
        meta: The holon ``_meta.yaml`` content as a dict.

    Returns:
        A new ``AttractorField`` with position-derived defaults.
    """
    holon_id = meta.get("holon_id", "")
    tetra = meta.get("tetra_coordinates", {}) or {}
    octave_id = meta.get("octave_id", "gross")
    octave_level = meta.get("octave_level", 1)

    # Derive attractor basin from tetra / octave
    ul = str(tetra.get("UL", "00"))
    ray_map = {"causal": "D7", "subtle": "D5", "gross": f"D{min(max(octave_level, 1), 7)}"}
    density_label = ray_map.get(octave_id, f"D{min(max(octave_level, 1), 7)}")
    attractor_basin = f"{density_label}-S{min(max(octave_level, 1), 7)}-{tetra.get('UL', 'UL')}"

    # Actualized depth
    actualized_depth: dict[str, int] = {"causal": 1, "subtle": 1, "gross": 1}
    if octave_id == "causal":
        actualized_depth["causal"] = min(octave_level, 19)
    elif octave_id == "subtle":
        actualized_depth["subtle"] = min(octave_level, 19)
    elif octave_id == "gross":
        actualized_depth["gross"] = min(octave_level, 19)

    # Drives from meta
    drives_block = meta.get("archetypal_mind", {}).get("drives", {}) or {}
    drives: dict[str, float] = {
        "eros": 0.5,
        "agape": 0.5,
        "agency": 0.5,
        "communion": 0.5,
    }
    primary = drives_block.get("primary_vector", "")
    if primary == "eros":
        drives["eros"] = 0.8
    elif primary in ("agape", "sophia"):
        drives["agape"] = 0.8
    momentum = drives_block.get("momentum", "")
    if momentum == "high":
        for k in drives:
            drives[k] = min(drives[k] + 0.2, 1.0)
    elif momentum == "low":
        for k in drives:
            drives[k] = max(drives[k] - 0.2, 0.1)

    field = AttractorField(
        holon_id=holon_id,
        attractor_basin=attractor_basin,
        actualized_depth=actualized_depth,
        drives=drives,
    )
    field.resonance_strength = compute_resonance(field)
    return field


# ── display ────────────────────────────────────────────────────

def summarize_attractor(field: AttractorField) -> str:
    """Return a human-readable summary of the attractor field.

    Args:
        field: The ``AttractorField`` to summarise.

    Returns:
        Multi-line string summary.
    """
    depth = field.actualized_depth or {}
    drives = field.drives or {}
    lines = [
        f"Attractor Field  [{field.attractor_basin}]",
        f"  Holon:              {field.holon_id}",
        f"  Resonance strength: {field.resonance_strength:.3f}",
        f"  Actualized depth:",
        f"    Causal:  {depth.get('causal', 1)} / 19",
        f"    Subtle:  {depth.get('subtle', 1)} / 19",
        f"    Gross:   {depth.get('gross', 1)} / 19",
    ]
    if field.potentiated_target:
        lines.append(f"  Potentiated target:  {field.potentiated_target}")
    lines.append("  Drives:")
    for k in ("eros", "agape", "agency", "communion"):
        val = drives.get(k, 0.5)
        bar_len = int(val * 20)
        bar = "█" * bar_len + "░" * (20 - bar_len)
        lines.append(f"    {k:12s}: {bar} {val:.3f}")
    return "\n".join(lines)
