"""archetype_lens.py — Complete holonic analysis instruments.

Provides deep analysis functions for:
  - Shadow condition analysis across all archetypes
  - Evolutionary trajectory computation (Pz, transitions)
  - Octave/density dimensional positioning
  - Cross-holon metric comparison
  - Domain-level synthesis across holons
  - Master lens: unified analysis combining all of the above

Each function returns a dict suitable for JSON serialization.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Optional

from .holon import (
    Holon,
    discover_holons,
    find_holon_by_id,
    discover_archetype_states,
    load_archetype_state,
    load_all_archetype_states,
    compute_drives_from_reservoirs,
    ArchetypeState,
)
from .metrics import compute_all_metrics
from .compare import compare_holons as _lib_compare_holons
from .paths import find_repo_root
from .octave_scaffold import (
    CAUSAL_DENSITIES,
    SUBTLE_DENSITIES,
    GROSS_DENSITIES,
)

# ── Shadow score computation ────────────────────────────────────────────────

_SHADOW_TYPES = [
    "dark_addiction",
    "dark_allergy",
    "golden_addiction",
    "golden_allergy",
]

_STATE_INTENSITY = {
    "undetermined": 0.0,
    "hijacked": 1.0,
    "conditioned": 0.6,
    "clarified": 0.1,
    "blocked": 0.8,
    "partial": 0.4,
    "open": 0.05,
    "dissolved": 0.0,
}


def compute_holon_metrics(holon_path: Path) -> dict[str, Any]:
    """Compute aggregate metrics for a holon from its archetype states."""
    states = load_all_archetype_states(holon_path)
    if not states:
        return {
            "holon_path": str(holon_path),
            "states_found": 0,
            "archetype_roles": [],
            "drives": {},
            "shadows": {"total_fractures": 0, "total_horizon": 0},
            "state_distribution": {},
            "boundaries": {"avg_horizontal": 0.0, "avg_vertical": 0.0},
        }

    m = states.get("matrix")
    p = states.get("potentiator")

    drives = {}
    if m and p:
        drives = compute_drives_from_reservoirs(m, p)

    # Shadow totals
    total_fractures = 0
    total_horizon = 0
    for s in states.values():
        sh = s.shadows or {}
        total_fractures += len(sh.get("submergent_fractures", []))
        total_horizon += len(sh.get("emergent_horizon", []))

    # State distribution
    state_dist: dict[str, int] = {}
    for s in states.values():
        st = s.state or "undetermined"
        state_dist[st] = state_dist.get(st, 0) + 1

    # Boundary averages
    horiz_vals = []
    vert_vals = []
    for s in states.values():
        b = s.boundaries or {}
        if "horizontal" in b:
            horiz_vals.append(b["horizontal"])
        if "vertical" in b:
            vert_vals.append(b["vertical"])

    avg_h = sum(horiz_vals) / len(horiz_vals) if horiz_vals else 0.0
    avg_v = sum(vert_vals) / len(vert_vals) if vert_vals else 0.0

    return {
        "holon_path": str(holon_path),
        "states_found": len(states),
        "archetype_roles": sorted(states.keys()),
        "drives": drives,
        "shadows": {
            "total_fractures": total_fractures,
            "total_horizon": total_horizon,
        },
        "state_distribution": state_dist,
        "boundaries": {
            "avg_horizontal": round(avg_h, 4),
            "avg_vertical": round(avg_v, 4),
        },
    }


def analyze_shadows(holon_path: Path) -> dict[str, Any]:
    """Analyze shadow conditions across all archetype states.

    Returns per-archetype shadow scores using the four shadow types:
      dark_addiction, dark_allergy, golden_addiction, golden_allergy.

    Also computes composite shadow intensity and integration status.
    """
    states = load_all_archetype_states(holon_path)
    if not states:
        return {
            "holon_path": str(holon_path),
            "archetypes": {},
            "composite": {},
        }

    archetype_shadows: dict[str, dict[str, Any]] = {}
    all_intensities: list[float] = []

    for name, s in states.items():
        sh = s.shadows or {}
        fractures = sh.get("submergent_fractures", [])
        horizon = sh.get("emergent_horizon", [])

        # Compute intensity from state
        state_int = _STATE_INTENSITY.get(s.state, 0.5)

        # Shadow type counts from fracture/horizon data
        dark_count = len(fractures)
        golden_count = len(horizon)

        # Normalize to 0-1 scores
        dark_addiction = min(1.0, dark_count * 0.25) if dark_count else 0.0
        dark_allergy = state_int * 0.8 if dark_count > 2 else 0.0
        golden_addiction = min(1.0, golden_count * 0.2) if golden_count else 0.0
        golden_allergy = state_int * 0.6 if golden_count > 2 else 0.0

        # Composite intensity for this archetype
        intensity = (dark_addiction + dark_allergy + golden_addiction + golden_allergy) / 4
        all_intensities.append(intensity)

        # Determine active shadows
        active = []
        if dark_addiction > 0.1:
            active.append("dark_addiction")
        if dark_allergy > 0.1:
            active.append("dark_allergy")
        if golden_addiction > 0.1:
            active.append("golden_addiction")
        if golden_allergy > 0.1:
            active.append("golden_allergy")

        archetype_shadows[name] = {
            "role": s.role,
            "state": s.state,
            "scores": {
                "dark_addiction": round(dark_addiction, 3),
                "dark_allergy": round(dark_allergy, 3),
                "golden_addiction": round(golden_addiction, 3),
                "golden_allergy": round(golden_allergy, 3),
            },
            "active_shadows": active,
            "fracture_count": dark_count,
            "horizon_count": golden_count,
            "intensity": round(intensity, 3),
        }

    composite_intensity = (
        sum(all_intensities) / len(all_intensities) if all_intensities else 0.0
    )

    # Integration status
    if composite_intensity < 0.1:
        integration = "integrated"
    elif composite_intensity < 0.3:
        integration = "moderate"
    elif composite_intensity < 0.6:
        integration = "dissonant"
    else:
        integration = "shadow_dominant"

    return {
        "holon_path": str(holon_path),
        "archetypes": archetype_shadows,
        "composite": {
            "intensity": round(composite_intensity, 3),
            "integration_status": integration,
            "total_active_shadows": sum(
                len(v["active_shadows"]) for v in archetype_shadows.values()
            ),
        },
    }


def evolution_trajectory(holon_path: Path) -> dict[str, Any]:
    """Compute evolutionary trajectory for a holon.

    Reads matrix and potentiator states to compute:
      - Pz (transcendental tension / polarization power)
      - Current evolutionary direction
      - Suggested next density transition
    """
    states = load_all_archetype_states(holon_path)
    m = states.get("matrix")
    p = states.get("potentiator")

    result: dict[str, Any] = {
        "holon_path": str(holon_path),
        "has_matrix": m is not None,
        "has_potentiator": p is not None,
    }

    if not m or not p:
        result["trajectory"] = "insufficient_data"
        return result

    # State mapping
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

    M = _STATE_MAP.get(m.state, 50.0)
    P = _STATE_MAP.get(p.state, 50.0)
    epsilon = 1e-6

    # Gradient (drive gradient)
    gradient = abs(P - M) / (P + M + epsilon)
    result["gradient_psi"] = round(gradient, 4)

    # Direction
    if P > M + 10:
        direction = "evolving"  # Potentiator exceeds Matrix — growth pressure
    elif M > P + 10:
        direction = "consolidating"  # Matrix exceeds Potentiator — integration phase
    else:
        direction = "equilibrium"  # Balanced
    result["direction"] = direction

    # Polarity
    if M > 60 and P > 60:
        polarity = "positive_transcendence"
    elif M < 40 and P < 40:
        polarity = "negative_transcendence"
    else:
        polarity = "mixed"
    result["polarity"] = polarity

    # Boundary effects
    B_H = m.boundaries.get("horizontal", 1.0) if m.boundaries else 1.0
    B_V = p.boundaries.get("vertical", 1.0) if p.boundaries else 1.0

    # Eros (G_z component)
    erosion = m.drives.get("eros", 0.5) if m.drives else 0.5
    agape = p.drives.get("agape", 0.5) if p.drives else 0.5
    G_z = 100.0 * (M / 100.0 * P / 100.0 * B_H * B_V) ** 0.25

    result["G_z"] = round(G_z, 2)

    # Transcendental tension Pz
    theta = math.atan2(P - M, P + M + epsilon) if (P + M) > epsilon else 0.0
    P_z = 100.0 * gradient * abs(math.cos(theta))
    result["P_z"] = round(P_z, 2)
    result["theta"] = round(theta, 4)

    # Suggested next transition
    total = G_z * P_z / 100.0
    result["total_health"] = round(total, 2)

    if total > 80:
        suggestion = "Ready for higher density transition"
    elif total > 50:
        suggestion = "Strengthen boundary conditions before transition"
    elif total > 20:
        suggestion = "Focus on shadow integration and drive balance"
    else:
        suggestion = "Foundation work needed — address matrix/potentiator states"
    result["suggestion"] = suggestion

    # Current density (from _meta.yaml)
    meta_path = holon_path / "_meta.yaml"
    if meta_path.exists():
        import yaml
        with open(meta_path) as f:
            meta = yaml.safe_load(f) or {}
        result["octave_id"] = meta.get("octave_id", "unknown")
        result["octave_level"] = meta.get("octave_level", 0)
        result["holon_id"] = meta.get("holon_id", "")
    else:
        result["octave_id"] = "unknown"
        result["octave_level"] = 0

    return result


def octave_position(holon_path: Path) -> dict[str, Any]:
    """Determine dimensional position in the 7^n × 4 holarchical tree.

    Maps holon to its octave/density/sub-density/quadrant position.
    """
    meta_path = holon_path / "_meta.yaml"
    if not meta_path.exists():
        return {"holon_path": str(holon_path), "position": "no_meta"}

    import yaml
    with open(meta_path) as f:
        meta = yaml.safe_load(f) or {}

    octave_id = meta.get("octave_id", "unknown")
    octave_level = meta.get("octave_level", 0)
    holon_id = meta.get("holon_id", "")

    # Parse octave level into density / sub-density
    # Level N within an octave: density = ceil(N/7), sub_density = ((N-1) % 7) + 1
    if octave_level > 0:
        density_num = math.ceil(octave_level / 7)
        sub_density_num = ((octave_level - 1) % 7) + 1
    else:
        density_num = 0
        sub_density_num = 0

    # Map density name
    density_names = {
        "causal": CAUSAL_DENSITIES,
        "subtle": SUBTLE_DENSITIES,
        "gross": GROSS_DENSITIES,
    }
    octave_data = density_names.get(octave_id, {})
    density_key = f"D{density_num}"
    density_info = octave_data.get(density_key, {})
    density_name = density_info.get("name", "Unknown")

    sub_densities = density_info.get("sub_densities", [])
    sub_density_name = "Unknown"
    for num, name in sub_densities:
        if num == sub_density_num:
            sub_density_name = name
            break

    # Quadrant from tetra_coordinates
    tetra = meta.get("tetra_coordinates", {})
    quadrant = None
    for q_name in ["UL", "UR", "LL", "LR"]:
        if tetra.get(q_name) not in (None, "00", "0"):
            quadrant = q_name
            break

    # Holarchical tree path
    tree_path_parts = []
    if octave_id != "unknown":
        tree_path_parts.append(octave_id)
    if density_num > 0:
        tree_path_parts.append(f"D{density_num}:{density_name}")
    if sub_density_num > 0:
        tree_path_parts.append(f"SD{sub_density_num}:{sub_density_name}")
    if quadrant:
        tree_path_parts.append(quadrant)

    return {
        "holon_path": str(holon_path),
        "holon_id": holon_id,
        "octave_id": octave_id,
        "octave_level": octave_level,
        "density_number": density_num,
        "density_name": density_name,
        "sub_density_number": sub_density_num,
        "sub_density_name": sub_density_name,
        "quadrant": quadrant,
        "tree_path": " → ".join(tree_path_parts) if tree_path_parts else "unpositioned",
        "total_positions_in_octave": 7 * 7 * 4,  # 196
        "position_index": octave_level,
    }


def compare_holons(id1: str, id2: str) -> dict[str, Any]:
    """Compare two holons by their archetype states and metrics.

    Returns metric differences, shadow differences, and structural comparisons.
    """
    h1 = find_holon_by_id(id1)
    h2 = find_holon_by_id(id2)
    if not h1:
        return {"error": f"Holon not found: {id1}"}
    if not h2:
        return {"error": f"Holon not found: {id2}"}

    metrics1 = compute_holon_metrics(h1.path)
    metrics2 = compute_holon_metrics(h2.path)
    shadows1 = analyze_shadows(h1.path)
    shadows2 = analyze_shadows(h2.path)

    # Drive differences
    drive_diff = {}
    d1 = metrics1.get("drives", {})
    d2 = metrics2.get("drives", {})
    for key in ("eros", "agape", "agency", "communion"):
        v1 = d1.get(key, 0)
        v2 = d2.get(key, 0)
        drive_diff[key] = {
            id1: round(v1, 2),
            id2: round(v2, 2),
            "difference": round(v1 - v2, 2),
        }

    # Shadow differences
    s1_comp = shadows1.get("composite", {})
    s2_comp = shadows2.get("composite", {})
    shadow_diff = {
        "intensity": {
            id1: s1_comp.get("intensity", 0),
            id2: s2_comp.get("intensity", 0),
            "difference": round(
                s1_comp.get("intensity", 0) - s2_comp.get("intensity", 0), 3
            ),
        },
        "active_count": {
            id1: s1_comp.get("total_active_shadows", 0),
            id2: s2_comp.get("total_active_shadows", 0),
        },
    }

    # State differences
    state_diff = {
        id1: metrics1.get("state_distribution", {}),
        id2: metrics2.get("state_distribution", {}),
    }

    # Boundary differences
    b1 = metrics1.get("boundaries", {})
    b2 = metrics2.get("boundaries", {})
    boundary_diff = {
        "avg_horizontal": {
            id1: b1.get("avg_horizontal", 0),
            id2: b2.get("avg_horizontal", 0),
        },
        "avg_vertical": {
            id1: b1.get("avg_vertical", 0),
            id2: b2.get("avg_vertical", 0),
        },
    }

    # Structural differences
    arch_diff = {
        id1: metrics1.get("archetype_roles", []),
        id2: metrics2.get("archetype_roles", []),
        "only_in_first": list(
            set(metrics1.get("archetype_roles", []))
            - set(metrics2.get("archetype_roles", []))
        ),
        "only_in_second": list(
            set(metrics2.get("archetype_roles", []))
            - set(metrics1.get("archetype_roles", []))
        ),
    }

    return {
        "holons": [id1, id2],
        "drive_differences": drive_diff,
        "shadow_differences": shadow_diff,
        "state_distributions": state_diff,
        "boundary_differences": boundary_diff,
        "structural_differences": arch_diff,
    }


def synthesize_domain(domain_path: str | Path) -> dict[str, Any]:
    """Synthesize metrics across all holons under a parent directory.

    Aggregates metrics, finds patterns and anomalies.
    """
    domain_path = Path(domain_path)
    if not domain_path.is_dir():
        return {"error": f"Not a directory: {domain_path}"}

    holon_dirs = []
    for child in sorted(domain_path.iterdir()):
        if child.is_dir() and (child / "_meta.yaml").exists():
            holon_dirs.append(child)

    if not holon_dirs:
        return {
            "domain_path": str(domain_path),
            "holon_count": 0,
            "synthesis": "no_holons_found",
        }

    all_metrics = []
    all_shadows = []
    all_drives = []

    for hd in holon_dirs:
        m = compute_holon_metrics(hd)
        s = analyze_shadows(hd)
        all_metrics.append(m)
        all_shadows.append(s)
        if m.get("drives"):
            all_drives.append(m["drives"])

    # Aggregate
    total_states = sum(m["states_found"] for m in all_metrics)
    total_fractures = sum(m["shadows"]["total_fractures"] for m in all_metrics)
    total_horizon = sum(m["shadows"]["total_horizon"] for m in all_metrics)

    # Drive averages
    avg_drives: dict[str, float] = {}
    if all_drives:
        for key in ("eros", "agape", "agency", "communion"):
            vals = [d.get(key, 0) for d in all_drives if key in d]
            avg_drives[key] = round(sum(vals) / len(vals), 2) if vals else 0.0

    # State distribution across domain
    domain_state_dist: dict[str, int] = {}
    for m in all_metrics:
        for st, count in m.get("state_distribution", {}).items():
            domain_state_dist[st] = domain_state_dist.get(st, 0) + count

    # Shadow integration status
    integration_statuses = [
        s.get("composite", {}).get("integration_status", "unknown")
        for s in all_shadows
    ]
    integration_counts: dict[str, int] = {}
    for status in integration_statuses:
        integration_counts[status] = integration_counts.get(status, 0) + 1

    # Anomalies: holons with unusually high/low metrics
    anomalies = []
    if all_drives:
        for i, hd in enumerate(holon_dirs):
            m = all_metrics[i]
            drives = m.get("drives", {})
            for key in ("eros", "agape", "agency", "communion"):
                v = drives.get(key, 50)
                if v < 20 or v > 80:
                    anomalies.append({
                        "holon": hd.name,
                        "metric": key,
                        "value": round(v, 2),
                        "type": "low" if v < 20 else "high",
                    })
            shadows = all_shadows[i].get("composite", {})
            if shadows.get("intensity", 0) > 0.5:
                anomalies.append({
                    "holon": hd.name,
                    "metric": "shadow_intensity",
                    "value": shadows["intensity"],
                    "type": "high",
                })

    # Patterns
    patterns = []
    if len(integration_counts) > 0:
        dominant = max(integration_counts.keys(), key=lambda k: integration_counts[k])
        patterns.append({
            "type": "dominant_integration_status",
            "value": dominant,
            "count": integration_counts[dominant],
        })
    if total_fractures > total_horizon * 3 and total_fractures > 0:
        patterns.append({
            "type": "fracture_excess",
            "description": "Fractures significantly outnumber horizon elements",
            "fractures": total_fractures,
            "horizon": total_horizon,
        })

    return {
        "domain_path": str(domain_path),
        "holon_count": len(holon_dirs),
        "holon_names": [h.name for h in holon_dirs],
        "total_states": total_states,
        "aggregate_shadows": {
            "total_fractures": total_fractures,
            "total_horizon": total_horizon,
        },
        "avg_drives": avg_drives,
        "state_distribution": domain_state_dist,
        "integration_summary": integration_counts,
        "patterns": patterns,
        "anomalies": anomalies,
    }


def apply_lens(holon_id: str) -> dict[str, Any]:
    """Master analysis: complete holonic lens for a holon.

    Combines archetypes, drives, metrics, shadows, evolution, and position
    into a single unified analysis dict.
    """
    holon = find_holon_by_id(holon_id)
    if not holon:
        return {"error": f"Holon not found: {holon_id}"}

    # Gather all analyses
    metrics = compute_holon_metrics(holon.path)
    shadows = analyze_shadows(holon.path)
    trajectory = evolution_trajectory(holon.path)
    position = octave_position(holon.path)

    # Archetype details
    archetype_details = {}
    states = load_all_archetype_states(holon.path)
    for name, s in states.items():
        archetype_details[name] = {
            "role": s.role,
            "polarity": s.polarity,
            "dimension": s.dimension,
            "state": s.state,
            "drives": s.drives,
            "shadows": s.shadows,
            "currencies": s.currencies,
            "boundaries": s.boundaries,
        }

    # Summary
    state_counts = {}
    for name, s in states.items():
        st = s.state or "undetermined"
        state_counts[st] = state_counts.get(st, 0) + 1

    dominant_state = max(state_counts.keys(), key=lambda k: state_counts[k]) if state_counts else "unknown"

    # Health rating
    drives = metrics.get("drives", {})
    erosion = drives.get("eros", 50)
    shadow_int = shadows.get("composite", {}).get("intensity", 0)
    pz = trajectory.get("P_z", 0)
    gz = trajectory.get("G_z", 0)

    if erosion > 60 and shadow_int < 0.2 and pz > 30:
        health = "thriving"
    elif erosion > 40 and shadow_int < 0.4:
        health = "healthy"
    elif shadow_int > 0.5:
        health = "shadow_heavy"
    elif erosion < 20:
        health = "depleted"
    else:
        health = "developing"

    return {
        "holon_id": holon_id,
        "holon_name": holon.name,
        "health_rating": health,
        "archetype_count": len(states),
        "archetypes": archetype_details,
        "drives": drives,
        "metrics": {
            "G_z": trajectory.get("G_z"),
            "P_z": trajectory.get("P_z"),
            "total_health": trajectory.get("total_health"),
            "gradient_psi": trajectory.get("gradient_psi"),
        },
        "shadows": shadows,
        "evolution": {
            "direction": trajectory.get("direction"),
            "polarity": trajectory.get("polarity"),
            "suggestion": trajectory.get("suggestion"),
        },
        "position": position,
        "dominant_state": dominant_state,
        "state_distribution": state_counts,
    }
