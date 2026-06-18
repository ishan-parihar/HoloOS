"""Archetype file generation and management for holons.

Each holon can have up to 8 archetype role files stored under
``{holon_path}/_Archetypes/{role}.md``, containing ray-tempered
descriptions drawn from ELEMENT_TEMPLATES in the ontology module.
"""

from __future__ import annotations

from pathlib import Path

import yaml

from .ontology import ELEMENT_TEMPLATES


# ── constants ──────────────────────────────────────────────────

ARCHETYPE_ROLES: list[str] = [
    "matrix",
    "potentiator",
    "catalyst",
    "experience",
    "significator",
    "transformation",
    "great_way",
    "choice",
]

ARCHETYPE_LABELS: dict[str, str] = {
    "matrix":         "Matrix (M)",
    "potentiator":    "Potentiator (P)",
    "catalyst":       "Catalyst (C)",
    "experience":     "Experience (E)",
    "significator":   "Significator (S)",
    "transformation": "Transformation (T)",
    "great_way":      "Great Way (G)",
    "choice":         "Choice (Ch)",
}

_RAYS = ["red", "orange", "yellow", "green", "blue", "indigo", "violet"]


# ── public API ─────────────────────────────────────────────────

def generate_archetype_file(role: str, holon_meta: dict) -> str:
    """Generate complete markdown content for a single archetype file.

    The content includes YAML frontmatter (role, label, holon_id,
    holon_name) followed by ray-tempered descriptions from
    ELEMENT_TEMPLATES.

    Args:
        role: One of ARCHETYPE_ROLES.
        holon_meta: The holon's ``_meta.yaml`` content as a dict.

    Returns:
        Markdown string ready to write to ``{role}.md``.
    """
    if role not in ARCHETYPE_LABELS:
        raise ValueError(f"Unknown archetype role: {role!r}. "
                         f"Valid roles: {', '.join(ARCHETYPE_ROLES)}")

    label = ARCHETYPE_LABELS[role]
    holon_id = holon_meta.get("holon_id", "unknown")
    holon_name = holon_meta.get("name", "Unnamed Holon")
    templates = ELEMENT_TEMPLATES.get(role, {})

    frontmatter = {
        "role": role,
        "label": label,
        "holon_id": holon_id,
        "holon_name": holon_name,
    }

    lines = ["---"]
    lines.append(yaml.dump(frontmatter, sort_keys=False, default_flow_style=False).strip())
    lines.append("---")
    lines.append("")
    lines.append(f"# {label}")
    lines.append("")
    lines.append(f"Archetype role for **{holon_name}** (`{holon_id}`).")
    lines.append("")

    # Build a table of ray-tempered descriptions
    lines.append("## Ray-Tempered Expressions")
    lines.append("")
    lines.append("| Ray | Description |")
    lines.append("|-----|-------------|")
    for ray in _RAYS:
        desc = templates.get(ray, "undetermined")
        lines.append(f"| {ray.capitalize():8s} | {desc} |")
    lines.append("")

    # Detailed per-ray sections
    lines.append("## Detailed Descriptions")
    lines.append("")
    for ray in _RAYS:
        desc = templates.get(ray, "undetermined")
        lines.append(f"### {ray.capitalize()} Ray")
        lines.append("")
        lines.append(desc)
        lines.append("")

    return "\n".join(lines)


def write_archetype_files(holon_path: Path) -> int:
    """Create ``_Archetypes/`` directory and write all 8 archetype files.

    Args:
        holon_path: Path to the holon directory (must contain
            ``_meta.yaml``).

    Returns:
        Number of files written (0-8).
    """
    meta_path = holon_path / "_meta.yaml"
    if not meta_path.exists():
        return 0

    with open(meta_path) as f:
        meta = yaml.safe_load(f) or {}

    arch_dir = holon_path / "_Archetypes"
    arch_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    for role in ARCHETYPE_ROLES:
        content = generate_archetype_file(role, meta)
        file_path = arch_dir / f"{role}.md"
        file_path.write_text(content, encoding="utf-8")
        count += 1

    return count


def read_archetype(holon_path: Path, role: str) -> dict:
    """Read a single archetype file and return parsed frontmatter + content.

    Args:
        holon_path: Path to the holon directory.
        role: One of ARCHETYPE_ROLES.

    Returns:
        Dict with ``frontmatter`` (parsed YAML) and ``body`` (rest of
        content) keys.  Raises FileNotFoundError if the file is missing.
    """
    file_path = holon_path / "_Archetypes" / f"{role}.md"
    if not file_path.exists():
        raise FileNotFoundError(f"Archetype file not found: {file_path}")

    text = file_path.read_text(encoding="utf-8")

    # Parse frontmatter between --- markers
    parts = text.split("---", 2)
    if len(parts) >= 3:
        frontmatter = yaml.safe_load(parts[1]) or {}
        body = parts[2].strip()
    else:
        frontmatter = {}
        body = text.strip()

    return {"frontmatter": frontmatter, "body": body, "path": str(file_path)}


def list_archetypes(holon_path: Path) -> list[str]:
    """List which archetype role files exist for a holon.

    Args:
        holon_path: Path to the holon directory.

    Returns:
        Sorted list of role names whose ``.md`` files exist under
        ``_Archetypes/``.
    """
    arch_dir = holon_path / "_Archetypes"
    if not arch_dir.is_dir():
        return []

    existing: list[str] = []
    for role in ARCHETYPE_ROLES:
        if (arch_dir / f"{role}.md").is_file():
            existing.append(role)
    return existing
