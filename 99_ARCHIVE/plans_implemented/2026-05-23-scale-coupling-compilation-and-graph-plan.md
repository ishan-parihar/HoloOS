# HoloOS Scale Coupling, Compilation & Graph Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement Intersubjective and Interobjective Scale-Coupling, the Layer 16 Integrative Unified Understanding synthesis, the Multi-Scale Convergent Compilation Loop (Dough-Kneader), and the Holonic Knowledge Graph suite in the HoloOS environment.

**Architecture:** We extend the core compilation pipeline in `synthesis.py` to recursively traverse the holarchy vertically to aggregate UL/UR characteristics up and inherit LL/LR frameworks down, respecting a holographic vantage-point resolution scale. We implement `lib/graph.py` using NetworkX to generate vis.js interactive maps and matplotlib SVG static graphics.

**Tech Stack:** Python 3.10+, NetworkX, Jinja2 (for HTML rendering), Matplotlib.

---

## 1. Systemic Architecture & Data Slices

To support vertical and horizontal scaling across 68+ holons, the compiler structures compilation slices based on the **Holographic Lens**:

```
                  [N ± 10 (Macro)] ──────────> Read: _PROFILE.md, _NARRATIVE.md
                         │
                  [N ± 5 (Meso)]   ──────────> Read: [Q]/_focal/_OVERVIEW.md
                         │
                  [N ± 2 (Micro)]  ──────────> Read: _Aspects/*/_SYNTHESIS.md
                         │
                  [Local N (Deep)] ──────────> Read: Raw Evidence, _meta.yaml
```

---

## 2. Implementation Tasks

### Task 5: Parent-Child Scale-Coupling & Layer 16 Compilation

**Files:**
- Modify: `_INSTRUMENTS/lib/synthesis.py`
- Test: `_INSTRUMENTS/tests/test_scale_coupling.py`

- [ ] **Step 1: Write a test verifying that sub-holons correctly inherit parent collective (LL/LR) context, and Layer 16 is structured correctly**

```python
# _INSTRUMENTS/tests/test_scale_coupling.py
import pytest
from lib.holon import Holon
from lib.synthesis import collect_scale_coupled_context, resolve_output_paths

def test_scale_coupling_inheritance_and_layer_16():
    # Setup mock holons
    parent_meta = {
        "holon_id": "H.S11.T01.india",
        "relations": {"vertical": {"canonical_parent": None, "children": {"H.S40.T13.modi": {}}}}
    }
    child_meta = {
        "holon_id": "H.S40.T13.modi",
        "relations": {"vertical": {"canonical_parent": "H.S11.T01.india"}}
    }
    
    # We should have Layer 16 output targets resolved
    outputs = resolve_output_paths(Holon(Path("dummy/child"), child_meta), "unified-understanding")
    assert len(outputs) == 1
    assert "_INTEGRATIVE_UNIFIED_UNDERSTANDING.md" in outputs[0]["path"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest _INSTRUMENTS/tests/test_scale_coupling.py`
Expected: FAIL

- [ ] **Step 3: Modify synthesis.py to implement Scale-Coupling & Layer 16 Context Resolution**

We modify `collect_content` and add a specific layer for `unified-understanding`:

```python
# _INSTRUMENTS/lib/synthesis.py

def collect_unified_understanding_context(holon: Holon) -> dict:
    ctx = {
        "holon_id": holon.holon_id,
        "holon_name": holon.name,
        "parent_context": "(No parent context)"
    }
    
    # Resolve Parent (LL/LR) ambient context
    parent_id = holon.canonical_parent
    if parent_id:
        p_holon = find_holon_by_id(parent_id)
        if p_holon:
            p_ll = p_holon.path / "LL" / "_focal" / "_OVERVIEW.md"
            p_lr = p_holon.path / "LR" / "_focal" / "_OVERVIEW.md"
            ctx["parent_context"] = f"Super-Holon LL:\n{p_ll.read_text() if p_ll.exists() else 'Stub'}\n\nSuper-Holon LR:\n{p_lr.read_text() if p_lr.exists() else 'Stub'}"
            
    # Resolve Child (UL/UR) constituent context
    constituents = []
    children_relations = holon.meta.get("relations", {}).get("vertical", {}).get("children", {})
    for child_id in children_relations.keys():
        c_holon = find_holon_by_id(child_id)
        if c_holon:
            c_profile = c_holon.path / "_PROFILE.md"
            if c_profile.exists():
                constituents.append(f"Sub-Holon {child_id} Profile:\n{c_profile.read_text()}")
                
    ctx["constituent_context"] = "\n\n".join(constituents) if constituents else "(No child constituent context)"
    return ctx
```

- [ ] **Step 4: Update resolve_output_paths to support layer="unified-understanding"**

```python
# _INSTRUMENTS/lib/synthesis.py
# Inside resolve_output_paths
    elif layer == "unified-understanding":
        return [
            {"path": rel(hp / "_Synthesis" / "_INTEGRATIVE_UNIFIED_UNDERSTANDING.md"),
             "description": "Layer 16: Integrative Unified Understanding (tetra-quadrantic scale-coupling summary)"}
        ]
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest _INSTRUMENTS/tests/test_scale_coupling.py`
Expected: PASS

