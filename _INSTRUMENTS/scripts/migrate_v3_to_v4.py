#!/usr/bin/env python3
"""Migration script from HoloOS v3.0 to v4.0.

Merges UL/LL to Interior and UR/LR to Exterior, moves universe to root of _UNIVERSE,
updates holon IDs to stage-based scale codes, and updates metadata/frontmatter.
"""

import os
import shutil
import re
import yaml
from pathlib import Path

# Load placement rules and taxonomy
repo_root = Path(__file__).resolve().parent.parent.parent
taxonomy_path = repo_root / "_INSTRUMENTS/schemas/taxonomy_v4.yaml"

with open(taxonomy_path) as f:
    taxonomy = yaml.safe_load(f)

placement_rules = taxonomy["holon_type_placement"]

# Default stage mappings if center_of_gravity is empty
DEFAULT_STAGES = {
    "universe": "S01",
    "galaxy_cluster": "S01",
    "galaxy": "S01",
    "stellar_system": "S01",
    "planet": "S01",
    "biosphere": "S02",
    "biome": "S02",
    "civilization_bloc": "S06a",
    "civilization": "S06a",
    "trans_national": "S06a",
    "inter_govt_org": "S06a",
    "state": "S05a",
    "metropolitan": "S05a",
    "city": "S05a",
    "village": "S05a",
    "neighborhood": "S05a",
    "organization": "S05a",
    "network": "S05a",
    "family": "S05a",
    "person": "S05a",
    "role": "S05a",
    "religion": "S05a",
    "ideology": "S05a",
    "language": "S05a",
    "movement": "S05a",
    "identity_group": "S05a",
    "concept": "S05a",
    "technology": "S04",
    "document": "S04",
    "legal_document": "S04",
    "thing": "S04",
    "building": "S04",
    "species": "S04",
    "astronomical": "S04",
    "theater": "S05a",
    "crisis": "S05a"
}

# Mapping from v3 stage/sub-octave to v4 scale code
STAGE_MAP = {
    "L1": "S01",
    "L2": "S02",
    "L3": "S03",
    "L4": "S04",
    "L5a": "S05a",
    "L5b": "S05b",
    "L6a": "S06a",
    "L6b": "S06b",
    "L7": "S07",
    "L8": "S08"
}

class V3Holon:
    def __init__(self, path: Path, meta: dict):
        self.old_path = path
        self.meta = meta
        self.slug = meta["slug"]
        self.name = meta["name"]
        self.holon_type = meta["holon_type"]
        self.v3_id = meta["holon_id"]
        
        # Determine new stage_of_complexity
        cog = meta.get("stage", {}).get("center_of_gravity", [])
        if cog and isinstance(cog, list):
            old_cog = cog[0]
            self.stage_of_complexity = STAGE_MAP.get(old_cog, DEFAULT_STAGES.get(self.holon_type, "S05a"))
        else:
            self.stage_of_complexity = DEFAULT_STAGES.get(self.holon_type, "S05a")
            
        # Determine new dimension (UL, UR, LL, LR)
        self.placement = placement_rules.get(self.holon_type, {"dimension": "Exterior", "under_dir": "Things"})
        self.dimension = self.placement.get("dimension", "Exterior")
        self.under_dir = self.placement.get("under_dir", "Things")
        
        if self.slug == "universe":
            self.dimension_abbrev = "LR"
            self.v4_id = "H.S01.LR.universe"
            self.stage_of_complexity = "S01"
        else:
            # Match old quadrant abbreviation mappings
            if self.holon_type in ["person", "role"]:
                self.dimension_abbrev = "UL"
            elif self.holon_type in ["religion", "ideology", "language", "movement", "identity_group", "concept"]:
                self.dimension_abbrev = "LL"
            elif self.holon_type in ["technology", "document", "legal_document", "thing", "building", "species", "astronomical"]:
                self.dimension_abbrev = "UR"
            else:
                self.dimension_abbrev = "LR"
            self.v4_id = f"H.{self.stage_of_complexity}.{self.dimension_abbrev}.{self.slug}"

        self.parent = None
        self.children = []
        self.new_path = None

    def __repr__(self):
        return f"<Holon v3={self.v3_id} v4={self.v4_id} path={self.old_path.name}>"


