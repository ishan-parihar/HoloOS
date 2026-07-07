"""Holon discovery, metadata loading, ID derivation."""

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, Optional

import yaml

from .paths import (
    find_repo_root,
    vault_dir,
    SKIP_DIRS,
    QUADRANT_NAMES,
    DIMENSION_NAMES,
    QUADRANT_TO_DIMENSION,
    DIMENSION_QUADRANTS,
)
from .paths import archetype_state_path, holon_archetype_dir
from .taxonomy import is_valid_scale, is_valid_type


# S-codes (S00 to S80) for organizational scale classifications
_S_CODES = r"S\d{2}[a-z]*"
HOLON_ID_PATTERN = re.compile(
    rf"^H\.({_S_CODES})\.((UL|UR|LL|LR)|T\d{{2}})\.[a-z0-9-]+$"
)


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
        """Organizational scale (S-code, e.g. S11). Reads stage_of_complexity field."""
        return self.meta.get("stage_of_complexity", self.meta.get("scale_code", ""))

    @property
    def cog_stage(self) -> str:
        """Developmental center-of-gravity (L-code, e.g. L4). Distinct from scale_code."""
        return self.meta.get("center_of_gravity_stage", "")

    @property
    def primary_axis(self) -> str:
        """Primary developmental axis for this holon.

        Reads from stage.primary_axis (v5 multi-axis format) if present,
        otherwise infers from holon_type via taxonomy.
        """
        stage_field = self.meta.get("stage")
        if isinstance(stage_field, dict):
            return stage_field.get("primary_axis") or self._infer_axis()
        return self._infer_axis()

    def _infer_axis(self) -> str:
        from .taxonomy import axis_for
        return axis_for(self.holon_type)

    @property
    def center_of_gravity(self) -> list[str]:
        """Center-of-gravity stage codes (single or multi-peak) from v5 stage field."""
        stage_field = self.meta.get("stage")
        if isinstance(stage_field, dict):
            cog = stage_field.get("center_of_gravity", [])
            if isinstance(cog, list):
                return cog
            if isinstance(cog, str):
                return [cog]
        # Fallback: old-style string or cog_stage property
        cog_old = self.cog_stage
        return [cog_old] if cog_old else []

    @property
    def type_code(self) -> str:
        if "type_code" in self.meta:
            return self.meta["type_code"]
        htype = self.holon_type
        if htype:
            from .taxonomy import type_to_code
            return type_to_code(htype)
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
        """Return the canonical parent from the new ``edges.parent`` field (preferred)
        or fall back to the old ``relations.vertical.canonical_parent``."""
        edges = self.meta.get("edges", {}) or {}
        if edges.get("parent"):
            return edges["parent"]
        return self.meta.get("relations", {}).get("vertical", {}).get("canonical_parent")

    @property
    def edges_data(self) -> dict:
        """Return the full ``edges`` block, or empty dict if absent."""
        return self.meta.get("edges", {}) or {}

    @property
    def temporal_data(self) -> dict:
        """Return the full ``temporal`` block, or empty dict if absent."""
        return self.meta.get("temporal", {}) or {}

    @property
    def edge_parent(self) -> Optional[str]:
        """Convenience: the single parent from edges block."""
        return self.edges_data.get("parent") or None

    @property
    def edge_children(self) -> dict[str, list[str]]:
        """Convenience: children grouped by type (interior, exterior, collective)."""
        return self.edges_data.get("children", {}) or {}

    @property
    def edge_subjects(self) -> list[str]:
        """Precomputed list of all related holon_ids (for O(1) graph queries)."""
        return self.edges_data.get("subjects", []) or []

    @property
    def timeline_present(self) -> bool:
        """Whether a _TIMELINE.yaml exists for this holon."""
        return bool(self.temporal_data.get("timeline_present", False))

    @property
    def current_era(self) -> Optional[str]:
        """Current era/epoch label (from temporal block)."""
        return self.temporal_data.get("current_era") or None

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
    root = root or vault_dir()
    if not root.exists():
        return
    for meta_file in root.rglob("_meta.yaml"):
        if any(part in SKIP_DIRS for part in meta_file.parts):
            continue
        meta = load_meta(meta_file.parent)
        holon_class = meta.get("holon_class", "")
        if holon_class in ("module", "stage"):
            continue
        yield Holon(path=meta_file.parent, meta=meta)


