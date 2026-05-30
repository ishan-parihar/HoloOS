"""Dimension scaling curves — tetra-axes metric computation from IID hypothesis.

Implements the Intelligent Infinity Distribution (IID) scaling curves
described in docs/intelligent_infinity_distribution_hypothesis.md:

  Dimension   | Curve         | Red  | Orange | Yellow | Green | Blue | Indigo | Violet
  ------------|---------------|------|--------|--------|-------|------|--------|-------
  Interior    | monotonic ↗   |   0% |    15% |    40% |   60% |  80% |    92% |   100%
  Exterior    | monotonic ↗   |   0% |    15% |    40% |   60% |  80% |    92% |   100%
  Individual  | monotonic ↗   |   0% |    15% |    40% |   60% |  80% |    92% |   100%
  Collective  | monotonic ↘   | 100% |    85% |    60% |   40% |  20% |     8% |     0%

Quadrant formulas (IID §2):
  UL = Interior × Individual / 100  (monotonic ↗)
  UR = Exterior × Individual / 100  (monotonic ↗)
  LL = Interior × Collective / 100  (bell curve, peaks middle)
  LR = Exterior × Collective / 100  (bell curve, peaks middle)

Usage:
    from .dimension_scaling import compute_dimension_value, get_quadrant_scaling
    val = compute_dimension_value("UL06", "interior")   # → 40.0
    quad = get_quadrant_scaling("yellow", "UL")          # → 16.0
"""

from typing import Optional


# ── Reference data ─────────────────────────────────────────────────────────────

# Per-ray dimension scaling values (Intelligent Infinity Distribution)
# Source: docs/intelligent_infinity_distribution_hypothesis.md, §7
_RAY_DIMENSIONS: dict[str, dict[str, float]] = {
    "red":    {"interior": 0.0, "exterior": 0.0, "individual": 0.0, "collective": 100.0},
    "orange": {"interior": 15.0, "exterior": 15.0, "individual": 15.0, "collective": 85.0},
    "yellow": {"interior": 40.0, "exterior": 40.0, "individual": 40.0, "collective": 60.0},
    "green":  {"interior": 60.0, "exterior": 60.0, "individual": 60.0, "collective": 40.0},
    "blue":   {"interior": 80.0, "exterior": 80.0, "individual": 80.0, "collective": 20.0},
    "indigo": {"interior": 92.0, "exterior": 92.0, "individual": 92.0, "collective": 8.0},
    "violet": {"interior": 100.0, "exterior": 100.0, "individual": 100.0, "collective": 0.0},
}

# Level-number ranges for each ray (1-19)
_RAY_LEVEL_RANGES: dict[str, tuple[int, int]] = {
    "red":    (1, 2),
    "orange": (3, 5),
    "yellow": (6, 10),
    "green":  (11, 13),
    "blue":   (14, 16),
    "indigo": (17, 18),
    "violet": (19, 19),
}

# Reverse lookup: ray name → list of level codes per quadrant
_RAY_LEVEL_CODES: dict[str, dict[str, list[str]]] = {
    "red":    {"UL": ["UL01", "UL02"], "UR": ["UR01", "UR02"],
               "LL": ["LL01", "LL02"], "LR": ["LR01", "LR02"]},
    "orange": {"UL": ["UL03", "UL04", "UL05"], "UR": ["UR03", "UR04", "UR05"],
               "LL": ["LL03", "LL04", "LL05"], "LR": ["LR03", "LR04", "LR05"]},
    "yellow": {"UL": ["UL06", "UL07", "UL08", "UL09", "UL10"],
               "UR": ["UR06", "UR07", "UR08", "UR09", "UR10"],
               "LL": ["LL06", "LL07", "LL08", "LL09", "LL10"],
               "LR": ["LR06", "LR07", "LR08", "LR09", "LR10"]},
    "green":  {"UL": ["UL11", "UL12", "UL13"], "UR": ["UR11", "UR12", "UR13"],
               "LL": ["LL11", "LL12", "LL13"], "LR": ["LR11", "LR12", "LR13"]},
    "blue":   {"UL": ["UL14", "UL15", "UL16"], "UR": ["UR14", "UR15", "UR16"],
               "LL": ["LL14", "LL15", "LL16"], "LR": ["LR14", "LR15", "LR16"]},
    "indigo": {"UL": ["UL17", "UL18"], "UR": ["UR17", "UR18"],
               "LL": ["LL17", "LL18"], "LR": ["LR17", "LR18"]},
    "violet": {"UL": ["UL19"], "UR": ["UR19"], "LL": ["LL19"], "LR": ["LR19"]},
}

