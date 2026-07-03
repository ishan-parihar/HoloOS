"""Trans-domain bridges and motifs — Pillar 4 of HoloOS v5.

Bridges are typed semantic edges between holons (e.g. structural_isomorphism,
formal_dual, archetypal_motif). Motifs are first-class cross-domain pattern
holons (T36) that other holons can "instance".
"""

from pathlib import Path
from typing import Optional
import yaml

from .paths import find_repo_root
from .holon import Holon, find_holon_by_id, load_meta, write_meta, discover_holons
from .taxonomy import load_taxonomy


def bridge_types() -> dict:
    """Return the registered bridge_types from taxonomy."""
    return load_taxonomy().get("bridge_types", {})


def motif_seeds() -> dict:
    """Return the motif_seed_library from taxonomy."""
    return load_taxonomy().get("motif_seed_library", {})


def is_valid_bridge_type(bridge_type: str) -> bool:
    return bridge_type in bridge_types()


def motifs_root() -> Path:
    from .paths import vault_dir
    return vault_dir() / "_Motifs"


def discover_motifs() -> list[Holon]:
    """List all motif holons under the KB's _Motifs/ directory (per 08.8.20: _CREATION/_Motifs/)."""
    root = motifs_root()
    motifs: list[Holon] = []
    if not root.exists():
        return motifs
    for meta_file in root.rglob("_meta.yaml"):
        meta = load_meta(meta_file.parent)
        if meta.get("holon_type") == "cross_domain_pattern":
            motifs.append(Holon(path=meta_file.parent, meta=meta))
    return motifs


def find_motif(motif_id: str) -> Optional[Holon]:
    """Find a motif by slug or full holon_id."""
    for motif in discover_motifs():
        if (
            motif.holon_id == motif_id
            or motif.slug == motif_id
            or motif.path.name == motif_id
        ):
            return motif
    return None


def _ensure_bridges_list(meta: dict) -> list[dict]:
    """Ensure edges.bridges (v3.1, primary) is a list and return it.

    Also mirrors to relations.semantic.bridges (legacy) for backward compatibility
    with older readers. New code should read from edges.bridges first, falling
    back to relations.semantic.bridges.
    """
    edges = meta.setdefault("edges", {})
    bridges = edges.setdefault("bridges", [])
    if not isinstance(bridges, list):
        bridges = []
        edges["bridges"] = bridges
    # Mirror to legacy location for backward compat
    relations = meta.setdefault("relations", {})
    semantic = relations.setdefault("semantic", {})
    semantic["bridges"] = bridges
    return bridges


def _read_bridges(meta: dict) -> list[dict]:
    """Read bridges from edges.bridges (v3.1) or fall back to legacy location."""
    bridges = meta.get("edges", {}).get("bridges")
    if bridges is None:
        bridges = meta.get("relations", {}).get("semantic", {}).get("bridges", []) or []
    return bridges if isinstance(bridges, list) else []


def add_bridge(
    source_id: str,
    target_id: str,
    bridge_type: str,
    *,
    motif_ref: Optional[str] = None,
    isomorphism_strength: str = "medium",
    what_is_preserved: str = "",
    what_is_transformed: str = "",
    rationale_ref: str = "",
    confidence: float = 0.5,
    established_by: str = "ai-draft",
    directionality: Optional[str] = None,
) -> tuple[bool, str]:
    """Add a typed bridge from source_id to target_id.

    Returns (success, message). Writes the bridge into source holon's
    edges.bridges (v3.1, primary) and (if bidirectional) the reverse holon too.
    Also mirrors to relations.semantic.bridges for backward compatibility.
    """
    if not is_valid_bridge_type(bridge_type):
        return False, f"Invalid bridge_type: {bridge_type}"

    source = find_holon_by_id(source_id)
    if not source:
        return False, f"Source holon not found: {source_id}"

    target = find_holon_by_id(target_id) or find_motif(target_id)
    if not target:
        return False, f"Target holon not found: {target_id}"

    bt = bridge_types()[bridge_type]
    if directionality is None:
        directionality = bt.get("directionality", "bidirectional")

    bridge_entry = {
        "target": target.holon_id or target.slug,
        "type": bridge_type,
        "directionality": directionality,
        "isomorphism_strength": isomorphism_strength,
        "confidence": float(confidence),
        "established_by": established_by,
    }
    if motif_ref:
        bridge_entry["motif_ref"] = motif_ref
    if what_is_preserved:
        bridge_entry["what_is_preserved"] = what_is_preserved
    if what_is_transformed:
        bridge_entry["what_is_transformed"] = what_is_transformed
    if rationale_ref:
        bridge_entry["rationale_ref"] = rationale_ref

    # Write to source (with provenance)
    bridges = _ensure_bridges_list(source.meta)
    if any(b.get("target") == bridge_entry["target"] and b.get("type") == bridge_type for b in bridges):
        return False, f"Bridge already exists: {source.holon_id} --[{bridge_type}]--> {target.holon_id}"
    bridges.append(bridge_entry)
    from .holon import write_meta_with_provenance
    write_meta_with_provenance(source.path, source.meta, agent="holos-cli",
                                action="bridge-added", target=f"edges.bridges:{target.holon_id}",
                                status=established_by, bridge_type=bridge_type,
                                confidence=confidence)

    # Reverse-write if bidirectional
    if directionality == "bidirectional" and bridge_type != "archetypal_motif":
        rev_bridges = _ensure_bridges_list(target.meta)
        if not any(b.get("target") == source.holon_id and b.get("type") == bridge_type for b in rev_bridges):
            rev_entry = dict(bridge_entry)
            rev_entry["target"] = source.holon_id
            rev_bridges.append(rev_entry)
            write_meta_with_provenance(target.path, target.meta, agent="holos-cli",
                                        action="bridge-added", target=f"edges.bridges:{source.holon_id}",
                                        status=established_by, bridge_type=bridge_type,
                                        confidence=confidence)

    return True, f"Bridge created: {source.holon_id} --[{bridge_type}]--> {target.holon_id}"


