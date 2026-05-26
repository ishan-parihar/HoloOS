"""CCI and CoG Compilation Diagnostics for HoloOS v5.

Axis-aware: resolves each holon's developmental axis dynamically rather than
hardcoding spiral_dynamics L-codes. Falls back to spiral_dynamics for legacy
holons without a `stage.primary_axis` field.
"""

import yaml
from pathlib import Path
from .holon import write_meta
from .taxonomy import (
    canonical_stage_order,
    stage_code_map,
    stages_for_axis,
    axis_for,
)


def _resolve_axis(meta: dict) -> tuple[str, list[str]]:
    """Return (axis_id, ordered_stage_codes) for the holon's primary axis."""
    stage_field = meta.get("stage")
    axis_id = None
    if isinstance(stage_field, dict):
        axis_id = stage_field.get("primary_axis")
    if not axis_id:
        axis_id = axis_for(meta.get("holon_type", ""))
    stages = stages_for_axis(axis_id)
    if not stages:
        # Fall back to spiral_dynamics canonical order (with sub-stages)
        return "spiral_dynamics", canonical_stage_order(sub_stages=True)
    return axis_id, stages


def _stage_code_from_dir(dir_name: str, axis_id: str, valid_stages: list[str]) -> str | None:
    """Extract the stage code from a directory name like 'L4_Amber_Mythic' or 'normal-science_X'.

    For spiral_dynamics: maps S-code aliases (S04 → L4) via stage_code_map.
    For other axes: returns the longest valid-stage prefix that matches.
    """
    prefix = dir_name.split("_")[0]

    if axis_id == "spiral_dynamics":
        if prefix in valid_stages:
            return prefix
        for canonical, info in stage_code_map().items():
            if prefix in info.get("aliases", []):
                return canonical
        return None

    # Non-spiral axes use kebab-case stage IDs (e.g. "normal-science")
    # Match longest valid-stage prefix
    for s in sorted(valid_stages, key=len, reverse=True):
        if dir_name == s or dir_name.startswith(s + "_") or dir_name.startswith(s + "-"):
            return s
    return None


def compile_holon_cci(holon_path: Path):
    """Compiles bottom-up diagnostic scores and updates root _meta.yaml.

    Uses the holon's primary developmental axis to determine valid stage codes.
    """
    meta_path = holon_path / "_meta.yaml"
    if not meta_path.exists():
        return

    try:
        with open(meta_path) as f:
            meta = yaml.safe_load(f)
    except Exception as e:
        print(f"Error reading {meta_path}: {e}")
        return

    if not meta or meta.get("holon_class") != "specific":
        return

    lines_root = holon_path / "_Lines"
    if not lines_root.is_dir():
        return

    axis_id, canonical_stages = _resolve_axis(meta)
    line_scores: dict[str, float] = {}
    stage_healths: dict[str, list[float]] = {s: [] for s in canonical_stages}

    # 1. Walk each line directory under _Lines/
    for line_dir in lines_root.iterdir():
        if not line_dir.is_dir():
            continue
        line_name = line_dir.name

        line_meta_path = line_dir / "_meta.yaml"
        if not line_meta_path.exists():
            continue

        stages_root = line_dir / "_Stages"
        line_stage_healths: list[float] = []

        if stages_root.is_dir():
            for stage_dir in stages_root.iterdir():
                if not stage_dir.is_dir():
                    continue
                stage_meta_path = stage_dir / "_meta.yaml"
                if not stage_meta_path.exists():
                    continue

                try:
                    with open(stage_meta_path) as f:
                        smeta = yaml.safe_load(f)
                except Exception:
                    continue

                if not smeta or "components" not in smeta:
                    continue

                comp = smeta["components"]
                cap = comp.get("capacity", 0.5)
                dh = comp.get("drive_health", 0.5)
                si = comp.get("shadow_integration", 0.5)
                td = comp.get("theta_decay", 0.0)

                health = max(0.0, min(1.0, (cap + dh + si) / 3.0 - td))

                if abs(smeta.get("health_score", 0.0) - health) > 0.01:
                    smeta["health_score"] = float(round(health, 2))
                    try:
                        write_meta(stage_dir, smeta)
                    except Exception:
                        pass

                line_stage_healths.append(health)

                code = _stage_code_from_dir(stage_dir.name, axis_id, canonical_stages)
                if code and code in stage_healths:
                    stage_healths[code].append(health)

        line_score = sum(line_stage_healths) / len(line_stage_healths) if line_stage_healths else 0.5
        line_scores[line_name] = line_score

        try:
            with open(line_meta_path) as f:
                lmeta = yaml.safe_load(f)
            if abs(lmeta.get("health_score", 0.0) - line_score) > 0.01:
                lmeta["health_score"] = float(round(line_score, 2))
                write_meta(line_dir, lmeta)
        except Exception:
            pass

    if not line_scores:
        return

    cci = sum(line_scores.values()) / len(line_scores)

    scores_list = list(line_scores.values())
    if len(scores_list) > 1:
        mean = sum(scores_list) / len(scores_list)
        variance = sum((x - mean) ** 2 for x in scores_list) / len(scores_list)
        std_dev = variance ** 0.5
    else:
        std_dev = 0.0
    balance_multiplier = max(0.0, min(1.0, 1.0 - std_dev))

    stage_averages: dict[str, float] = {}
    for s in canonical_stages:
        healths = stage_healths.get(s, [])
        stage_averages[s] = sum(healths) / len(healths) if healths else 0.0

    cog_stage = canonical_stages[0]
    max_avg = -1.0
    for s in canonical_stages:
        avg = stage_averages.get(s, 0.0)
        if avg > max_avg:
            max_avg = avg
            cog_stage = s

    # Multi-peak detection: any stage within 0.05 of the max average
    cog_peaks = [s for s in canonical_stages if abs(stage_averages.get(s, 0.0) - max_avg) <= 0.05 and stage_averages.get(s, 0.0) > 0.0]
    if not cog_peaks:
        cog_peaks = [cog_stage]

    lower_stages = []
    for s in canonical_stages:
        lower_stages.append(s)
        if s == cog_stage:
            break

    lower_healths: list[float] = []
    for ls in lower_stages:
        lower_healths.extend(stage_healths.get(ls, []))

    holonic_integrity = sum(lower_healths) / len(lower_healths) if lower_healths else 0.5

    # 3. Update root _meta.yaml
    # Legacy single-stage field (kept for back-compat)
    meta["center_of_gravity_stage"] = cog_stage
    meta["cumulative_consciousness_index"] = float(round(cci, 2))
    meta["holonic_integrity"] = float(round(holonic_integrity, 2))
    meta["balance_multiplier"] = float(round(balance_multiplier, 2))

    # v5 multi-axis stage block
    stage_block = meta.get("stage") if isinstance(meta.get("stage"), dict) else {}
    stage_block["primary_axis"] = axis_id
    stage_block["center_of_gravity"] = cog_peaks
    meta["stage"] = stage_block

    try:
        write_meta(holon_path, meta)
    except Exception as e:
        print(f"Error writing compiled meta back to {meta_path}: {e}")
