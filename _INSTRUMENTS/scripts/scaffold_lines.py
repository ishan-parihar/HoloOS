#!/usr/bin/env python3
"""Scaffolding lines and diagnostics for HoloOS v4.0.

Finds all specific holons and creates the `_Lines/` directories, Layer 2 line scores,
and Layer 1 stage modules.
"""

import os
import yaml
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent.parent
universe_dir = repo_root / "_CREATION"
taxonomy_path = repo_root / "_INSTRUMENTS/schemas/taxonomy"

# Load stage_codes.yaml for lines_of_development
with open(taxonomy_path / "stage_codes.yaml") as f:
    stage_codes_data = yaml.safe_load(f)

lines_config = stage_codes_data["lines_of_development"]
universal_lines = lines_config["universal"]
typology_specific_lines = lines_config["typology_specific"]

STAGES_LIST = [
    "D01_Physical",
    "D02_Protoplasmic",
    "D03_Instinctive",
    "D04_Emotional",
    "D05a_Symbolic",
    "D05ap_EarlyRational",
    "D05b_Pluralistic",
    "D06a_Teal",
    "D06b_Turquoise",
    "D06bp_Extended",
    "D06bpp_Master",
    "D07_Harvest",
    "D08_Planetary"
]

def discover_specific_holons() -> list[Path]:
    holons = []
    # Walk all directories looking for _meta.yaml
    for meta_file in universe_dir.rglob("_meta.yaml"):
        # Skip directories inside _Evidence, _Synthesis, _Stages, _Lines
        parts = meta_file.parts
        if any(p in ["_Evidence", "_Synthesis", "_Stages", "_Lines"] for p in parts):
            continue
        try:
            with open(meta_file) as f:
                meta = yaml.safe_load(f)
            if meta and meta.get("holon_class") == "specific":
                holons.append(meta_file.parent)
        except Exception as e:
            print(f"Error reading {meta_file}: {e}")
    return holons

def scaffold_lines():
    specific_holons = discover_specific_holons()
    print(f"Found {len(specific_holons)} specific holons.")
    
    count_lines = 0
    count_stages = 0
    
    for holon_dir in specific_holons:
        meta_file = holon_dir / "_meta.yaml"
        with open(meta_file) as f:
            meta = yaml.safe_load(f)
            
        holon_type = meta["holon_type"]
        
        # Determine lines of development
        lines = list(universal_lines)
        if holon_type in typology_specific_lines:
            lines.extend(typology_specific_lines[holon_type])
            
        lines_root = holon_dir / "_Lines"
        os.makedirs(lines_root, exist_ok=True)
        
        for line in lines:
            line_dir = lines_root / line
            os.makedirs(line_dir, exist_ok=True)
            
            # Create Layer 2 line _meta.yaml
            line_meta = line_dir / "_meta.yaml"
            if not line_meta.exists():
                line_meta_content = {
                    "holon_class": "module",
                    "line": line,
                    "stage": "Line",
                    "health_score": 0.5,
                    "components": {
                        "capacity": 0.5,
                        "drive_health": 0.5,
                        "shadow_integration": 0.5,
                        "theta_decay": 0.0
                    }
                }
                with open(line_meta, "w") as f:
                    yaml.dump(line_meta_content, f, sort_keys=False, default_flow_style=False)
                count_lines += 1
                
            # Create Layer 1 stages
            stages_root = line_dir / "_Stages"
            os.makedirs(stages_root, exist_ok=True)
            
            for stage in STAGES_LIST:
                stage_dir = stages_root / stage
                os.makedirs(stage_dir, exist_ok=True)
                
                stage_meta = stage_dir / "_meta.yaml"
                if not stage_meta.exists():
                    stage_meta_content = {
                        "holon_class": "module",
                        "line": line,
                        "stage": stage,
                        "health_score": 0.5,
                        "components": {
                            "capacity": 0.5,
                            "drive_health": 0.5,
                            "shadow_integration": 0.5,
                            "theta_decay": 0.0
                        }
                    }
                    with open(stage_meta, "w") as f:
                        yaml.dump(stage_meta_content, f, sort_keys=False, default_flow_style=False)
                    count_stages += 1

    print(f"Scaffolded {count_lines} line meta files and {count_stages} stage module meta files.")

if __name__ == "__main__":
    scaffold_lines()
