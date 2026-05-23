"""Validation: JSON Schema for YAML, frontmatter parsing, structural checks."""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator

import yaml

try:
    from jsonschema import Draft7Validator
    HAS_JSONSCHEMA = True
except ImportError:
    HAS_JSONSCHEMA = False

from .paths import schemas_dir, find_repo_root, ROOT_SYNTHESIS_DOCS, QUADRANT_NAMES
from .holon import discover_holons, Holon, load_meta


FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)


@dataclass
class ValidationIssue:
    severity: str          # error | warning | info
    path: str
    rule: str
    message: str

    def __str__(self) -> str:
        sev = {"error": "❌", "warning": "⚠️ ", "info": "ℹ️ "}.get(self.severity, "•")
        return f"{sev} [{self.rule}] {self.path}: {self.message}"


@dataclass
class ValidationReport:
    issues: list = field(default_factory=list)

    def add(self, severity: str, path: str, rule: str, message: str) -> None:
        self.issues.append(ValidationIssue(severity, path, rule, message))

    @property
    def errors(self) -> list:
        return [i for i in self.issues if i.severity == "error"]

    @property
    def warnings(self) -> list:
        return [i for i in self.issues if i.severity == "warning"]

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0


def _load_schema(name: str) -> dict:
    with open(schemas_dir() / name) as f:
        return json.load(f)


def validate_meta(meta: dict, path: str = "") -> list:
    """Validate _meta.yaml against schema. Returns list of (severity, rule, message)."""
    if not HAS_JSONSCHEMA:
        return [("warning", "schema-skip", "jsonschema not installed; skipping schema validation")]
    issues = []
    schema = _load_schema("holon_meta_v3.schema.json")
    validator = Draft7Validator(schema)
    for err in validator.iter_errors(meta):
        loc = ".".join(str(p) for p in err.absolute_path) or "(root)"
        issues.append(("error", "meta-schema", f"{loc}: {err.message}"))

    # Diagnostic rules from Drive-Shadow Coupling Framework
    metabolic = meta.get("metabolic_dynamics", {}) or {}
    boundary = metabolic.get("contact_boundary", {}) or {}
    dist_mode = boundary.get("distortion_mode")
    
    drives_shadows = meta.get("drives_and_shadows", {}) or {}
    drives = drives_shadows.get("drives", {}) or {}
    shadows = drives_shadows.get("shadows", {}) or {}
    
    momentum = drives.get("momentum")
    inertia = drives.get("inertia")
    prim_vector = drives.get("primary_vector")
    eros_agape = drives.get("eros_agape_balance")
    
    # Rule 1: Stagnation (Boundary Isolation)
    if dist_mode == "isolation":
        if momentum != "stagnant" or inertia != "extreme":
            issues.append(("error", "coupling-stagnation", 
                           f"Stagnation: contact_boundary distortion_mode is 'isolation', "
                           f"so drives momentum must be 'stagnant' (got '{momentum}') and "
                           f"inertia must be 'extreme' (got '{inertia}')"))
                           
    # Rule 2: Dissolution (Boundary Confluence)
    if dist_mode == "confluence":
        if prim_vector != "undetermined":
            issues.append(("error", "coupling-dissolution", 
                           f"Dissolution: contact_boundary distortion_mode is 'confluence', "
                           f"so drives primary_vector must be 'undetermined' (got '{prim_vector}')"))
                           
    # Rule 3: Drainage (Submergent Trauma)
    fractures = shadows.get("submergent_structural_fractures", [])
    if isinstance(fractures, list) and len(fractures) > 0:
        if momentum not in ["low", "stagnant"]:
            issues.append(("error", "coupling-drainage", 
                           f"Drainage: submergent_structural_fractures are present, "
                           f"so drives momentum must be 'low' or 'stagnant' (got '{momentum}')"))
                           
    # Rule 4: Stalling (Emergent Resistance)
    horizon = shadows.get("emergent_potential_horizon", [])
    if isinstance(horizon, list):
        active_mechanisms = ["rationalization", "isolation", "desacralizing", "substitution"]
        has_active_resistance = any(
            isinstance(item, dict) and item.get("resistance_mechanism") in active_mechanisms
            for item in horizon
        )
        if has_active_resistance:
            if eros_agape == "ascending_dominant" or prim_vector == "eros":
                issues.append(("error", "coupling-stalling", 
                               f"Stalling: active resistance mechanism in emergent_potential_horizon, "
                               f"so vertical ascending drive (eros) is stalled (eros_agape_balance: '{eros_agape}', primary_vector: '{prim_vector}')"))
    return issues


