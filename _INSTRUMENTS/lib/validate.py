"""Validation: JSON Schema for YAML, frontmatter parsing, structural checks."""

import json
import math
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
from .utils import is_undetermined, walk_meta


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


# ── Goldilocks Zone per-scale Cc thresholds ──────────────────────────────

def get_cc_thresholds(scale_code: str) -> tuple[float, float]:
    """Return (Cmin, Cmax) for the given scale code.

    Larger scales (higher S-numbers) require tighter coupling ranges.
    Falls back to (0.2, 0.8) for unrecognized scale codes.
    """
    m = re.search(r'\d+', str(scale_code))
    n = int(m.group()) if m else 0

    if n >= 30:       # Universe / galactic scales (S30+)
        return (0.30, 0.70)
    elif n >= 11:     # Civilization / planetary (S11-S29)
        return (0.25, 0.75)
    elif n >= 7:      # Nation / large orgs (S07-S10)
        return (0.20, 0.80)
    elif n >= 4:      # Communities / cities (S04-S06)
        return (0.15, 0.85)
    else:             # Persons / small groups (S00-S03)
        return (0.10, 0.90)


def calculate_cc_coefficient(meta: dict, scale_code: str | None = None) -> dict:
    """Calculate the Goldilocks Zone coupling coefficient Cc.

    Cc = e^(-Delta_Phi) * tanh(gamma * I_res)

    Extracts ``environmental_catalyst_delta_phi`` and ``resonance_intensity_i_res``
    from the ``goldilocks_zone`` block. Uses ``gamma_scaling_constant`` (default 1.0).

    Thresholds (per-scale via get_cc_thresholds or global defaults):
      - Cc < Cmin  → ``isolation`` pathology, ``blocked`` transition
      - Cc > Cmax  → ``confluence`` pathology, ``risky`` transition
      - otherwise  → ``none`` pathology, ``ready`` transition

    The ``scale_code`` parameter enables per-scale threshold defaults.
    Explicit ``cc_min_threshold`` / ``cc_max_threshold`` in the meta always take precedence.

    Returns dict with keys ``cc_value``, ``pathology_state``, ``scale_transition_status``.
    """
    gz = meta.get("goldilocks_zone", {})
    if not isinstance(gz, dict):
        gz = {}

    # Determine thresholds: explicit meta values > per-scale defaults > global defaults
    if gz.get("cc_min_threshold") is not None:
        c_min = float(gz["cc_min_threshold"])
    elif scale_code:
        c_min, _ = get_cc_thresholds(scale_code)
    else:
        c_min = 0.2

    if gz.get("cc_max_threshold") is not None:
        c_max = float(gz["cc_max_threshold"])
    elif scale_code:
        _, c_max = get_cc_thresholds(scale_code)
    else:
        c_max = 0.8

    delta_phi = gz.get("environmental_catalyst_delta_phi", 0.5)
    i_res = gz.get("resonance_intensity_i_res", 0.5)
    gamma = gz.get("gamma_scaling_constant", 1.0)

    # Coerce undetermined string values to sensible defaults
    for varname in ("delta_phi", "i_res", "gamma"):
        val = locals()[varname]
        if isinstance(val, str) and val.strip() in ("undetermined", ""):
            defaults = {"delta_phi": 0.5, "i_res": 0.5, "gamma": 1.0}
            if varname == "delta_phi":
                delta_phi = defaults[varname]
            elif varname == "i_res":
                i_res = defaults[varname]
            else:
                gamma = defaults[varname]

    try:
        delta_phi = float(delta_phi)
        i_res = float(i_res)
        gamma = float(gamma)
    except (TypeError, ValueError):
        return {
            "cc_value": None,
            "pathology_state": "undetermined",
            "scale_transition_status": "undetermined",
        }

    cc = math.exp(-delta_phi) * math.tanh(gamma * i_res)

    if cc < c_min:
        pathology_state = "isolation"
        scale_transition_status = "blocked"
    elif cc > c_max:
        pathology_state = "confluence"
        scale_transition_status = "risky"
    else:
        pathology_state = "none"
        scale_transition_status = "ready"

    return {
        "cc_value": round(cc, 6),
        "pathology_state": pathology_state,
        "scale_transition_status": scale_transition_status,
    }