def find_holon_by_id(holon_id: str) -> Optional[Holon]:
    for holon in discover_holons():
        if holon.holon_id == holon_id:
            return holon
    return None


def derive_holon_id(scale_code: str, type_code: str, slug: str, quadrant: Optional[str] = None) -> str:
    if not is_valid_scale(scale_code):
        raise ValueError(f"Invalid scale_code: {scale_code}")
    # Canonical grammar: H.{S##}.{T##}.{slug} — quadrant arg kept for compatibility but not used
    id_part = type_code
    if not is_valid_type(type_code) and not re.match(r"^T\d{2}$", id_part):
        raise ValueError(f"Invalid type_code: {id_part}")
    slug_clean = slug.lower().replace("_", "-").replace(" ", "-")
    if not re.match(r"^[a-z0-9-]+$", slug_clean):
        raise ValueError(f"Invalid slug: {slug}")
    return f"H.{scale_code}.{id_part}.{slug_clean}"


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


def write_meta_with_provenance(holon_path: Path, meta: dict, *, agent: str,
                                 action: str, target: str,
                                 status: Optional[str] = None, **extra) -> None:
    """Write _meta.yaml AND emit a provenance event to _kb_events.jsonl.

    Phase 0 fix: wire kb.append_event into semantic write paths. Use this for
    writes that change the holon's ontological state (attractor field, edges,
    bridges, metabolic state, synthesis status). Do NOT use for bulk migrations
    or low-level reformatting — those should call write_meta directly.

    Parameters
    ----------
    holon_path : path to the holon directory
    meta       : the full meta dict to write
    agent      : name of the agent/tool making the change (e.g. "holos-cli", "claude-opus")
    action     : short verb describing the change (e.g. "attractor-field-computed")
    target     : the meta field/path affected (e.g. "attractor_field", "edges.bridges")
    status     : optional status string (e.g. the new synthesis_status)
    **extra    : additional provenance fields (e.g. pi=0.61, choice_flag="graduated")
    """
    write_meta(holon_path, meta)
    # Import here to avoid circular import (kb imports from holon indirectly)
    from .kb import append_event
    append_event(holon_path, agent=agent, action=action, target=target,
                 status=status, **extra)


def compute_canonical_path(holon_path: Path) -> str:
    try:
        return str(holon_path.relative_to(find_repo_root()))
    except ValueError:
        return str(holon_path)


# ─── ID normalization ───────────────────────────────────────────

LEGACY_QUADRANTS = {"UL", "UR", "LL", "LR"}


def normalize_holon_id(holon: Holon, dry_run: bool = False) -> tuple[bool, str]:
    """Check if holon_id uses legacy quadrant format and migrate to T-code format.

    Returns (changed, message) where message is the new ID if changed,
    or a reason if unchanged.
    """
    if not holon.holon_id:
        return False, "no holon_id"
    parts = holon.holon_id.split(".")
    if len(parts) != 4 or parts[2] not in LEGACY_QUADRANTS:
        return False, "already canonical"

    tcode = holon.type_code
    if not tcode:
        return False, f"cannot determine type_code for holon_type={holon.holon_type!r}"

    new_id = f"H.{parts[1]}.{tcode}.{parts[3]}"
    if not dry_run:
        meta = load_meta(holon.path)
        meta["holon_id"] = new_id
        write_meta(holon.path, meta)
    return True, new_id


def normalize_all_holon_ids(dry_run: bool = False) -> list[dict]:
    """Iterate all holons and normalize any legacy quadrant-format IDs.

    Args:
        dry_run: If True, return what *would* change without writing.

    Returns:
        List of change records: {old_id, new_id, path, status}
    """
    changes: list[dict] = []
    for holon in discover_holons():
        old_id = holon.holon_id
        changed, message = normalize_holon_id(holon, dry_run=dry_run)
        if changed:
            changes.append({
                "old_id": old_id,
                "new_id": message,
                "path": str(holon.relative_path),
                "status": "would_change" if dry_run else "changed",
            })
    return changes


# ─── Archetype State File Support ──────────────────────────────

# The 8 canonical archetype roles that have state files
ARCHETYPE_STATE_ROLES = [
    "matrix", "potentiator", "catalyst", "experience",
    "significator", "transformation", "great_way", "choice",
]

