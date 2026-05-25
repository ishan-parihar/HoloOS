"""CCI and CoG Compilation Diagnostics for HoloOS v4.0.

Uses canonical L-codes from taxonomy as single source of truth.
"""

import yaml
from pathlib import Path
from .holon import write_meta
from .taxonomy import canonical_stage_order, stage_code_map


def compile_holon_cci(holon_path: Path):
    """Compiles bottom-up diagnostic scores and updates root _meta.yaml."""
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

    line_scores = {}
    # Canonical stage codes from taxonomy (with sub-stages for _Lines directory match)
    canonical_stages = canonical_stage_order(sub_stages=True)
    stage_healths = {s: [] for s in canonical_stages}
    code_map = stage_code_map()

    # 1. Walk each line directory under _Lines/
    for line_dir in lines_root.iterdir():
        if not line_dir.is_dir():
            continue
        line_name = line_dir.name

        line_meta_path = line_dir / "_meta.yaml"
        if not line_meta_path.exists():
            continue

        stages_root = line_dir / "_Stages"
        line_stage_healths = []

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

                dir_prefix = stage_dir.name.split("_")[0]
                # Check if it's an S-code alias
                lcode = dir_prefix
                for canonical, info in code_map.items():
                    if dir_prefix in info.get("aliases", []):
                        lcode = canonical
                        break
                if lcode in stage_healths:
                    stage_healths[lcode].append(health)

        if line_stage_healths:
            line_score = sum(line_stage_healths) / len(line_stage_healths)
        else:
            line_score = 0.5

        line_scores[line_name] = line_score

        try:
            with open(line_meta_path) as f:
                lmeta = yaml.safe_load(f)
            if abs(lmeta.get("health_score", 0.0) - line_score) > 0.01:
                lmeta["health_score"] = float(round(line_score, 2))
                write_meta(line_dir, lmeta)
        except Exception:
            pass

    # 2. Compute Layer 3: CCI, CoG, integrity, balance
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

    stage_averages = {}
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

    lower_stages = []
    for s in canonical_stages:
        lower_stages.append(s)
        if s == cog_stage:
            break

    lower_healths = []
    for ls in lower_stages:
        lower_healths.extend(stage_healths.get(ls, []))

    holonic_integrity = sum(lower_healths) / len(lower_healths) if lower_healths else 0.5

    # 3. Update root _meta.yaml — preserve stage_of_complexity (S-code, not L-code)
    # CoG is stored in a separate field to avoid colliding with the scale-code field
    meta["center_of_gravity_stage"] = cog_stage
    meta["cumulative_consciousness_index"] = float(round(cci, 2))
    meta["holonic_integrity"] = float(round(holonic_integrity, 2))
    meta["balance_multiplier"] = float(round(balance_multiplier, 2))
    # DO NOT overwrite stage_of_complexity or holon_id — they use S-codes (scale), not L-codes (stage)

    try:
        write_meta(holon_path, meta)
    except Exception as e:
        print(f"Error writing compiled meta back to {meta_path}: {e}")
