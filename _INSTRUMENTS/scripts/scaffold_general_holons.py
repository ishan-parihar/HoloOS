#!/usr/bin/env python3
"""Scaffolding general holons for HoloOS v4.0.

Finds all type-group directories under `_sub/` folders in `_CREATION` and creates
`_meta.yaml` with `holon_class: general` for each.
"""

import os
import yaml
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent.parent
universe_dir = repo_root / "_CREATION"
taxonomy_path = repo_root / "_INSTRUMENTS/schemas/taxonomy"

# Load holon_type_placement.yaml
with open(taxonomy_path / "holon_type_placement.yaml") as f:
    placement_data = yaml.safe_load(f)

placement_rules = placement_data["holon_type_placement"]

# Build reverse mapping from under_dir to holon_type
under_dir_to_type = {}
for htype, placement in placement_rules.items():
    under_dir = placement.get("under_dir")
    if under_dir:
        under_dir_to_type[under_dir] = htype

# Explicit overrides for clarity
under_dir_to_type.update({
    "Civilizations": "civilization",
    "Religions": "religion",
    "People": "person",
    "Things": "thing",
    "States": "state",
    "Organizations": "organization",
    "Ideologies": "ideology",
    "Languages": "language",
    "Movements": "movement",
    "Identity_Groups": "identity_group",
    "Concepts": "concept",
    "Galaxy_Clusters": "galaxy_cluster",
    "Galaxies": "galaxy",
    "Stellar_Systems": "stellar_system",
    "Planets": "planet",
    "Biospheric": "biosphere",
    "Trans_National": "trans_national",
    "Inter_Govt_Orgs": "inter_govt_org",
    "Metropolitan": "metropolitan",
    "Cities": "city",
    "Villages": "village",
    "Neighborhoods": "neighborhood",
    "Networks": "network",
    "Families": "family",
    "Roles": "role"
})

def scaffold_general_holons():
    count = 0
    # Walk all directories under _CREATION
    for root, dirs, files in os.walk(universe_dir):
        root_path = Path(root)
        if root_path.name == "_sub":
            # The children of a _sub directory are the type-groups
            for d in dirs:
                type_group_path = root_path / d
                meta_file = type_group_path / "_meta.yaml"
                if not meta_file.exists():
                    holon_type = under_dir_to_type.get(d)
                    if not holon_type:
                        print(f"Warning: No holon_type mapping for directory: {d}")
                        continue
                    
                    meta_content = {
                        "slug": d.lower().replace("_", "-"),
                        "name": d,
                        "holon_type": holon_type,
                        "holon_class": "general"
                    }
                    
                    # Create directory if needed
                    os.makedirs(type_group_path, exist_ok=True)
                    with open(meta_file, "w") as f:
                        yaml.dump(meta_content, f, sort_keys=False, default_flow_style=False)
                    
                    print(f"Scaffolded general holon: {d} at {type_group_path.relative_to(repo_root)}")
                    count += 1
    print(f"Scaffolded {count} general holon meta files.")

if __name__ == "__main__":
    scaffold_general_holons()
