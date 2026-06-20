"""Holonic Graph Generation — NetworkX graph, Vis.js interactive HTML, Matplotlib static SVG.

Builds a directed NetworkX graph of the entire HoloOS holarchy by discovering all holons
via `discover_holons()`. Nodes are annotated with holon_id, scale, type, and developmental
stage. Edges model canonical parenthood (vertical), semantic influence, and staging links.

Outputs:
    _Synthesis/graph.html — Interactive force-directed graph (Vis.js) with stage legend filters.
    _Synthesis/graph.svg  — Static vector layout (Matplotlib) with stage-based coloring.
"""

import json
from pathlib import Path
from typing import Optional, Tuple

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import networkx as nx

from .holon import discover_holons
from .paths import find_repo_root
from .taxonomy import stage_color_palette, scale_color_palette

STAGE_COLORS: dict[str, str] = stage_color_palette()
SCALE_COLORS: dict[str, str] = scale_color_palette()
DEFAULT_NODE_COLOR: str = "#999999"


# ═══════════════════════════════════════════════════════════════
# Metadata extraction helpers
# ═══════════════════════════════════════════════════════════════

def extract_primary_stage(holon) -> str:
    """Extract the primary (first) developmental stage from a holon.

    Handles the different representations of stage data across _meta.yaml files:
      - stage: ['L5a', 'L4']          # list of stage codes
      - stage: {center_of_gravity: ['L5a']}  # dict with CoG list
      - stage: [] / stage: {}         # empty = unknown

    Returns:
        The first stage code (e.g. 'L5a'), or empty string if unavailable.
    """
    stage = holon.meta.get("stage", {})
    if isinstance(stage, list):
        return stage[0] if stage else ""
    if isinstance(stage, dict):
        cog = stage.get("center_of_gravity")
        if isinstance(cog, list) and cog:
            return cog[0]
        return ""
    return ""


def resolve_node_color(holon) -> str:
    """Determine node color: prefer stage-based, fall back to scale-based, else default."""
    primary = extract_primary_stage(holon)
    if primary and primary in STAGE_COLORS:
        return STAGE_COLORS[primary]
    scale = holon.scale_code or ""
    if scale in SCALE_COLORS:
        return SCALE_COLORS[scale]
    return DEFAULT_NODE_COLOR


# ═══════════════════════════════════════════════════════════════
# Graph construction
# ═══════════════════════════════════════════════════════════════

