"""docs.py — Ontology doc navigation and semantic ingestion utilities.

Per 08.8.28: provides the `holos docs` command's backend — the ontology-as-tool that
lets AI agents ingest the ontological docs at varying resolutions (H1, H1H2, H1H2H3,
full), get curated context-packs, and read individual docs.

The Framework Lens (the 8 Level-1 docs' summaries) is the MOST IMPORTANT utility —
it provides the epistemology injection that prevents AQAL/Vedic conflation.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional
import re


# The Framework Lens — the 8 Level-1 docs every AI agent must know
# Per 08.8.27 §9 and 08.8.28 §1.2
FRAMEWORK_LENS = [
    {
        "id": "00",
        "file": "00.md",
        "title": "The Complete Holonic Architecture",
        "role": "meta-whole",
        "summary": "The master overview — every component of the architecture, with Gz/Pz metrics.",
        "level": 1,
    },
    {
        "id": "02.1",
        "file": "02.1_Microcosmic_Metabolic_Architecture.md",
        "title": "The Lesser Cycle (M·P·C·E) — THE TRUSTED ANCHOR",
        "role": "trusted-anchor",
        "summary": "M·P·C·E — the current-stage metabolic engine. Matrix·Potentiator·Catalyst·Experience.",
        "level": 1,
    },
    {
        "id": "02.2",
        "file": "02.2_Macrocosmic_Metabolic_Architecture.md",
        "title": "The Greater Cycle (S·T·G·Ch)",
        "role": "trusted-anchor",
        "summary": "S·T·G·Ch — the all-stage trajectory. Significator≈Matrix, Great Way≈Potentiator.",
        "level": 1,
    },
    {
        "id": "04.2",
        "file": "04.2_Intra_Holonic_Specialization.md",
        "title": "Intra-Holonic Specialization (Compartmentalization Mechanism)",
        "role": "mechanism",
        "summary": "The 5-step compartmentalization mechanism: catalytic interference → membrane → sub-holon → integration → coherence.",
        "level": 1,
    },
    {
        "id": "08.8",
        "file": "08.8_Redesigned_Coordinate_System.md",
        "title": "The V/C/R/N Coordinate System",
        "role": "coordinate-system",
        "summary": "V=Verticality, C=Collectivity, R=Realm-Placement, N=Nesting. The 4-axis coordinate system (NOT AQAL).",
        "level": 1,
    },
    {
        "id": "08.8.7",
        "file": "08.8.7_Primal_Distortion_Genesis_Theorem.md",
        "title": "The Primal Distortion Genesis Theorem",
        "role": "theorem",
        "summary": "Each Law (Free Will, Love, Light) required a complete octave to establish. N-3, N-2, N-1 are the establishing octaves.",
        "level": 1,
    },
    {
        "id": "08.8.24",
        "file": "08.8.24_System_Emergence_Compartmentalization_D3_Functioning.md",
        "title": "System Emergence + Compartmentalization (replaces Vedic template)",
        "role": "mechanism",
        "summary": "Systemic-coherence-driven compartmentalization. Compartments form in response to Great-Way catalyst-classes, NOT from a fixed [causal/subtle/gross] template.",
        "level": 1,
    },
    {
        "id": "08.8.25",
        "file": "08.8.25_Holonic_Dynamics_Grounded_in_Reality.md",
        "title": "Holonic Dynamics Grounded in Reality",
        "role": "dynamics",
        "summary": "4 dynamics: specialization, endosymbiosis, parallel co-evolution, substrate-transformation. Validated against atoms→molecules→cells→civilizations.",
        "level": 1,
    },
]

NOT_OUR_FRAMEWORK = [
    "AQAL (Wilber) — 4-quadrant perspective. WITNESS only. Our R and C axes are continuous gradients, not binary quadrants.",
    "Vedic philosophy — 3-bodies (causal/subtle/gross). WITNESS only. Our R axis is derived from the Three Primal Distortions.",
    "Spiral Dynamics — developmental-psychology stages. WITNESS only. Our arcs are derived from the lesser cycle.",
    "Law of One — cosmology, densities, rays. WITNESS only. Corroborates our derived structure.",
    "Chakra system — energy-centers. WITNESS only. Our Energy-Ray-Center Profile is derived from the 8 archetypal roles.",
]


def get_ontology_dir() -> Path:
    """Get the 02_Ontology directory."""
    from .paths import find_repo_root
    return find_repo_root() / "_THEORY" / "02_Ontology"


def get_lens_text() -> str:
    """Get the Framework Lens text (for epistemology injection).
    
    Per 08.8.28 §2.4: this is the ~200-token injection that every AI agent should
    receive at session start to prevent AQAL/Vedic conflation.
    """
    lines = [
        "FRAMEWORK LENS (Level 1 — the 8 docs every AI agent must know)",
        "Per 08.8.27 §9: this is OUR framework, NOT AQAL/Vedic/etc.",
        "",
    ]
    for i, doc in enumerate(FRAMEWORK_LENS, 1):
        lines.append(f"{i}. {doc['file']} — {doc['title']}")
        lines.append(f"   {doc['summary']}")
        lines.append("")
    lines.append("NOT OUR FRAMEWORK (witnesses only, never sources):")
    for item in NOT_OUR_FRAMEWORK:
        lines.append(f"  {item}")
    return "\n".join(lines)


def list_all_docs() -> list[dict]:
    """List all ontology docs with their metadata."""
    ont_dir = get_ontology_dir()
    docs = []
    for md in sorted(ont_dir.glob("*.md")):
        # Extract the first H1 heading as the title
        title = md.stem
        with open(md) as f:
            for line in f:
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
        docs.append({
            "file": md.name,
            "path": str(md),
            "title": title,
            "lines": sum(1 for _ in open(md)),
        })
    return docs


def extract_headings(filepath: Path, max_level: int = 3) -> list[dict]:
    """Extract H1/H2/H3 headings from a markdown file.
    
    Args:
        filepath: Path to the markdown file
        max_level: Maximum heading level to extract (1, 2, or 3)
    
    Returns:
        List of {level, text, line_num} dicts
    """
    headings = []
    with open(filepath) as f:
        for i, line in enumerate(f, 1):
            if line.startswith("#"):
                match = re.match(r"^(#{1,6})\s+(.+)$", line)
                if match:
                    level = len(match.group(1))
                    if level <= max_level:
                        headings.append({
                            "level": level,
                            "text": match.group(2).strip(),
                            "line_num": i,
                        })
    return headings


def read_doc(filepath: Path) -> str:
    """Read the full content of a doc (prompt-injection ready)."""
    with open(filepath) as f:
        return f.read()


def find_doc_by_id(doc_id: str) -> Optional[Path]:
    """Find a doc file by its ID (e.g., '00', '02.1', '08.8.7')."""
    ont_dir = get_ontology_dir()
    # Try exact match first
    for md in ont_dir.glob("*.md"):
        if md.name.startswith(doc_id + "_") or md.name == doc_id + ".md":
            return md
    # Try fuzzy match
    for md in ont_dir.glob("*.md"):
        if md.stem.startswith(doc_id):
            return md
    return None


def get_resolution(resolution: str) -> dict:
    """Get the ontology at a specific resolution.
    
    Args:
        resolution: 'H1', 'H1H2', 'H1H2H3', 'summary', or 'lens'
    
    Returns:
        Dict with the resolution data
    """
    ont_dir = get_ontology_dir()
    
    if resolution == "lens":
        return {"resolution": "lens", "content": get_lens_text(), "docs": FRAMEWORK_LENS}
    
    if resolution == "summary":
        docs = []
        for doc in FRAMEWORK_LENS:
            docs.append({"id": doc["id"], "file": doc["file"], "summary": doc["summary"]})
        # Also list all other docs with their first H1 as summary
        for md in sorted(ont_dir.glob("*.md")):
            if md.name in [d["file"] for d in FRAMEWORK_LENS]:
                continue
            title = md.stem
            with open(md) as f:
                for line in f:
                    if line.startswith("# "):
                        title = line[2:].strip()
                        break
            docs.append({"file": md.name, "summary": title})
        return {"resolution": "summary", "docs": docs}
    
    # H1, H1H2, H1H2H3
    max_level = {"H1": 1, "H1H2": 2, "H1H2H3": 3}.get(resolution, 1)
    docs = []
    for md in sorted(ont_dir.glob("*.md")):
        headings = extract_headings(md, max_level)
        docs.append({
            "file": md.name,
            "headings": headings,
        })
    return {"resolution": resolution, "docs": docs}