def discover_holons(universe_dir: Path) -> list[V3Holon]:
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
            if meta and "holon_id" in meta:
                holons.append(V3Holon(meta_file.parent, meta))
        except Exception as e:
            print(f"Error reading {meta_file}: {e}")
    return holons


def build_tree(holons: list[V3Holon]) -> V3Holon:
    # Find universe root
    root = None
    for h in holons:
        if h.slug == "universe":
            root = h
            break
            
    if not root:
        raise ValueError("Could not find root universe holon!")

    # Connect parents and children by checking directory paths
    for h in holons:
        if h == root:
            continue
        # Find parent: the nearest ancestor directory that is a holon
        candidate = h.old_path.parent
        parent = None
        while candidate != universe_dir.parent:
            parent_match = next((x for x in holons if x.old_path == candidate), None)
            if parent_match:
                parent = parent_match
                break
            candidate = candidate.parent
            
        if parent:
            h.parent = parent
            parent.children.append(h)
        else:
            # If no parent found, default to root
            h.parent = root
            root.children.append(h)
            
    return root


def compute_new_paths(node: V3Holon, root_new_dir: Path):
    if node.slug == "universe":
        node.new_path = root_new_dir
    else:
        parent = node.parent
        node.new_path = parent.new_path / node.dimension / "_sub" / node.under_dir / node.slug
        
    for child in node.children:
        compute_new_paths(child, root_new_dir)


def update_md_frontmatter(file_path: Path, old_id: str, new_id: str):
    if not file_path.exists():
        return
    text = file_path.read_text(encoding="utf-8")
    # Replace holon_id in frontmatter
    # Matches holon_id: <old_id>
    pattern = re.compile(rf"(holon_id:\s*['\"]?){re.escape(old_id)}(['\"]?)")
    new_text, count = pattern.subn(rf"\g<1>{new_id}\g<2>", text)
    if count > 0:
        file_path.write_text(new_text, encoding="utf-8")


