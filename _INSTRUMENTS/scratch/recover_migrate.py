import os
import shutil
import yaml
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent.parent
creation_dir = repo_root / "_CREATION"
staging_dir = repo_root / "_MIGRATION_STAGING"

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
    # Discover holons from _MIGRATION_STAGING instead of _CREATION since _CREATION has been partially cleared
    holons = {}
    for meta_path in staging_dir.rglob("_meta.yaml"):
        # We only want the root meta for each staged holon, which is at the root of its staged directory
        # e.g. _MIGRATION_STAGING/H.Sxx.Tyy.slug/_meta.yaml
        if len(meta_path.relative_to(staging_dir).parts) != 2:
            continue
        try:
            with open(meta_path) as f:
                meta = yaml.safe_load(f)
        except Exception as e:
            print(f"Error loading {meta_path}: {e}")
            continue
        if not meta or "holon_id" not in meta:
            continue
        
        h_id = meta["holon_id"]
        holons[h_id] = {
            "id": h_id,
            "staged_path": meta_path.parent,
            "meta": meta,
            "type": meta.get("holon_type"),
            "slug": meta.get("slug") or meta_path.parent.name.split(".")[-1],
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
            
    # Second pass: handle nested children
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

def copy_without_sub(src, dst):
    """Copy directory src to dst ignoring any _sub folder recursively."""
    # We use ignore_patterns to filter out '_sub'
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns('_sub'), dirs_exist_ok=True)

def migrate_holons(holons, target_paths):
    print("--- Copying/Moving Holons from Staging ---")
    
    # 1. Clean destination paths if they exist
    for h_id, dest_path in target_paths.items():
        if dest_path.exists():
            shutil.rmtree(dest_path)
            
    # 2. Copy each holon cleanly (ignoring _sub)
    for h_id, h in holons.items():
        src = h["staged_path"]
        dst = target_paths[h_id]
        dst.mkdir(parents=True, exist_ok=True)
        copy_without_sub(src, dst)
        
        # Update _meta.yaml with new canonical path and general_parent
        meta_file = dst / "_meta.yaml"
        if meta_file.exists():
            with open(meta_file) as f:
                meta = yaml.safe_load(f)
            
            # Compute new canonical path
            rel_path = dst.relative_to(repo_root)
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
            
            # Make sure edges parent is set correctly in vertical relations
            meta["relations"]["vertical"]["canonical_parent"] = meta.get("edges", {}).get("parent")
            
            with open(meta_file, "w") as f:
                yaml.dump(meta, f, sort_keys=False, default_flow_style=False)
                
    # 3. Clean up staging directory
    shutil.rmtree(staging_dir)
    print("Migration and recovery successful.")

def main():
    create_ght_directories()
    holons = discover_all_holons()
    print(f"Found {len(holons)} staged holons.")
    target_paths = compute_target_paths(holons)
    migrate_holons(holons, target_paths)

if __name__ == "__main__":
    main()