# Archetype state field keys (the symmetric drive model fields)
ARCHETYPE_STATE_FIELDS = ["role", "polarity", "dimension", "state",
                          "drives", "shadows", "currencies", "boundaries"]


@dataclass
class ArchetypeState:
    """Complete state for a single archetype role within a holon.

    Attributes:
        name: Archetype name (e.g. ``matrix``).
        role: Functional role label (e.g. ``"M"``).
        polarity: Polarity label (e.g. ``"positive"``, ``"negative"``).
        dimension: Dimension label (e.g. ``"Interior"``, ``"Exterior"``).
        state: Current state string (e.g. ``"clarified"``, ``"open"``).
        drives: Four-drive balance: {eros, agape, agency, communion}.
        shadows: Shadow references for this archetype.
        currencies: Currency flows through this archetype.
        boundaries: Boundary configuration for this archetype.
    """

    name: str = ""
    role: str = ""
    polarity: str = "undetermined"
    dimension: str = "undetermined"
    state: str = "undetermined"
    drives: dict = field(default_factory=lambda: {
        "eros": 0.5, "agape": 0.5, "agency": 0.5, "communion": 0.5,
    })
    shadows: dict = field(default_factory=dict)
    currencies: dict = field(default_factory=dict)
    boundaries: dict = field(default_factory=dict)


def discover_archetype_states(holon_path: Path) -> list[str]:
    """Scan for ``*_state.yaml`` files in a holon directory.

    Args:
        holon_path: Path to the holon directory.

    Returns:
        Sorted list of archetype role names that have state files.
    """
    found: list[str] = []
    if not holon_path.is_dir():
        return found
    for p in sorted(holon_path.glob("*_state.yaml")):
        name = p.stem.replace("_state", "")
        if name:
            found.append(name)
    return found

def _extract_state_label(data: dict) -> str:
    """Extract a simple state label from archetype data (schema 6.0 compatible).

    Schema 6.0 uses nested state dicts. We look for:
    1. ``state_label`` (explicit label added by scaffold 6.0+)
    2. ``state`` as a string (schema 4.0 compat)
    3. ``state`` as a dict (fallback: first numeric-efficiency key → state name)
    """
    # Explicit label from scaffold
    if "state_label" in data:
        return str(data["state_label"])
    state = data.get("state", "undetermined")
    if isinstance(state, str):
        return state
    if isinstance(state, dict):
        # Try common efficiency keys to derive state name
        if "consolidation_efficiency" in state:
            eff = state["consolidation_efficiency"]
            if eff >= 0.7:
                return "clarified"
            return "conditioned"
        if "conductance_efficiency" in state:
            eff = state["conductance_efficiency"]
            if eff >= 0.7:
                return "open"
            if eff >= 0.4:
                return "partial"
            return "blocked"
        if "generation_rate" in state:
            return "active"
    return "undetermined"

def _extract_drive_values(drives: dict) -> dict:
    """Extract simple numeric drive values from schema 6.0 nested drive dicts.

    Schema 6.0 wraps each drive as ``{value: float, function: str, metric: str}``.
    Schema 4.0 had plain floats. This normalizes both to ``{name: float}``.
    """
    result = {}
    for name, v in drives.items():
        if isinstance(v, dict) and "value" in v:
            result[name] = v["value"]
        elif isinstance(v, (int, float)):
            result[name] = v
        else:
            result[name] = 0.5
    return result

def load_archetype_state(holon_path: Path, archetype_name: str) -> ArchetypeState | None:
    """Load a single archetype state from ``{name}_state.yaml``.

    Args:
        holon_path: Path to the holon directory.
        archetype_name: Archetype name (e.g. ``matrix``).

    Returns:
        Populated ``ArchetypeState`` or ``None`` if the file is missing.
    """
    path = archetype_state_path(holon_path, archetype_name)
    if not path.exists():
        return None
    try:
        with open(path) as f:
            data = yaml.safe_load(f) or {}
        return ArchetypeState(
            name=archetype_name,
            role=data.get("role", ""),
            polarity=data.get("polarity", "undetermined"),
            dimension=data.get("dimension", "undetermined"),
            state=_extract_state_label(data),
            drives=_extract_drive_values(data.get("drives", {})),
            shadows=data.get("shadows", {}),
            currencies=data.get("currencies", {}),
            boundaries=data.get("boundaries", {}),
        )
    except (yaml.YAMLError, TypeError, ValueError):
        return None


