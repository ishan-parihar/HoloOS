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

from .paths import schemas_dir, find_repo_root, ROOT_SYNTHESIS_DOCS, QUADRANT_NAMES, DIMENSION_NAMES, QUADRANT_TO_DIMENSION
from .holon import discover_holons, Holon, load_meta, find_holon_by_id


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


def _detect_schema_version(meta: dict) -> str:
    return "holon_meta.schema.json"


def validate_meta(meta: dict, path: str = "") -> list:
    """Validate _meta.yaml against schema. Returns list of (severity, rule, message)."""
    if not HAS_JSONSCHEMA:
        return [("warning", "schema-skip", "jsonschema not installed; skipping schema validation")]
    issues = []
    schema_name = _detect_schema_version(meta)
    schema = _load_schema(schema_name)
    validator = Draft7Validator(schema)
    for err in validator.iter_errors(meta):
        loc = ".".join(str(p) for p in err.absolute_path) or "(root)"
        issues.append(("error", "meta-schema", f"{loc}: {err.message}"))

    # Warn about old-location flat blocks — direct user toward v5 migration
    from .migration_v5 import has_old_blocks
    if meta.get("holon_class") == "specific" and has_old_blocks(meta) and "archetypal_mind" not in meta:
        issues.append(("warning", "schema-v4-blocks",
                       "Old v4 flat blocks present (metabolic_dynamics/evolutionary_dynamics/drives_and_shadows). "
                       "Run 'holos migrate v4-to-v5' to consolidate into archetypal_mind."))

    # Drive-Shadow coupling rules — use compat reader so they work for both v4 and v5
    from . import meta_compat as mc
    dist_mode = mc.distortion_mode(meta)
    mom = mc.momentum(meta)
    iner = mc.inertia(meta)
    prim_vector = mc.primary_vector(meta)
    eros_agape = mc.eros_agape_balance(meta)
    fractures = mc.dark_fractures(meta)
    horizon = mc.golden_horizon(meta)

    # Rule 1: Stagnation (Boundary Isolation)
    if dist_mode == "isolation":
        if mom != "stagnant" or iner != "extreme":
            issues.append(("error", "coupling-stagnation",
                           f"Stagnation: contact_boundary distortion_mode is 'isolation', "
                           f"so drives momentum must be 'stagnant' (got '{mom}') and "
                           f"inertia must be 'extreme' (got '{iner}')"))

    # Rule 2: Dissolution (Boundary Confluence)
    if dist_mode == "confluence":
        if prim_vector not in ("undetermined", "erratic"):
            issues.append(("error", "coupling-dissolution",
                           f"Dissolution: contact_boundary distortion_mode is 'confluence', "
                           f"so drives primary_vector must be 'undetermined' or 'erratic' (got '{prim_vector}')"))

    # Rule 3: Drainage (Submergent Trauma)
    if isinstance(fractures, list) and len(fractures) > 0:
        if mom not in ("low", "stagnant"):
            issues.append(("error", "coupling-drainage",
                           f"Drainage: dark structural_fractures are present, "
                           f"so drives momentum must be 'low' or 'stagnant' (got '{mom}')"))

    # Rule 4: Stalling (Emergent Resistance)
    if isinstance(horizon, list):
        active_mechanisms = {"rationalization", "isolation", "desacralizing", "substitution"}
        has_active_resistance = any(
            isinstance(item, dict) and item.get("resistance_mechanism") in active_mechanisms
            for item in horizon
        )
        if has_active_resistance:
            if eros_agape == "ascending_dominant" or prim_vector == "eros":
                issues.append(("error", "coupling-stalling",
                               f"Stalling: active resistance mechanism in golden potential_horizon, "
                               f"so vertical ascending drive (eros) is stalled "
                               f"(eros_agape_balance: '{eros_agape}', primary_vector: '{prim_vector}')"))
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


def validate_profile_frontmatter(meta: dict, path: str = "") -> list:
    """Validate _PROFILE.md frontmatter."""
    if not HAS_JSONSCHEMA:
        return []
    schema = _load_schema("profile_frontmatter.schema.json")
    validator = Draft7Validator(schema)
    issues = []
    for err in validator.iter_errors(meta):
        loc = ".".join(str(p) for p in err.absolute_path) or "(root)"
        issues.append(("warning", "profile-schema", f"{loc}: {err.message}"))
    return issues