def list_bridges(holon_id: Optional[str] = None, *, bridge_type: Optional[str] = None) -> list[dict]:
    """List bridges. If holon_id given, only that holon's. Optionally filter by type."""
    results: list[dict] = []
    sources: list[Holon] = []
    if holon_id:
        h = find_holon_by_id(holon_id) or find_motif(holon_id)
        if h:
            sources = [h]
    else:
        sources = list(discover_holons()) + discover_motifs()

    for h in sources:
        bridges = _read_bridges(h.meta)
        for b in bridges:
            if bridge_type and b.get("type") != bridge_type:
                continue
            results.append({
                "source": h.holon_id or h.slug,
                "target": b.get("target"),
                "type": b.get("type"),
                "directionality": b.get("directionality"),
                "confidence": b.get("confidence"),
                "motif_ref": b.get("motif_ref"),
            })
    return results


def list_motif_instances(motif_id: str) -> list[str]:
    """List all holons that instance the given motif (archetypal_motif bridge)."""
    motif = find_motif(motif_id)
    if not motif:
        return []
    target_id = motif.holon_id or motif.slug
    instances: list[str] = []
    for h in discover_holons():
        bridges = _read_bridges(h.meta)
        for b in bridges:
            if b.get("type") == "archetypal_motif" and b.get("target") == target_id:
                instances.append(h.holon_id)
                break
    return instances


def instantiate_motif(motif_id: str, holon_id: str, *, confidence: float = 0.5,
                     what_is_preserved: str = "", what_is_transformed: str = "") -> tuple[bool, str]:
    """Mark `holon_id` as an instance of `motif_id` via an archetypal_motif bridge."""
    motif = find_motif(motif_id)
    if not motif:
        return False, f"Motif not found: {motif_id}"
    target = motif.holon_id or motif.slug
    return add_bridge(
        source_id=holon_id,
        target_id=target,
        bridge_type="archetypal_motif",
        motif_ref=target,
        confidence=confidence,
        what_is_preserved=what_is_preserved,
        what_is_transformed=what_is_transformed,
    )


def scaffold_motif(motif_slug: str, *, label: str = "", description: str = "",
                  domains: Optional[list[str]] = None, exemplars: Optional[list[str]] = None) -> tuple[bool, str]:
    """Create a new motif holon under _UNIVERSE/_Motifs/<slug>/ from seed parameters."""
    root = motifs_root()
    root.mkdir(parents=True, exist_ok=True)
    motif_dir = root / motif_slug
    if motif_dir.exists():
        return False, f"Motif already exists: {motif_dir}"

    motif_dir.mkdir(parents=True)
    (motif_dir / "_Instances").mkdir()
    for q in ("UL", "UR", "LL", "LR"):
        (motif_dir / "_focal" / q / "_Aspects").mkdir(parents=True)

    holon_id = f"H.S70.T36.{motif_slug}"
    meta = {
        "holon_id": holon_id,
        "name": label or motif_slug.replace("-", " ").title(),
        "slug": motif_slug,
        "holon_class": "specific",
        "holon_type": "cross_domain_pattern",
        "type_code": "T36",
        "stage_of_complexity": "S70",
        "scale_code": "S70",
        "description": description or f"Cross-domain motif: {motif_slug}",
        "domains": domains or [],
        "exemplars": exemplars or [],
        "schema_version": "v5",
        "relations": {
            "vertical": {
                "superstrate": None,
                "general_parent": None,
                "substrates": {"interior": [], "exterior": []},
            },
            "horizontal": [],
            "semantic": {"bridges": []},
        },
    }
    write_meta(motif_dir, meta)
    return True, f"Created motif {holon_id} at {motif_dir}"


def seed_motifs() -> list[tuple[bool, str]]:
    """Scaffold all motifs in the seed library that don't already exist."""
    seeds = motif_seeds()
    results: list[tuple[bool, str]] = []
    for slug, info in seeds.items():
        ok, msg = scaffold_motif(
            slug,
            label=info.get("label", ""),
            description=info.get("description", ""),
            domains=info.get("domains", []),
            exemplars=info.get("exemplars", []),
        )
        results.append((ok, msg))
    return results
