"""Taxonomy loader — reads schemas/taxonomy_v4.yaml as single source of truth."""

from functools import lru_cache
from pathlib import Path
import yaml

from .paths import schemas_dir


@lru_cache(maxsize=1)
def load_taxonomy() -> dict:
    """Load the taxonomy YAML once, cached."""
    path = schemas_dir() / "taxonomy_v4.yaml"
    with open(path) as f:
        return yaml.safe_load(f)


def scale_codes() -> dict:
    return load_taxonomy()["scale_codes"]


def type_codes() -> dict:
    return load_taxonomy()["type_codes"]


def stage_codes() -> dict:
    return load_taxonomy()["stage_codes"]


def quadrants() -> dict:
    return load_taxonomy().get("dimensions", {})


def holon_type_placement() -> dict:
    return load_taxonomy().get("holon_type_placement", {})


def get_placement(holon_type: str) -> dict:
    """Get placement directive for a holon_type. Returns dict with quadrant/under_dir/special."""
    placements = holon_type_placement()
    if holon_type not in placements:
        return {"quadrant": "LR", "under_dir": "Things", "has_theaters": False}
    return placements[holon_type]


def required_anatomy() -> dict:
    return load_taxonomy()["required_anatomy"]


def density_thresholds() -> dict:
    return load_taxonomy()["density_thresholds"]


def is_valid_scale(code: str) -> bool:
    return code in scale_codes()


def is_valid_type(code: str) -> bool:
    return code in type_codes()


def is_valid_stage(code: str) -> bool:
    return code in stage_codes()


def density_label(count: int) -> str:
    """Map a file count to a density label."""
    thresholds = density_thresholds()
    for label, bounds in thresholds.items():
        if bounds["min"] <= count <= bounds["max"]:
            return label
    return "DENSE"


def stage_dir_name(stage_code: str) -> str:
    """Convert L4 → 'L4_Amber_Mythic' for use as directory name."""
    if stage_code not in stage_codes():
        return stage_code
    info = stage_codes()[stage_code]
    name_parts = info["name"].split("/")[0].replace(" ", "")
    return f"{stage_code}_{name_parts}"


def general_specific(category: str | None = None, code: str | None = None) -> dict:
    """Unified taxonomy accessor — fetch a full section or a specific code within it.

    Args:
        category: Top-level taxonomy key (e.g. 'stage_codes', 'tetra_scalar', 'stage_scale')
        code:     Specific entry code within that category (e.g. 'L4', 'UL')

    Returns:
        If category+code: the specific entry dict.
        If category only: the full section dict.
        If neither: the entire taxonomy.

    Examples:
        general_specific('stage_codes', 'L4')       → {"name": "Amber/Mythic-Membership", ...}
        general_specific('tetra_scalar', 'UL')      → {"consciousness_depth": {...}, ...}
        general_specific('stage_scale')             → {"L1": {...}, "L2": {...}, ...}
    """
    data = load_taxonomy()
    if category:
        section = data.get(category, {})
        if code:
            return section.get(code, {})
        return section
    return data
