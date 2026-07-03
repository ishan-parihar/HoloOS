"""Persistent Tree Cache — cache holon tree data for fast queries.

Provides:
  - TreeCache: load/save/rebuild/clear cached holon metadata
  - cached_holon_map(): return cached flat dict of holon info
"""

import json
import os
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from .holon import discover_holons, find_holon_by_id
from .paths import instruments_dir, find_repo_root

CACHE_FILE = "_INSTRUMENTS/.holon_tree_cache.json"


@dataclass
class TreeCache:
    """Cache for holon tree metadata.

    Stores a dict of {holon_id: {path, slug, name, scale, stage, parent, mtime}}
    so tree queries, listing, and filtering can avoid YAML parsing.
    """
    cache_path: Path = field(default_factory=lambda: find_repo_root() / CACHE_FILE)

    def rebuild(self) -> dict:
        """Scan all _meta.yaml files, build fresh cache dict."""
        data: dict[str, dict] = {}
        for holon in discover_holons():
            hid = holon.holon_id
            if not hid:
                continue
            mtime = 0.0
            meta_path = holon.path / "_meta.yaml"
            if meta_path.exists():
                mtime = meta_path.stat().st_mtime
            data[hid] = {
                "path": str(holon.relative_path),
                "slug": holon.slug,
                "name": holon.name,
                "scale": holon.scale_code,
                "stage": holon.cog_stage,
                "parent": holon.canonical_parent or "",
                "mtime": mtime,
            }
        self.save(data)
        return data

    def is_stale(self) -> bool:
        """Check if any _meta.yaml is newer than cache mtime."""
        cache = self.cache_path
        if not cache.exists():
            return True
        cache_mtime = cache.stat().st_mtime
        for holon in discover_holons():
            meta_path = holon.path / "_meta.yaml"
            if meta_path.exists() and meta_path.stat().st_mtime > cache_mtime:
                return True
        return False

    def load(self) -> Optional[dict]:
        """Load cache if valid, else return None."""
        if not self.cache_path.exists():
            return None
        try:
            with open(self.cache_path) as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return None

    def save(self, data: dict) -> None:
        """Write cache to disk."""
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.cache_path, "w") as f:
            json.dump(data, f, indent=2, default=str)

    def clear(self) -> None:
        """Delete cache file."""
        if self.cache_path.exists():
            self.cache_path.unlink()

    def stats(self) -> dict:
        """Return cache stats: exists, file_size_bytes, age_seconds, freshness, holon_count."""
        if not self.cache_path.exists():
            return {"exists": False, "file_size_bytes": 0, "holon_count": 0, "age_seconds": 0, "stale": True, "cache_path": str(self.cache_path)}
        mtime = self.cache_path.stat().st_mtime
        age = datetime.now().timestamp() - mtime
        size = self.cache_path.stat().st_size
        stale = self.is_stale()
        data = self.load()
        holon_count = len(data) if data else 0
        return {
            "exists": True,
            "file_size_bytes": size,
            "holon_count": holon_count,
            "age_seconds": int(age),
            "stale": stale,
            "cache_path": str(self.cache_path.relative_to(find_repo_root())),
        }


def cached_holon_map(force_rebuild: bool = False) -> dict:
    """Return cached flat dict of {holon_id: info}, rebuilding if stale.

    Args:
        force_rebuild: If True, always rebuild from disk.

    Returns:
        Dict of {holon_id: {path, slug, name, scale, stage, parent, mtime}}.
    """
    cache = TreeCache()
    if force_rebuild:
        return cache.rebuild()
    data = cache.load()
    if data is not None and not cache.is_stale():
        return data
    return cache.rebuild()
