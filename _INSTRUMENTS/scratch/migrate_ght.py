import os
import shutil
import yaml
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent.parent
creation_dir = repo_root / "_CREATION"
instruments_dir = repo_root / "_INSTRUMENTS"

# Define GHT configuration
GHT_CONFIGS = [
    {"path": "GO/D1/S1/LR/sub-atomic", "name": "sub-atomic", "type": "sub_atomic_particle"},
    {"path": "GO/D1/S2/LR/atoms", "name": "atoms", "type": "atom"},
    {"path": "GO/D2/S1/LR/molecules", "name": "molecules", "type": "molecule"},
    {"path": "GO/D2/S2/LR/cells", "name": "cells", "type": "eukaryotic_cell"},
    {"path": "GO/D2/S3/LR/organisms", "name": "organisms", "type": "multicellular_organism"},
    {"path": "GO/D3/S5/UL/people", "name": "people", "type": "person"},
    {"path": "GO/D3/S6/LR/organizations", "name": "organizations", "type": "organization"},
    {"path": "GO/D3/S7/LR/countries", "name": "countries", "type": "civilization"},
]

def create_ght_directories():
    print("--- Creating General Holon Type (GHT) Directories ---")
    for cfg in GHT_CONFIGS:
        path = creation_dir / cfg["path"]
        path.mkdir(parents=True, exist_ok=True)
        meta_file = path / "_meta.yaml"
        meta_content = {
            "slug": cfg["name"],
            "name": cfg["name"].capitalize(),
            "holon_type": cfg["type"],
            "holon_class": "general"
        }
        with open(meta_file, "w") as f:
            yaml.dump(meta_content, f, sort_keys=False, default_flow_style=False)
        print(f"Created GHT at: {cfg['path']}")

def discover_all_holons():
    holons = {}
    for meta_path in creation_dir.rglob("_meta.yaml"):
        if "_Lines" in meta_path.parts or "_Stages" in meta_path.parts:
            continue
        try:
            with open(meta_path) as f:
                meta = yaml.safe_load(f)
        except Exception as e:
            print(f"Error loading {meta_path}: {e}")
            continue
        if not meta or "holon_id" not in meta:
            continue
        if meta.get("holon_class") == "general":
            continue
        
        h_id = meta["holon_id"]
        holons[h_id] = {
            "id": h_id,
            "path": meta_path.parent,
            "meta": meta,
            "type": meta.get("holon_type"),
            "slug": meta.get("slug") or meta_path.parent.name,
            "parent_id": meta.get("edges", {}).get("parent") or meta.get("relations", {}).get("vertical", {}).get("canonical_parent")
        }
    return holons