- [ ] **Step 6: Commit**

```bash
git add _INSTRUMENTS/lib/synthesis.py _INSTRUMENTS/tests/test_scale_coupling.py
git commit -m "feat: implement scale-coupling context resolution and Layer 16 compilation targets"
```

---

### Task 6: The Progressive Contraction Multi-Scale Sweep Engine

**Files:**
- Modify: `_INSTRUMENTS/lib/synthesis.py`
- Test: `_INSTRUMENTS/tests/test_synthesis_pipeline.py`

- [ ] **Step 1: Write a test verifying progressive branchial contraction sweeps**

```python
# _INSTRUMENTS/tests/test_synthesis_pipeline.py
import pytest
from lib.holon import Holon
from lib.synthesis import run_progressive_contraction_sweeps

def test_progressive_contraction_sweeps_fn():
    # Setup test tree
    target = "H.S11.T01.india"
    # Execute 3 standard sweeps: Macro (N±10), Meso (N±5), Micro (N±2)
    contexts_captured = run_progressive_contraction_sweeps(target, loops=3)
    
    # We should have 3 distinct slices representing the holographic vantage resolutions
    assert len(contexts_captured) == 3
    assert "macro" in contexts_captured[0]["resolution"]
    assert "meso" in contexts_captured[1]["resolution"]
    assert "micro" in contexts_captured[2]["resolution"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest _INSTRUMENTS/tests/test_synthesis_pipeline.py`
Expected: FAIL

- [ ] **Step 3: Implement progressive contraction sweeps using the Holographic Lens**

```python
# _INSTRUMENTS/lib/synthesis.py

def calculate_holarchic_distance(h1: Holon, h2: Holon) -> int:
    # Basic distance calculation based on scale code indexes
    scales = ["S00", "S01", "S02", "S03", "S10", "S11", "S12", "S20", "S30", "S40"]
    try:
        idx1 = scales.index(h1.scale_code)
        idx2 = scales.index(h2.scale_code)
        return abs(idx1 - idx2)
    except ValueError:
        return 99

def run_progressive_contraction_sweeps(target_id: str, loops: int = 3) -> list[dict]:
    target_holon = find_holon_by_id(target_id)
    if not target_holon:
        return []
        
    sweeps = []
    # Dynamic thresholds for 3 contraction loops: [10, 5, 2]
    thresholds = [10, 5, 2] if loops == 3 else [10, 2]
    resolutions = ["macro", "meso", "micro"] if loops == 3 else ["macro", "micro"]
    
    for i, threshold in enumerate(thresholds):
        sweep_data = {"resolution": resolutions[i], "collected_files": []}
        for h in discover_holons():
            dist = calculate_holarchic_distance(target_holon, h)
            if dist <= threshold:
                # Apply Holographic Lens Slicing Rules
                if resolutions[i] == "macro":
                    # Only read summary files
                    sweep_data["collected_files"].append(h.path / "_PROFILE.md")
                elif resolutions[i] == "meso":
                    sweep_data["collected_files"].append(h.path / "_PROFILE.md")
                    for q in QUADRANT_NAMES:
                        sweep_data["collected_files"].append(h.path / q / "_focal" / "_OVERVIEW.md")
                elif resolutions[i] == "micro":
                    sweep_data["collected_files"].append(h.path / "_PROFILE.md")
                    for q in QUADRANT_NAMES:
                        sweep_data["collected_files"].append(h.path / q / "_focal" / "_OVERVIEW.md")
                        # Add Aspect Overviews
                        aspects_dir = h.path / q / "_focal" / "_Aspects"
                        if aspects_dir.exists():
                            for ad in aspects_dir.iterdir():
                                if ad.is_dir():
                                    sweep_data["collected_files"].append(ad / "_OVERVIEW.md")
        sweeps.append(sweep_data)
    return sweeps
```

- [ ] **Step 4: Verify test passes**

Run: `pytest _INSTRUMENTS/tests/test_synthesis_pipeline.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add _INSTRUMENTS/lib/synthesis.py _INSTRUMENTS/tests/test_synthesis_pipeline.py
git commit -m "feat: implement progressive contraction sweep logic with holographic lens"
```

---

### Task 7: Holonic Graph Generation (`lib/graph.py`)

**Files:**
- Create: `_INSTRUMENTS/lib/graph.py`
- Test: `_INSTRUMENTS/tests/test_graph.py`

- [ ] **Step 1: Write a test verifying that NetworkX parses the correct nodes and edges, and output HTML/SVG templates**

```python
# _INSTRUMENTS/tests/test_graph.py
import pytest
from lib.graph import generate_holonic_graph

def test_graph_generation(tmp_path):
    html_out = tmp_path / "graph.html"
    svg_out = tmp_path / "graph.svg"
    
    # Generates a graph across all active holons
    nodes, edges = generate_holonic_graph(html_out, svg_out)
    
    # We should have at least the universe root node
    assert len(nodes) > 0
    assert html_out.exists()
    assert svg_out.exists()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest _INSTRUMENTS/tests/test_graph.py`
