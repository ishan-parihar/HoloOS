#!/usr/bin/env python3
"""update_schema.py — Update holon_meta.schema.json to include the new 4-axis coordinate fields.

Per 08.8.19 Gaps 1, 8, 9 and 08.8.20: add the coordinate, verticality, ray, substrate,
veil_status, substrate_layer_law, and involution_ground fields. Relax the holon_id pattern
to accept the new canonical format: H.{octave}.D{density}.S{sub}.C{coll}.R{realm}.{slug}
"""

import json
from pathlib import Path

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "_INSTRUMENTS/schemas/holon_meta.schema.json"

def main():
    with open(SCHEMA_PATH) as f:
        schema = json.load(f)
    
    props = schema.get("properties", {})
    
    # 1. Relax the holon_id pattern to accept both old and new formats
    # Old: H.S11.T01.india
    # New: H.N.D3.S3.C9.G.india
    props["holon_id"]["pattern"] = (
        r"^H\."
        r"(?:"
        # Old format: H.{scale}.{type}.{slug}
        r"(?:S\d{2}[a-z]*|UL\d{2}|UR\d{2}|LL\d{2}|LR\d{2}|UL\d{2}\.UR\d{2}\.LL\d{2}\.LR\d{2})\."
        r"(?:S\d{2}[a-z]*|UL\d{2}|UR\d{2}|LL\d{2}|LR\d{2}|T\d{2}|UL|UR|LL|LR|Interior|Exterior)\."
        r"[a-z0-9-]+"
        r"|"
        # New format: H.{octave}.D{density}.S{sub}.C{coll}.R{realm}.{slug}
        # Note: the realm code is a single char (G/S/C), not "RG"/"RS"/"RC"
        r"(?:N(?:-\d+)?)\.D[1-7]\.S[1-7]\.C\d+(?:\.\d+)?\.[GSC](?:/[GSC])*\.[a-z0-9-]+"
        r")$"
    )
    props["holon_id"]["description"] = (
        "The holon's unique ID. Two formats supported: "
        "(1) Legacy: H.{scale_code}.{type_code}.{slug} (e.g. H.S11.T01.india); "
        "(2) Canonical (per 08.8 rev 2): H.{octave}.D{density}.S{sub_density}.C{collectivity}.R{realm}.{slug} "
        "(e.g. H.N.D3.S3.C9.G.india). The canonical format is preferred for new holons."
    )
    
    # 2. Add the new coordinate block (per 08.8.19 Gap 1)
    props["coordinate"] = {
        "type": "object",
        "description": "The 4-axis coordinate (per Doc 08.8 rev 2). V=⟨O,D,S⟩, C, R. N is a query parameter.",
        "properties": {
            "octave": {
                "type": "string",
                "description": "The Octave (O sub-axis of Verticality). N-3, N-2, N-1, N, N+1, etc.",
                "default": "N"
            },
            "density": {
                "type": "integer",
                "minimum": 1,
                "maximum": 7,
                "description": "The Densification (D sub-axis of Verticality). D1-D7 (VIBGYOR)."
            },
            "sub_density": {
                "type": "integer",
                "minimum": 1,
                "maximum": 7,
                "description": "The Sub-Density (S sub-axis of Verticality). 1-7 (fractal position).",
                "default": 1
            },
            "collectivity": {
                "type": "number",
                "minimum": 0,
                "description": "The Collectivity (C axis). log10(constituent_count). 0=individual, 9=civilization.",
                "default": 0.0
            },
            "realm": {
                "type": "string",
                "enum": ["Gross", "Subtle", "Causal", "G/S", "S/C", "G/S/C"],
                "description": "The Realm-Placement (R axis). Within-octave dimensional layer.",
                "default": "Gross"
            }
        }
    }
    
    # 3. Add the derived fields (per 08.8.19 Gaps 8, 9)
    props["verticality"] = {
        "type": "string",
        "description": "The verticality label (auto-computed): {octave}.D{density}.S{sub_density}. e.g. 'N.D3.S3'."
    }
    props["ray"] = {
        "type": "string",
        "enum": ["Red", "Orange", "Yellow", "Green", "Blue", "Indigo", "Violet"],
        "description": "The VIBGYOR ray (auto-computed from density)."
    }
    props["substrate"] = {
        "type": "string",
        "description": "The substrate type (auto-computed from density). e.g. 'neural', 'biological', 'elemental'."
    }
    props["veil_status"] = {
        "type": "string",
        "enum": ["absent", "active", "thinning", "dissolved"],
        "description": "The Veil status (auto-computed from density). Per 08.8.3 §4.2."
    }
    props["substrate_layer_law"] = {
        "type": ["string", "null"],
        "enum": ["free_will", "love", "light", None],
        "description": "Which Primal Distortion this density's substrate-layer carries (auto-computed, per 08.8.7 §6.2). D1→free_will, D2→love, D3→light, D4+→null."
    }
    props["involution_ground"] = {
        "type": ["object", "null"],
        "description": "The involutionary ground (auto-computed, per 06.2 §5.4.4). Records the prior-octave weight carried by each substrate-layer.",
        "properties": {
            "octaves": {"type": "array", "items": {"type": "string"}},
            "total_weight": {"type": "string"},
            "veil_status": {"type": "string"},
            "substrate_composition": {"type": "object"}
        }
    }
    
    # 4. Update the schema version
    schema["version"] = "6.0"
    schema["description"] = (
        "Holon metadata schema v6.0 — includes the 4-axis coordinate system (per 08.8 rev 2), "
        "the substrate-layer Law (per 08.8.7), and the involution-ground (per 06.2). "
        "Backward-compatible with v5.0 (all v5.0 fields retained)."
    )
    
    # Write the updated schema
    with open(SCHEMA_PATH, 'w') as f:
        json.dump(schema, f, indent=2, ensure_ascii=False)
    
    print(f"Schema updated to v6.0: {SCHEMA_PATH}")
    print(f"New properties added: coordinate, verticality, ray, substrate, veil_status, substrate_layer_law, involution_ground")
    print(f"holon_id pattern relaxed to accept both legacy and canonical formats")

if __name__ == "__main__":
    main()