def parse_frontmatter(md_path: Path) -> tuple[dict, str]:
    """Extract YAML frontmatter from a markdown file. Returns (meta, body)."""
    text = md_path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}, text
    try:
        meta = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError:
        meta = {}
    body = text[match.end():]
    return meta, body


def validate_doc_frontmatter(meta: dict, path: str = "") -> list:
    """Validate document frontmatter."""
    if not HAS_JSONSCHEMA:
        return []
    schema = _load_schema("doc_frontmatter_v2.schema.json")
    validator = Draft7Validator(schema)
    issues = []
    for err in validator.iter_errors(meta):
        loc = ".".join(str(p) for p in err.absolute_path) or "(root)"
        issues.append(("warning", "doc-schema", f"{loc}: {err.message}"))
    return issues


def validate_holon_anatomy(holon: Holon) -> list:
    """Check that a holon has required directories and files."""
    issues = []
    base = holon.path

    # Required files
    if not (base / "_meta.yaml").exists():
        issues.append(("error", "anatomy-missing-meta", "_meta.yaml is missing"))
    if not (base / "_PROFILE.md").exists():
        issues.append(("warning", "anatomy-missing-profile", "_PROFILE.md is missing"))

    # Required quadrant dirs
    for q in QUADRANT_NAMES:
        qpath = base / q
        if not qpath.is_dir():
            issues.append(("warning", "anatomy-missing-quadrant", f"Missing quadrant: {q}"))

    # Required other dirs
    for d in ["_Theaters", "_Evidence", "_Synthesis"]:
        if not (base / d).is_dir():
            issues.append(("info", "anatomy-missing-dir", f"Missing directory: {d}"))

    return issues


def validate_holon_id_consistency(holon: Holon) -> list:
    """Check holon_id matches scale_code + type_code + slug."""
    issues = []
    expected = f"H.{holon.scale_code}.{holon.type_code}.{holon.slug}"
    if holon.holon_id and holon.holon_id != expected:
        issues.append(("error", "id-mismatch",
                      f"holon_id={holon.holon_id} but expected {expected} from fields"))
    return issues


def validate_repo() -> ValidationReport:
    """Full repository validation."""
    report = ValidationReport()
    seen_ids = {}

    for holon in discover_holons():
        rel = str(holon.relative_path)

        # Schema validation
        for sev, rule, msg in validate_meta(holon.meta, rel):
            report.add(sev, rel, rule, msg)

        # ID consistency
        for sev, rule, msg in validate_holon_id_consistency(holon):
            report.add(sev, rel, rule, msg)

        # Anatomy
        for sev, rule, msg in validate_holon_anatomy(holon):
            report.add(sev, rel, rule, msg)

        # Duplicate IDs
        if holon.holon_id:
            if holon.holon_id in seen_ids:
                report.add("error", rel, "id-duplicate",
                          f"holon_id {holon.holon_id} also at {seen_ids[holon.holon_id]}")
            else:
                seen_ids[holon.holon_id] = rel

    # Validate document frontmatter
    universe = find_repo_root() / "_UNIVERSE"
    if universe.exists():
        for md_file in universe.rglob("*.md"):
            if md_file.name.startswith("_") or md_file.name.startswith("."):
                meta, _ = parse_frontmatter(md_file)
                if meta:
                    rel_md = str(md_file.relative_to(find_repo_root()))
                    for sev, rule, msg in validate_doc_frontmatter(meta, rel_md):
                        report.add(sev, rel_md, rule, msg)

    return report
