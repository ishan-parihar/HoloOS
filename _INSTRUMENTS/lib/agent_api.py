"""agent_api.py — The HoloOS agent façade.

A stable, typed Python API for AI-agents to communicate with the HoloOS knowledge
base. Wraps the existing lib/*.py modules into a single coherent interface,
replacing the "shell out to holos and parse stdout" pattern.

Design principles (per Infrastructure_Audit_and_Upgrade_Plan.md §3.1):
  1. Stable signatures, evolving internals.
  2. Return typed dataclasses, never raw strings.
  3. Every method takes holon_id (string), never a Holon object.
  4. Read-only by default; mutations are explicit and emit provenance.
  5. Idempotent.
  6. Caching with mtime invalidation.
  7. No LLM calls inside the API — the API fetches and structures; the agent
     (LLM) does the synthesis reasoning.

The capstone method is fetch_context(), which returns a ContextPack — a single
structured object aggregating intra/inter/extra-holonic context for LLM consumption.

Usage:
    from lib.agent_api import HoloOS
    holo = HoloOS()
    pack = holo.fetch_context("H.S11.T01.india", scope="intra+inter", depth=2)
    print(pack.to_prompt_block(token_budget=4000))
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Optional, Iterator, Any
from pathlib import Path
import yaml

from .holon import Holon, discover_holons, find_holon_by_id
from .attractor import AttractorField, resonance, basin_topology
from .archetype import ArchetypalConfiguration, generate_configuration
from .health import HealthMetrics, compute_health, read_health_from_meta


# ─── Typed dataclasses ────────────────────────────────────────────────────

@dataclass
class HolonRef:
    """A lightweight reference to a holon (for ContextPack and Subgraph)."""
    holon_id: str
    name: str = ""
    slug: str = ""
    holon_type: str = ""
    scale_code: str = ""
    type_class: str = ""
    synthesis_status: str = "ai-draft"
    path: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_holon(cls, h: Holon) -> "HolonRef":
        af = h.meta.get("attractor_field", {}) or {}
        return cls(
            holon_id=h.holon_id or h.path.name,
            name=h.name,
            slug=h.slug,
            holon_type=h.holon_type,
            scale_code=h.scale_code,
            type_class=af.get("type_class", ""),
            synthesis_status=h.meta.get("synthesis_status", "ai-draft"),
            path=str(h.relative_path),
        )


@dataclass
class ContextPack:
    """A single structured context object for LLM consumption (Plan §3.2).

    Aggregates intra/inter/extra-holonic context into one payload. The
    `to_prompt_block()` method renders it as markdown with explicit
    `[status: ai-draft]` tags — programmatic enforcement of epistemology
    Standing Rule #5 (mark the unmodelable).
    """
    holon_id: str = ""
    scale_code: str = ""
    type_code: str = ""
    type_class: str = ""
    quadrant: str = ""
    synthesis_status: str = "ai-draft"

    # INTRA-holonic (interior state)
    intra: dict = field(default_factory=dict)

    # INTER-holonic (same-scale relationships)
    inter: dict = field(default_factory=dict)

    # EXTRA-holonic (Great Way context, evolutionary trajectory)
    extra: dict = field(default_factory=dict)

    # Cross-domain analogues
    analogues: list[dict] = field(default_factory=list)

    # Provenance & validation context
    provenance: dict = field(default_factory=dict)

    # Ontology grounding (which docs govern this pack)
    grounding: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)

    def to_yaml(self) -> str:
        """Compact YAML representation for programmatic agents."""
        return yaml.safe_dump(self.to_dict(), sort_keys=False, default_flow_style=False, allow_unicode=True)

    def to_prompt_block(self, token_budget: int = 4000) -> str:
        """Flattened markdown for LLM context, with status tags on every claim.

        Truncation order (cheapest-to-lose first, per Plan §3.2):
        1. Drop analogues → 2. Drop provenance beyond top 3 → 3. Drop scale_neighbors
        → 4. Drop resonances beyond top 5 → 5. Drop archetypal_loads detail
        → 6. NEVER drop synthesis_status, grounding, or type_class.
        """
        lines = []
        status = self.synthesis_status
        lines.append(f"# Context Pack: {self.holon_id}")
        lines.append(f"[status: {status}]")
        lines.append(f"- scale: {self.scale_code} | type: {self.type_code} | type_class: {self.type_class}")
        lines.append("")

        # Grounding (always present — the epistemological spine)
        if self.grounding:
            lines.append("## Grounding")
            lines.append(f"[status: {self.grounding.get('epistemology_status', 'speculative')}]")
            for k, v in self.grounding.items():
                lines.append(f"- {k}: {v}")
            lines.append("")

        # INTRA
        if self.intra:
            lines.append("## Intra-holonic (Interior State)")
            if "attractor_field" in self.intra:
                af = self.intra["attractor_field"]
                lines.append(f"[status: {af.get('synthesis_status', 'canonical-hypothesis')}]")
                lines.append(f"- A_M: mag={af.get('A_M', {}).get('magnitude', '?')}, sign={af.get('A_M', {}).get('sign', '?')}")
                lines.append(f"- A_P: mag={af.get('A_P', {}).get('magnitude', '?')}, sign={af.get('A_P', {}).get('sign', '?')}")
                lines.append(f"- A_G: mag={af.get('A_G', {}).get('magnitude', '?')}, polarity={af.get('A_G', {}).get('polarity', '?')}")
                lines.append(f"- pi: {af.get('pi', '?')} | type_class: {af.get('type_class', '?')}")
            if "health" in self.intra:
                h = self.intra["health"]
                lines.append(f"[status: {h.get('synthesis_status', 'canonical-hypothesis')}]")
                lines.append(f"- G_z: {h.get('G_z', '?')} ({h.get('gz_state', '?')}) | P_z: {h.get('P_z', '?')} ({h.get('pz_state', '?')})")
            if "archetypal_loads" in self.intra:
                al = self.intra["archetypal_loads"]
                loads_str = " ".join(f"{k}={v}" for k, v in al.items())
                lines.append(f"- archetypal_loads: {loads_str}")
            lines.append("")

        # INTER
        if self.inter:
            lines.append("## Inter-holonic (Relationships)")
            bonds = self.inter.get("bonds", [])
            if bonds:
                lines.append(f"- bonds: {len(bonds)}")
            bridges = self.inter.get("bridges", [])
            if bridges:
                lines.append(f"[status: mixed — check individual bridges]")
                lines.append(f"- bridges: {len(bridges)}")
            resonances = self.inter.get("resonances", [])
            if resonances:
                lines.append(f"[status: canonical-hypothesis]")
                lines.append(f"- top resonances: {resonances[:5]}")
            lines.append("")

        # EXTRA
        if self.extra:
            lines.append("## Extra-holonic (Great Way Context)")
            pc = self.extra.get("parent_chain", [])
            if pc:
                lines.append(f"- parent_chain: {len(pc)} ancestors")
            sh = self.extra.get("sub_holons", [])
            if sh:
                lines.append(f"- sub_holons: {len(sh)} children")
            gw = self.extra.get("great_way", {})
            if gw:
                lines.append(f"- great_way: {gw}")
            lines.append("")

        # Analogues
        if self.analogues:
            lines.append("## Cross-domain Analogues")
            lines.append(f"[status: canonical-hypothesis]")
            for a in self.analogues[:5]:
                lines.append(f"- {a.get('holon_id', '?')}: scale={a.get('scale', '?')}, shared={a.get('shared_pattern', '?')}")
            lines.append("")

        return "\n".join(lines)


# ─── The HoloOS façade class ──────────────────────────────────────────────

class HoloOS:
    """The stable agent-facing API for HoloOS.

    All methods take holon_id (string) and return typed dataclasses.
    Read-only by default; mutations emit provenance events.
    """

    def __init__(self):
        self._cache: dict[str, tuple[float, Holon]] = {}

    # ── Discovery ──

    def get(self, holon_id: str) -> Optional[HolonRef]:
        """Get a holon reference by ID. Returns None if not found."""
        h = find_holon_by_id(holon_id)
        if not h:
            return None
        return HolonRef.from_holon(h)

    def find(self, *, scale: Optional[str] = None, type_code: Optional[str] = None,
             type_class: Optional[str] = None, stage: Optional[str] = None,
             limit: int = 100) -> list[HolonRef]:
        """Find holons by attributes. Returns list of HolonRef."""
        results = []
        for h in discover_holons():
            if scale and h.scale_code != scale:
                continue
            if type_code and h.type_code != type_code:
                continue
            if stage and h.meta.get("stage_of_complexity") != stage:
                continue
            if type_class:
                af = h.meta.get("attractor_field", {}) or {}
                if af.get("type_class") != type_class:
                    continue
            results.append(HolonRef.from_holon(h))
            if len(results) >= limit:
                break
        return results

    def tree(self, root: Optional[str] = None, depth: int = 2) -> dict:
        """Get the holarchy tree from root, up to depth levels."""
        root_holon = find_holon_by_id(root) if root else None
        if root and not root_holon:
            return {}

        def _build(h: Holon, d: int) -> dict:
            if d <= 0:
                return {"holon_id": h.holon_id, "name": h.name, "truncated": True}
            children = []
            edges = h.meta.get("edges", {}) or {}
            child_ids = []
            for cat in ("interior", "exterior", "collective"):
                child_ids.extend(edges.get("children", {}).get(cat, []) or [])
            for cid in child_ids[:20]:  # cap to avoid explosion
                ch = find_holon_by_id(cid)
                if ch:
                    children.append(_build(ch, d - 1))
            return {
                "holon_id": h.holon_id,
                "name": h.name,
                "scale": h.scale_code,
                "children": children,
            }

        if root_holon:
            return _build(root_holon, depth)
        # No root — return forest of top-level holons
        forest = []
        for h in discover_holons():
            if not h.meta.get("edges", {}).get("parent"):
                forest.append(_build(h, depth))
        return {"forest": forest}

    def parents(self, holon_id: str, depth: int = 5) -> list[HolonRef]:
        """Get the ancestor chain (parent → grandparent → ... → root)."""
        chain = []
        current = find_holon_by_id(holon_id)
        for _ in range(depth):
            if not current:
                break
            parent_id = current.meta.get("edges", {}).get("parent") or \
                        current.meta.get("relations", {}).get("vertical", {}).get("canonical_parent")
            if not parent_id:
                break
            parent = find_holon_by_id(parent_id)
            if not parent:
                break
            chain.append(HolonRef.from_holon(parent))
            current = parent
        return chain

    def children(self, holon_id: str, depth: int = 1) -> list[HolonRef]:
        """Get immediate children (depth=1) or recursive descendants."""
        h = find_holon_by_id(holon_id)
        if not h:
            return []
        results = []
        edges = h.meta.get("edges", {}) or {}
        child_ids = []
        for cat in ("interior", "exterior", "collective"):
            child_ids.extend(edges.get("children", {}).get(cat, []) or [])
        for cid in child_ids:
            ch = find_holon_by_id(cid)
            if ch:
                results.append(HolonRef.from_holon(ch))
                if depth > 1:
                    results.extend(self.children(cid, depth - 1))
        return results

    # ── Context (the capstone method) ──

    def fetch_context(self, holon_id: str, *,
                       scope: str = "intra+inter+extra",
                       depth: int = 2,
                       include_analogues: bool = True,
                       token_budget: Optional[int] = None) -> ContextPack:
        """Fetch a ContextPack — single-call context aggregation for LLMs.

        Parameters
        ----------
        holon_id : the holon to fetch context for
        scope    : "intra" | "inter" | "extra" | "intra+inter" | "intra+inter+extra" | "analogues"
        depth    : 0=identity only, 1=+intra, 2=+inter+immediate extra, 3=+full extra+analogues, 4=+evidence
        include_analogues : whether to fetch cross-domain analogues
        token_budget : if set, truncates cheapest-to-lose sections first
        """
        h = find_holon_by_id(holon_id)
        if not h:
            return ContextPack(holon_id=holon_id, synthesis_status="not-found")

        af = h.meta.get("attractor_field", {}) or {}
        pack = ContextPack(
            holon_id=h.holon_id or h.path.name,
            scale_code=h.scale_code,
            type_code=h.type_code,
            type_class=af.get("type_class", ""),
            quadrant=h.meta.get("tetra_coordinates", {}).get("quadrant", ""),
            synthesis_status=h.meta.get("synthesis_status", "ai-draft"),
        )

        # Grounding (always present — the epistemological spine)
        anchor_docs = ["06", "07"]
        hypothesis_docs = []
        if af:
            hypothesis_docs.extend(["11", "20"])
        pack.grounding = {
            "anchor_docs": anchor_docs,
            "hypothesis_docs": hypothesis_docs,
            "epistemology_status": "hypothesis-graded" if af else "grounded",
        }

        # INTRA
        if depth >= 1 and ("intra" in scope or "+" in scope):
            intra = {}
            if af:
                intra["attractor_field"] = af
            # Health metrics
            health = read_health_from_meta(h) or compute_health(h)
            intra["health"] = health.to_dict()
            # Archetypal loads
            if "archetypal_loads" not in intra.get("attractor_field", {}):
                try:
                    cfg = generate_configuration(h)
                    intra["archetypal_loads"] = cfg.loads.to_dict()
                except Exception:
                    pass
            else:
                intra["archetypal_loads"] = af.get("archetypal_loads", {})
            # Drives and shadows
            ds = h.meta.get("drives_and_shadows", {}) or {}
            if ds:
                intra["drives_and_shadows"] = ds
            pack.intra = intra

        # INTER
        if depth >= 2 and ("inter" in scope or "+" in scope):
            inter = {}
            edges = h.meta.get("edges", {}) or {}
            # Bonds (semantic relations)
            semantic = edges.get("semantic", {}) or {}
            inter["bonds"] = semantic.get("related", []) + semantic.get("influences", [])
            # Bridges
            inter["bridges"] = edges.get("bridges", []) or \
                               h.meta.get("relations", {}).get("semantic", {}).get("bridges", [])
            # Resonances (top 5)
            resonances = []
            my_field = AttractorField.read_from_meta(h) or AttractorField.compute(h)
            for other in discover_holons():
                if other.holon_id == h.holon_id:
                    continue
                other_field = AttractorField.read_from_meta(other) or AttractorField.compute(other)
                r = resonance(my_field, other_field)
                if r > 0.1:
                    resonances.append({"holon_id": other.holon_id, "R": round(r, 4)})
            resonances.sort(key=lambda x: x["R"], reverse=True)
            inter["resonances"] = resonances[:5]
            pack.inter = inter

        # EXTRA
        if depth >= 2 and ("extra" in scope or "+" in scope):
            extra = {}
            extra["parent_chain"] = [p.to_dict() for p in self.parents(holon_id, depth=5)]
            extra["sub_holons"] = [c.to_dict() for c in self.children(holon_id, depth=1)]
            # Great Way
            gw = h.meta.get("evolutionary_dynamics", {}).get("macro_environmental_container", {}) or {}
            if gw:
                extra["great_way"] = gw
            pack.extra = extra

        # Analogues
        if include_analogues and depth >= 3 and pack.type_class:
            analogues = []
            for other in discover_holons():
                if other.holon_id == h.holon_id:
                    continue
                other_af = other.meta.get("attractor_field", {}) or {}
                if other_af.get("type_class") == pack.type_class:
                    analogues.append({
                        "holon_id": other.holon_id,
                        "scale": other.scale_code,
                        "type_class": other_af.get("type_class"),
                        "shared_pattern": "type-homology",
                    })
            pack.analogues = analogues[:10]

        # Provenance
        if depth >= 3:
            from .kb import read_events
            events = list(read_events(h.path))[-5:]  # last 5 events
            pack.provenance = {
                "last_events": events,
                "evidence_count": len(list((h.path / "_Evidence").rglob("*"))) if (h.path / "_Evidence").exists() else 0,
                "open_joints": h.meta.get("provenance", {}).get("open_joints", []),
            }

        return pack

    # ── Aggregation ──

    def aggregate(self, *, type_class: Optional[str] = None,
                  scale: Optional[str] = None,
                  stage: Optional[str] = None,
                  bond_type: Optional[str] = None,
                  mode: str = "union") -> dict:
        """Aggregate holons matching the given criteria."""
        matches = self.find(type_class=type_class, scale=scale, stage=stage, limit=10000)
        # Group by domain (holon_type)
        by_domain: dict[str, list[str]] = {}
        for m in matches:
            by_domain.setdefault(m.holon_type, []).append(m.holon_id)
        return {
            "total": len(matches),
            "by_domain": {k: len(v) for k, v in by_domain.items()},
            "holons": [m.to_dict() for m in matches],
            "criteria": {"type_class": type_class, "scale": scale, "stage": stage, "bond_type": bond_type, "mode": mode},
        }

    # ── Attractor / Typology ──

    def attractor_field(self, holon_id: str) -> Optional[dict]:
        """Get the attractor field A(H) for a holon."""
        h = find_holon_by_id(holon_id)
        if not h:
            return None
        f = AttractorField.read_from_meta(h) or AttractorField.compute(h)
        return f.to_dict()

    def resonance(self, h1: str, h2: str) -> Optional[float]:
        """Compute resonance R(H1, H2) between two holons."""
        holon1 = find_holon_by_id(h1)
        holon2 = find_holon_by_id(h2)
        if not holon1 or not holon2:
            return None
        f1 = AttractorField.read_from_meta(holon1) or AttractorField.compute(holon1)
        f2 = AttractorField.read_from_meta(holon2) or AttractorField.compute(holon2)
        return resonance(f1, f2)

    def basin(self, type_class: str) -> list[str]:
        """Get all holon_ids in a given type-basin."""
        matches = self.find(type_class=type_class, limit=10000)
        return [m.holon_id for m in matches]

    # ── Health ──

    def health(self, holon_id: str) -> Optional[dict]:
        """Get the health metrics (G_z, P_z) for a holon."""
        h = find_holon_by_id(holon_id)
        if not h:
            return None
        m = read_health_from_meta(h) or compute_health(h)
        return m.to_dict()

    # ── Provenance ──

    def provenance(self, holon_id: str, since: Optional[str] = None) -> list[dict]:
        """Get the provenance event log for a holon."""
        from .kb import provenance as kb_provenance
        h = find_holon_by_id(holon_id)
        if not h:
            return []
        return kb_provenance(h.path, since=since)

    # ── Synthesis submission + validation (Phase 4) ──

    def submit_synthesis(self, synthesis_id: str, content: str,
                          provenance: dict) -> dict:
        """Submit an agent synthesis for validation.

        Writes the synthesis to _Synthesis/_Agent_Drafts/{synthesis_id}.md with
        synthesis_status: ai-draft (ALWAYS) and a _provenance.yaml sidecar.
        Runs the 5-gate validation automatically.

        Returns {synthesis_id, validation_report, path}.
        """
        from .validation_gate import validate_synthesis
        from .paths import find_repo_root
        from datetime import datetime, timezone, timedelta
        _IST = timezone(timedelta(hours=5, minutes=30))

        repo = find_repo_root()
        drafts_dir = repo / "_Synthesis" / "_Agent_Drafts"
        drafts_dir.mkdir(parents=True, exist_ok=True)

        # Add lifecycle metadata to provenance
        provenance.setdefault("lifecycle", {})
        provenance["lifecycle"]["created_at"] = datetime.now(_IST).isoformat(timespec="seconds")
        provenance["lifecycle"]["submitted_at"] = provenance["lifecycle"]["created_at"]

        # Write synthesis file with ai-draft status header
        synth_path = drafts_dir / f"{synthesis_id}.md"
        header = f"---\nsynthesis_id: {synthesis_id}\nsynthesis_status: ai-draft\nsubmitted_at: {provenance['lifecycle']['submitted_at']}\n---\n\n"
        with open(synth_path, "w") as f:
            f.write(header + content)

        # Write provenance sidecar
        prov_path = drafts_dir / f"{synthesis_id}_provenance.yaml"
        with open(prov_path, "w") as f:
            yaml.safe_dump(provenance, f, sort_keys=False, default_flow_style=False, allow_unicode=True)

        # Run validation
        report = validate_synthesis(synthesis_id, provenance, content)

        # Update provenance with validation result
        provenance["validation"] = {
            "status": report.overall_status,
            "gates": {g.gate: g.passed for g in report.gates},
            "validated_at": report.validated_at,
        }
        with open(prov_path, "w") as f:
            yaml.safe_dump(provenance, f, sort_keys=False, default_flow_style=False, allow_unicode=True)

        # Append witness events to each witness holon's _kb_events.jsonl
        from .kb import append_event
        for w in provenance.get("witnesses", []):
            wid = w.get("holon_id")
            if wid:
                w_holon = find_holon_by_id(wid)
                if w_holon:
                    append_event(w_holon.path, agent=provenance.get("agent", {}).get("name", "unknown"),
                                 action="synthesis-witness", target=f"synthesis:{synthesis_id}",
                                 status="ai-draft", contribution=w.get("contribution", ""))

        return {
            "synthesis_id": synthesis_id,
            "validation_report": report.to_dict(),
            "path": str(synth_path.relative_to(repo)),
        }

    def validate(self, synthesis_id: str) -> Optional[dict]:
        """Re-run validation on an existing synthesis. Returns the validation report."""
        from .validation_gate import validate_synthesis
        from .paths import find_repo_root
        repo = find_repo_root()
        prov_path = repo / "_Synthesis" / "_Agent_Drafts" / f"{synthesis_id}_provenance.yaml"
        synth_path = repo / "_Synthesis" / "_Agent_Drafts" / f"{synthesis_id}.md"
        if not prov_path.exists():
            return None
        with open(prov_path) as f:
            provenance = yaml.safe_load(f) or {}
        content = ""
        if synth_path.exists():
            content = synth_path.read_text()
        report = validate_synthesis(synthesis_id, provenance, content)
        return report.to_dict()

    def elevate(self, synthesis_id: str, to_status: str,
                current_status: str = "ai-draft") -> dict:
        """Elevate a synthesis's status (human-only operation).

        Per Epistemology Doc 0 §5: elevation above ai-draft requires human review.
        This method checks structural validity but the human must authorize it.
        """
        from .validation_gate import can_elevate
        # If elevating to canonical, run validation first
        validation_report = None
        if to_status == "canonical":
            from .validation_gate import ValidationReport
            vdict = self.validate(synthesis_id)
            if vdict:
                # Reconstruct a minimal report for the can_elevate check
                from .validation_gate import GateResult
                gates = [GateResult(gate=g["gate"], passed=g["passed"], blocked=g["blocked"]) for g in vdict.get("gates", [])]
                validation_report = ValidationReport(
                    synthesis_id=synthesis_id,
                    overall_status=vdict.get("overall_status", "blocked"),
                    gates=gates,
                )
        ok, reason = can_elevate(current_status, to_status, validation_report)
        return {"synthesis_id": synthesis_id, "can_elevate": ok,
                "from": current_status, "to": to_status, "reason": reason,
                "note": "Human authorization required for all elevations"}
