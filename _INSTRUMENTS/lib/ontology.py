"""Ontological position model — universal coordinate system for ALL holons.

Every holon occupies a position in 4-dimensional ontological space defined
by tetra_coordinates (UL, UR, LL, LR). From this position, ALL correct
defaults can be derived: density¹, ray, QIM shell, scale_code, center of
gravity stage, framework plugins, boundary depth n, etc.

The invariant VIBGYOR/QIM/II template (from scalar_fractal.yaml) provides
the fixed mappings from octave_level to density, ray, shell, etc. These
are the SAME at EVERY ontological depth — the template is universal.

Usage:
    pos = OntologicalPosition({"UL": "03", "UR": "03", "LL": "03", "LR": "03"},
                              octave_id="subtle", octave_level=5)
    pos.density       # 2 (Orange ray)
    pos.ray           # "orange"
    pos.qim_shell     # "2p"
    pos.coupling_mode # "triadic"
    pos.scale_code    # "S03"
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Optional


# ════════════════════════════════════════════════════════════════
# Invariant Level Maps (from scalar_fractal.yaml)
# These NEVER change — they are the universal structural template
# ════════════════════════════════════════════════════════════════

LEVEL_TO_DENSITY: dict[int, int] = {
    1: 1, 2: 1,
    3: 2, 4: 2, 5: 2,
    6: 3, 7: 3, 8: 3, 9: 3, 10: 3,
    11: 4, 12: 4, 13: 4,
    14: 5, 15: 5, 16: 5,
    17: 6, 18: 6,
    19: 7,
}

LEVEL_TO_RAY: dict[int, str] = {
    1: "red", 2: "red",
    3: "orange", 4: "orange", 5: "orange",
    6: "yellow", 7: "yellow", 8: "yellow", 9: "yellow", 10: "yellow",
    11: "green", 12: "green", 13: "green",
    14: "blue", 15: "blue", 16: "blue",
    17: "indigo", 18: "indigo",
    19: "violet",
}

LEVEL_TO_QIM: dict[int, dict] = {
    1: {"shell": 1, "subshell": "s"},  2: {"shell": 1, "subshell": "s"},
    3: {"shell": 2, "subshell": "s"},
    4: {"shell": 2, "subshell": "p"},  5: {"shell": 2, "subshell": "p"},
    6: {"shell": 3, "subshell": "s"},  7: {"shell": 3, "subshell": "s"},
    8: {"shell": 3, "subshell": "p"},  9: {"shell": 3, "subshell": "p"},
    10: {"shell": 3, "subshell": "p"},
    11: {"shell": 4, "subshell": "s"},
    12: {"shell": 4, "subshell": "p"}, 13: {"shell": 4, "subshell": "p"},
    14: {"shell": 5, "subshell": "s"},
    15: {"shell": 5, "subshell": "p"}, 16: {"shell": 5, "subshell": "p"},
    17: {"shell": 6, "subshell": "d"}, 18: {"shell": 6, "subshell": "d"},
    19: {"shell": 7, "subshell": "f"},
}

# Subshell coupling modes (from QIM theory)
SUBSHELL_COUPLING: dict[str, str] = {
    "s": "monadic",     # 1-orbital: single-point organizing, UL-pivot
    "p": "triadic",     # 3-orbital: temporal cycle, UR-pivot
    "d": "pentadic",    # 5-orbital: full operational set, LL-pivot
    "f": "heptadic",    # 7-orbital: resonance channels, LR-pivot
}

# QIM boundary depth range per subshell (FIXED from qim_subshells.yaml)
SUBSHELL_BOUNDARY_MAP: dict[str, list[int]] = {
    "s": [1, 3],   # Levels 1-3:  Shell 1-2s
    "p": [4, 8],   # Levels 4-8:  Shell 2-3p
    "d": [9, 14],  # Levels 9-14: Shell 3d-5d
    "f": [15, 19], # Levels 15-19: Shell 5f-7f
}

# Center of gravity stage per density (for Integral framework)
# Each density expresses a different C-o-G modality
DENSITY_TO_COG_STAGE: dict[int, str] = {
    1: "intentional",      # Red: nascent awareness/being
    2: "pluralistic",      # Orange: polarity/growth
    3: "individualistic",  # Yellow: self-consciousness/choice
    4: "pluralistic",      # Green: love/relation
    5: "integral",         # Blue: wisdom/system
    6: "transpersonal",    # Indigo: unity/transcendence
    7: "non-dual",         # Violet: gateway/completion
}


# ─── Ray-Tempered Archetype Templates (module-level constants) ──
ELEMENT_TEMPLATES: dict[str, dict[str, str]] = {
    "matrix": {
        "red":    "nascent ground state — pure potential before any determination",
        "orange": "polarized field — the first distinction between self and not-self",
        "yellow": "structured field — complex self-organization crystallizing through will",
        "green":  "loving field — communion-oriented consciousness opening to other",
        "blue":   "wise field — integrated systemic awareness in full coherence",
        "indigo": "unified field — transcendental non-duality as living presence",
        "violet": "complete field — the perfected ground, gateway to the next octave",
    },
    "potentiator": {
        "red":    "latent impulse toward expression — what could be from the void",
        "orange": "dynamic tension — the pull toward differentiation and relationship",
        "yellow": "diverse pathways — multiple organizational possibilities held in potential",
        "green":  "opening to other — relational potential awakening",
        "blue":   "deep order — systemic intelligence awaiting activation",
        "indigo": "transcendent horizon — beyond-current-structure beckoning",
        "violet": "total potential — all possibilities within the completed spectrum",
    },
    "catalyst": {
        "red":    "contact event — the first perturbation that stirs ground",
        "orange": "polarity encounter — difference that generates friction and growth",
        "yellow": "complex challenge — multi-faceted stimuli demanding organization",
        "green":  "relational catalyst — the other as mirror and teacher",
        "blue":   "pattern disruption — systemic tension demanding integration",
        "indigo": "transformative crisis — structure-dissolving for higher synthesis",
        "violet": "completion pressure — the pull to consummate and transcend",
    },
    "experience": {
        "red":    "raw impression — pre-reflective registration of contact",
        "orange": "differentiated response — the first processing of encounter",
        "yellow": "organized learning — structured integration of multiple inputs",
        "green":  "shared understanding — relational processing and mutual insight",
        "blue":   "systemic integration — wisdom crystallized from accumulated experience",
        "indigo": "transcendental insight — experience digested beyond form",
        "violet": "complete assimilation — experience fully integrated, nothing left over",
    },
    "significator": {
        "red":    "nascent self-impulse — the seed of identity before formation",
        "orange": "emergent identity — self defined through polarity and boundary",
        "yellow": "self-system — complex identity with multiple integrated facets",
        "green":  "relational self — identity formed through communion and care",
        "blue":   "integral self — wise identity encompassing all prior stages",
        "indigo": "transpersonal self — identity transcending the individual",
        "violet": "completed self — the self that has included and transcended all",
    },
    "transformation": {
        "red":    "primordial shift — the first movement from potential to actual",
        "orange": "polarity transition — crossing the boundary of identity",
        "yellow": "structural reorganization — fundamental re-patterning of being",
        "green":  "relational transformation — healing through love and connection",
        "blue":   "systemic reframing — integrating new wisdom into all levels",
        "indigo": "radical transcendence — dissolving the previous container entirely",
        "violet": "consummate shift — the final transformation into completion",
    },
    "great_way": {
        "red":    "primordial context — the ground within which being emerges",
        "orange": "polarized environment — the field of relationship and tension",
        "yellow": "structured macrocosm — systematic environment with nested levels",
        "green":  "communal field — the shared context of relational beings",
        "blue":   "integrated system — ordered cosmos with coherent law",
        "indigo": "unified container — the all-encompassing beyond-structure",
        "violet": "consummate environment — the completed context for all that is",
    },
    "choice": {
        "red":    "pre-choice — no differentiation, no selection possible",
        "orange": "proto-choice — first binary (approach/avoid) emerging",
        "yellow": "conscious choice — full will, self-aware selection between paths",
        "green":  "relational choice — decisions made in communion with others",
        "blue":   "integral choice — wise selection honoring all perspectives",
        "indigo": "transcendent choice — beyond duality, spontaneous right-action",
        "violet": "consummate choice — the final selection that completes the octave",
    },
}

# ─── Process Names (invariant across ALL octaves) ──────────────
# Each density follows the same creation-process arc
DENSITY_PROCESS_NAMES: dict[int, str] = {
    1: "Posit",           # Red: emergence, ground, first-being
    2: "Polarize",        # Orange: differentiation, polarity
    3: "Systematize",     # Yellow: structure, complexification
    4: "Relate",          # Green: relation, formalization
    5: "Crystallize",     # Blue: integration, crystallization
    6: "Synthesize",      # Indigo: transcendence, unity
    7: "Consummate",      # Violet: completion, gateway
}

# ─── Planetary Scale ↦ Organizational Scale mapping ────────────
# For ontological holons that have physical scale equivalents
UL_TO_ORG_SCALE: dict[int, str] = {
    -1: "S00",
    0: "S00",
    1: "S01",
    2: "S01",
    3: "S03",
    4: "S03",
    5: "S03",
    6: "S06",
    7: "S06",
    8: "S06",
    9: "S09",
    10: "S09",
    11: "S11",
    12: "S12",
    13: "S12",
    14: "S14",
    15: "S15",
    16: "S15",
    17: "S17",
    18: "S18",
    19: "S19",
}


@dataclass
class OntologicalPosition:
    """Universal position identifier in 4D ontological space.

    The tetra_coordinates (UL, UR, LL, LR) define WHERE in reality
    a holon exists. From this position, ALL correct defaults derive.

    Attributes:
        tetra_coordinates: Dict with keys UL/UR/LL/LR, values "XX" (two-digit int)
        octave_id: Which octave (causal, subtle, gross, etc.)
        octave_level: Position within octave (1-19), None if not octave-member
        scale_code: Auto-derived from tetra UL if not provided
    """

    tetra_coordinates: dict
    octave_id: Optional[str] = None
    octave_level: Optional[int] = None
    scale_code: Optional[str] = None

    def __post_init__(self):
        if self.scale_code is None:
            self.scale_code = self._derive_scale_code()

    # ── Coordinate Accessors ───────────────────────────────────

    def ul(self) -> int:
        return self._tetra_int("UL")

    def ur(self) -> int:
        return self._tetra_int("UR")

    def ll(self) -> int:
        return self._tetra_int("LL")

    def lr(self) -> int:
        return self._tetra_int("LR")

    def _tetra_int(self, key: str) -> int:
        v = self.tetra_coordinates.get(key, "00")
        try:
            return int(v)
        except (ValueError, TypeError):
            return 0

    def _derive_scale_code(self) -> str:
        """Derive S-code from tetra UL value."""
        ul = self.ul()
        if ul in UL_TO_ORG_SCALE:
            return UL_TO_ORG_SCALE[ul]
        if ul < 0:
            return "S00"
        if ul <= 80:
            return f"S{ul:02d}"
        return "S80"

    def is_pre_physical(self) -> bool:
        """True if this holon exists before/beyond the Gross octave."""
        return self.ul() <= 0 or self.octave_id in ("causal", "subtle")

    # ── Derived Ontological Properties ─────────────────────────

    @property
    def density(self) -> Optional[int]:
        if self.octave_level is None:
            return None
        return LEVEL_TO_DENSITY.get(self.octave_level)

    @property
    def ray(self) -> Optional[str]:
        if self.octave_level is None:
            return None
        return LEVEL_TO_RAY.get(self.octave_level)

    @property
    def qim(self) -> Optional[dict]:
        if self.octave_level is None:
            return None
        return LEVEL_TO_QIM.get(self.octave_level)

    @property
    def qim_shell_abbr(self) -> Optional[str]:
        """E.g. '1s', '2p', '3d', '7f'"""
        q = self.qim
        if q:
            return f"{q['shell']}{q['subshell']}"
        return None

    @property
    def coupling_mode(self) -> Optional[str]:
        """E.g. 'monadic', 'triadic', 'pentadic', 'heptadic'"""
        q = self.qim
        if q:
            return SUBSHELL_COUPLING.get(q["subshell"])
        return None

    @property
    def process_name(self) -> Optional[str]:
        """Invariant density process name (Posit → Consummate)."""
        d = self.density
        if d:
            return DENSITY_PROCESS_NAMES.get(d)
        return None

    # ── Default Derivation Methods ─────────────────────────────

    def derive_cog_stage(self) -> str:
        """Default center_of_gravity_stage from ontological position."""
        d = self.density
        if d:
            return DENSITY_TO_COG_STAGE.get(d, "undetermined")
        # Non-level positions derive from tetra magnitude
        ul = self.ul()
        if ul <= 0:
            return "non-dual"
        if ul <= 3:
            return "intentional"
        if ul <= 10:
            return "individualistic"
        if ul <= 16:
            return "integral"
        return "transpersonal"

    def derive_plugins(self) -> list[str]:
        """Default framework_plugins from ontological position.
        
        Pre-physical holons get [integral, primordial].
        Gross octave holons get [integral].
        """
        if self.is_pre_physical():
            return ["integral", "primordial"]
        return ["integral"]

    def derive_qim_boundary_depth(self) -> int:
        """QIM boundary depth n from position.
        
        For octave_level positions, n = level.
        For point positions, n = min(UL, 19).
        """
        if self.octave_level is not None:
            return self.octave_level
        ul = self.ul()
        if ul <= 0:
            return 1
        return min(ul, 19)

    def derive_qim_subsymmetry(self) -> str:
        """QIM symmetry geometry l from boundary depth."""
        bd = self.derive_qim_boundary_depth()
        for subshell, (lo, hi) in SUBSHELL_BOUNDARY_MAP.items():
            if lo <= bd <= hi:
                return subshell
        return "s"

    def derive_type_code(self) -> str:
        """Default type_code from position.
        
        Pre-gross holons use T00 (generic concept).
        Gross octave uses T20 (astronomical) at large scale,
        T45-T47 for biological, etc.
        """
        if self.is_pre_physical():
            return "T00"
        ul = self.ul()
        if ul >= 19:
            return "T20"  # Universe scale
        return "T00"

    def derive_holon_type(self) -> str:
        """Default holon_type from position."""
        if self.is_pre_physical():
            return "concept"
        return "civilization"

    # ════════════════════════════════════════════════════════════════
    # Full Meta Content Derivation
    # Each method generates position-derived content for its block.
    # ════════════════════════════════════════════════════════════════

    # ── Position-Derived State Values ────────────────────────────

    def _ray_temper(self) -> str:
        """Qualitative temper of the current ray position."""
        r = self.ray
        if r in ("red",):
            return "primordial"
        if r in ("orange",):
            return "dynamic"
        if r in ("yellow",):
            return "complex"
        if r in ("green",):
            return "loving"
        if r in ("blue",):
            return "wise"
        if r in ("indigo",):
            return "transcendent"
        if r in ("violet",):
            return "complete"
        return "undetermined"

    def _veil_status(self) -> str:
        """Veil of Forgetting status from octave position."""
        if self.octave_id in ("causal",):
            return "translucent"
        if self.octave_id in ("subtle",):
            return "thin"
        # Gross octave: veil status correlates with density
        d = self.density
        if d is None:
            return "heavy"
        if d <= 1:
            return "thin"
        if d == 2:
            return "emergent"
        if d == 3:
            return "heavy"
        if d == 4:
            return "softening"
        return "lifting"

    def _matrix_state(self) -> str:
        """Conscious will matrix state from position."""
        if self.octave_id in ("causal",):
            return "clarified"
        if self.octave_id in ("subtle",):
            return "clarified"
        # Gross octave
        d = self.density
        if d is None:
            return "undetermined"
        if d <= 1:
            return "primordial"
        if d == 2:
            return "awakening"
        if d >= 3 and d <= 4:
            return "unclear"
        return "clarified"

    def _catalyst_ingestion(self) -> str:
        """Catalyst ingestion rate character from position."""
        if self.is_pre_physical():
            return "optimal"
        d = self.density
        if d is None:
            return "undetermined"
        if d == 1:
            return "minimal"
        if d == 2:
            return "variable"
        if d == 3:
            return "high"
        if d >= 4:
            return "integrated"
        return "undetermined"

    def _processing_quality(self) -> str:
        if self.is_pre_physical():
            return "integrated"
        d = self.density
        if d is None:
            return "undetermined"
        if d <= 2:
            return "partial"
        if d == 3:
            return "developing"
        return "integrated"

    def _permeability_from_shell(self) -> str:
        """Contact boundary permeability from QIM shell."""
        q = self.qim
        if not q:
            return "undetermined"
        s = q["shell"]
        if s <= 1:
            return "porous"
        if s <= 2:
            return "permeable"
        if s <= 3:
            return "semi_permeable"
        if s <= 5:
            return "structured"
        return "healthy"

    def _distortion_from_subshel(self) -> str:
        """Default distortion mode from QIM subshell coupling."""
        q = self.qim
        if not q:
            return "undetermined"
        ss = q["subshell"]
        if ss == "s":
            return "isolation"
        if ss == "p":
            return "projection"
        if ss == "d":
            return "retroflection"
        return "confluence"

    def _crystallization_degree(self) -> str:
        """Self-pattern crystallization from ontological depth."""
        d = self.density
        if d is None:
            if self.is_pre_physical():
                return "high"
            return "undetermined"
        if d <= 2:
            return "low"
        if d == 3:
            return "medium"
        if d >= 4:
            return "high"
        return "undetermined"

    def _primary_drive_vector(self) -> str:
        """Primary drive vector from ray temper."""
        t = self._ray_temper()
        if t in ("primordial",):
            return "being"
        if t in ("dynamic",):
            return "eros"
        if t in ("complex", "loving"):
            return "agape"
        if t in ("wise",):
            return "sophia"
        if t in ("transcendent", "complete"):
            return "agape"
        return "undetermined"

    def _drive_momentum(self) -> str:
        """Drive momentum from ontological depth."""
        d = self.density
        if d is None:
            return "undetermined"
        if d <= 1:
            return "nascent"
        if d == 2:
            return "low"
        if d == 3:
            return "high"
        if d <= 5:
            return "moderate"
        return "stable"

    def _polarity_orientation(self) -> str:
        """Default teleological polarity."""
        if self.is_pre_physical():
            return "cooperative_integration"
        d = self.density
        if d is None:
            return "undetermined"
        if d <= 1:
            return "undifferentiated"
        if d <= 3:
            return "undetermined"
        if d >= 4:
            return "cooperative_integration"
        return "undetermined"

    def _shadow_density(self) -> list:
        """Submergent fracture shadows from density depth.
        
        Higher densities in Gross octave accumulate more shadow.
        Pre-physical holons have no shadow.
        """
        if self.is_pre_physical():
            return []
        d = self.density
        if d is None:
            return []
        if d <= 2:
            return []
        if d == 3:
            return ["identity-formation: shadow of unintegrated self-states"]
        if d == 4:
            return ["identity-formation: shadow of unintegrated self-states",
                    "relational-wounding: shadow of communion distorted"]
        if d == 5:
            return ["identity-formation: shadow of unintegrated self-states",
                    "relational-wounding: shadow of communion distorted",
                    "systemic-blindness: shadow of partial wisdom"]
        return ["identity-formation: shadow of unintegrated self-states",
                "relational-wounding: shadow of communion distorted",
                "systemic-blindness: shadow of partial wisdom",
                "transcendence-avoidance: shadow of completion resisted"]

    # ── Main Derivation Entry Point ──────────────────────────────

    def derive_full_meta(self, parent_id: str | None = None) -> dict:
        """Generate complete _meta.yaml content from ontological position.
        
        Every block (archetypal_mind, metabolic_dynamics, evolutionary_dynamics,
        drives_and_shadows, quantum_isomorphism, goldilocks_zone) gets
        position-derived content — NOT 'undetermined' placeholders.
        
        Args:
            parent_id: Optional parent holon ID for edges.parent
            
        Returns:
            dict suitable for merging into scaffold_holon() extra_meta
        """
        meta: dict = {
            "framework_plugins": self.derive_plugins(),
            "tetra_coordinates": dict(self.tetra_coordinates),
            "center_of_gravity_stage": self.derive_cog_stage(),
            "archetypal_mind": self._derive_archetypal_mind(),
            "metabolic_dynamics": self._derive_metabolic_dynamics(),
            "evolutionary_dynamics": self._derive_evolutionary_dynamics(parent_id),
            "drives_and_shadows": self._derive_drives_and_shadows(),
            "quantum_isomorphism": self._derive_quantum_isomorphism(),
            "goldilocks_zone": self._derive_goldilocks_zone(),
        }

        if self.octave_id and self.octave_level is not None:
            meta["octave_id"] = self.octave_id
            meta["octave_level"] = self.octave_level

        if parent_id:
            meta["edges"] = {"parent": parent_id}

        return meta

    # ── Block Derivers ───────────────────────────────────────────

    def _archetype_desc(self, element: str) -> str:
        """Generate ray-tempered archetype description."""
        templates = ELEMENT_TEMPLATES.get(element, {})
        r = self.ray or "red"
        desc = templates.get(r, templates.get("red", "undetermined"))
        oc = self.octave_id or "ontological"
        d = self.density or 1
        return f"At {oc} D{d}({r}), the {element} manifests as {desc}"

    def _derive_archetypal_mind(self) -> dict:
        ve = self._veil_status()
        ma_state = self._matrix_state()
        po_level = "open" if self.is_pre_physical() else "veiled"
        pr_qual = self._processing_quality()
        cry = self._crystallization_degree()
        dr_vec = self._primary_drive_vector()
        dr_mom = self._drive_momentum()

        return {
            "ground": {
                "veil_status": ve,
                "veil_penetration_events": [],
                "intelligent_infinity_orientation": {
                    "description": self._archetype_desc("matrix"),
                    "access_quality": po_level,
                },
            },
            "lesser_cycle": {
                "matrix": {"state": ma_state, "fill_level": 0.5, "clarification_history": []},
                "potentiator": {
                    "access_level": po_level,
                    "fill_level": 0.5,
                    "blocked_horizons": [],
                    "gateway_events": [],
                },
                "catalyst": {
                    "active_catalysts": [],
                    "ingestion_rate": self._catalyst_ingestion(),
                    "dominant_unfinished_business": "undetermined",
                },
                "experience": {
                    "processing_quality": pr_qual,
                    "deviation_events": [],
                    "integration_trajectory": "evolve_heal",
                },
                "contact_boundary": {
                    "permeability_state": self._permeability_from_shell(),
                    "distortion_mode": self._distortion_from_subshel(),
                    "dominant_unfinished_business": "undetermined",
                },
                "shadows": {
                    "dark": {
                        "structural_fractures": self._shadow_density(),
                        "addiction_concentrations": {},
                        "allergy_concentrations": {},
                    },
                    "golden": {
                        "potential_horizon": [],
                        "addiction_concentrations": {},
                        "allergy_concentrations": {},
                    },
                    "projection_ecology": {
                        "dark_targets": [],
                        "golden_targets": [],
                    },
                    "atman_project": {
                        "rationalization": {"active": False, "intensity": 0.0},
                        "isolation": {"active": False, "intensity": 0.0},
                        "desacralizing": {"active": False, "intensity": 0.0},
                        "substitution": {"active": False, "intensity": 0.0},
                    },
                    "jonah_complex": {"active": False},
                },
            },
            "greater_cycle": {
                "significator": {
                    "description": self._archetype_desc("significator"),
                    "crystallization_degree": cry,
                    "hierophant_phase": "stable",
                    "persistent_pattern_history": [],
                    "covenant_with_spirit": "",
                },
                "transformation": {
                    "current_phase": "pre",
                    "crucible_intensity": "low",
                    "transformation_history": [],
                },
                "great_way": {
                    "container_id": None,
                    "ambient_container_id": None,
                    "pestle": {
                        "political": {"alignment": "undetermined", "catalyst_intensity": 0.0},
                        "economic": {"alignment": "undetermined", "catalyst_intensity": 0.0},
                        "social": {"alignment": "undetermined", "catalyst_intensity": 0.0},
                        "technological": {"alignment": "undetermined", "catalyst_intensity": 0.0},
                        "legal": {"alignment": "undetermined", "catalyst_intensity": 0.0},
                        "environmental": {"alignment": "undetermined", "catalyst_intensity": 0.0},
                    },
                    "co_creation_partners": [],
                    "chariot_orientation": "cooperative",
                },
                "choice": {
                    "dominant_orientation": self._polarity_orientation(),
                    "crystallization_ratio": 0.0,
                    "polarity_lock_status": "open",
                },
            },
            "drives": {
                "primary_vector": dr_vec,
                "momentum": dr_mom,
                "inertia": "low",
                "eros_agape_balance": "balanced",
                "agency_communion_balance": "balanced",
                "distortion_factors": [],
                "quadrant_expressions": {
                    "UL": "undetermined",
                    "UR": "undetermined",
                    "LL": "undetermined",
                    "LR": "undetermined",
                },
            },
        }

    def _derive_metabolic_dynamics(self) -> dict:
        return {
            "conscious_will_matrix": self._matrix_state(),
            "latent_emergent_potential": "open" if self.is_pre_physical() else "blocked",
            "environmental_inputs": {
                "catalyst_ingestion_rate": self._catalyst_ingestion(),
                "processing_quality": self._processing_quality(),
                "integration_trajectory": "evolve_heal",
            },
            "contact_boundary": {
                "permeability_state": self._permeability_from_shell(),
                "distortion_mode": self._distortion_from_subshel(),
                "dominant_unfinished_business": "undetermined",
            },
        }

    def _derive_evolutionary_dynamics(self, parent_id: str | None = None) -> dict:
        cry = self._crystallization_degree()
        pol = self._polarity_orientation()
        ve = self._veil_status()
        return {
            "persistent_self_pattern": {
                "description": self._archetype_desc("significator"),
                "crystallization_degree": cry,
            },
            "structural_frame_change_status": {
                "transition_state": "stable",
                "crucible_intensity": "low",
            },
            "macro_environmental_container": {
                "parent_holon_id": parent_id or "undetermined",
                "pestle_alignment": {
                    "political": "undetermined",
                    "economic": "undetermined",
                    "social": "undetermined",
                    "technological": "undetermined",
                    "legal": "undetermined",
                    "environmental": "undetermined",
                },
            },
            "teleological_polarity": {
                "dominant_orientation": pol,
                "crystallization_ratio": 0.0,
            },
            "epistemological_veil_status": ve,
        }

    def _derive_drives_and_shadows(self) -> dict:
        dr_vec = self._primary_drive_vector()
        dr_mom = self._drive_momentum()
        shadows = self._shadow_density()

        return {
            "drives": {
                "primary_vector": dr_vec,
                "momentum": dr_mom,
                "inertia": "low",
                "eros_agape_balance": "balanced",
                "agency_communion_balance": "balanced",
                "distortion_factors": [],
            },
            "shadows": {
                "submergent_structural_fractures": shadows,
                "emergent_potential_horizon": [],
                "substitute_transcendence_mechanisms": [],
                "actualization_resistance": [],
                "projection_ecology": {
                    "dark_targets": [],
                    "golden_targets": [],
                },
                "quadrant_expressions": {
                    "UL": "undetermined",
                    "UR": "undetermined",
                    "LL": "undetermined",
                    "LR": "undetermined",
                },
            },
        }

    def _derive_quantum_isomorphism(self) -> dict:
        bd = self.derive_qim_boundary_depth()
        return {
            "boundary_depth_n": bd,
            "symmetry_geometry_l": self.derive_qim_subsymmetry(),
            "relational_alignment_ml": 0,
            "polarity_ms": "undetermined",
            "holonic_charge_z": 0,
            "valence": min(2 * bd * bd, 8),
            "bonding_type": "undetermined",
            "active_bonds": [],
        }

    def _derive_goldilocks_zone(self) -> dict:
        return {
            "contact_boundary_coupling_cc": 0.5,
            "environmental_catalyst_delta_phi": 0.5,
            "resonance_intensity_i_res": 0.5,
            "gamma_scaling_constant": 1.0,
            "coupling_threshold_min": 0.2,
            "coupling_threshold_max": 0.8,
            "pathology_state": "undetermined",
            "scale_transition_status": "stable",
        }

    # ── Display ────────────────────────────────────────────────

    def as_label(self) -> str:
        """Human-readable position label."""
        tc = self.tetra_coordinates
        parts = [
            f"({tc.get('UL','??')}, {tc.get('UR','??')}, {tc.get('LL','??')}, {tc.get('LR','??')})",
        ]
        if self.octave_id:
            parts.append(f"octave={self.octave_id}")
        if self.octave_level is not None:
            parts.append(f"L{self.octave_level}")
        if self.density:
            parts.append(f"D{self.density}({self.ray})")
        return " ".join(parts)

    def table_row(self) -> list:
        """Position data as table row: [ul, ur, ll, lr, oc, lv, D, ray, shell, mode]."""
        return [
            self.tetra_coordinates.get("UL", "??"),
            self.tetra_coordinates.get("UR", "??"),
            self.tetra_coordinates.get("LL", "??"),
            self.tetra_coordinates.get("LR", "??"),
            self.octave_id or "",
            str(self.octave_level or ""),
            str(self.density or ""),
            self.ray or "",
            self.qim_shell_abbr or "",
            self.coupling_mode or "",
        ]
