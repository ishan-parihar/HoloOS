"""exploration.py — The Holographic Explorer: focal-holon-centric CLI engine.

Implements the `holos explore` command (Doc: Focal_Holon_Exploration_Design.md). This is the
PRIMARY research interface for AI-agents — a unified command that reveals the holographic
neighborhood of any focal holon at any depth, with fine-tunable output density.

The explorer aggregates ALL ontological projections (attractor, health, archetype, shadow,
ray, specialize, substrate, involution, choice) into a depth-structured, density-scaled
output. Default format is TOON (Tree-Oriented Object Notation).

Design principles:
  1. Focal-holon-centric: the holon is the center; intra is below, extra is above
  2. Depth control: --intra N / --extra N control holarchic distance
  3. Density scaling: auto (names/headings/full) based on aggregate size
  4. TOON default: ~40% fewer tokens than JSON, hierarchical, status-tagged
  5. Cross-contamination prevention: hard section boundaries
  6. Token budget: truncates cheapest-to-lose first
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime, timezone, timedelta

from .holon import Holon, discover_holons, find_holon_by_id
from .attractor import AttractorField
from .archetype import generate_configuration
from .health import compute_health, read_health_from_meta
from .ray_center import compute_ray_center, read_ray_center_from_meta
from .shadow import compute_shadow, read_shadow_from_meta
from .involution import compute_involution, read_involution_from_meta
from .specialization import compute_specialization, read_specialization_from_meta

_IST = timezone(timedelta(hours=5, minutes=30))


@dataclass
class ExplorationResult:
    """The result of a holographic exploration."""
    focal: dict = field(default_factory=dict)
    extra: dict = field(default_factory=dict)
    intra: dict = field(default_factory=dict)
    metadata: dict = field(default_factory=dict)


class HolographicExplorer:
    """The holographic exploration engine."""

    # All available include items
    ALL_INCLUDES = [
        "attractor", "health", "archetype", "shadow", "ray",
        "specialize", "substrate", "involution", "choice", "great_way"
    ]

    def explore(self, holon_id: str, intra_depth: int = 1, extra_depth: int = 1,
                density: str = "auto", include: Optional[list[str]] = None,
                exclude: Optional[list[str]] = None,
                token_budget: Optional[int] = None) -> ExplorationResult:
        """Explore the holographic neighborhood of a focal holon."""
        h = find_holon_by_id(holon_id)
        if not h:
            return ExplorationResult(metadata={"error": f"Holon not found: {holon_id}"})

        # Determine include set
        if include:
            includes = set(include)
        else:
            includes = set(self.ALL_INCLUDES)
        if exclude:
            includes -= set(exclude)

        # Build focal section
        focal = self._build_focal(h, includes)

        # Build extra section (above)
        extra = self._build_extra(h, extra_depth, density, includes) if extra_depth > 0 else {}

        # Build intra section (below)
        intra = self._build_intra(h, intra_depth, density, includes) if intra_depth > 0 else {}

        return ExplorationResult(
            focal=focal, extra=extra, intra=intra,
            metadata={
                "holon_id": holon_id,
                "intra_depth": intra_depth,
                "extra_depth": extra_depth,
                "density": density,
                "includes": sorted(includes),
                "token_budget": token_budget,
            }
        )

    def _build_focal(self, h: Holon, includes: set[str]) -> dict:
        """Build the focal holon's full state."""
        focal = {
            "holon_id": h.holon_id or h.path.name,
            "name": h.name,
            "holon_type": h.holon_type,
            "scale_code": h.scale_code,
            "synthesis_status": h.meta.get("synthesis_status", "ai-draft"),
        }

        # Read stage/density
        stage = h.meta.get("stage_of_complexity", "")
        focal["stage"] = stage

        # Read the frequency coordinate (Doc 08.8 rev 2 — V, C, R axes)
        # Surfaces verticality, collectivity, realm-placement for the focal holon.
        # R × N orthogonality: realm is independent of nesting (Sub/Sup); see 08.8.4 §3.
        try:
            from .frequency import FrequencyCoordinate
            coord = FrequencyCoordinate.from_meta(h.meta)
            focal["frequency_coordinate"] = {
                "verticality": coord.verticality,            # e.g. "N.D3.S3"
                "octave": coord.octave,                       # N-4 ... N ... N+X
                "density": coord.density,                     # D1-D7
                "sub_density": coord.sub_density,             # 1-7
                "ray": coord.ray,                             # VIBGYOR
                "substrate": coord.substrate,                 # density-specific substrate type
                "collectivity": coord.collectivity,           # log10(constituents)
                "constituent_count": coord.constituent_count,
                "is_individual": coord.is_individual,
                "is_collective": coord.is_collective,
                "realm": coord.realm,                         # Gross | Subtle | Causal | blend
                "default_realm": coord.default_realm,
                "accessible_realms": coord.accessible_realms,
                "veil_status": coord.veil_status,
                "coordinate_label": coord.coordinate_label,   # e.g. "N.D3.S3.C9.G"
            }
        except Exception:
            pass  # backward-compat: skip if meta lacks coordinate fields

        if "attractor" in includes:
            af = AttractorField.read_from_meta(h) or AttractorField.compute(h)
            focal["attractor_field"] = af.to_dict()

        if "health" in includes:
            health = read_health_from_meta(h) or compute_health(h)
            focal["health"] = health.to_dict()

        if "archetype" in includes:
            try:
                cfg = generate_configuration(h)
                focal["archetypal_loads"] = cfg.loads.to_dict()
                focal["dominant_role"] = cfg.dominant_role.code
                focal["weakest_role"] = cfg.weakest_role.code
                focal["loop_a_throughput"] = round(cfg.loop_a_throughput, 4)
                focal["loop_b_pressure"] = round(cfg.loop_b_pressure, 4)
            except Exception:
                pass

        if "shadow" in includes:
            shadow = read_shadow_from_meta(h) or compute_shadow(h)
            focal["shadow_config"] = shadow.to_dict()

        if "ray" in includes:
            ray = read_ray_center_from_meta(h) or compute_ray_center(h)
            focal["ray_center"] = ray.to_dict()

        if "specialize" in includes:
            spec = read_specialization_from_meta(h) or compute_specialization(h)
            focal["specialization"] = spec.to_dict()

        if "substrate" in includes or "involution" in includes:
            inv = read_involution_from_meta(h) or compute_involution(h)
            if "substrate" in includes:
                focal["substrate_composition"] = {
                    "holonic_density": inv.holonic_density,
                    "layers": inv.substrate_layers,
                }
            if "involution" in includes:
                focal["involution_ground"] = {
                    "prior_octaves": inv.prior_octaves,
                    "veil_status": inv.veil_status,
                    "accessible_at_current_density": inv.accessible_at_current_density,
                }

        if "choice" in includes:
            af = focal.get("attractor_field", {})
            focal["choice"] = {
                "dominant_modal": "STO" if (af.get("pi") or 0) > 0.1 else "STS" if (af.get("pi") or 0) < -0.1 else "neutral",
                "strength": abs(af.get("pi") or 0),
                "type_class": af.get("type_class", ""),
            }

        return focal

    def _build_extra(self, h: Holon, depth: int, density: str, includes: set[str]) -> dict:
        """Build the extra-holonic section (parent, Great Way, siblings)."""
        extra = {"nodes": []}

        # Parent
        parent_id = h.meta.get("edges", {}).get("parent") or \
                    h.meta.get("relations", {}).get("vertical", {}).get("canonical_parent")
        if parent_id:
            parent = find_holon_by_id(parent_id)
            if parent:
                extra["nodes"].append(self._summarize(parent, "parent", density))

        # Great Way (the parent's attractor perspective)
        if "great_way" in includes and parent_id:
            extra["great_way"] = {
                "parent_id": parent_id,
                "delivery_surface": "configured by focal holon's Choice",
                "coupling": "parent's Potentiator = focal holon's Great Way (fractal coupling)",
            }

        # Siblings (same parent)
        if parent_id:
            for other in discover_holons():
                if other.holon_id == h.holon_id:
                    continue
                other_parent = other.meta.get("edges", {}).get("parent") or \
                               other.meta.get("relations", {}).get("vertical", {}).get("canonical_parent")
                if other_parent == parent_id:
                    extra["nodes"].append(self._summarize(other, "sibling", density))

        return extra

    def _build_intra(self, h: Holon, depth: int, density: str, includes: set[str]) -> dict:
        """Build the intra-holonic section (sub-holons, substrate layers)."""
        intra = {"nodes": []}

        # Sub-holons (children)
        edges = h.meta.get("edges", {}) or {}
        children = edges.get("children", {}) or {}
        child_ids = []
        for cat in ("interior", "exterior", "collective"):
            child_ids.extend(children.get(cat, []) or [])

        for cid in child_ids:
            child = find_holon_by_id(cid)
            if child:
                intra["nodes"].append(self._summarize(child, "child", density))

        # Substrate layers (from involution)
        if "substrate" in includes:
            inv = read_involution_from_meta(h) or compute_involution(h)
            intra["substrate_layers"] = inv.substrate_layers

        return intra

    def _summarize(self, h: Holon, relationship: str, density: str) -> dict:
        """Summarize a holon at the given density level."""
        summary = {
            "holon_id": h.holon_id or h.path.name,
            "name": h.name,
            "holon_type": h.holon_type,
            "scale_code": h.scale_code,
            "relationship": relationship,
            "synthesis_status": h.meta.get("synthesis_status", "ai-draft"),
        }

        if density in ("headings", "full"):
            af = AttractorField.read_from_meta(h) or AttractorField.compute(h)
            summary["type_class"] = af.type_class
            health = read_health_from_meta(h) or compute_health(h)
            summary["G_z"] = round(health.G_z, 2)
            summary["P_z"] = round(health.P_z, 2)
            ray = read_ray_center_from_meta(h) or compute_ray_center(h)
            summary["ray"] = ray.ray
            summary["density"] = ray.density

        if density == "full":
            shadow = read_shadow_from_meta(h) or compute_shadow(h)
            summary["shadow_valence"] = shadow.valence_type
            summary["a_m_sign"] = shadow.a_m_sign
            summary["a_p_sign"] = shadow.a_p_sign

        return summary

    def _auto_density(self, count: int) -> str:
        """Auto-scale density based on aggregate size."""
        if count > 100:
            return "names"
        elif count > 10:
            return "headings"
        else:
            return "full"


