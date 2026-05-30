"""Taxonomy loader — reads modular taxonomy/ directory as single source of truth."""

from functools import lru_cache
from pathlib import Path
import yaml

from .paths import schemas_dir


@lru_cache(maxsize=1)
def load_taxonomy() -> dict:
    """Load all taxonomy YAML files from taxonomy/ directory, merged into one dict."""
    taxonomy_dir = schemas_dir() / "taxonomy"
    merged: dict = {}
    for yaml_file in sorted(taxonomy_dir.glob("*.yaml")):
        if yaml_file.name == "_index.yaml":
            continue
        with open(yaml_file) as f:
            data = yaml.safe_load(f)
            if data:
                merged.update(data)
    return merged


def scale_codes() -> dict:
    """Return all scale codes (organizational S-codes + developmental D-codes)."""
    data = load_taxonomy()
    codes = {}
    codes.update(data.get("organizational", {}))
    codes.update(data.get("developmental", {}))
    return codes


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
    # Case-insensitive lookup
    key = holon_type.lower()
    if key in placements:
        return placements[key]
    # Also try the original key
    if holon_type in placements:
        return placements[holon_type]
    return {"quadrant": "LR", "under_dir": "Things", "has_theaters": False}


def required_anatomy() -> dict:
    return load_taxonomy()["required_anatomy"]


def density_thresholds() -> dict:
    return load_taxonomy()["density_thresholds"]


def type_to_code(holon_type: str) -> str:
    tc = type_codes()
    for code, name in tc.items():
        if name == holon_type:
            return code
    return ""


def is_valid_scale(code: str) -> bool:
    return code in scale_codes()


def is_valid_type(code: str) -> bool:
    return code in type_codes()


def is_valid_stage(code: str) -> bool:
    return code in stage_codes()


def aspect_categories() -> dict:
    """Return aspect category sets (UL_SHADOW, UL_DARK_SHADOW, etc.) from taxonomy."""
    return load_taxonomy().get("aspect_categories", {})


def evidence_types() -> list:
    """Return ordered list of evidence type directory names."""
    return load_taxonomy().get("evidence_types", ["Datasets", "Primary", "Secondary", "AI_Generated", "Images"])


def stage_color_palette() -> dict[str, str]:
    """Return stage → color mapping from taxonomy stage_codes."""
    stages = stage_codes()
    return {code: info["color"] for code, info in stages.items() if "color" in info}


def scale_color_palette() -> dict[str, str]:
    """Return scale → color mapping from taxonomy organizational scale_codes."""
    scales = load_taxonomy().get("organizational", {})
    return {code: info["color"] for code, info in scales.items() if "color" in info}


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


# ── Developmental Axes API ────────────────────────────────────────────────────

def developmental_axes() -> dict:
    """Return the developmental_axes registry from taxonomy."""
    return load_taxonomy().get("developmental_axes", {})


def stages_for_axis(axis_id: str) -> list[str]:
    """Return ordered stage list for a given axis (e.g. 'scientific_paradigm')."""
    ax = developmental_axes().get(axis_id, {})
    return ax.get("stages", [])


def axis_for(holon_type: str) -> str:
    """Return the default primary axis for a holon type.

    Falls back to 'spiral_dynamics' if the type has no more specific match.
    """
    axes = developmental_axes()
    for axis_id, ax_data in axes.items():
        if holon_type in ax_data.get("applies_to_default", []):
            return axis_id
    return "spiral_dynamics"


def is_valid_stage_for_axis(stage_code: str, axis_id: str) -> bool:
    """Check whether stage_code is valid within the given axis."""
    stages = stages_for_axis(axis_id)
    if stages:
        return stage_code in stages
    # Fallback: check against the universal spiral_dynamics stage codes
    return stage_code in stage_codes()


def lines_of_development() -> dict:
    """Return the lines_of_development registry from taxonomy."""
    return load_taxonomy().get("lines_of_development", {})


def lines_for_holon_type(holon_type: str) -> list[dict]:
    """Return the combined list of universal + type-specific lines for a holon type."""
    lod = lines_of_development()
    result = list(lod.get("universal", []))
    # Add domain-specific lines if present (case-insensitive lookup)
    key = holon_type.lower()
    type_lines = lod.get(key, lod.get(holon_type, []))
    result.extend(type_lines)
    return result