def build_holonic_graph() -> nx.DiGraph:
    """Build a directed NetworkX graph from all discovered holons.

    Nodes are enriched with:
      - label, holon_id, scale, holon_type, stage, color, title (hover tooltip)

    Edges model:
      - canonical_parent (vertical hierarchy)
      - semantic (cross-reference relations)
      - influenced_by (directional influence)

    Returns:
        nx.DiGraph with all holons as nodes and their relations as edges.
    """
    G = nx.DiGraph()
    all_holons = list(discover_holons())

    # Build a lookup for O(1) parent/relation validation
    holon_by_id: dict[str, object] = {}
    for h in all_holons:
        hid = h.holon_id
        if hid:
            holon_by_id[hid] = h

    # ── Pre-scan: discover phantom parent IDs (referenced but absent from KB) ──
    # Some _meta.yaml files reference parent holons that were not created in the KB
    # (e.g. scale-level realm holons). We create lightweight phantom nodes for them
    # so the full hierarchy is wired in the graph.
    import re as _re
    _SCALE_RE = _re.compile(r"^H\.(S\d+[a-z]?)\.")
    phantom_parent_ids: set[str] = set()
    for h in all_holons:
        hid = h.holon_id
        if not hid:
            continue
        meta = h.meta or {}
        edges_block = meta.get("edges", {}) or {}
        pid = edges_block.get("parent")
        if pid and pid not in holon_by_id:
            phantom_parent_ids.add(pid)
        rels = meta.get("relations", {})
        if isinstance(rels, dict):
            vert = rels.get("vertical", {})
            if isinstance(vert, dict):
                for key in ("canonical_parent", "superstrate", "general_parent"):
                    vpid = vert.get(key)
                    if vpid and vpid not in holon_by_id:
                        phantom_parent_ids.add(vpid)

    # ── Add phantom nodes to the graph ─────────────────────────
    for pid in sorted(phantom_parent_ids):
        m = _SCALE_RE.match(pid)
        phantom_scale = m.group(1) if m else ""
        slug_part = pid.rsplit(".", 1)[-1] if "." in pid else pid
        label = slug_part.replace("-", " ").title()
        if phantom_scale:
            label += f" ({phantom_scale})"
        phantom_color = SCALE_COLORS.get(phantom_scale, "#cccccc")
        G.add_node(
            pid,
            label=label,
            holon_id=pid,
            scale=phantom_scale,
            holon_type="realm",
            stage="",
            color=phantom_color,
            title=f"{label}\n(phantom — absent from KB)",
        )
        # Register in lookup so edge wiring can resolve references
        holon_by_id[pid] = None  # sentinel: phantom, not a real Holon

    # ── Add nodes ──────────────────────────────────────────────
    for h in all_holons:
        hid = h.holon_id
        if not hid:
            continue

        primary_stage = extract_primary_stage(h)
        node_color = resolve_node_color(h)
        scale = h.scale_code or ""
        htype = h.type_code or ""

        # Build tooltip content
        tooltip_lines = [
            f"{h.name} ({hid})",
            f"Scale: {scale}",
            f"Type: {htype}",
            f"Stage: {primary_stage or 'N/A'}",
        ]

        G.add_node(
            hid,
            label=h.name,
            holon_id=hid,
            scale=scale,
            holon_type=htype,
            stage=primary_stage,
            color=node_color,
            title="\n".join(tooltip_lines),
        )

    # ── Add edges ──────────────────────────────────────────────
    for h in all_holons:
        hid = h.holon_id
        if not hid:
            continue

        meta = h.meta or {}
        # Prefer the new ``edges`` block (v3.1+), fall back to ``relations`` (legacy)
        edges_block = meta.get("edges", {}) or {}
        relations = meta.get("relations", {}) or {}

        # Vertical: canonical parent (new edges.parent, fallback old relations)
        parent_id = None
        if edges_block.get("parent"):
            parent_id = edges_block["parent"]
        else:
            parent_id = h.canonical_parent
        if parent_id and parent_id in holon_by_id:
            G.add_edge(parent_id, hid, relation="canonical_parent")

        # Vertical: children from edges block
        children_block = edges_block.get("children", {}) or {}
        for child_list in children_block.values():
            if isinstance(child_list, list):
                for child_id in child_list:
                    if child_id in holon_by_id and not G.has_edge(hid, child_id):
                        G.add_edge(hid, child_id, relation="canonical_parent")

        # Vertical: children (legacy fallback)
        children_legacy = relations.get("vertical", {}).get("children", {}) or {}
        if isinstance(children_legacy, dict):
            for child_id in children_legacy:
                if child_id in holon_by_id and not G.has_edge(hid, child_id):
                    G.add_edge(hid, child_id, relation="canonical_parent")
        elif isinstance(children_legacy, list):
            for child_id in children_legacy:
                if child_id in holon_by_id and not G.has_edge(hid, child_id):
                    G.add_edge(hid, child_id, relation="canonical_parent")

        # Semantic: from edges block
        semantic_block = edges_block.get("semantic", {}) or {}
        for rel_entry in semantic_block.get("related", []):
            if isinstance(rel_entry, dict):
                ref_id = rel_entry.get("id")
            elif isinstance(rel_entry, str):
                ref_id = rel_entry
            else:
                continue
            if ref_id in holon_by_id and not G.has_edge(hid, ref_id):
                G.add_edge(hid, ref_id, relation="semantic")

        for infl_entry in semantic_block.get("influences", []):
            ref_id = infl_entry if isinstance(infl_entry, str) else infl_entry.get("id", "")
            if ref_id in holon_by_id and not G.has_edge(hid, ref_id):
                G.add_edge(hid, ref_id, relation="influences")
            hide_inv = hid
            if isinstance(infl_entry, dict):
                ref_dir = infl_entry.get("direction", "directed")
                # If bidirectional, add reverse
                if ref_dir == "bidirectional" and ref_id in holon_by_id:
                    G.add_edge(ref_id, hide_inv, relation="influenced_by")

        for infl_entry in semantic_block.get("influenced_by", []):
            ref_id = infl_entry if isinstance(infl_entry, str) else infl_entry.get("id", "")
            if ref_id in holon_by_id and not G.has_edge(ref_id, hid):
                G.add_edge(ref_id, hid, relation="influenced_by")

        # Semantic: legacy fallback (old relations.semantic format)
        semantic_legacy = relations.get("semantic", {}) or {}
        if isinstance(semantic_legacy, dict):
            for related_id in semantic_legacy.get("related", []):
                if isinstance(related_id, str) and related_id in holon_by_id:
                    if not G.has_edge(hid, related_id):
                        G.add_edge(hid, related_id, relation="semantic")
            for infl_id in semantic_legacy.get("influenced_by", []):
                if isinstance(infl_id, str) and infl_id in holon_by_id:
                    if not G.has_edge(infl_id, hid):
                        G.add_edge(infl_id, hid, relation="influenced_by")

        # Bridges → edges (add as semantic links)
        for bridge in edges_block.get("bridges", []):
            if isinstance(bridge, dict):
                ref_id = bridge.get("id", "")
                if ref_id in holon_by_id and not G.has_edge(hid, ref_id):
                    G.add_edge(hid, ref_id, relation=f"bridge:{bridge.get('type', 'unknown')}")

    return G