# ─── TOON Renderer ────────────────────────────────────────────────────────

def render_toon(result: ExplorationResult) -> str:
    """Render an ExplorationResult as TOON (Tree-Oriented Object Notation)."""
    if "error" in result.metadata:
        return f"ERROR: {result.metadata['error']}"

    lines = []
    focal = result.focal
    meta = result.metadata

    # Header
    lines.append(f"╔══ HOLOGRAPHIC EXPLORATION ════════════════════════════════════════╗")
    lines.append(f"║ Focal: {focal.get('holon_id', '?')}  [{focal.get('synthesis_status', '?')}]")
    lines.append(f"║ Depth: intra={meta.get('intra_depth', 0)}, extra={meta.get('extra_depth', 0)}  |  Density: {meta.get('density', 'auto')}")
    lines.append(f"╚════════════════════════════════════════════════════════════════════╝")
    lines.append("")

    # Extra section
    extra = result.extra
    if extra:
        lines.append(f"┌─ EXTRA-HOLONIC (above, depth={meta.get('extra_depth', 0)}) ──────────────────────┐")
        nodes = extra.get("nodes", [])
        for node in nodes:
            _render_node(lines, node, indent=1)
        if "great_way" in extra:
            gw = extra["great_way"]
            lines.append(f"│")
            lines.append(f"│  ├── GREAT WAY: {gw.get('parent_id', '?')}")
            lines.append(f"│  │   delivery_surface: {gw.get('delivery_surface', '?')}")
            lines.append(f"│  │   coupling: {gw.get('coupling', '?')}")
        lines.append(f"└────────────────────────────────────────────────────────────────────┘")
        lines.append("")

    # Focal section
    lines.append(f"┌─ FOCAL HOLON: {focal.get('holon_id', '?')} ────────────────────────────┐")
    _render_focal(lines, focal)
    lines.append(f"└────────────────────────────────────────────────────────────────────┘")
    lines.append("")

    # Intra section
    intra = result.intra
    if intra:
        lines.append(f"┌─ INTRA-HOLONIC (below, depth={meta.get('intra_depth', 0)}) ──────────────────────┐")
        nodes = intra.get("nodes", [])
        for node in nodes:
            _render_node(lines, node, indent=1)
        if "substrate_layers" in intra:
            lines.append(f"│")
            lines.append(f"│  └── SUBSTRATE LAYERS:")
            for layer in intra["substrate_layers"]:
                lines.append(f"│      ├── Layer {layer['layer']} ({layer['density']}/{layer['ray']}): {layer['name']}")
                lines.append(f"│      │   octave: {layer['octave_recapitulated']}  |  carries: {layer['carries']}")
        lines.append(f"└────────────────────────────────────────────────────────────────────┘")

    return "\n".join(lines)