def migrate_holon_files(h: V3Holon):
    print(f"Migrating files for: {h.slug} -> {h.new_path.relative_to(repo_root)}")
    # Create new directories
    os.makedirs(h.new_path, exist_ok=True)
    os.makedirs(h.new_path / "Interior" / "_focal" / "_Aspects", exist_ok=True)
    os.makedirs(h.new_path / "Interior" / "_sub", exist_ok=True)
    os.makedirs(h.new_path / "Exterior" / "_focal" / "_Aspects", exist_ok=True)
    os.makedirs(h.new_path / "Exterior" / "_sub", exist_ok=True)

    # Move general root-level files (excluding UL, LL, UR, LR, _meta.yaml)
    for p in h.old_path.iterdir():
        if p.is_file() and p.name != "_meta.yaml":
            dest = h.new_path / p.name
            shutil.move(str(p), str(dest))
            if p.suffix == ".md":
                update_md_frontmatter(dest, h.v3_id, h.v4_id)

    # Move evidence and synthesis and theaters wholesale
    for d in ["_Evidence", "_Synthesis", "_Theaters"]:
        src_d = h.old_path / d
        if src_d.is_dir():
            dest_d = h.new_path / d
            shutil.move(str(src_d), str(dest_d))
            # Update holon_id in any md files inside
            for md_file in dest_d.rglob("*.md"):
                update_md_frontmatter(md_file, h.v3_id, h.v4_id)

    # Move aspects bottom-up
    # UL / LL -> Interior
    for q_old, q_new in [("UL", "Interior"), ("LL", "Interior"), ("UR", "Exterior"), ("LR", "Exterior")]:
        aspects_dir = h.old_path / q_old / "_focal" / "_Aspects"
        if aspects_dir.is_dir():
            for p in aspects_dir.iterdir():
                if p.is_dir():
                    dest = h.new_path / q_new / "_focal" / "_Aspects" / p.name
                    if dest.exists():
                        shutil.rmtree(dest)
                    shutil.move(str(p), str(dest))

    # Construct new _meta.yaml
    new_meta = {
        "holon_id": h.v4_id,
        "slug": h.slug,
        "name": h.name,
        "holon_type": h.holon_type,
        "holon_class": "specific",
        "stage_of_complexity": h.stage_of_complexity,
        "cumulative_consciousness_index": 0.5,
        "holonic_integrity": 0.5,
        "balance_multiplier": 0.5
    }
    
    if "aliases" in h.meta:
        new_meta["aliases"] = h.meta["aliases"]

    # Relations
    parent_v4_id = h.parent.v4_id if h.parent else None
    
    interior_children = [c.v4_id for c in h.children if c.dimension == "Interior"]
    exterior_children = [c.v4_id for c in h.children if c.dimension == "Exterior"]
    
    new_meta["relations"] = {
        "vertical": {
            "superstrate": parent_v4_id,
            "general_parent": f"_{h.under_dir}" if h.slug != "universe" else None,
            "substrates": {
                "interior": interior_children,
                "exterior": exterior_children
            }
        }
    }
    
    if "semantic" in h.meta.get("relations", {}):
        new_meta["relations"]["semantic"] = h.meta["relations"]["semantic"]

    # Metabolic, Evolutionary, Drives from old
    new_meta["metabolic_dynamics"] = h.meta.get("metabolic_dynamics", {})
    
    # Update parent_holon_id in evolutionary_dynamics
    evo = h.meta.get("evolutionary_dynamics", {})
    if isinstance(evo, dict) and "macro_environmental_container" in evo:
        macro = evo["macro_environmental_container"]
        if isinstance(macro, dict):
            macro["parent_holon_id"] = parent_v4_id
    new_meta["evolutionary_dynamics"] = evo
    
    new_meta["drives_and_shadows"] = h.meta.get("drives_and_shadows", {})
    
    # Optional diagnostics if present
    if "kb" in h.meta:
        new_meta["kb"] = h.meta["kb"]
        new_meta["kb"]["schema_version"] = "4.0"

    # Write new _meta.yaml
    with open(h.new_path / "_meta.yaml", "w") as f:
        yaml.dump(new_meta, f, sort_keys=False, default_flow_style=False)


if __name__ == "__main__":
    universe_dir = repo_root / "_UNIVERSE"
    temp_dir = repo_root / "_UNIVERSE_MIGRATED_TEMP"

    if temp_dir.exists():
        shutil.rmtree(temp_dir)

    print("Step 1: Discovering v3 Holons...")
    holons = discover_holons(universe_dir)
    print(f"Found {len(holons)} holons.")

    print("\nStep 2: Building Holarchy Tree...")
    root = build_tree(holons)
    print(f"Root holon found: {root}")

    print("\nStep 3: Computing target paths in v4 structure...")
    compute_new_paths(root, temp_dir)

    # Verify all targets mapped
    print("\nTarget paths calculated. Example mappings:")
    for h in sorted(holons, key=lambda x: len(x.slug)):
        if h.slug in ["universe", "earth", "india", "modi", "upi", "hinduism"]:
            print(f"  {h.slug}: {h.old_path.relative_to(repo_root)} -> {h.new_path.relative_to(repo_root)} [{h.v4_id}]")

    print("\nStep 4: Executing bottom-up migration...")
    # Sort holons by path length descending (deepest children first)
    # This guarantees child directories are moved and cleaned up before parents are processed
    sorted_holons = sorted(holons, key=lambda x: len(str(x.old_path)), reverse=True)

    for h in sorted_holons:
        migrate_holon_files(h)
        # Delete old folder if empty or clean up
        if h.old_path.exists() and h.slug != "universe":
            try:
                shutil.rmtree(h.old_path)
            except Exception as e:
                print(f"Warning: could not delete old directory {h.old_path}: {e}")

    # Now move temp_dir to replacing _UNIVERSE
    print("\nStep 5: Finalizing directory swaps...")
    shutil.rmtree(universe_dir)
    shutil.move(str(temp_dir), str(universe_dir))

    print("\n✅ Migration complete! Checking directory structures...")
    print(f"Root _UNIVERSE files: {os.listdir(universe_dir)}")
