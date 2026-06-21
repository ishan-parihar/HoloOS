"""Generic scaffolding harness — scaffold ANY holon at ANY ontological position.

This is the GENERIC primitive. All specific scaffolding (octave sub-levels,
vault initialization, primordial chain, taxonomy expansion) should call
into this module rather than duplicating scaffold_holon() calls.

Two main operations:
    scaffold_at(position, name, slug, ...)
        Scaffold a SINGLE holon at a given OntologicalPosition.
        Auto-derives tetra_coordinates, framework_plugins, cog_stage, QIM defaults.

    scaffold_octave_levels(octave_id, level_names, tetra_base, parent_id, prefix, ...)
        Scaffold ALL 19 levels of an octave at a fixed tetra base.
        Each level is a point in ontological space with correct auto-derivations.

Usage:
    pos = OntologicalPosition({"UL": "03", "UR": "03", "LL": "03", "LR": "03"},
                              octave_id="subtle", octave_level=5)
    result = scaffold_at(pos, "Archetypal Polarity", "subtle-l5",
                         parent_id="H.S00.T00.subtle-realm")
"""

from pathlib import Path
from typing import Optional

from .ontology import OntologicalPosition
from .paths import vault_dir
from .scaffold import scaffold_holon, _deep_merge


# ─── Octave Tetra Bases ─────────────────────────────────────────
# Default tetra_coordinates for known octaves.
# These map octave_id → fixed tetra_base for sub-level scaffolding.
OCTAVE_TETRA_BASES: dict[str, Optional[dict]] = {
    "causal":       {"UL": "01", "UR": "01", "LL": "01", "LR": "01"},
    "subtle":       {"UL": "03", "UR": "03", "LL": "03", "LR": "03"},
    "gross":        None,  # Dynamic — varies per level
    "love":         {"UL": "05", "UR": "05", "LL": "05", "LR": "05"},
    "light":        {"UL": "07", "UR": "07", "LL": "07", "LR": "07"},
    "trans-gross":  None,  # Not yet derived
}


# ════════════════════════════════════════════════════════════════
# Default Generators
# ════════════════════════════════════════════════════════════════

def generate_defaults(
    position: OntologicalPosition,
    parent_id: Optional[str] = None,
) -> dict:
    """Generate complete _meta.yaml defaults from ontological position.

    Uses derive_full_meta() for position-derived content across ALL
    meta blocks (archetypal_mind, metabolic/evolutionary dynamics,
    drives/shadows, quantum_isomorphism, goldilocks_zone).

    Every field is position-derived — no "undetermined" placeholders.
    Override any via extra_meta.
    """
    defaults = position.derive_full_meta(parent_id=parent_id)
    return defaults


# ════════════════════════════════════════════════════════════════
# Scaffold Operations
# ════════════════════════════════════════════════════════════════

def scaffold_at(
    position: OntologicalPosition,
    name: str,
    slug: str,
    *,
    vault_path: Optional[Path] = None,
    holon_type: str = "concept",
    type_code: str = "T00",
    parent_id: Optional[str] = None,
    extra_meta: Optional[dict] = None,
    dry_run: bool = False,
) -> dict:
    """Scaffold a SINGLE holon at ANY ontological position.

    This is the ONE generic primitive. Everything else should
    build on this.

    Returns dict: {slug, name, holon_id, status, path, tetra, level, density, ray}
    """
    vd = vault_path or vault_dir()
    vd.mkdir(parents=True, exist_ok=True)

    meta_defaults = generate_defaults(position, parent_id)
    if extra_meta:
        _deep_merge(meta_defaults, extra_meta)

    try:
        path, ops = scaffold_holon(
            parent_path=vd,
            slug=slug,
            name=name,
            holon_type=holon_type,
            scale_code=position.scale_code or "S00",
            type_code=type_code,
            extra_meta=meta_defaults,
            dry_run=dry_run,
        )
        holon_id = ops[1][1] if len(ops) > 1 else "unknown"
        return {
            "slug": slug,
            "name": name,
            "holon_id": holon_id,
            "status": "dry-run" if dry_run else "created",
            "path": str(path),
            "tetra_coordinates": position.tetra_coordinates,
            "octave_id": position.octave_id,
            "octave_level": position.octave_level,
            "density": position.density,
            "ray": position.ray,
        }
    except Exception as e:
        return {"slug": slug, "name": name, "status": "error", "error": str(e)}


def scaffold_octave_levels(
    octave_id: str,
    level_names: list[tuple[int, str]],
    *,
    tetra_base: Optional[dict] = None,
    parent_id: str = "",
    prefix: str = "",
    vault_path: Optional[Path] = None,
    holon_type: str = "concept",
    type_code: str = "T00",
    dry_run: bool = False,
) -> list[dict]:
    """Scaffold ALL 19 levels of an octave at a fixed tetra base.

    Each level becomes a holon with:
      - tetra_coordinates = tetra_base (octave-fixed)
      - octave_level = N (1-19)
      - All ontological properties auto-derived (density, ray, QIM shell, etc.)
      - edges.parent = parent_id

    Args:
        octave_id: 'causal', 'subtle', etc.
        level_names: list of (level_num, level_name) tuples
        tetra_base: Fixed tetra for all levels (from OCTAVE_TETRA_BASES if None)
        parent_id: Holon ID of the parent realm
        prefix: Slug prefix, e.g. 'causal-l' or 'subtle-l'
    """
    if tetra_base is None:
        tb = OCTAVE_TETRA_BASES.get(octave_id)
        if tb is None:
            raise ValueError(
                f"No tetra_base for octave '{octave_id}' and none provided. "
                f"Known: {[k for k, v in OCTAVE_TETRA_BASES.items() if v]}"
            )
        tetra_base = tb

    results = []
    for level_num, level_name in level_names:
        pos = OntologicalPosition(
            tetra_coordinates=dict(tetra_base),
            octave_id=octave_id,
            octave_level=level_num,
        )
        slug = f"{prefix}{level_num}"
        result = scaffold_at(
            pos,
            level_name,
            slug,
            vault_path=vault_path,
            holon_type=holon_type,
            type_code=type_code,
            parent_id=parent_id,
            dry_run=dry_run,
        )
        results.append(result)

    return results