def load_all_archetype_states(holon_path: Path) -> dict[str, ArchetypeState]:
    """Load all available archetype state files for a holon.

    Args:
        holon_path: Path to the holon directory.

    Returns:
        Dict mapping archetype name → ArchetypeState.
    """
    states = {}
    for name in discover_archetype_states(holon_path):
        s = load_archetype_state(holon_path, name)
        if s is not None:
            states[name] = s
    return states


def compute_drives_from_reservoirs(
    m_state: ArchetypeState,
    p_state: ArchetypeState,
) -> dict[str, float]:
    """Compute the four canonical drive scores from Matrix and Potentiator states.

    Uses the symmetrical drive model formulas:

    - **Eros (G_z)**:
      ``G_z = 100 · (A_z/100 · C_z/100 · B_H · B_V) ^ {1/4}``

    - **Agency (P_z)**:
      ``P_z = 100 · ∇Ψ · cos(θ)`` where ``∇Ψ = |P-M|/(P+M+ε)``

    - **Communion (A_z)**:
      ``A_z = 100 · exp(-|ln(Ω_A)|)`` where ``Ω_A = M·η_M/(|C|+ε)``

    - **Agape (C_z)**:
      ``C_z = 100 · exp(-|ln(σ_C)|)`` where ``σ_C = P·η_P/(|E|+ε)``

    Args:
        m_state: Matrix archetype state.
        p_state: Potentiator archetype state.

    Returns:
        Dict with keys ``eros``, ``agape``, ``agency``, ``communion``.
    """
    import math
    epsilon = 1e-6

    _STATE_MAP = {
        "undetermined": 50.0,
        "hijacked": 10.0,
        "conditioned": 25.0,
        "clarified": 75.0,
        "blocked": 15.0,
        "partial": 50.0,
        "open": 90.0,
        "dissolved": 95.0,
        # Experience states (schema 6.0)
        "latent": 20.0,
        "emergent": 35.0,
        "active": 55.0,
        "integrated": 70.0,
        "reflective": 80.0,
        "transpersonal": 88.0,
        "unitive": 95.0,
    }

    M = _STATE_MAP.get(m_state.state, 50.0)
    P = _STATE_MAP.get(p_state.state, 50.0)
    C = 50.0
    E = 50.0

    # Support both schema 4.0 (horizontal/vertical) and 6.0 (permeability) boundary formats
    B_H = 1.0
    B_V = 1.0
    if m_state.boundaries:
        B_H = m_state.boundaries.get("horizontal",
               m_state.boundaries.get("permeability", 1.0))
    if p_state.boundaries:
        B_V = p_state.boundaries.get("vertical",
               p_state.boundaries.get("permeability", 1.0))

    eta_M = m_state.drives.get("agency", 1.0) if m_state.drives else 1.0
    eta_P = p_state.drives.get("agency", 1.0) if p_state.drives else 1.0

    # Agency (P_z): gradient of potential
    grad_psi = abs(P - M) / (P + M + epsilon)
    theta = 0.0
    P_z = 100.0 * grad_psi * math.cos(theta)

    # Communion (A_z): Matrix efficiency
    omega_A = (M * eta_M) / (abs(C) + epsilon)
    A_z = 100.0 * math.exp(-abs(math.log(max(omega_A, epsilon))))

    # Agape (C_z): Potentiator efficiency
    sigma_C = (P * eta_P) / (abs(E) + epsilon)
    C_z = 100.0 * math.exp(-abs(math.log(max(sigma_C, epsilon))))

    # Eros (G_z): geometric mean of all factors
    raw = (A_z / 100.0) * (C_z / 100.0) * B_H * B_V
    raw = max(raw, epsilon)
    G_z = 100.0 * (raw ** 0.25)

    def _clamp(v: float) -> float:
        return max(0.0, min(100.0, v))

    return {
        "eros": round(_clamp(G_z), 1),
        "agape": round(_clamp(C_z), 1),
        "agency": round(_clamp(P_z), 1),
        "communion": round(_clamp(A_z), 1),
    }