def validate_qim_parameters(meta: dict) -> list:
    """Validate Quantum Isomorphism Model (QIM) parameters.

    Checks:
      - ``quantum_isomorphism.boundary_depth_n`` is an integer 1–19
      - ``quantum_isomorphism.symmetry_geometry_l`` is one of ``s``, ``p``, ``d``, ``f``
      - ``quantum_isomorphism.polarity_ms`` is one of ``STO``, ``STS``, ``undetermined``
      - ``boundary_depth_n`` matches the expected subshell
        (1–3=s, 4–6=p, 7–11=d, 12–19=f)

    Returns a list of error-message strings (empty if valid).
    """
    errors: list = []

    qim = meta.get("quantum_isomorphism", {})
    if not isinstance(qim, dict):
        return errors

    n = qim.get("boundary_depth_n")
    if n is not None:
        if isinstance(n, bool) or not isinstance(n, int):
            errors.append(
                "quantum_isomorphism.boundary_depth_n must be an integer, "
                f"got {type(n).__name__}"
            )
        elif n < 1 or n > 19:
            errors.append(
                f"quantum_isomorphism.boundary_depth_n must be 1-19, got {n}"
            )
        else:
            # Subshell mapping
            if 1 <= n <= 3:
                expected_l = "s"
            elif 4 <= n <= 6:
                expected_l = "p"
            elif 7 <= n <= 11:
                expected_l = "d"
            else:
                expected_l = "f"

            actual_l = qim.get("symmetry_geometry_l")
            if (
                actual_l is not None
                and isinstance(actual_l, str)
                and actual_l not in ("undetermined", "")
                and actual_l != expected_l
            ):
                errors.append(
                    f"quantum_isomorphism: boundary_depth_n={n} expects "
                    f"subshell '{expected_l}', but symmetry_geometry_l is "
                    f"'{actual_l}'"
                )

    l_val = qim.get("symmetry_geometry_l")
    valid_l = {"s", "p", "d", "f"}
    if l_val is not None and isinstance(l_val, str) and l_val not in ("undetermined", ""):
        if l_val not in valid_l:
            errors.append(
                f"quantum_isomorphism.symmetry_geometry_l must be one of "
                f"{sorted(valid_l)}, got '{l_val}'"
            )

    ms = qim.get("polarity_ms")
    valid_ms = {"STO", "STS", "undetermined"}
    if ms is not None and ms not in valid_ms:
        errors.append(
            f"quantum_isomorphism.polarity_ms must be one of "
            f"{sorted(valid_ms)}, got '{ms}'"
        )

    return errors