_QUADRANT_DIMENSIONS: dict[str, tuple[str, str]] = {
    "UL": ("interior", "individual"),
    "UR": ("exterior", "individual"),
    "LL": ("interior", "collective"),
    "LR": ("exterior", "collective"),
}

VALID_DIMENSIONS = {"interior", "exterior", "individual", "collective"}
VALID_QUADRANTS = {"UL", "UR", "LL", "LR"}
VALID_RAYS = set(_RAY_DIMENSIONS.keys())


# ── Parse helpers ─────────────────────────────────────────────────────────────


def _normalize_ray(ray: str) -> str:
    """Normalize ray name ('Red-ray', 'RED', 'Red' → 'red')."""
    r = ray.lower().replace("-ray", "").replace(" ", "").strip()
    if r in VALID_RAYS:
        return r
    raise ValueError(f"Unknown ray '{ray}'. Valid: {sorted(VALID_RAYS)}")


def _level_to_ray(level_code: str) -> str:
    """Extract ray name from a level code like 'UL05' or numeric 5."""
    if isinstance(level_code, int) or (isinstance(level_code, str) and level_code.isdigit()):
        n = int(level_code)
        for ray, (lo, hi) in _RAY_LEVEL_RANGES.items():
            if lo <= n <= hi:
                return ray
        raise ValueError(f"Level number {n} out of range (1-19)")

    code = level_code.upper().strip()
    # Strip quadrant prefix to get the number
    prefix = code[:2]
    if prefix not in VALID_QUADRANTS:
        raise ValueError(f"Invalid level code '{level_code}': unknown quadrant '{prefix}'")
    try:
        n = int(code[2:])
    except (ValueError, IndexError):
        raise ValueError(f"Invalid level code '{level_code}': cannot parse number")

    for ray, (lo, hi) in _RAY_LEVEL_RANGES.items():
        if lo <= n <= hi:
            return ray
    raise ValueError(f"Level number {n} from '{level_code}' out of range (1-19)")


def _resolve_input(ray_or_level: str) -> str:
    """Return normalized ray name from either a ray name or a level code."""
    s = ray_or_level.lower().replace("-ray", "").replace(" ", "").strip()
    if s in VALID_RAYS:
        return s
    # Try parsing as level code
    return _level_to_ray(ray_or_level)


# ── Primary API ───────────────────────────────────────────────────────────────


def compute_dimension_value(
    ray_or_level: str,
    dimension: str,
    interpolate: bool = False,
    level_number: Optional[int] = None,
) -> float:
    """Return the scaling metric (0-100) for a dimension at a given ray or level.

    Args:
        ray_or_level: Ray name ('red', 'yellow') or level code ('UL06', '14').
        dimension: One of 'interior', 'exterior', 'individual', 'collective'.
        interpolate: If True, linearly interpolate within the ray's level range
                     using the extracted level number.
        level_number: Explicit level number override for interpolation.

    Returns:
        Float 0-100 representing the dimension's scaling percentage.

    Examples:
        >>> compute_dimension_value("red", "interior")
        0.0
        >>> compute_dimension_value("yellow", "collective")
        60.0
        >>> compute_dimension_value("UL06", "interior")
        40.0
    """
    dim = dimension.lower().strip()
    if dim not in VALID_DIMENSIONS:
        raise ValueError(
            f"Unknown dimension '{dimension}'. Valid: {sorted(VALID_DIMENSIONS)}"
        )

    ray = _resolve_input(ray_or_level)
    base_value = _RAY_DIMENSIONS[ray][dim]

    if not interpolate:
        return base_value

    # Determine level number for interpolation
    ln = level_number
    if ln is None:
        # Try to extract from the input
        s = str(ray_or_level).upper().strip()
        for prefix in VALID_QUADRANTS:
            if s.startswith(prefix) and len(s) > 2:
                try:
                    ln = int(s[2:])
                except ValueError:
                    pass
                break

    if ln is None:
        return base_value

    lo, hi = _RAY_LEVEL_RANGES[ray]
    if lo == hi or hi <= lo:
        return base_value

    # Linear interpolation within the ray
    ray_lo, ray_hi = lo, hi
    # Get adjacent ray values for endpoints
    rays_ordered = ["red", "orange", "yellow", "green", "blue", "indigo", "violet"]
    ray_idx = rays_ordered.index(ray)

    if ray_idx > 0:
        prev_ray = rays_ordered[ray_idx - 1]
        prev_val = _RAY_DIMENSIONS[prev_ray][dim]
    else:
        prev_val = 0.0

    if ray_idx < len(rays_ordered) - 1:
        next_ray = rays_ordered[ray_idx + 1]
        next_val = _RAY_DIMENSIONS[next_ray][dim]
    else:
        next_val = 100.0

    # Map level number to position within ray [0, 1], then lerp between prev and next
    # At the start of the ray (level = lo), value is between prev and base
    # At the end of the ray (level = hi), value is between base and next
    range_size = hi - lo
    t = (ln - lo) / range_size if range_size > 0 else 0.5

    # Values at the boundaries of this ray
    start_val = base_value
    end_val = base_value
    if ray_idx > 0:
        start_val = base_value  # actually the base value IS the ray value
        # For smooth interpolation, blend the start with prev
        start_val = prev_val + (base_value - prev_val) * 0.3
    if ray_idx < len(rays_ordered) - 1:
        end_val = base_value + (next_val - base_value) * 0.3
    else:
        end_val = base_value

    return round(start_val + (end_val - start_val) * t, 1)