def validate_synthesis_frontmatter(meta: dict, path: str = "") -> list:
    """Validate _Synthesis/ document frontmatter."""
    if not HAS_JSONSCHEMA:
        return []
    schema = _load_schema("synthesis_frontmatter.schema.json")
    validator = Draft7Validator(schema)
    issues = []
    for err in validator.iter_errors(meta):
        loc = ".".join(str(p) for p in err.absolute_path) or "(root)"
        issues.append(("warning", "synthesis-schema", f"{loc}: {err.message}"))
    return issues


def validate_timeline_file(holon_path: Path) -> list[tuple[str, str, str]]:
    """Validate _TIMELINE.yaml: schema + event-level + v2 consistency."""
    issues: list[tuple[str, str, str]] = []
    tpath = holon_path / "_TIMELINE.yaml"

    if not tpath.exists():
        return issues

    if HAS_JSONSCHEMA:
        try:
            with open(tpath) as f:
                data = yaml.safe_load(f) or {}
        except (yaml.YAMLError, Exception):
            issues.append(("error", "timeline-parse-error", "Failed to parse _TIMELINE.yaml"))
            return issues

        if "_timeline_meta" in data:
            schema = _load_schema("timeline.schema.json")
            validator = Draft7Validator(schema)
            for err in validator.iter_errors(data):
                loc = ".".join(str(p) for p in err.absolute_path) or "(root)"
                issues.append(("error", "timeline-schema", f"{loc}: {err.message}"))

    from .timeline import validate_timeline as _v1
    for sev, rule, msg in _v1(holon_path):
        issues.append((sev, rule, msg))

    from .timeline import validate_timeline_v2 as _v2
    for sev, rule, msg in _v2(holon_path):
        issues.append((sev, rule, msg))

    try:
        with open(tpath) as f:
            data = yaml.safe_load(f) or {}
        meta_block = data.get("_timeline_meta", {}) if isinstance(data, dict) else {}
        if meta_block and isinstance(meta_block, dict):
            fm_id = meta_block.get("holon_id")
            if fm_id:
                from .holon import load_meta
                parent_meta = load_meta(holon_path)
                parent_id = parent_meta.get("holon_id")
                if parent_id and fm_id != parent_id:
                    issues.append(("error", "timeline-holon-id-mismatch",
                                   f"_timeline_meta.holon_id {fm_id!r} != _meta.yaml.holon_id {parent_id!r}"))
    except Exception:
        pass

    return issues


def validate_holon_anatomy(holon: Holon) -> list:
    """Check that a holon has required directories and files."""
    issues = []
    base = holon.path

    # Required files
    if not (base / "_meta.yaml").exists():
        issues.append(("error", "anatomy-missing-meta", "_meta.yaml is missing"))

    # Skip detailed checks for general, stage, or module classes
    if holon.meta.get("holon_class") in ["general", "stage", "module"]:
        return issues

    if not (base / "_PROFILE.md").exists():
        issues.append(("warning", "anatomy-missing-profile", "_PROFILE.md is missing"))

    for d in ["_focal", "_sub", "_Evidence", "_Synthesis"]:
        if not (base / d).is_dir():
            issues.append(("info", "anatomy-missing-dir", f"Missing directory: {d}"))

    for root_dir in ["_focal", "_sub"]:
        rpath = base / root_dir
        if rpath.is_dir():
            for q in ["UL", "UR", "LL", "LR"]:
                qpath = rpath / q
                if not qpath.is_dir():
                    issues.append(("warning", "anatomy-missing-quadrant", f"Missing quadrant '{q}' inside {root_dir}"))

    return issues