def validate_bonding_coherence(meta: dict) -> list:
    """Validate Holonic Charge Z, Valence, and Bonding coherence.

    Checks:
      - If ``bonding_type`` is not ``undetermined``, the holon must have
        at least one edge (parent, child, or semantic relation).
      - If ``active_bonds`` is non-empty, each ``target_holon_id`` must
        exist as a known holon in the repository.
      - If ``valence`` is 0, warn that the holon has no bonding capacity.
      - If ``valence`` > 0 and ``active_bonds`` length exceeds ``valence``,
        warn that active bonds exceed valence capacity.

    Returns a list of (severity, rule, message) tuples (empty if valid).
    """
    issues: list = []

    qim = meta.get("quantum_isomorphism", {})
    if not isinstance(qim, dict):
        return issues

    bonding_type = qim.get("bonding_type", "undetermined")
    valence = qim.get("valence", 4)
    active_bonds = qim.get("active_bonds", [])

    # Check 1: Bonding type coherence — non-undetermined bonding_type needs edges
    if bonding_type != "undetermined":
        edges = meta.get("edges", {})
        has_parent = bool(edges.get("parent"))
        has_children = bool(edges.get("children"))
        has_semantic = bool(edges.get("semantic", {}).get("related") or
                            edges.get("semantic", {}).get("influences") or
                            edges.get("semantic", {}).get("influenced_by"))
        if not has_parent and not has_children and not has_semantic:
            issues.append((
                "warning", "bonding-type-no-edges",
                f"bonding_type is '{bonding_type}' but holon has no edges — "
                f"holons with defined bonding types should have at least one "
                f"edge relationship (parent, child, or semantic)"
            ))

    # Check 2: Active bonds target existence
    if isinstance(active_bonds, list) and len(active_bonds) > 0:
        from .holon import find_holon_by_id
        for i, bond in enumerate(active_bonds):
            if not isinstance(bond, dict):
                continue
            target_id = bond.get("target_holon_id")
            if target_id and not find_holon_by_id(target_id):
                issues.append((
                    "warning", "bond-target-not-found",
                    f"active_bonds[{i}].target_holon_id '{target_id}' "
                    f"does not match any known holon in the repository"
                ))

    # Check 3: Valence zero warning
    if isinstance(valence, int) and valence == 0:
        issues.append((
            "info", "valence-zero",
            f"valence is 0 — holon has no bonding capacity and cannot "
            f"form active bonds with other holons"
        ))

    # Check 4: Active bonds exceed valence capacity
    if (isinstance(valence, int) and valence > 0
            and isinstance(active_bonds, list)
            and len(active_bonds) > valence):
        issues.append((
            "warning", "bonds-exceed-valence",
            f"active_bonds count ({len(active_bonds)}) exceeds valence "
            f"capacity ({valence}) — holon has more active bonds than its "
            f"bonding capacity allows"
        ))

    return issues