def stage_code_map() -> dict:
    """Canonical stage-to-alias mapping for L-codes (taxonomy canonical).

    Returns:
        dict keyed by canonical L-code (e.g. 'L5a'), each value a dict with:
          - aliases: list of alternative codes (historical S-codes, etc.)
          - spiral: spiral dynamic name
          - dir_name: directory suffix (e.g. 'Orange_Rational')
          - name: canonical stage name from taxonomy
          - order: sort position (0-based)
    """
    stages = stage_codes()
    # Define alias maps for historical S-code → L-code consistency
    _S_MAP = {
        "L1":  ["S01"],    "L2":  ["S02"],    "L3":  ["S03"],
        "L4":  ["S04"],    "L5a": ["S05a"],   "L5ap": ["S05ap"],  "L5b": ["S05b"],
        "L6a": ["S06a"],   "L6b": ["S06b"],   "L6bp": ["S06bp"],  "L6bpp": ["S06bpp"],
        "L7":  ["S07"],    "L8":  ["S08"],
    }
    canonical_order = list(stages.keys())
    result = {}
    for idx, code in enumerate(canonical_order):
        info = stages.get(code, {})
        name = info.get("name", code)
        short = name.split("/")[0].replace(" ", "_")
        short = short.replace("+", "plus").replace("-", "_").replace("(", "").replace(")", "").replace(" ", "")
        result[code] = {
            "order": idx,
            "name": name,
            "spiral": info.get("spiral", ""),
            "tier": info.get("tier", ""),
            "ray": info.get("ray", ""),
            "sub_octave": info.get("sub_octave", ""),
            "dir_name": short,
            "aliases": _S_MAP.get(code, []),
            "label": f"{code}_{short}",
        }
    return result


def canonical_stage_order(sub_stages: bool = False) -> list:
    """Ordered list of canonical L-codes for diagnostics/iteration.

    Args:
        sub_stages: If True, include sub-stage variants (L5ap, L6bp, L6bpp).
                    If False (default), only core codes (L1-L8, L5a, L5b, L6a, L6b).
    """
    stages = stage_codes()
    all_codes = list(stages.keys())
    if sub_stages:
        return all_codes
    return [code for code in all_codes if "p" not in code]


def stage_lcode_from_scode(scode: str) -> str | None:
    """Look up canonical L-code from an S-code alias.

    Args:
        scode: e.g. 'S01', 'S05ap', 'S06bp'

    Returns:
        Canonical L-code (e.g. 'L1', 'L5a', 'L6b') or None if not found.
    """
    stage_map = stage_code_map()
    for lcode, info in stage_map.items():
        if scode in info["aliases"]:
            return lcode
        if info["label"].startswith(scode):
            return lcode
    return None


# ── QIM Subshell API (v4.0+) ────────────────────────────────────────────────

def get_qim_subshells() -> dict:
    """Return subshell archetypes (s/p/d/f) from qim_subshells.yaml."""
    return load_taxonomy().get("subshells", {})


def get_subshell_for_depth(n: int) -> dict:
    """Look up subshell info for a given boundary depth n (1-19).

    Returns a dict with subshell type, shell number, and archetype details.
    Example: get_subshell_for_depth(5) → {"subshell": "p", "shell": 2}
    """
    depth_map = load_taxonomy().get("boundary_depth_map", {})
    entry = depth_map.get(n, {})
    if entry:
        subshell_key = entry.get("subshell")
        subshells = get_qim_subshells()
        archetype_info = subshells.get(subshell_key, {})
        return {
            "subshell": subshell_key,
            "shell": entry.get("shell"),
            "name": archetype_info.get("name", ""),
            "archetypes": archetype_info.get("archetypes", 0),
            "description": archetype_info.get("description", ""),
            "bonding_capacity": archetype_info.get("bonding_capacity", 0),
        }
    return {}


def get_bonding_types() -> dict:
    """Return bonding type definitions (ionic, covalent, coordinate, metallic)."""
    return load_taxonomy().get("bonding_types", {})


def get_goldilocks_defaults() -> dict:
    """Return Goldilocks Zone default parameters from goldilocks_defaults.yaml."""
    return load_taxonomy().get("defaults", {})


def get_goldilocks_pathologies() -> dict:
    """Return goldilocks pathology thresholds from goldilocks_defaults.yaml."""
    return load_taxonomy().get("pathologies", {})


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