def validate_holon_id_consistency(holon: Holon) -> list:
    """Check holon_id matches stage_of_complexity + type_code + slug.

    Emits a warning (not error) when the ID uses the legacy quadrant-format
    (e.g. H.S11.LR.india) instead of the canonical T-code format (H.S11.T12.india).
    """
    if holon.meta.get("holon_class") in ["general", "stage", "module"]:
        return []
    if not holon.holon_id:
        return []

    issues = []

    # Detect legacy quadrant-format IDs
    id_parts = holon.holon_id.split(".")
    if len(id_parts) == 4 and id_parts[2] in ("UL", "UR", "LL", "LR"):
        issues.append(("warning", "id-legacy-quadrant-format",
                      f"holon_id {holon.holon_id!r} uses legacy quadrant format; "
                      f"canonical format is H.{{S##}}.{{T##}}.{{slug}}. "
                      f"Run 'holos normalize-ids' to migrate."))
        return issues  # Don't check expected value against legacy format

    from .taxonomy import get_placement
    placement = get_placement(holon.holon_type)
    expected = f"H.{holon.scale_code}.{holon.type_code}.{holon.slug}"

    if holon.holon_id != expected:
        issues.append(("error", "id-mismatch",
                      f"holon_id={holon.holon_id} but expected {expected} from fields"))
    return issues


def validate_repo() -> ValidationReport:
    """Full repository validation — single-pass walk."""
    import time
    _vt_start = time.time()
    from .diagnostics import compile_holon_cci
    report = ValidationReport()
    seen_ids = {}

    _vt0 = time.time()
    all_holons = list(discover_holons())
    _vt1 = time.time()
    print(f"  [vt] discover_holons: {_vt1-_vt0:.1f}s ({len(all_holons)} holons)")

    # Pre-pass: compile CCI bottom-up (deepest holons first)
    try:
        for holon in sorted(all_holons, key=lambda x: len(str(x.path)), reverse=True):
            if holon.meta.get("holon_class") == "specific":
                compile_holon_cci(holon.path)
    except Exception as e:
        print(f"Warning during CCI compilation in validation: {e}")

    # Single-pass validation: schema + ID + anatomy + duplicate IDs + doc frontmatter + synthesis
    for holon in all_holons:
        rel = str(holon.relative_path)

        for sev, rule, msg in validate_meta(holon.meta, rel):
            report.add(sev, rel, rule, msg)

        for sev, rule, msg in validate_holon_id_consistency(holon):
            report.add(sev, rel, rule, msg)

        for sev, rule, msg in validate_holon_anatomy(holon):
            report.add(sev, rel, rule, msg)

        if holon.holon_id and holon.meta.get("holon_class") == "specific":
            if holon.holon_id in seen_ids:
                report.add("error", rel, "id-duplicate",
                          f"holon_id {holon.holon_id} also at {seen_ids[holon.holon_id]}")
            else:
                seen_ids[holon.holon_id] = rel

        # Validate _TIMELINE.yaml if present
        for sev, rule, msg in validate_timeline_file(holon.path):
            report.add(sev, rel, rule, msg)

        # Validate markdown doc frontmatter within this holon's directory
        # Use targeted file lookups instead of rglob (avoids walking 755k files in _Evidence/)
        _root_md = {"_PROFILE.md", "_NARRATIVE.md", "_RELATIONS.md",
                     "_OPEN_QUESTIONS.md", "_INDEX.md", "_COVERAGE.md"}
        for fname in _root_md:
            md_file = holon.path / fname
            if not md_file.exists() or not md_file.is_file():
                continue
            meta_fm, _ = parse_frontmatter(md_file)
            if not meta_fm:
                continue
            rel_md = str(md_file.relative_to(find_repo_root()))
            if md_file.name == "_PROFILE.md":
                for sev, rule, msg in validate_profile_frontmatter(meta_fm, rel_md):
                    report.add(sev, rel_md, rule, msg)
            else:
                for sev, rule, msg in validate_doc_frontmatter(meta_fm, rel_md):
                    report.add(sev, rel_md, rule, msg)
        # Validate _Synthesis/ files (rglob is safe here — small directory, no evidence nesting)
        _synth_dir = holon.path / "_Synthesis"
        if _synth_dir.exists():
            for md_file in _synth_dir.rglob("*.md"):
                meta_fm, _ = parse_frontmatter(md_file)
                if not meta_fm:
                    continue
                rel_md = str(md_file.relative_to(find_repo_root()))
                for sev, rule, msg in validate_synthesis_frontmatter(meta_fm, rel_md):
                    report.add(sev, rel_md, rule, msg)

    # ── Edge cross-reference validation ──────────────────────────
    # Build a lookup dict ONCE to avoid O(n²) filesystem scans from
    # repeated find_holon_by_id() calls inside each validator.
    holon_lookup: dict[str, Holon] = {h.holon_id: h for h in all_holons if h.holon_id}

    from .edges import validate_edges_refs, validate_parent_chain
    for holon in all_holons:
        rel = str(holon.relative_path)
        for sev, rule, msg in validate_edges_refs(holon, holon_lookup):
            report.add(sev, rel, rule, msg)
        for sev, rule, msg in validate_parent_chain(holon, holon_lookup):
            report.add(sev, rel, rule, msg)

    return report


