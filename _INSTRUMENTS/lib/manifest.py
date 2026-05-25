"""Manifest: declarative YAML-driven holon creation."""

from pathlib import Path
from typing import Optional
import yaml

from .paths import find_repo_root, universe_dir
from .holon import find_holon_by_id, derive_holon_id, Holon, load_meta
from .taxonomy import get_placement
from .scaffold import scaffold_holon, add_aspect


def load_manifest(path: Path) -> dict:
    with open(path) as f:
        return yaml.safe_load(f)


def _resolve_parent(parent_id: str, created_paths: dict) -> Optional[Holon]:
    """Find parent: first in already-created paths, then on disk."""
    if parent_id in created_paths:
        p = created_paths[parent_id]
        if p.exists():
            return Holon(path=p, meta=load_meta(p))
        # Dry-run: path doesn't exist yet, synthesize a minimal Holon
        return Holon(path=p, meta={"holon_id": parent_id, "holon_type": "unknown"})
    return find_holon_by_id(parent_id)


def apply_manifest(manifest_path: Path, dry_run: bool = False) -> list:
    """
    Apply a manifest YAML. Returns list of result dicts.
    Resolves parents from the current batch so chained creation works.
    """
    manifest = load_manifest(manifest_path)
    results = []
    # Track holon_id → expected path for chained parent resolution
    created_paths: dict[str, Path] = {}

    for entry in manifest.get("holons", []):
        slug = entry["slug"]
        name = entry["name"]
        type_code = entry["type"]
        scale_code = entry["scale"]
        type_name = entry["type_name"]
        parent_id = entry.get("parent")
        extra_meta = {}

        if "stage" in entry:
            extra_meta["stage"] = entry["stage"]

        placement = get_placement(type_name)

        if placement.get("special") == "root":
            parent_path = universe_dir()
        elif parent_id:
            parent_holon = _resolve_parent(parent_id, created_paths)
            if not parent_holon:
                results.append({"slug": slug, "status": "error",
                                 "message": f"Parent not found: {parent_id}"})
                continue
            if placement.get("special") == "theater":
                parent_path = parent_holon.path / "_Theaters"
            else:
                q = placement["quadrant"]
                ud = placement["under_dir"]
                parent_path = parent_holon.path / q / "_sub" / ud
        else:
            results.append({"slug": slug, "status": "error",
                             "message": "No parent and not a root type"})
            continue

        target = parent_path / slug
        placement = get_placement(type_name)
        quadrant = placement.get("quadrant")
        holon_id = derive_holon_id(scale_code, type_code, slug, quadrant)

        # Register expected path immediately (for chained resolution)
        created_paths[holon_id] = target

        if target.exists():
            results.append({"slug": slug, "status": "skipped",
                             "path": str(target.relative_to(find_repo_root()))})
            continue

        if not dry_run:
            parent_path.mkdir(parents=True, exist_ok=True)

        holon_path, ops = scaffold_holon(
            parent_path=parent_path,
            slug=slug,
            name=name,
            holon_type=type_name,
            scale_code=scale_code,
            type_code=type_code,
            extra_meta=extra_meta if extra_meta else None,
            dry_run=dry_run,
        )

        if "aspects" in entry and not dry_run:
            for quadrant, aspect_list in entry["aspects"].items():
                for aspect in aspect_list:
                    add_aspect(holon_path, aspect, quadrant)

        results.append({
            "slug": slug,
            "holon_id": holon_id,
            "status": "dry_run" if dry_run else "created",
            "path": str(target.relative_to(find_repo_root())),
            "ops_count": len(ops),
        })

    return results
