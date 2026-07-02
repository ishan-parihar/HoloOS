"""query_graph.py — Fluent relationship-graph query API for AI-agents.

Implements the typed, hop-limited subgraph query language specified in
Infrastructure_Audit_and_Upgrade_Plan.md §3.8.

Agents need to map relationship subgraphs (e.g. "all holons within 3 hops of
India bonded by covalent bonds") before constructing cross-domain analogies.
This module provides a fluent Python API (not a string DSL) for that purpose.

Usage:
    from lib.query_graph import QueryBuilder
    subgraph = (QueryBuilder(holo)
                .start_at("H.S80.T08.civilization-india")
                .hop(max_hops=3)
                .edge_type("bridge")
                .bond_type("covalent")
                .execute())
    # subgraph: Subgraph(nodes=[...], edges=[...], paths={holon_id: [path from start]})
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, Any
from collections import deque

from .holon import Holon, discover_holons, find_holon_by_id
from .attractor import AttractorField, resonance
from .agent_api import HolonRef


# ─── Dataclasses ──────────────────────────────────────────────────────────

@dataclass
class Edge:
    """A typed edge between two holons in the relationship graph."""
    source: str
    target: str
    edge_type: str       # "parent" | "child" | "bridge" | "semantic" | "motif" | "resonance"
    weight: float = 1.0
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {"source": self.source, "target": self.target,
                "edge_type": self.edge_type, "weight": self.weight, "metadata": self.metadata}


@dataclass
class Subgraph:
    """The result of a graph query — nodes, edges, and path metadata."""
    start: str = ""
    nodes: list[HolonRef] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)
    paths: dict[str, list[str]] = field(default_factory=dict)       # holon_id → shortest path from start
    hop_distances: dict[str, int] = field(default_factory=dict)     # holon_id → hop count
    bond_breakdown: dict[str, int] = field(default_factory=dict)
    grounding_status: dict[str, str] = field(default_factory=dict)  # per-node synthesis_status

    def to_dict(self) -> dict:
        return {
            "start": self.start,
            "nodes": [n.to_dict() for n in self.nodes],
            "edges": [e.to_dict() for e in self.edges],
            "paths": self.paths,
            "hop_distances": self.hop_distances,
            "bond_breakdown": self.bond_breakdown,
            "grounding_status": self.grounding_status,
            "node_count": len(self.nodes),
            "edge_count": len(self.edges),
        }


# ─── Edge collection ─────────────────────────────────────────────────────

def _collect_edges(holon: Holon) -> list[Edge]:
    """Collect all edges FROM this holon (outbound)."""
    edges = []
    hid = holon.holon_id or holon.path.name

    # Parent-child (edges block, v3.1)
    e = holon.meta.get("edges", {}) or {}
    # Parent (this → parent)
    parent = e.get("parent")
    if parent:
        edges.append(Edge(source=hid, target=parent, edge_type="parent"))
    # Children
    children = e.get("children", {}) or {}
    for cat in ("interior", "exterior", "collective"):
        for cid in (children.get(cat) or []):
            edges.append(Edge(source=hid, target=cid, edge_type="child"))

    # Bridges (edges.bridges v3.1, or legacy relations.semantic.bridges)
    bridges = e.get("bridges")
    if bridges is None:
        bridges = holon.meta.get("relations", {}).get("semantic", {}).get("bridges", []) or []
    for b in bridges:
        target = b.get("target")
        if target:
            edges.append(Edge(source=hid, target=target, edge_type="bridge",
                              weight=b.get("confidence", 0.5),
                              metadata={"bridge_type": b.get("type"),
                                        "isomorphism_strength": b.get("isomorphism_strength"),
                                        "established_by": b.get("established_by")}))

    # Semantic relations
    semantic = e.get("semantic", {}) or {}
    for rel_type in ("related", "influences", "influenced_by"):
        for target in (semantic.get(rel_type) or []):
            edges.append(Edge(source=hid, target=target, edge_type="semantic",
                              metadata={"relation": rel_type}))

    return edges


def _collect_all_edges() -> dict[str, list[Edge]]:
    """Build an adjacency map: {holon_id: [outbound edges]}."""
    adj: dict[str, list[Edge]] = {}
    for h in discover_holons():
        hid = h.holon_id or h.path.name
        adj[hid] = _collect_edges(h)
    return adj


# ─── QueryBuilder ────────────────────────────────────────────────────────

class QueryBuilder:
    """Fluent query builder for relationship-graph subgraph extraction.

    Usage:
        subgraph = (QueryBuilder(holo)
                    .start_at("H.S80.T08.civilization-india")
                    .hop(max_hops=3)
                    .edge_type("bridge")
                    .bond_type("covalent")
                    .execute())
    """

    def __init__(self, holo=None):
        self._holo = holo
        self._start_ids: list[str] = []
        self._max_hops: int = 1
        self._edge_types: set[str] = set()
        self._bond_types: set[str] = set()
        self._bridge_types: set[str] = set()
        self._motif: Optional[str] = None
        self._scales: set[str] = set()
        self._type_classes: set[str] = set()
        self._stages: set[str] = set()
        self._resonance_threshold: Optional[float] = None
        self._same_basin: bool = False
        self._canonical_only: bool = False
        self._include_self: bool = False
        self._limit: Optional[int] = None

    def start_at(self, holon_id: str) -> "QueryBuilder":
        self._start_ids = [holon_id]
        return self

    def start_at_many(self, holon_ids: list[str]) -> "QueryBuilder":
        self._start_ids = list(holon_ids)
        return self

    def hop(self, max_hops: int = 1) -> "QueryBuilder":
        self._max_hops = max_hops
        return self

    def edge_type(self, t: str) -> "QueryBuilder":
        self._edge_types.add(t)
        return self

    def bond_type(self, b: str) -> "QueryBuilder":
        self._bond_types.add(b)
        return self

    def bridge_type(self, bt: str) -> "QueryBuilder":
        self._bridge_types.add(bt)
        return self

    def motif(self, m: str) -> "QueryBuilder":
        self._motif = m
        return self

    def scale(self, s) -> "QueryBuilder":
        if isinstance(s, str):
            self._scales.add(s)
        else:
            self._scales.update(s)
        return self

    def type_class(self, tc: str) -> "QueryBuilder":
        self._type_classes.add(tc)
        return self

    def stage(self, st: str) -> "QueryBuilder":
        self._stages.add(st)
        return self

    def resonance_above(self, threshold: float) -> "QueryBuilder":
        self._resonance_threshold = threshold
        return self

    def same_basin(self) -> "QueryBuilder":
        self._same_basin = True
        return self

    def canonical_only(self) -> "QueryBuilder":
        self._canonical_only = True
        return self

    def include_self(self, b: bool = True) -> "QueryBuilder":
        self._include_self = b
        return self

    def limit(self, n: int) -> "QueryBuilder":
        self._limit = n
        return self

    def execute(self) -> Subgraph:
        """Execute the query and return a Subgraph."""
        if not self._start_ids:
            return Subgraph()

        # Build adjacency map
        adj = _collect_all_edges()

        # BFS from start nodes
        visited: dict[str, int] = {}  # holon_id → hop distance
        paths: dict[str, list[str]] = {}
        queue = deque()
        for sid in self._start_ids:
            visited[sid] = 0
            paths[sid] = [sid]
            queue.append(sid)

        collected_edges: list[Edge] = []
        bond_breakdown: dict[str, int] = {}

        while queue:
            current = queue.popleft()
            current_hops = visited[current]
            if current_hops >= self._max_hops:
                continue

            for edge in adj.get(current, []):
                # Filter by edge type
                if self._edge_types and edge.edge_type not in self._edge_types:
                    continue
                # Filter by bridge type
                if self._bridge_types:
                    bt = edge.metadata.get("bridge_type")
                    if edge.edge_type == "bridge" and bt not in self._bridge_types:
                        continue
                # Filter by bond type (resonance-derived)
                if self._bond_types:
                    bond = edge.metadata.get("bond_type", "")
                    if bond not in self._bond_types:
                        continue
                # Filter by motif
                if self._motif:
                    if edge.metadata.get("motif_ref") != self._motif:
                        continue

                target = edge.target
                if target in visited:
                    continue

                # Apply node filters
                target_holon = find_holon_by_id(target)
                if not target_holon:
                    continue

                if self._scales and target_holon.scale_code not in self._scales:
                    continue
                if self._stages and target_holon.meta.get("stage_of_complexity") not in self._stages:
                    continue
                target_af = target_holon.meta.get("attractor_field", {}) or {}
                if self._type_classes and target_af.get("type_class") not in self._type_classes:
                    continue
                if self._canonical_only:
                    status = target_holon.meta.get("synthesis_status", "ai-draft")
                    if status != "canonical":
                        continue
                if self._same_basin:
                    # Compare basin to start holon's basin
                    start_holon = find_holon_by_id(self._start_ids[0])
                    if start_holon:
                        start_af = start_holon.meta.get("attractor_field", {}) or {}
                        if target_af.get("type_class") != start_af.get("type_class"):
                            continue
                if self._resonance_threshold is not None:
                    start_holon = find_holon_by_id(self._start_ids[0])
                    if start_holon:
                        f1 = AttractorField.read_from_meta(start_holon) or AttractorField.compute(start_holon)
                        f2 = AttractorField.read_from_meta(target_holon) or AttractorField.compute(target_holon)
                        r = resonance(f1, f2)
                        if r < self._resonance_threshold:
                            continue

                visited[target] = current_hops + 1
                paths[target] = paths[current] + [target]
                collected_edges.append(edge)
                bond_key = edge.metadata.get("bridge_type", edge.edge_type)
                bond_breakdown[bond_key] = bond_breakdown.get(bond_key, 0) + 1
                queue.append(target)

        # Build node list
        if not self._include_self and len(self._start_ids) == 1:
            visited.pop(self._start_ids[0], None)
            paths.pop(self._start_ids[0], None)

        nodes: list[HolonRef] = []
        grounding_status: dict[str, str] = {}
        for hid in visited:
            h = find_holon_by_id(hid)
            if h:
                ref = HolonRef.from_holon(h)
                nodes.append(ref)
                grounding_status[hid] = ref.synthesis_status

        if self._limit and len(nodes) > self._limit:
            nodes = nodes[:self._limit]

        return Subgraph(
            start=self._start_ids[0] if len(self._start_ids) == 1 else ",".join(self._start_ids),
            nodes=nodes,
            edges=collected_edges,
            paths=paths,
            hop_distances=visited,
            bond_breakdown=bond_breakdown,
            grounding_status=grounding_status,
        )


# ─── Resonance edge computation (Plan §3.2) ──────────────────────────────

def compute_resonance_edges(threshold: float = 0.3,
                             limit: Optional[int] = None) -> list[Edge]:
    """Compute resonance edges for all holon pairs above threshold.

    This operationalizes Doc 20 §11 (J2 hypothesis) in the graph layer.
    Returns a list of Edge objects with edge_type="resonance" and weight=R.
    """
    holons = list(discover_holons())
    edges: list[Edge] = []
    fields: dict[str, AttractorField] = {}
    for h in holons:
        try:
            f = AttractorField.read_from_meta(h) or AttractorField.compute(h)
            fields[h.holon_id or h.path.name] = f
        except Exception:
            continue

    ids = list(fields.keys())
    for i, id1 in enumerate(ids):
        for id2 in ids[i+1:]:
            r = resonance(fields[id1], fields[id2])
            if r >= threshold:
                edges.append(Edge(source=id1, target=id2, edge_type="resonance",
                                  weight=r, metadata={"R": r}))
            if limit and len(edges) >= limit:
                return edges
    return edges