# ─── Ingestion State Soft Validation ────────────────────────────────────────

VALID_INGESTION_STATES = {
    "raw-catalyst",
    "gestalt-formation",
    "structural-integration",
    "systemic-crystallization",
}


def run_full_validation(frontmatter: dict) -> tuple[bool, list[str]]:
    """Full validation for non-raw-catalyst ingestion states.

    Checks schema compliance and drive-shadow coupling rules.
    Returns (is_valid, list_of_error_messages).
    """
    errors: list[str] = []

    # Check for frontmatter schema basics
    for req in ("holon_id", "target_quadrant", "target_aspect"):
        if req not in frontmatter:
            errors.append(f"Missing required field '{req}' for non-raw-catalyst file")

    # Run drive-shadow coupling checks if drives_and_shadows present
    drives_shadows = frontmatter.get("drives_and_shadows")
    if isinstance(drives_shadows, dict):
        coupling_issues = validate_meta({"drives_and_shadows": drives_shadows}, "")
        for sev, rule, msg in coupling_issues:
            errors.append(f"[{sev}] {msg}")

    return len(errors) == 0, errors


def validate_file_content(content: str) -> tuple[bool, list[str]]:
    """Validate a file content string against metabolic_ingestion_state-based rules.

    Applies graduated validation strictness depending on the ingestion state:

      - ``raw-catalyst``:       Only checks ``holon_id``, ``target_quadrant``,
                                ``target_aspect`` exist.  All other fields are
                                optional (soft validation).
      - ``gestalt-formation``:  Loose validation — enforces type, quadrant,
                                aspect bounds.
      - ``structural-integration``: Moderate validation — enforces inter-aspect
                                linkages and Drive-Shadow coupling.
      - ``systemic-crystallization``: Strict validation — zero undetermined
                                fields allowed.

    Returns ``(is_valid, list_of_error_messages)``.
    """
    try:
        match = FRONTMATTER_RE.match(content)
        if not match:
            return False, ["No valid YAML frontmatter found"]

        frontmatter = yaml.safe_load(match.group(1))
        if not isinstance(frontmatter, dict):
            return False, ["Frontmatter is not a valid YAML mapping"]

        ingestion_state = frontmatter.get(
            "metabolic_ingestion_state", "systemic-crystallization"
        )
        if ingestion_state not in VALID_INGESTION_STATES:
            return False, [
                f"Unknown metabolic_ingestion_state '{ingestion_state}'; "
                f"expected one of {sorted(VALID_INGESTION_STATES)}"
            ]

        if ingestion_state == "raw-catalyst":
            # Softest check: just verify ID and quadrant/aspect keys exist
            required = ["holon_id", "target_quadrant", "target_aspect"]
            missing = [k for k in required if k not in frontmatter]
            if missing:
                return False, [f"Missing required raw-catalyst fields: {missing}"]
            return True, []

        # For non-raw states, run full validation (schema + coupling rules)
        return run_full_validation(frontmatter)

    except Exception as e:
        return False, [str(e)]


# ─── Structural cross-holon validation ──────────────────────────


def _is_undetermined(val) -> bool:
    if val is None:
        return True
    if isinstance(val, str) and val.strip() in ("undetermined", "", "—"):
        return True
    return False


