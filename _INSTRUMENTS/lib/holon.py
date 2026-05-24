"""Holon discovery, metadata loading, ID derivation."""

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, Optional

import yaml

from .paths import (
    find_repo_root,
    SKIP_DIRS,
    QUADRANT_NAMES,
    DIMENSION_NAMES,
    QUADRANT_TO_DIMENSION,
    DIMENSION_QUADRANTS,
)
from .taxonomy import is_valid_scale, is_valid_type


HOLON_ID_PATTERN = re.compile(r"^H\.(S0[1-4]|S05a|S05ap|S05b|S06a|S06b|S06bp|S06bpp|S07|S08)\.(UL|UR|LL|LR)\.[a-z0-9-]+$")


@dataclass
class Holon:
    path: Path
    meta: dict = field(default_factory=dict)

    @property
    def holon_id(self) -> str:
        if self.meta.get("holon_class") == "general":
            return f"_{self.name}"
        return self.meta.get("holon_id", "")

    @property
    def slug(self) -> str:
        return self.meta.get("slug") or self.path.name.lower().replace("_", "-")

    @property
    def name(self) -> str:
        return self.meta.get("name", self.path.name)

    @property
    def scale_code(self) -> str:
        return self.meta.get("stage_of_complexity", self.meta.get("scale_code", ""))

    @property
    def type_code(self) -> str:
        if "type_code" in self.meta:
            return self.meta["type_code"]
        htype = self.holon_type
        if htype in ["person", "role"]:
            return "UL"
        elif htype in ["religion", "ideology", "language", "movement", "identity_group", "concept"]:
            return "LL"
        elif htype in ["technology", "document", "legal_document", "thing", "building", "species", "astronomical"]:
            return "UR"
        elif htype:
            return "LR"
        return ""

    @property
    def dimension_code(self) -> Optional[str]:
        """Return 'Interior' or 'Exterior' based on this holon's type_code (quadrant)."""
        if self.type_code is None:
            return None
        return QUADRANT_TO_DIMENSION.get(self.type_code)

    @property
    def holon_type(self) -> str:
        return self.meta.get("holon_type", "")

    @property
    def canonical_parent(self) -> Optional[str]:
        return self.meta.get("relations", {}).get("vertical", {}).get("canonical_parent")

    @property
    def relative_path(self) -> Path:
        try:
            return self.path.relative_to(find_repo_root())
        except ValueError:
            return self.path


def load_meta(holon_path: Path) -> dict:
    meta_path = holon_path / "_meta.yaml"
    if not meta_path.exists():
        return {}
    try:
        with open(meta_path) as f:
            return yaml.safe_load(f) or {}
    except yaml.YAMLError as e:
        return {"_load_error": str(e)}


def discover_holons(root: Optional[Path] = None) -> Iterator[Holon]:
    root = root or find_repo_root() / "_UNIVERSE"
    if not root.exists():
        return
    for meta_file in root.rglob("_meta.yaml"):
        if any(part in SKIP_DIRS for part in meta_file.parts):
            continue
        yield Holon(path=meta_file.parent, meta=load_meta(meta_file.parent))


def find_holon_by_id(holon_id: str) -> Optional[Holon]:
    for holon in discover_holons():
        if holon.holon_id == holon_id:
            return holon
    return None


def derive_holon_id(scale_code: str, type_code: str, slug: str) -> str:
    if not is_valid_scale(scale_code):
        raise ValueError(f"Invalid scale_code: {scale_code}")
    if not is_valid_type(type_code) and type_code not in ["UL", "UR", "LL", "LR"]:
        raise ValueError(f"Invalid type_code: {type_code}")
    slug_clean = slug.lower().replace("_", "-").replace(" ", "-")
    if not re.match(r"^[a-z0-9-]+$", slug_clean):
        raise ValueError(f"Invalid slug: {slug}")
    return f"H.{scale_code}.{type_code}.{slug_clean}"


def parse_holon_id(holon_id: str) -> dict:
    if not HOLON_ID_PATTERN.match(holon_id):
        raise ValueError(f"Invalid holon_id: {holon_id}")
    parts = holon_id.split(".")
    return {"scale_code": parts[1], "type_code": parts[2], "slug": parts[3]}


def find_parent_holon(holon_path: Path) -> Optional[Holon]:
    """Walk up from holon_path to find nearest ancestor with _meta.yaml."""
    current = holon_path.parent
    repo = find_repo_root()
    while current != current.parent and current != repo:
        if (current / "_meta.yaml").exists():
            return Holon(path=current, meta=load_meta(current))
        current = current.parent
    return None


def write_meta(holon_path: Path, meta: dict) -> None:
    meta_path = holon_path / "_meta.yaml"
    tmp = meta_path.with_suffix(".yaml.tmp")
    with open(tmp, "w") as f:
        yaml.safe_dump(meta, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
    tmp.replace(meta_path)


def compute_canonical_path(holon_path: Path) -> str:
    try:
        return str(holon_path.relative_to(find_repo_root()))
    except ValueError:
        return str(holon_path)