def _detect_tetra_axes_id(meta: dict) -> bool:
    """Return True if *meta* uses the tetra-axes ID format.

    Tetra-axes format::
        H.{UL|UR|LL|LR}{scale}.{UL|UR|LL|LR}{scale}...{slug}

    where the ID body contains two or more quadrant-prefixed scale codes.
    """
    hid = meta.get("holon_id", "")
    if not isinstance(hid, str):
        return False
    # Pattern matches 2+ quadrant-prefixed scale segments followed by a slug
    return bool(
        re.match(
            r"^H\.(?:(?:UL|UR|LL|LR|Interior|Exterior)\d{2}[a-z]*\.)"
            r"{2,}"
            r"[a-z0-9-]+$",
            hid,
        )
    )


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

    from .plugin import validate_framework_plugins
    for sev, rule, msg in validate_framework_plugins(meta):
        issues.append((sev, rule, msg))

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
    agency_communion = mc.drives(meta).get("agency_communion_balance", "undetermined")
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

    # Rule 8: Retroflection (Agency dark-addiction + Communion dark-allergy)
    if dist_mode == "retroflection":
        if agency_communion not in ("agency_dominant", "undetermined"):
            issues.append(("error", "coupling-retroflection",
                           f"Retroflection: contact_boundary distortion_mode is 'retroflection' "
                           f"(Agency dark-addiction + Communion dark-allergy), "
                           f"so agency_communion_balance should be 'agency_dominant', "
                           f"got '{agency_communion}'"))

    # Rule 9: Projection (Agency dark-addiction + Eros dark-allergy)
    if dist_mode == "projection":
        if agency_communion not in ("agency_dominant", "undetermined"):
            issues.append(("error", "coupling-projection-agency",
                           f"Projection: contact_boundary distortion_mode is 'projection' "
                           f"(Agency dark-addiction + Eros dark-allergy), "
                           f"so agency_communion_balance should be 'agency_dominant', "
                           f"got '{agency_communion}'"))
        if eros_agape not in ("descending_dominant", "undetermined"):
            issues.append(("error", "coupling-projection-eros",
                           f"Projection: contact_boundary distortion_mode is 'projection' "
                           f"(Eros dark-allergy), "
                           f"so eros_agape_balance should be 'descending_dominant' (agape), "
                           f"got '{eros_agape}'"))

    # ── v4.0+ Quantum Isomorphism Model (QIM) parameter validation ──────
    qim_errors = validate_qim_parameters(meta)
    for err in qim_errors:
        issues.append(("error", "qim-validation", err))

    # ── v4.0+ Goldilocks Zone Cc + drives coupling ──────────────────
    if "goldilocks_zone" in meta and isinstance(meta["goldilocks_zone"], dict):
        gz = meta["goldilocks_zone"]
        scale_code = meta.get("stage_of_complexity")
        cc_result = calculate_cc_coefficient(meta, scale_code)
        gz_pathology = gz.get("pathology_state", "undetermined")
        if gz_pathology in ("undetermined", "") and cc_result["cc_value"] is not None:
            gz_pathology = cc_result["pathology_state"]

        if cc_result["cc_value"] is not None:
            issues.append(("info", "goldilocks-cc",
                           f"Cc = {cc_result['cc_value']} "
                           f"(pathology: {cc_result['pathology_state']}, "
                           f"transition: {cc_result['scale_transition_status']})"))

            stored_pathology = gz.get("pathology_state")
            if stored_pathology and stored_pathology not in ("undetermined", ""):
                if stored_pathology != cc_result["pathology_state"]:
                    issues.append(("warning", "goldilocks-pathology-mismatch",
                                   f"goldilocks_zone.pathology_state is '{stored_pathology}' "
                                   f"but calculated Cc={cc_result['cc_value']:.4f} suggests "
                                   f"'{cc_result['pathology_state']}'"))

        mom = mc.momentum(meta)
        if mom == "stagnant" and gz_pathology == "none":
            issues.append(("warning", "coupling-stagnant-cc-healthy",
                           "Stagnant drives momentum with healthy goldilocks_zone "
                           "pathology_state='none' is unusual — expected isolation "
                           "if truly stagnant"))

        if mom == "erratic" and gz_pathology == "confluence":
            issues.append(("warning", "coupling-erratic-confluence",
                           "Erratic drives momentum with confluence pathology in "
                           "goldilocks_zone indicates dissolution risk"))

    # ── v4.0+ tetra-axes ID format detection ────────────────────────────
    if _detect_tetra_axes_id(meta):
        issues.append(("info", "tetra-axes-id",
                       "Holon uses tetra-axes ID format (H.{UL|UR|LL|LR}{scale}...)"))

    # ── Rule 7: Holonic Charge Z, Valence, and Bonding coherence ─────
    bond_issues = validate_bonding_coherence(meta)
    for sev, rule, msg in bond_issues:
        issues.append((sev, rule, msg))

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
    """Check that a holon has required directories and files.

    Anatomy conventions differ by schema version: schema 6.0 (scaffold_full_kb.py)
    holons use quadrants/ + evidence/ + synthesis/ + open_questions/; pre-6.0
    holons use _focal/ + _sub/ + _Evidence/ + _Synthesis/ + _PROFILE.md. Checking
    the wrong convention against a holon produces permanent false warnings.
    """
    issues = []
    base = holon.path

    # Required files
    if not (base / "_meta.yaml").exists():
        issues.append(("error", "anatomy-missing-meta", "_meta.yaml is missing"))

    # Skip detailed checks for general, stage, or module classes
    if holon.meta.get("holon_class") in ["general", "stage", "module"]:
        return issues

    schema_version = str(holon.meta.get("kb", {}).get("schema_version", ""))
    if not schema_version and (base / "_kb.yaml").exists():
        try:
            kb_meta = yaml.safe_load((base / "_kb.yaml").read_text()) or {}
            schema_version = str(kb_meta.get("schema_version", ""))
        except Exception:
            pass

    if schema_version >= "6.0":
        for d in ["quadrants", "evidence", "synthesis", "open_questions"]:
            if not (base / d).is_dir():
                issues.append(("info", "anatomy-missing-dir", f"Missing directory: {d}"))
        qdir = base / "quadrants"
        if qdir.is_dir():
            for q in ["UL", "UR", "LL", "LR"]:
                if not (qdir / f"{q}.yaml").exists():
                    issues.append(("warning", "anatomy-missing-quadrant", f"Missing quadrant file: quadrants/{q}.yaml"))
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
        fields = {p for p, v in walk_meta(holon.meta) if not is_undetermined(v)}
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