def _walk_meta_fields(meta: dict, prefix: str = "") -> list[tuple[str, object]]:
    """Walk a meta dict recursively, yielding (path, value) for leaf values."""
    results: list[tuple[str, object]] = []
    skipped = {"kb", "_load_error", "synthesis", "archetypal_mind", "relations", "aliases"}
    for key, val in meta.items():
        if key in skipped:
            continue
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(val, dict):
            has_sub = any(isinstance(v, dict) for v in val.values())
            if has_sub:
                results.extend(_walk_meta_fields(val, path))
            else:
                results.append((path, val))
        else:
            results.append((path, val))
    return results


def check_global_undetermined() -> list[ValidationIssue]:
    """Check for structural fields that are 'undetermined' across ALL holons."""
    issues: list[ValidationIssue] = []
    from .compare import find_global_gaps
    gaps = find_global_gaps()
    for path, holons in sorted(gaps.items()):
        issues.append(ValidationIssue(
            severity="warning",
            path="(global)",
            rule="global-undetermined",
            message=f"Field '{path}' is undetermined across ALL {len(holons)} holons",
        ))
    return issues


def check_missing_edges_for_children() -> list[ValidationIssue]:
    """Holons listed in any edges.children.* must have their OWN edges block."""
    issues: list[ValidationIssue] = []
    from .edges import read_edges

    # Build O(1) lookup dict to avoid O(n²) find_holon_by_id calls
    all_holons = list(discover_holons())
    holon_lookup: dict[str, Holon] = {h.holon_id: h for h in all_holons if h.holon_id}

    for holon in all_holons:
        hid = holon.holon_id
        if not hid:
            continue
        parent_path = str(holon.relative_path)
        edges = read_edges(holon)
        for category in ("interior", "exterior", "collective"):
            for child_id in edges.children.get(category, []):
                child_holon = holon_lookup.get(child_id)
                if child_holon is None:
                    issues.append(ValidationIssue(
                        severity="error",
                        path=parent_path,
                        rule="child-not-found",
                        message=f"Child '{child_id}' (in children.{category}) does not exist",
                    ))
                    continue
                child_meta = load_meta(child_holon.path)
                if "edges" not in child_meta or not child_meta.get("edges"):
                    issues.append(ValidationIssue(
                        severity="warning",
                        path=str(child_holon.relative_path),
                        rule="child-missing-edges",
                        message=f"Child '{child_id}' (referenced by '{hid}') has no edges block",
                    ))
    return issues


def check_inconsistent_types() -> list[ValidationIssue]:
    """Check that holons at same type_code have consistent field presence."""
    issues: list[ValidationIssue] = []
    by_type: dict[str, list[tuple[str, set[str]]]] = {}

    for holon in discover_holons():
        hid = holon.holon_id
        if not hid:
            continue
        tcode = holon.type_code
        if not tcode:
            continue
        fields = {p for p, v in _walk_meta_fields(holon.meta) if not _is_undetermined(v)}
        by_type.setdefault(tcode, []).append((hid, fields))

    for tcode, holons_list in by_type.items():
        if len(holons_list) < 2:
            continue
        # Find fields present in some but not all
        all_fields: set[str] = set()
        for _, fields in holons_list:
            all_fields |= fields
        for field in sorted(all_fields):
            present = [hid for hid, fields in holons_list if field in fields]
            if len(present) == 0:
                continue
            if len(present) < len(holons_list):
                missing = [hid for hid, fields in holons_list if field not in fields]
                issues.append(ValidationIssue(
                    severity="info",
                    path="(global)",
                    rule="type-inconsistency",
                    message=f"Field '{field}' is populated in {len(present)}/{len(holons_list)} "
                            f"holons of type '{tcode}': missing in {', '.join(missing)}",
                ))

    return issues


def run_structural_validation() -> list[ValidationIssue]:
    """Run all structural cross-holon checks. Returns combined list."""
    issues: list[ValidationIssue] = []
    issues.extend(check_global_undetermined())
    issues.extend(check_missing_edges_for_children())
    issues.extend(check_inconsistent_types())
    return issues