# Compute target path for each holon
def compute_target_paths(holons):
    target_paths = {}
    
    # First pass: determine top-level/un-nested target paths
    for h_id, h in holons.items():
        t = h["type"]
        slug = h["slug"]
        
        if h_id == "H.S00.T20.universe":
            target_paths[h_id] = creation_dir / "GO/D7/S1/universe"
        elif h_id == "H.S00.T20.local-group":
            target_paths[h_id] = creation_dir / "GO/D6/S1/LR/Galaxy_Clusters/local-group"
        elif h_id == "H.S01.T20.milky-way":
            target_paths[h_id] = creation_dir / "GO/D5/S1/LR/Galaxies/milky-way"
        elif h_id == "H.S02.T20.sol":
            target_paths[h_id] = creation_dir / "GO/D5/S2/LR/Stellar_Systems/sol"
        elif h_id == "H.S03.T20.earth":
            target_paths[h_id] = creation_dir / "GO/D4/S1/LR/Planets/earth"
        elif h_id == "H.S03.T20.mars":
            target_paths[h_id] = creation_dir / "GO/D4/S1/LR/Planets/mars"
        elif h_id == "H.S03.T20.moon":
            target_paths[h_id] = creation_dir / "GO/D4/S1/LR/Planets/moon"
        elif h_id == "H.S00.T41.sub-atomic-particles":
            target_paths[h_id] = creation_dir / "GO/D1/S1/LR/sub-atomic/sub-atomic-particles"
        elif h_id == "H.S01.T42.atoms":
            target_paths[h_id] = creation_dir / "GO/D1/S2/LR/atoms/atoms"
        elif h_id == "H.S02.T43.molecules":
            target_paths[h_id] = creation_dir / "GO/D2/S1/LR/molecules/molecules"
        elif h_id == "H.S02.T44.organic-chemistry":
            target_paths[h_id] = creation_dir / "GO/D2/S1/LR/molecules/organic-chemistry"
        elif h_id == "H.S03.T45.prokaryotic-cells":
            target_paths[h_id] = creation_dir / "GO/D2/S2/LR/cells/prokaryotic-cells"
        elif h_id == "H.S03.T46.eukaryotic-cells":
            target_paths[h_id] = creation_dir / "GO/D2/S2/LR/cells/eukaryotic-cells"
        elif h_id == "H.S03.T47.multicellular-organisms":
            target_paths[h_id] = creation_dir / "GO/D2/S3/LR/organisms/multicellular-organisms"
        elif h_id == "H.S04.T47.homo-erectus":
            target_paths[h_id] = creation_dir / "GO/D2/S3/LR/organisms/homo-erectus"
        elif h_id == "H.S03.T48.populations":
            target_paths[h_id] = creation_dir / "GO/D2/S3/LR/organisms/populations"
        elif h_id == "H.S04.T48.early-humans":
            target_paths[h_id] = creation_dir / "GO/D2/S3/LR/organisms/early-humans"
        elif h_id == "H.S03.T49.ecosystems":
            target_paths[h_id] = creation_dir / "GO/D2/S3/LR/organisms/ecosystems"
        elif h_id == "H.S04.T49.savanna-ecosystem":
            target_paths[h_id] = creation_dir / "GO/D2/S3/LR/organisms/savanna-ecosystem"
        elif h_id == "H.S70.T01.violet-ray-sages":
            target_paths[h_id] = creation_dir / "GO/D3/S5/UL/people/violet-ray-sages"
        elif t in ("civilization", "state"):
            target_paths[h_id] = creation_dir / f"GO/D3/S7/LR/countries/{slug}"
        elif t == "organization":
            target_paths[h_id] = creation_dir / f"GO/D3/S6/LR/organizations/{slug}"
            
    # Second pass: handle nested children that shouldn't be at the top level GHTs
    # E.g. people (modi, trump, putin) should be nested under their parent countries (india, usa, russia)
    # E.g. cities (tokyo, london, sao-paulo) under countries (japan, uk, brazil)
    # E.g. languages under earth
    # E.g. brain/neuron under homo-erectus
    
    # We resolve recursively
    def resolve_path(h_id):
        if h_id in target_paths:
            return target_paths[h_id]
        
        h = holons[h_id]
        parent_id = h["parent_id"]
        slug = h["slug"]
        t = h["type"]
        
        if not parent_id or parent_id not in holons:
            # Fallback if no parent
            if t == "person":
                return creation_dir / f"GO/D3/S5/UL/people/{slug}"
            return creation_dir / f"GO/D7/S7/_sub/LR/Things/{slug}"
            
        parent_target = resolve_path(parent_id)
        
        # Determine child path segment based on type
        # person -> _sub/UL/people/
        # city -> _sub/LR/Cities/
        # language -> _sub/LL/Languages/
        # anything else -> _sub/LR/Things/
        if t == "person":
            return parent_target / f"_sub/UL/people/{slug}"
        elif t == "city":
            return parent_target / f"_sub/LR/Cities/{slug}"
        elif t == "language":
            return parent_target / f"_sub/LL/Languages/{slug}"
        else:
            under_dir = "Things"
            quad = "LR"
            if t == "eukaryotic_cell" and slug == "neuron":
                under_dir = "cells"
                quad = "LR"
            elif t == "thing" and slug == "human-brain":
                under_dir = "organisms"
                quad = "LR"
            return parent_target / f"_sub/{quad}/{under_dir}/{slug}"

    for h_id in holons:
        target_paths[h_id] = resolve_path(h_id)
        
    return target_paths