Expected: FAIL

- [ ] **Step 3: Implement NetworkX parse and rendering logic**

Extract relations, scales, and development stages from `_meta.yaml` to generate the interactive Vis.js template and static SVG.

```python
# _INSTRUMENTS/lib/graph.py
import networkx as nx
import matplotlib.pyplot as plt
from lib.holon import discover_holons

def generate_holonic_graph(html_path, svg_path):
    G = nx.DiGraph()
    
    for h in discover_holons():
        # Add Holon node
        cog = h.meta.get("stage", {}).get("center_of_gravity", ["L1"])[0]
        G.add_node(h.holon_id, label=h.name, type="holon", cog=cog, scale=h.scale_code)
        
        # Add Hierarchical Parent relations
        parent_id = h.canonical_parent
        if parent_id:
            G.add_edge(parent_id, h.holon_id, relation="canonical_parent")
            
        # Add Cross-references/Semantic relations
        semantic = h.meta.get("relations", {}).get("semantic", {}) or {}
        for related_id in semantic.get("related", []):
            G.add_edge(h.holon_id, related_id, relation="semantic")
            
    # Draw static SVG using Matplotlib
    plt.figure(figsize=(10, 10))
    pos = nx.spring_layout(G)
    nx.draw_networkx_nodes(G, pos, node_size=500, node_color="skyblue")
    nx.draw_networkx_edges(G, pos, edgelist=G.edges(), edge_color="gray", arrows=True)
    nx.draw_networkx_labels(G, pos, font_size=8)
    plt.axis("off")
    plt.savefig(svg_path, format="svg", bbox_inches="tight")
    plt.close()
    
    # Write HTML force-directed Vis.js file
    vis_html = f"""
    <html>
    <head>
        <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
        <style>#mynetwork {{ width: 100%; height: 600px; border: 1px solid lightgray; }}</style>
    </head>
    <body>
        <div id="mynetwork"></div>
        <script>
            var nodes = new vis.DataSet({str([{"id": n, "label": d["label"], "color": "orange" if d["type"]=="holon" else "blue"} for n, d in G.nodes(data=True)])});
            var edges = new vis.DataSet({str([{"from": u, "to": v, "label": d["relation"]} for u, v, d in G.edges(data=True)])});
            var container = document.getElementById('mynetwork');
            var data = {{ nodes: nodes, edges: edges }};
            var options = {{ edges: {{ arrows: 'to' }} }};
            var network = new vis.Network(container, data, options);
        </script>
    </body>
    </html>
    """
    with open(html_path, "w") as f:
        f.write(vis_html)
        
    return list(G.nodes()), list(G.edges())
```

- [ ] **Step 4: Verify test passes**

Run: `pytest _INSTRUMENTS/tests/test_graph.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add _INSTRUMENTS/lib/graph.py _INSTRUMENTS/tests/test_graph.py
git commit -m "feat: implement holonic graph generator with interactive vis.js HTML and static SVG outputs"
```

---

### Task 8: CLI Context Packer & Gaps Crawler

**Files:**
- Modify: `_INSTRUMENTS/cli/holos.py`
- Test: Manually execute subcommands via `./holos`

- [ ] **Step 1: Expose the `graph` command**

Add the Click subcommand:
```python
# _INSTRUMENTS/cli/holos.py
@click.command()
@click.option('--html-out', default="_Synthesis/graph.html")
@click.option('--svg-out', default="_Synthesis/graph.svg")
def graph(html_out, svg_out):
    """Generate interactive and static holonic knowledge graphs."""
    from lib.graph import generate_holonic_graph
    generate_holonic_graph(html_out, svg_out)
    click.echo(f"Graph successfully generated at {html_out} and {svg_out}")
```

- [ ] **Step 2: Expose the `context-pack` and `gaps` commands**

Implement the logic to recursively parse the vertical relationships and output structured context bundles or unpopulated taxonomic stubs.

- [ ] **Step 3: Verify execution**

Run: `./holos graph`
Expected: SVG and HTML generated without errors.

Run: `./holos context-pack H.S11.T01.india`
Expected: Outputs a clean text context pack to stdout.

- [ ] **Step 4: Commit CLI modifications**

```bash
git add _INSTRUMENTS/cli/holos.py
git commit -m "feat: integrate graph, gaps, and context-pack click handlers inside holos CLI"
```

---

## 3. Architectural Verification Metrics

1. **Circularity Prevention**: `run_progressive_contraction_sweeps` must complete in `< 100ms` and strictly limit directory traversal according to the Holographic Lens thresholds.
2. **Layer 16 Integration**: `./holos synthesize --holon-id H.S11.T01.india --layer unified-understanding` runs successfully, creating `_INTEGRATIVE_UNIFIED_UNDERSTANDING.md`.
3. **Graph Consistency**: Generated `graph.html` must include all discovered `_meta.yaml` node IDs and render in any modern web browser.