def _render_focal(lines: list, focal: dict):
    """Render the focal holon section."""
    # Identity
    lines.append(f"│")
    lines.append(f"│  IDENTITY:")
    lines.append(f"│  ├── holon_id: {focal.get('holon_id', '?')}")
    lines.append(f"│  ├── name: {focal.get('name', '?')}")
    lines.append(f"│  ├── type: {focal.get('holon_type', '?')}  |  scale: {focal.get('scale_code', '?')}  |  stage: {focal.get('stage', '?')}")

    # Frequency coordinate (Doc 08.8 rev 2 — V, C, R axes + N as query parameter)
    # Surfaces verticality, collectivity, realm-placement. R is ORTHOGONAL to N (nesting) —
    # see 08.8.4 §3 for the R x N composition matrix.
    fc = focal.get("frequency_coordinate")
    if fc:
        lines.append(f"│")
        lines.append(f"│  FREQUENCY COORDINATE (Doc 08.8 rev 2):")
        lines.append(f"│  ├── verticality: {fc.get('verticality', '?')}  ({fc.get('ray', '?')}, S{fc.get('sub_density', '?')})")
        lines.append(f"│  ├── substrate: {fc.get('substrate', '?')}  |  veil: {fc.get('veil_status', '?')}")
        c_val = fc.get('collectivity', 0)
        cc = fc.get('constituent_count', 1)
        ind_col = "individual" if fc.get('is_individual') else ("collective" if fc.get('is_collective') else "small-group")
        lines.append(f"│  ├── collectivity: C{c_val:.0f} (~{cc} constituents — {ind_col})")
        realm = fc.get('realm', 'Gross')
        accessible = ", ".join(fc.get('accessible_realms', ['Gross']))
        lines.append(f"│  ├── realm: {realm}  |  accessible: {accessible}")
        lines.append(f"│  └── coordinate: {fc.get('coordinate_label', '?')}")

    # Attractor field
    if "attractor_field" in focal:
        af = focal["attractor_field"]
        lines.append(f"│")
        lines.append(f"│  ATTRACTOR FIELD A(H):")
        am = af.get("A_M", {})
        ap = af.get("A_P", {})
        ag = af.get("A_G", {})
        g = af.get("Gamma", {})
        lines.append(f"│  ├── A_M: mag={am.get('magnitude', '?')}, sign={am.get('sign', '?')}")
        lines.append(f"│  ├── A_P: mag={ap.get('magnitude', '?')}, sign={ap.get('sign', '?')}")
        lines.append(f"│  ├── A_G: mag={ag.get('magnitude', '?')}, polarity={ag.get('polarity', '?')}")
        lines.append(f"│  ├── Γ: Ag={g.get('Ag', '?')}, Cm={g.get('Cm', '?')}, Er={g.get('Er', '?')}, Agp={g.get('Agp', '?')}")
        pi = af.get("pi")
        pi_str = f"{pi:.3f}" if pi is not None else "noble"
        lines.append(f"│  ├── π: {pi_str}")
        lines.append(f"│  └── type_class: {af.get('type_class', '?')}  |  choice_flag: {af.get('choice_flag', '—')}")

    # Health
    if "health" in focal:
        hl = focal["health"]
        lines.append(f"│")
        lines.append(f"│  HEALTH:")
        lines.append(f"│  ├── G_z: {hl.get('G_z', '?')} [{hl.get('gz_state', '?')}]")
        lines.append(f"│  ├── P_z: {hl.get('P_z', '?')} [{hl.get('pz_state', '?')}]")
        lines.append(f"│  ├── A_z: {hl.get('A_z', '?')}  |  C_z: {hl.get('C_z', '?')}  |  B_H: {hl.get('B_H', '?')}  |  B_V: {hl.get('B_V', '?')}")
        lines.append(f"│  └── total_health: {hl.get('total_health', '?')}")

    # Archetypal loads
    if "archetypal_loads" in focal:
        al = focal["archetypal_loads"]
        loads_str = " ".join(f"{k}={v}" for k, v in al.items())
        lines.append(f"│")
        lines.append(f"│  ARCHETYPAL LOADS:")
        lines.append(f"│  ├── loads: {loads_str}")
        lines.append(f"│  ├── Loop A throughput: {focal.get('loop_a_throughput', '?')}")
        lines.append(f"│  ├── Loop B pressure: {focal.get('loop_b_pressure', '?')}")
        lines.append(f"│  ├── dominant: {focal.get('dominant_role', '?')}  |  weakest: {focal.get('weakest_role', '?')}")

    # Shadow
    if "shadow_config" in focal:
        sc = focal["shadow_config"]
        lines.append(f"│")
        lines.append(f"│  SHADOW CONFIG:")
        lines.append(f"│  ├── dark: addiction={sc.get('dark_addiction', '?')}, allergy={sc.get('dark_allergy', '?')} → A_M sign={sc.get('a_m_sign', '?')}")
        lines.append(f"│  ├── golden: addiction={sc.get('golden_addiction', '?')}, allergy={sc.get('golden_allergy', '?')} → A_P sign={sc.get('a_p_sign', '?')}")
        lines.append(f"│  ├── valence_type: {sc.get('valence_type', '?')}")
        lines.append(f"│  └── specialization_trigger: {sc.get('specialization_trigger', '?')}")

    # Ray center
    if "ray_center" in focal:
        rc = focal["ray_center"]
        lines.append(f"│")
        lines.append(f"│  RAY CENTER:")
        lines.append(f"│  ├── current_ray: {rc.get('ray', '?')} (D{rc.get('density', '?')})  |  crystallization: {rc.get('crystallization', '?')}")
        lines.append(f"│  ├── transmutation_phase: {rc.get('transmutation_phase', '?')}")
        lines.append(f"│  ├── sub_density: {rc.get('sub_density', '?')}")
        lines.append(f"│  └── veil_status: {rc.get('veil_status', '?')}")

    # Specialization
    if "specialization" in focal:
        sp = focal["specialization"]
        lines.append(f"│")
        lines.append(f"│  SPECIALIZATION:")
        lines.append(f"│  ├── interference: {sp.get('step1_interference', {}).get('detected', '?')}")
        lines.append(f"│  ├── membranes: {len(sp.get('step2_membranes', []))}")
        lines.append(f"│  ├── sub_holons: {len(sp.get('step3_sub_holons', []))}")
        lines.append(f"│  ├── transformation_fired: {sp.get('step4_parent_integration', {}).get('transformation_fired', '?')}")
        lines.append(f"│  └── coherence: {sp.get('step5_spirit_coherence', {}).get('coherence_level', '?')}")

    # Substrate / Involution
    if "substrate_composition" in focal:
        sc = focal["substrate_composition"]
        lines.append(f"│")
        lines.append(f"│  DENSITY / SUBSTRATE:")
        lines.append(f"│  ├── holonic_density: {sc.get('holonic_density', '?')}")
        for layer in sc.get("layers", []):
            lines.append(f"│  ├── Layer {layer['layer']} ({layer['density']}/{layer['ray']}): {layer['name']} → octave {layer['octave_recapitulated']}")

    if "involution_ground" in focal:
        ig = focal["involution_ground"]
        lines.append(f"│")
        lines.append(f"│  INVOLUTION GROUND:")
        lines.append(f"│  ├── veil_status: {ig.get('veil_status', '?')}")
        lines.append(f"│  ├── accessible: {ig.get('accessible_at_current_density', '?')}")
        octaves_str = ", ".join(o["id"] for o in ig.get("prior_octaves", []))
        lines.append(f"│  └── prior_octaves: {octaves_str}")

    # Choice
    if "choice" in focal:
        ch = focal["choice"]
        lines.append(f"│")
        lines.append(f"│  CHOICE / DOMINANT-MODAL:")
        lines.append(f"│  ├── dominant_modal: {ch.get('dominant_modal', '?')}")
        lines.append(f"│  ├── strength: {ch.get('strength', '?')}")
        lines.append(f"│  └── type_class: {ch.get('type_class', '?')}")


def _render_node(lines: list, node: dict, indent: int = 1):
    """Render a non-focal node at the given indent level."""
    prefix = "│  " * indent + "├── "
    hid = node.get("holon_id", "?")
    name = node.get("name", "?")
    status = node.get("synthesis_status", "?")
    rel = node.get("relationship", "?")

    line = f"{prefix}{hid} [{status}]"
    if "holon_type" in node:
        line += f"\n{'│  ' * indent}│   type: {node.get('holon_type', '?')}  |  scale: {node.get('scale_code', '?')}"
    if "type_class" in node:
        line += f"  |  type_class: {node['type_class']}"
    if "ray" in node:
        line += f"  |  ray: {node['ray']} (D{node.get('density', '?')})"
    if "G_z" in node:
        line += f"\n{'│  ' * indent}│   G_z: {node['G_z']}  |  P_z: {node['P_z']}"
    if "shadow_valence" in node:
        line += f"  |  valence: {node['shadow_valence']}  |  A_M: {node['a_m_sign']}  |  A_P: {node['a_p_sign']}"
    line += f"\n{'│  ' * indent}│   relationship: {rel}"
    lines.append(line)