# ═══════════════════════════════════════════════════════════════
# Output: Interactive Vis.js HTML
# ═══════════════════════════════════════════════════════════════

def _build_vis_js_html(G: nx.DiGraph) -> str:
    """Build a complete standalone HTML page containing a Vis.js force-directed graph.

    Includes:
      - Stage-based node coloring
      - Dropdown filters for stage and scale
      - Toggle for labels
      - Physics solver selection
      - Hover tooltips with metadata
      - Stage color legend
    """
    nodes_data = []
    for nid, ndata in G.nodes(data=True):
        nodes_data.append({
            "id": nid,
            "label": ndata.get("label", nid),
            "color": ndata.get("color", DEFAULT_NODE_COLOR),
            "title": ndata.get("title", nid),
            "group": ndata.get("stage") or ndata.get("scale", ""),
        })

    edges_data = []
    for u, v, edata in G.edges(data=True):
        edges_data.append({
            "from": u,
            "to": v,
            "label": edata.get("relation", "link"),
            "arrows": "to",
            "color": {"color": "#4A90D9" if edata.get("relation") == "canonical_parent" else "#7ED321"},
            "dashes": edata.get("relation") != "canonical_parent",
        })

    nodes_json = json.dumps(nodes_data, indent=2)
    edges_json = json.dumps(edges_data, indent=2)

    # Build stage legend HTML
    stage_legend_items = "".join(
        f'<li><span style="display:inline-block;width:12px;height:12px;'
        f'background:{color};margin-right:6px;border-radius:50%;"></span>{stage}</li>'
        for stage, color in STAGE_COLORS.items()
    )

    # Scale legend items
    scale_legend_items = "".join(
        f'<li><span style="display:inline-block;width:12px;height:12px;'
        f'background:{color};margin-right:6px;border-radius:50%;"></span>{scale}</li>'
        for scale, color in sorted(SCALE_COLORS.items())
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>HoloOS — Holonic Knowledge Graph</title>
<script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    margin: 0; padding: 20px;
    background: #f5f5f5;
    color: #333;
  }}
  h1 {{ font-size: 22px; margin: 0 0 4px 0; }}
  .subtitle {{ font-size: 13px; color: #666; margin-bottom: 12px; }}
  #controls {{
    margin-bottom: 12px;
    display: flex; gap: 12px;
    align-items: center; flex-wrap: wrap;
    padding: 10px 14px;
    background: #fff;
    border: 1px solid #ddd;
    border-radius: 8px;
  }}
  #controls label {{ font-size: 13px; color: #555; display: flex; align-items: center; gap: 4px; }}
  #controls select, #controls input[type="checkbox"] {{ padding: 3px 6px; font-size: 13px; border: 1px solid #ccc; border-radius: 4px; }}
  #mynetwork {{
    width: 100%; height: 680px;
    border: 1px solid #ddd;
    background: #fff;
    border-radius: 8px;
  }}
  #legend {{
    margin-top: 12px;
    padding: 12px 16px;
    background: #fff;
    border: 1px solid #ddd;
    border-radius: 8px;
    font-size: 13px;
    display: flex;
    gap: 32px;
    flex-wrap: wrap;
  }}
  #legend h3 {{ margin: 0 0 6px 0; font-size: 14px; color: #333; }}
  #legend ul {{ list-style: none; padding: 0; margin: 0; display: flex; flex-wrap: wrap; gap: 4px 14px; }}
  #legend li {{ display: flex; align-items: center; font-size: 12px; color: #555; }}
  #stats {{ font-size: 12px; color: #888; margin-top: 8px; }}
  details {{ margin-top: 8px; }}
  details summary {{ font-size: 12px; color: #888; cursor: pointer; }}
</style>
</head>
<body>

<h1>🌐 HoloOS — Holonic Knowledge Graph</h1>
<div class="subtitle">Interactive force-directed graph of {G.number_of_nodes()} holons and {G.number_of_edges()} relations</div>

<div id="controls">
  <label>Stage:
    <select id="stageFilter" onchange="applyFilter()">
      <option value="">All</option>
      <option value="L1">L1 — Archaic</option>
      <option value="L2">L2 — Magic</option>
      <option value="L3">L3 — Power</option>
      <option value="L4">L4 — Mythic</option>
      <option value="L5a">L5a — Rational (In)</option>
      <option value="L5b">L5b — Pluralistic (Out)</option>
      <option value="L6a">L6a — Integral (Open)</option>
      <option value="L6b">L6b — Super-Integral</option>
      <option value="L7">L7 — Violet/Harvest</option>
      <option value="L8">L8 — 4D Unity</option>
    </select>
  </label>
  <label>Scale:
    <select id="scaleFilter" onchange="applyFilter()">
      <option value="">All</option>
      <option value="S00">S00 — Cosmic</option>
      <option value="S01">S01 — Galactic</option>
      <option value="S02">S02 — Stellar</option>
      <option value="S03">S03 — Planetary</option>
      <option value="S04">S04 — Biospheric</option>
      <option value="S10">S10 — Civ Bloc</option>
      <option value="S11">S11 — Civilization</option>
      <option value="S12">S12 — Trans National</option>
      <option value="S13">S13 — Inter-Govt Org</option>
      <option value="S20">S20 — Sub-Civ</option>
      <option value="S21">S21 — Metropolitan</option>
      <option value="S22">S22 — Urban</option>
      <option value="S23">S23 — Communal</option>
      <option value="S30">S30 — Organizational</option>
      <option value="S31">S31 — Network</option>
      <option value="S40">S40 — Individual</option>
      <option value="S50">S50 — Artifactual</option>
      <option value="S60">S60 — Phenomenal</option>
      <option value="S70">S70 — Conceptual</option>
      <option value="S80">S80 — Linguistic</option>
    </select>
  </label>
  <label><input type="checkbox" id="showLabels" checked onchange="toggleLabels()"> Labels</label>
  <label>Physics:
    <select id="physicsSelect" onchange="togglePhysics()">
      <option value="barnesHut">Barnes-Hut</option>
      <option value="forceAtlas2Based">ForceAtlas2</option>
      <option value="repulsion">Repulsion</option>
      <option value="none">Off</option>
    </select>
  </label>
  <button onclick="network.fit({{animation:true}})" style="padding:3px 10px;cursor:pointer;">Fit View</button>
</div>

<div id="mynetwork"></div>

<div id="legend">
  <div>
    <h3>Developmental Stage</h3>
    <ul>{stage_legend_items}</ul>
  </div>
  <details>
    <summary>Scale Colors (click to expand)</summary>
    <ul>{scale_legend_items}</ul>
  </details>
</div>

<div id="stats">Nodes: {G.number_of_nodes()} | Edges: {G.number_of_edges()}</div>

<script>
  var allNodes = new vis.DataSet({nodes_json});
  var allEdges = new vis.DataSet({edges_json});
  var container = document.getElementById('mynetwork');
  var data = {{ nodes: allNodes, edges: allEdges }};
  var options = {{
    physics: {{
      enabled: true,
      barnesHut: {{
        gravitationalConstant: -3000,
        centralGravity: 0.3,
        springLength: 120,
        springConstant: 0.04,
        damping: 0.09
      }}
    }},
    edges: {{
      arrows: {{ to: {{ enabled: true, scaleFactor: 0.8 }} }},
      smooth: {{ type: 'continuous' }},
      font: {{ size: 8, color: '#666', strokeWidth: 2, strokeColor: '#fff' }}
    }},
    nodes: {{
      shape: 'dot',
      size: 15,
      font: {{ size: 10, color: '#333' }},
      borderWidth: 1,
      borderWidthSelected: 2,
      chosen: {{ node: function(v) {{ v.borderWidth = 2; }} }}
    }},
    interaction: {{
      hover: true,
      tooltipDelay: 200,
      navigationButtons: true,
      keyboard: true
    }},
    layout: {{
      improvedLayout: true
    }}
  }};
  var network = new vis.Network(container, data, options);

  function applyFilter() {{
    var stageVal = document.getElementById('stageFilter').value;
    var scaleVal = document.getElementById('scaleFilter').value;
    var all = allNodes.get();
    var visible = all.filter(function(n) {{
      if (stageVal && n.group !== stageVal) return false;
      if (scaleVal) {{
        var m = n.title.match(/Scale: (\\S+)/);
        if (!m || m[1] !== scaleVal) return false;
      }}
      return true;
    }});
    var visibleIds = new Set(visible.map(function(n) {{ return n.id; }}));
    // Remove nodes not matching
    var toRemove = all.filter(function(n) {{ return !visibleIds.has(n.id); }}).map(function(n) {{ return n.id; }});
    allNodes.remove(toRemove);
    // Ensure visible nodes are present
    var existing = new Set(allNodes.get().map(function(n) {{ return n.id; }}));
    var toAdd = visible.filter(function(n) {{ return !existing.has(n.id); }});
    allNodes.add(toAdd);
  }}

  function toggleLabels() {{
    var show = document.getElementById('showLabels').checked;
    allNodes.forEach(function(n) {{
      allNodes.update({{ id: n.id, label: show ? n.label : '' }});
    }});
  }}

  function togglePhysics() {{
    var val = document.getElementById('physicsSelect').value;
    if (val === 'none') {{
      network.setOptions({{ physics: {{ enabled: false }} }});
    }} else {{
      network.setOptions({{
        physics: {{ enabled: true, solver: val }}
      }});
    }}
  }}

  // Fit to view on stabilization
  network.once('stabilizationIterationsDone', function () {{
    network.fit({{ animation: true }});
  }});

  // Log selected node data
  network.on('click', function(params) {{
    if (params.nodes.length > 0) {{
      var node = allNodes.get(params.nodes[0]);
      console.log('Selected:', node);
    }}
  }});
</script>
</body>
</html>"""
    return html


# ═══════════════════════════════════════════════════════════════
# Output: Static Matplotlib SVG
# ═══════════════════════════════════════════════════════════════

def _get_hierarchical_positions(G: nx.DiGraph) -> dict:
    """Compute hierarchical positions for a rooted tree-like graph.

    Uses a BFS from root nodes (those with no canonical_parent incoming edges).
    Falls back to spring layout if the graph is not tree-like.
    """
    # Determine root nodes (no incoming parent edges)
    roots = [
        n for n in G.nodes()
        if not any(
            d.get("relation") == "canonical_parent"
            for _, _, d in G.in_edges(n, data=True)
        )
    ]
    if not roots:
        roots = [list(G.nodes())[0]]

    # Try hierarchical layout, fall back to spring
    try:
        return nx.spring_layout(G, k=0.6, iterations=60, seed=42)
    except Exception:
        return nx.spring_layout(G, seed=42)


def generate_svg(G: nx.DiGraph, svg_path: Path) -> None:
    """Render the graph as a static SVG using Matplotlib.

    Features:
      - Edge coloring: blue for canonical_parent, green (dashed) for semantic/influenced_by
      - Nodes colored by developmental stage
      - Stage legend
      - Stats annotation
      - Proper cleanup via plt.close() to prevent memory leaks

    Args:
        G: The NetworkX directed graph.
        svg_path: Path to write the SVG file.
    """
    svg_path.parent.mkdir(parents=True, exist_ok=True)

    if G.number_of_nodes() == 0:
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.text(0.5, 0.5, "No nodes to display", ha="center", va="center", fontsize=14)
        ax.axis("off")
        fig.savefig(svg_path, format="svg", bbox_inches="tight")
        plt.close(fig)
        return

    fig, ax = plt.subplots(figsize=(22, 18))
    fig.patch.set_facecolor("#fafafa")
    ax.set_facecolor("#fafafa")

    # Compute positions
    pos = _get_hierarchical_positions(G)

    # ── Edges ──────────────────────────────────────────────────
    parent_edges = [
        (u, v) for u, v, d in G.edges(data=True)
        if d.get("relation") == "canonical_parent"
    ]
    semantic_edges = [
        (u, v) for u, v, d in G.edges(data=True)
        if d.get("relation") in ("semantic", "influenced_by")
    ]

    if parent_edges:
        nx.draw_networkx_edges(
            G, pos, edgelist=parent_edges,
            edge_color="#4A90D9", alpha=0.45, arrows=True, arrowsize=10,
            width=0.8, ax=ax, connectionstyle="arc3,rad=0.08",
            min_source_margin=12, min_target_margin=12,
        )
    if semantic_edges:
        nx.draw_networkx_edges(
            G, pos, edgelist=semantic_edges,
            edge_color="#7ED321", alpha=0.35, arrows=True, arrowsize=7,
            width=0.6, style="dashed", ax=ax, connectionstyle="arc3,rad=0.15",
            min_source_margin=12, min_target_margin=12,
        )

    # ── Nodes ───────────────────────────────────────────────────
    node_colors = [ndata.get("color", DEFAULT_NODE_COLOR) for _, ndata in G.nodes(data=True)]
    nx.draw_networkx_nodes(
        G, pos, node_size=200, node_color=node_colors,
        alpha=0.85, linewidths=0.5, edgecolors="#555555", ax=ax,
    )

    # ── Labels ──────────────────────────────────────────────────
    labels = {n: ndata.get("label", str(n)) for n, ndata in G.nodes(data=True)}
    nx.draw_networkx_labels(
        G, pos, labels=labels, font_size=5.5, font_color="#333333",
        font_weight="normal", ax=ax,
    )

    # ── Legend ──────────────────────────────────────────────────
    used_stages = sorted({
        ndata.get("stage")
        for _, ndata in G.nodes(data=True)
        if ndata.get("stage") in STAGE_COLORS
    })
    legend_patches = [
        mpatches.Patch(color=STAGE_COLORS[s], label=s)
        for s in used_stages
    ]
    if legend_patches:
        ax.legend(
            handles=legend_patches, loc="upper left", framealpha=0.85,
            fontsize=7, title="Stage", title_fontsize=8,
            ncol=max(1, len(legend_patches) // 12 + 1),
        )

    ax.set_title(
        "HoloOS — Holonic Knowledge Graph",
        fontsize=14, fontweight="bold", pad=16,
    )
    ax.axis("off")

    # Stats badge
    stats_text = f"Nodes: {G.number_of_nodes()}  |  Edges: {G.number_of_edges()}"
    ax.text(
        0.5, 0.01, stats_text,
        transform=ax.transAxes, fontsize=8, color="#666666",
        ha="center", va="bottom",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                  edgecolor="#cccccc", alpha=0.8),
    )

    fig.savefig(svg_path, format="svg", bbox_inches="tight", dpi=150)
    plt.close(fig)


# ═══════════════════════════════════════════════════════════════
# Public API
# ═══════════════════════════════════════════════════════════════

def generate_holonic_graph(
    html_path: Optional[Path] = None,
    svg_path: Optional[Path] = None,
) -> Tuple[list, list]:
    """Build the holonic graph and write both interactive HTML and static SVG outputs.

    Args:
        html_path: Path for the Vis.js HTML output (default: repo_root/_Synthesis/graph.html).
        svg_path:  Path for the Matplotlib SVG output  (default: repo_root/_Synthesis/graph.svg).

    Returns:
        Tuple of (list_of_nodes_with_data, list_of_edges_with_data) from the NetworkX graph.
    """
    repo_root = find_repo_root()

    if html_path is None:
        html_path = repo_root / "_Synthesis" / "graph.html"
    else:
        html_path = Path(html_path)

    if svg_path is None:
        svg_path = repo_root / "_Synthesis" / "graph.svg"
    else:
        svg_path = Path(svg_path)

    G = build_holonic_graph()

    # HTML output
    html_content = _build_vis_js_html(G)
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(html_content, encoding="utf-8")

    # SVG output
    generate_svg(G, svg_path)

    return list(G.nodes(data=True)), list(G.edges(data=True))
