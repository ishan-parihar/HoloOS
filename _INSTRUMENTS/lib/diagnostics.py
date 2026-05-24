"""CCI and CoG Compilation Diagnostics for HoloOS v4.0."""

import yaml
from pathlib import Path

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
    stage_healths = {} # key: stage, value: list of healths across lines
    
    stages_list = [
        "S01_Physical", "S02_Protoplasmic", "S03_Instinctive", "S04_Emotional",
        "S05a_Symbolic", "S05ap_EarlyRational", "S05b_Pluralistic", "S06a_Teal",
        "S06b_Turquoise", "S06bp_Extended", "S06bpp_Master", "S07_Harvest", "S08_Planetary"
    ]
    stage_short_codes = {s.split("_")[0]: s for s in stages_list}
    
    for s_short in stage_short_codes:
        stage_healths[s_short] = []
        
    # 1. Walk each line directory under _Lines/
    for line_dir in lines_root.iterdir():
        if not line_dir.is_dir():
            continue
        line_name = line_dir.name
        
        # Load Layer 2 line meta
        line_meta_path = line_dir / "_meta.yaml"
        if not line_meta_path.exists():
            continue
            
        # Walk Layer 1 stage modules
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
                
                # Compute Layer 1 Module Health
                health = max(0.0, min(1.0, (cap + dh + si) / 3.0 - td))
                
                # Update Layer 1 _meta.yaml if changed
                if abs(smeta.get("health_score", 0.0) - health) > 0.01:
                    smeta["health_score"] = float(round(health, 2))
                    try:
                        with open(stage_meta_path, "w") as f:
                            yaml.dump(smeta, f, sort_keys=False, default_flow_style=False)
                    except Exception:
                        pass
                        
                line_stage_healths.append(health)
                
                # Record for cross-line stage health
                s_code = stage_dir.name.split("_")[0]
                if s_code in stage_healths:
                    stage_healths[s_code].append(health)
                    
        # Compute Layer 2 Line Score (average of stage modules)
        if line_stage_healths:
            line_score = sum(line_stage_healths) / len(line_stage_healths)
        else:
            line_score = 0.5
            
        line_scores[line_name] = line_score
        
        # Update Layer 2 _meta.yaml if changed
        try:
            with open(line_meta_path) as f:
                lmeta = yaml.safe_load(f)
            if abs(lmeta.get("health_score", 0.0) - line_score) > 0.01:
                lmeta["health_score"] = float(round(line_score, 2))
                with open(line_meta_path, "w") as f:
                    yaml.dump(lmeta, f, sort_keys=False, default_flow_style=False)
        except Exception:
            pass
                
    # 2. Compute Layer 3: CCI, CoG, integrity, balance
    if not line_scores:
        return
        
    # CCI is the average of Line Scores
    cci = sum(line_scores.values()) / len(line_scores)
    
    # Balance Multiplier: 1.0 - standard deviation of Line Scores
    scores_list = list(line_scores.values())
    if len(scores_list) > 1:
        mean = sum(scores_list) / len(scores_list)
        variance = sum((x - mean) ** 2 for x in scores_list) / len(scores_list)
        std_dev = variance ** 0.5
    else:
        std_dev = 0.0
    balance_multiplier = max(0.0, min(1.0, 1.0 - std_dev))
    
    # CoG (Center of Gravity) stage
    # Find the stage with the highest average health across all lines
    stage_averages = {}
    for s, healths in stage_healths.items():
        if healths:
            stage_averages[s] = sum(healths) / len(healths)
        else:
            stage_averages[s] = 0.0
            
    # CoG is the stage with max average health
    cog_stage = "S05a"
    max_avg = -1.0
    
    # Preserve current CoG in case of ties to avoid ID fluctuation
    current_cog = meta.get("stage_of_complexity", "S05a")
    
    # Search in order S01 to S08 to pick the highest stage
    for s in ["S01", "S02", "S03", "S04", "S05a", "S05ap", "S05b", "S06a", "S06b", "S06bp", "S06bpp", "S07", "S08"]:
        avg = stage_averages.get(s, 0.0)
        if avg > max_avg:
            max_avg = avg
            cog_stage = s
            
    if stage_averages.get(current_cog, 0.0) == max_avg:
        cog_stage = current_cog
            
    # Holonic Integrity: average health of stages <= CoG
    lower_stages = []
    for s in ["S01", "S02", "S03", "S04", "S05a", "S05ap", "S05b", "S06a", "S06b", "S06bp", "S06bpp", "S07", "S08"]:
        lower_stages.append(s)
        if s == cog_stage:
            break
            
    lower_healths = []
    for ls in lower_stages:
        lower_healths.extend(stage_healths.get(ls, []))
        
    holonic_integrity = sum(lower_healths) / len(lower_healths) if lower_healths else 0.5
    
    # 3. Update root _meta.yaml
    meta["stage_of_complexity"] = cog_stage
    meta["cumulative_consciousness_index"] = float(round(cci, 2))
    meta["holonic_integrity"] = float(round(holonic_integrity, 2))
    meta["balance_multiplier"] = float(round(balance_multiplier, 2))
    
    # Update holon_id if stage changed
    old_id = meta["holon_id"]
    parts = old_id.split(".")
    if parts[1] != cog_stage:
        parts[1] = cog_stage
        new_id = ".".join(parts)
        meta["holon_id"] = new_id
        
    try:
        with open(meta_path, "w") as f:
            yaml.dump(meta, f, sort_keys=False, default_flow_style=False)
    except Exception as e:
        print(f"Error writing compiled meta back to {meta_path}: {e}")