def migrate_holons(holons, target_paths):
    print("--- Migrating Holon Folders ---")
    
    # Sort by path depth descending so we move children before moving parents!
    sorted_holons = sorted(holons.values(), key=lambda h: len(h["path"].parts), reverse=True)
    
    # We copy them to a temporary staging folder first to avoid deleting files during movement
    staging_dir = repo_root / "_MIGRATION_STAGING"
    staging_dir.mkdir(exist_ok=True)
    
    # 1. Copy each holon (without its _sub folder) to the staging directory
    for h in sorted_holons:
        h_id = h["id"]
        old_path = h["path"]
        staged_path = staging_dir / h_id
        staged_path.mkdir(exist_ok=True)
        
        # Copy everything except _sub
        for item in old_path.iterdir():
            if item.name == "_sub":
                continue
            if item.is_dir():
                shutil.copytree(item, staged_path / item.name, dirs_exist_ok=True)
            else:
                shutil.copy2(item, staged_path / item.name)
                
    # 2. Delete the old root universe folders under _CREATION to clear them out
    sub_dir_1 = creation_dir / "GO/D7/S7/LR/_sub"
    sub_dir_2 = creation_dir / "GO/D7/S7/_sub"
    if sub_dir_1.exists():
        shutil.rmtree(sub_dir_1)
    if sub_dir_2.exists():
        shutil.rmtree(sub_dir_2)
        
    # 3. Copy/Move staged holons to their final destinations
    for h in sorted_holons:
        h_id = h["id"]
        staged_path = staging_dir / h_id
        dest_path = target_paths[h_id]
        
        dest_path.mkdir(parents=True, exist_ok=True)
        shutil.copytree(staged_path, dest_path, dirs_exist_ok=True)
        
        # Update _meta.yaml with new canonical path and general_parent
        meta_file = dest_path / "_meta.yaml"
        if meta_file.exists():
            with open(meta_file) as f:
                meta = yaml.safe_load(f)
            
            # Compute new canonical path
            rel_path = dest_path.relative_to(repo_root)
            meta["relations"]["vertical"]["canonical_path"] = f"_CREATION/{rel_path.relative_to(Path('_CREATION'))}"
            
            # Compute new general parent
            t = h["type"]
            g_parent = "_Things"
            if t == "sub_atomic_particle":
                g_parent = "_sub-atomic"
            elif t == "atom":
                g_parent = "_atoms"
            elif t == "molecule" or t == "organic_chemistry":
                g_parent = "_molecules"
            elif t in ("prokaryotic_cell", "eukaryotic_cell"):
                g_parent = "_cells"
            elif t in ("multicellular_organism", "population", "ecosystem"):
                g_parent = "_organisms"
            elif t == "person":
                g_parent = "_people"
            elif t == "organization":
                g_parent = "_organizations"
            elif t in ("civilization", "state"):
                g_parent = "_countries"
                
            meta["relations"]["vertical"]["general_parent"] = g_parent
            
            with open(meta_file, "w") as f:
                yaml.dump(meta, f, sort_keys=False, default_flow_style=False)
                
    # 4. Clean up staging directory
    shutil.rmtree(staging_dir)
    print(f"Successfully migrated {len(holons)} holons.")

def main():
    create_ght_directories()
    holons = discover_all_holons()
    print(f"Found {len(holons)} specific holons to migrate.")
    target_paths = compute_target_paths(holons)
    migrate_holons(holons, target_paths)

if __name__ == "__main__":
    main()