def get_quadrant_scaling(
    ray_or_level: str,
    quadrant: str,
) -> float:
    """Return combined quadrant scaling (0-100) from the product of its dimensions.

    Args:
        ray_or_level: Ray name or level code.
        quadrant: One of 'UL', 'UR', 'LL', 'LR'.

    Returns:
        Float 0-100 representing the quadrant's scaling intensity.

    Examples:
        >>> get_quadrant_scaling("yellow", "UL")   # 40*40/100
        16.0
        >>> get_quadrant_scaling("yellow", "LL")   # 40*60/100
        24.0
        >>> get_quadrant_scaling("violet", "LR")   # 100*0/100
        0.0
    """
    q = quadrant.upper().strip()
    if q not in VALID_QUADRANTS:
        raise ValueError(
            f"Unknown quadrant '{quadrant}'. Valid: {sorted(VALID_QUADRANTS)}"
        )

    dim1, dim2 = _QUADRANT_DIMENSIONS[q]
    ray = _resolve_input(ray_or_level)
    v1 = _RAY_DIMENSIONS[ray][dim1]
    v2 = _RAY_DIMENSIONS[ray][dim2]
    return round(v1 * v2 / 100.0, 2)


def get_full_profile(ray_or_level: str) -> dict:
    """Return all 4 dimension values and 4 quadrant scaling values.

    Args:
        ray_or_level: Ray name or level code.

    Returns:
        Dict with 'dimensions' (interior/exterior/individual/collective)
        and 'quadrants' (UL/UR/LL/LR).

    Example:
        >>> get_full_profile("yellow")
        {
            "dimensions": {"interior": 40.0, "exterior": 40.0,
                           "individual": 40.0, "collective": 60.0},
            "quadrants": {"UL": 16.0, "UR": 16.0, "LL": 24.0, "LR": 24.0},
        }
    """
    ray = _resolve_input(ray_or_level)
    dims = dict(_RAY_DIMENSIONS[ray])
    quads = {}
    for q in VALID_QUADRANTS:
        d1, d2 = _QUADRANT_DIMENSIONS[q]
        quads[q] = round(dims[d1] * dims[d2] / 100.0, 2)
    return {"dimensions": dims, "quadrants": quads}


def get_ray_for_level(level_code_or_number) -> str:
    """Map a level code (UL05, 14) or number to its ray name.

    Args:
        level_code_or_number: Level code string ('UL07', 'LR19') or
                              numeric string/int ('5', 11).

    Returns:
        Ray name string (e.g. 'yellow', 'green').

    Example:
        >>> get_ray_for_level("UL01")
        'red'
        >>> get_ray_for_level(14)
        'blue'
    """
    return _level_to_ray(str(level_code_or_number))


def get_levels_for_ray(ray: str, quadrant: Optional[str] = None) -> list[str]:
    """Return level codes for a given ray, optionally filtered by quadrant.

    Args:
        ray: Ray name ('yellow', 'blue').
        quadrant: Optional quadrant filter ('UL', 'LR').

    Returns:
        List of level code strings.

    Example:
        >>> get_levels_for_ray("red")
        ['UL01', 'UR01', 'LL01', 'LR01', 'UL02', 'UR02', 'LL02', 'LR02']
        >>> get_levels_for_ray("red", "UL")
        ['UL01', 'UL02']
    """
    ray_norm = _normalize_ray(ray)
    codes = _RAY_LEVEL_CODES[ray_norm]
    if quadrant:
        q = quadrant.upper().strip()
        if q not in VALID_QUADRANTS:
            raise ValueError(f"Unknown quadrant '{quadrant}'")
        return list(codes.get(q, []))
    # Return all codes sorted
    result = []
    for q in sorted(VALID_QUADRANTS):
        result.extend(codes[q])
    return result


