"""fix_octave_meta_schema.py — Fix the octave-holon _meta.yaml files to be schema-compliant.

The holon_meta.schema.json uses oneOf[1] for general holons:
  required: [slug, name, holon_type, holon_class]
  holon_class must be "general"
  holon_type must be one of the enum values (we use "universe")

The octave-specific metadata (octave_lineage_position, primal_distortion_established, etc.)
is preserved as additional properties (the schema allows them since there's no
additionalProperties: false).
"""

from pathlib import Path
import yaml

OCTAVES = {
    "octave-n-3-free-will": {
        "holon_id": "H.S00.T00.octave-n-3-free-will",
        "slug": "octave-n-3-free-will",
        "name": "The Free-Will-Establishing Octave (N-3)",
        "octave_lineage_position": "N-3",
        "octave_role": "Free-Will-establishing",
        "primal_distortion_established": "Free Will",
        "primal_distortion_number": 1,
        "substrate_layer_provided": 1,
        "substrate_layer_depth": "deepest",
        "established_law_function": "the principle of choice — the capacity for intelligent infinity to differentiate, to choose, to direct itself",
        "vedic_annotation": "Causal",
        "vedic_sanskrit": "karana sharira",
        "veil_configuration": "partial",
        "veil_full": False,
        "parent": None,  # N-3 is the first octave (N-4 is speculative)
        "children": ["H.S00.T00.octave-n-2-love"],
    },
    "octave-n-2-love": {
        "holon_id": "H.S00.T00.octave-n-2-love",
        "slug": "octave-n-2-love",
        "name": "The Love-Establishing Octave (N-2)",
        "octave_lineage_position": "N-2",
        "octave_role": "Love-establishing",
        "primal_distortion_established": "Love",
        "primal_distortion_number": 2,
        "substrate_layer_provided": 2,
        "substrate_layer_depth": "middle",
        "established_law_function": "the Logos-focusing principle — the capacity to direct choice toward a focus, to cohere, to attract",
        "vedic_annotation": "Subtle",
        "vedic_sanskrit": "sukshma sharira",
        "veil_configuration": "partial",
        "veil_full": False,
        "parent": "H.S00.T00.octave-n-3-free-will",
        "children": ["H.S00.T00.octave-n-1-light"],
    },
    "octave-n-1-light": {
        "holon_id": "H.S00.T00.octave-n-1-light",
        "slug": "octave-n-1-light",
        "name": "The Light-Establishing Octave (N-1)",
        "octave_lineage_position": "N-1",
        "octave_role": "Light-establishing",
        "primal_distortion_established": "Light",
        "primal_distortion_number": 3,
        "substrate_layer_provided": 3,
        "substrate_layer_depth": "surface",
        "established_law_function": "the structured-medium principle — the capacity for the focused Logos to radiate, to manifest as structured energy/matter",
        "vedic_annotation": "Gross",
        "vedic_sanskrit": "sthula sharira",
        "veil_configuration": "partial",
        "veil_full": False,
        "parent": "H.S00.T00.octave-n-2-love",
        "children": ["H.S00.T00.octave-n-current"],
    },
    "octave-n-current": {
        "holon_id": "H.S00.T00.octave-n-current",
        "slug": "octave-n-current",
        "name": "Our Octave (N) — The First Octave Where All Three Laws Are Operative Together",
        "octave_lineage_position": "N",
        "octave_role": "current (the first octave with all three Laws operative together, enabling physical spacetime)",
        "primal_distortion_established": None,
        "primal_distortion_number": None,
        "substrate_layer_provided": None,
        "substrate_layer_depth": None,
        "established_law_function": "the integration of all three Laws (Free Will + Love + Light) operative together, enabling physical spacetime manifestation",
        "vedic_annotation": None,
        "vedic_sanskrit": None,
        "veil_configuration": "full",
        "veil_full": True,
        "parent": "H.S00.T00.octave-n-1-light",
        "children": [],  # N+1 doesn't exist yet (pending our D7 harvest)
    },
}


def create_valid_meta(slug: str, data: dict) -> dict:
    """Create a schema-compliant _meta.yaml dict for an octave-holon."""
    meta = {
        # Required by oneOf[1]
        "slug": data["slug"],
        "name": data["name"],
        "holon_type": "universe",
        "holon_class": "general",
        # Standard fields
        "holon_id": data["holon_id"],
        "scale_code": "S00",
        "type_code": "T00",
        "synthesis_status": "ai-draft",
        # Octave-specific metadata (additional properties, allowed by schema)
        "octave_lineage_position": data["octave_lineage_position"],
        "octave_role": data["octave_role"],
        "primal_distortion_established": data["primal_distortion_established"],
        "primal_distortion_number": data["primal_distortion_number"],
        "substrate_layer_provided": data["substrate_layer_provided"],
        "substrate_layer_depth": data["substrate_layer_depth"],
        "established_law_function": data["established_law_function"],
        "veil_configuration": data["veil_configuration"],
        "veil_full": data["veil_full"],
        "vedic_annotation": data["vedic_annotation"],
        "vedic_sanskrit": data["vedic_sanskrit"],
        "witness_traditions": ["law_of_one", "vedic"],
        # Edges (the parent/children relationships)
        "edges": {
            "parent": data["parent"],
            "children": {
                "interior": [],
                "exterior": [],
                "collective": data["children"],
            },
        },
    }
    return meta


def main():
    base = Path(__file__).resolve().parents[2] / "_CREATION/_Octaves"
    for slug, data in OCTAVES.items():
        odir = base / slug
        if not odir.exists():
            print(f"  ⚠️  Directory not found: {slug}")
            continue
        meta = create_valid_meta(slug, data)
        meta_path = odir / "_meta.yaml"
        with open(meta_path, "w") as f:
            yaml.dump(meta, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
        print(f"  ✅ Fixed: {slug}/_meta.yaml")

    # Also fix the _INDEX.md doc_ids (they were generated with CamelCase)
    import re
    for slug in OCTAVES:
        odir = base / slug
        index_path = odir / "_INDEX.md"
        if index_path.exists():
            content = index_path.read_text()
            # Fix doc_id to lowercase
            content = re.sub(
                r'doc_id:\s*\S+',
                f'doc_id: {slug}.index',
                content
            )
            # Fix holon_id
            content = re.sub(
                r'holon_id:\s*\S+',
                f'holon_id: H.S00.T00.{slug}',
                content
            )
            # Fix holon_path
            content = re.sub(
                r'holon_path:\s*\S+',
                f'holon_path: _CREATION/_Octaves/{slug}',
                content
            )
            index_path.write_text(content)
            print(f"  ✅ Fixed: {slug}/_INDEX.md")


if __name__ == "__main__":
    main()
