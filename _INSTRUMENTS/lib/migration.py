"""v3 → v4 disk-layout migration for HoloOS.

v3 layout:  <holon>/<Q>/_sub/<TypeDir>/<slug>/
v4 layout:  <holon>/_sub/<Q>/<TypeDir>/<slug>/

The migration moves all sub-holon content from v3 quadrant routing dirs into
the canonical v4 _sub/<Q>/<TypeDir>/ structure, then removes the empty v3 dirs.
"""

import shutil
from pathlib import Path
from typing import Optional

import yaml


QUADRANT_NAMES = ["UL", "UR", "LL", "LR"]


def _load_meta(path: Path) -> dict:
    try:
        with open(path) as f:
            return yaml.safe_load(f) or {}
    except Exception:
        return {}


def _save_meta(path: Path, meta: dict) -> None:
    tmp = path.with_suffix(".yaml.tmp")
    with open(tmp, "w") as f:
        yaml.safe_dump(meta, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
    tmp.replace(path)


def _update_canonical_path(holon_dir: Path, repo_root: Path) -> None:
    """Rewrite canonical_path in a moved holon's _meta.yaml."""
    meta_path = holon_dir / "_meta.yaml"
    if not meta_path.exists():
        return
    meta = _load_meta(meta_path)
    try:
        new_path = str(holon_dir.relative_to(repo_root))
    except ValueError:
        return
    rel = meta.get("relations", {}) or {}
    vert = rel.get("vertical", {}) or {}
    if vert.get("canonical_path") != new_path:
        vert["canonical_path"] = new_path
        rel["vertical"] = vert
        meta["relations"] = rel
        _save_meta(meta_path, meta)


def _v3_quadrant_dirs(holon_path: Path) -> list[Path]:
    """Return bare quadrant dirs at the holon root that contain _sub/ (v3 routing dirs)."""
    found = []
    for q in QUADRANT_NAMES:
        qdir = holon_path / q
        if qdir.is_dir() and (qdir / "_sub").is_dir():
            found.append(qdir)
    return found


def migrate_holon_v3_to_v4(
    holon_path: Path,
    repo_root: Path,
    dry_run: bool = False,
) -> list[str]:
    """Migrate one holon from v3 layout to v4.

    Returns a list of log messages describing every action taken or would-be-taken.
    Does NOT recurse into sub-holons — call this on each holon from the deepest level up.
    """
    logs = []
    v3_qdirs = _v3_quadrant_dirs(holon_path)
    if not v3_qdirs:
        return logs

    sub_root = holon_path / "_sub"

    for qdir in v3_qdirs:
        q = qdir.name
        old_sub = qdir / "_sub"

        for type_dir in old_sub.iterdir():
            if not type_dir.is_dir():
                continue
            type_name = type_dir.name

            new_type_dir = sub_root / q / type_name
            if not dry_run:
                new_type_dir.mkdir(parents=True, exist_ok=True)

            for slug_dir in type_dir.iterdir():
                if not slug_dir.is_dir():
                    continue
                dest = new_type_dir / slug_dir.name
                if dest.exists():
                    logs.append(
                        f"  SKIP (already exists): {slug_dir.name} → {dest.relative_to(repo_root)}"
                    )
                    continue
                logs.append(
                    f"  MOVE: {slug_dir.relative_to(repo_root)} → {dest.relative_to(repo_root)}"
                )
                if not dry_run:
                    shutil.move(str(slug_dir), str(dest))
                    _update_canonical_path(dest, repo_root)

            # Remove the now-empty old TypeDir
            remaining = list(type_dir.iterdir()) if not dry_run else []
            if not remaining:
                logs.append(f"  RMDIR: {type_dir.relative_to(repo_root)}")
                if not dry_run:
                    type_dir.rmdir()

        # Remove _sub/ and then the bare Q/ dir if empty
        if not dry_run and old_sub.exists():
            try:
                old_sub.rmdir()
                logs.append(f"  RMDIR: {old_sub.relative_to(repo_root)}")
            except OSError:
                logs.append(
                    f"  WARNING: Could not remove {old_sub.relative_to(repo_root)} — not empty"
                )
        if not dry_run and qdir.exists():
            try:
                qdir.rmdir()
                logs.append(f"  RMDIR: {qdir.relative_to(repo_root)}")
            except OSError:
                logs.append(
                    f"  WARNING: Could not remove {qdir.relative_to(repo_root)} — not empty (may have _Aspects or other content)"
                )

    return logs


def run_migration_v3_to_v4(
    universe_root: Path,
    repo_root: Path,
    dry_run: bool = False,
) -> dict:
    """Run the full v3→v4 migration across the _CREATION tree.

    Processes holons deepest-first so that sub-holon routing dirs are migrated
    before their parent's routing dirs are processed.

    Returns dict: {holon_slug: [log_messages]}
    """
    results = {}

    # Collect all holons (dirs with _meta.yaml)
    meta_files = list(universe_root.rglob("_meta.yaml"))

    # Sort by path depth descending (deepest first)
    meta_files.sort(key=lambda p: len(p.parts), reverse=True)

    for meta_file in meta_files:
        hpath = meta_file.parent
        v3_qdirs = _v3_quadrant_dirs(hpath)
        if not v3_qdirs:
            continue
        rel = str(hpath.relative_to(repo_root))
        logs = migrate_holon_v3_to_v4(hpath, repo_root, dry_run=dry_run)
        if logs:
            results[rel] = logs

    return results