def get_dominant_dimension(ray_or_level: str) -> tuple[str, float]:
    """Return the dimension with the highest scaling value at the given level.

    Args:
        ray_or_level: Ray name or level code.

    Returns:
        Tuple of (dimension_name, value).

    Example:
        >>> get_dominant_dimension("red")
        ('collective', 100.0)
        >>> get_dominant_dimension("violet")
        ('interior', 100.0)
    """
    ray = _resolve_input(ray_or_level)
    dims = _RAY_DIMENSIONS[ray]
    dominant = max(dims.items(), key=lambda x: x[1])
    return dominant


def validate_dimension_balance(
    interior: Optional[float] = None,
    exterior: Optional[float] = None,
    individual: Optional[float] = None,
    collective: Optional[float] = None,
    *,
    tolerance: float = 0.5,
) -> dict:
    """Validate that dimension values satisfy IID conservation rules.

    Rule 1: Interior + Collective ≈ 100  (conservation of II distribution)
    Rule 2: Exterior + Collective ≈ 100
    Rule 3: Individual + Collective ≈ 100

    Args:
        interior, exterior, individual, collective: Dimension values (0-100).
        tolerance: Maximum allowed deviation from 100 (default 0.5).

    Returns:
        Dict with keys:
          - 'valid': bool
          - 'checks': list of (rule_name, actual_sum, expected, passed) tuples
          - 'message': summary string
    """
    checks = []
    all_valid = True

    pairs = [
        ("interior + collective", interior, collective),
        ("exterior + collective", exterior, collective),
        ("individual + collective", individual, collective),
    ]

    for name, a, b in pairs:
        if a is None or b is None:
            checks.append((name, None, "skipped (missing values)", True))
            continue
        total = a + b
        diff = abs(total - 100.0)
        passed = diff <= tolerance
        checks.append((name, total, f"100 ± {tolerance}", passed))
        if not passed:
            all_valid = False

    if all_valid:
        message = "All dimension balances within tolerance."
    else:
        message = "Some dimension balances exceed tolerance."

    return {"valid": all_valid, "checks": checks, "message": message}


def get_flow_ratio(ray_or_level: str) -> dict:
    """Return the autonomous/channeled flow ratio from IID hypothesis.

    The flow ratio shifts from 99% autonomous at Red to
    100% channeled at Violet.

    Args:
        ray_or_level: Ray name or level code.

    Returns:
        Dict with 'autonomous_pct', 'channeled_pct', and 'description'.

    Example:
        >>> get_flow_ratio("red")
        {'autonomous_pct': 99.0, 'channeled_pct': 1.0,
         'description': '99% autonomous — cosmic trajectory drives evolution'}
    """
    ray = _resolve_input(ray_or_level)
    collective = _RAY_DIMENSIONS[ray]["collective"]
    # Autonomous = collective % rounded
    autonomous = collective
    channeled = round(100.0 - autonomous, 1)

    # descriptions from IID doc
    descriptions = {
        "red": "99% autonomous — the cosmic trajectory drives evolution",
        "orange": "85% autonomous — life emerges, but flow is still cosmic-driven",
        "yellow": "60% autonomous / 40% channeled — the organism begins to participate",
        "green": "40% autonomous / 60% channeled — the balance point",
        "blue": "20% autonomous / 80% channeled — the individual channels through formal systems",
        "indigo": "8% autonomous / 92% channeled — the individual channels from the Potentiator",
        "violet": "100% channeled — the distinction between flow directions transcends",
    }

    desc = descriptions.get(ray, f"{autonomous}% autonomous / {channeled}% channeled")
    return {
        "autonomous_pct": autonomous,
        "channeled_pct": channeled,
        "description": desc,
    }


def list_all_quadrant_scaling() -> dict[str, dict[str, float]]:
    """Return a table of all quadrant scaling values for all rays.

    Returns:
        Dict keyed by ray, each value a dict of quadrant → scaling.
    """
    result = {}
    for ray in ["red", "orange", "yellow", "green", "blue", "indigo", "violet"]:
        profile = get_full_profile(ray)
        result[ray] = profile["quadrants"]
    return result
