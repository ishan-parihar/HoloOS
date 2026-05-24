# HoloOS CLI Upgrades: Navigation, Interactive Explorer & Semantic Search

This specification outlines the technical design for upgrading the HoloOS CLI (`./holos`) to become the primary, highly efficient interface for R&D operations, eliminating the need for tedious manual directory navigation.

---

## 1. Architectural Components

We will introduce and upgrade four core operational capabilities inside `_INSTRUMENTS/cli/holos.py` and `_INSTRUMENTS/lib/`:

```
                           [./holos CLI Interface]
                                      │
        ┌───────────────────┬─────────┴─────────┬───────────────────┐
        ▼                   ▼                   ▼                   ▼
  [holos view]       [holos explore]      [holos graph]       [holos search]
  Reads & outputs     Interactive TUI    Constructs D3 map    Vector-semantic
  aspect overviews   console dashboard  of vertical/semantic  search via local
   and synthesis       for browsing        relations using     mempalace CLI
  documents directly     holons              graphify D3       interpreter
```

---

## 2. Command Specifications & Designs

### 2.1 CLI Reader: `holos view`

A robust, direct reader command that parses and outputs synthesis files or aspect overviews directly to stdout.

#### CLI Arguments
```bash
holos view <holon_id> [--quadrant <Q>] [--aspect <aspect>] [--layer <layer>] [--stage <stage>] [--limit <lines>]
```

#### Behavior & Output Selection Logic:
1. **Holon-Root View** (only `holon_id` specified):
   - Locate and print `_PROFILE.md`. If missing, output its stub state.
   - Display a brief metadata card: Name, Slug, Type, Scale, Parent, COG Stage.
2. **Quadrant-Level View** (`--quadrant` specified):
   - Locate and print `<Q>/_focal/_OVERVIEW.md` and `<Q>/_focal/_STAGE_HEATMAP.md`.
3. **Aspect-Level View** (`--quadrant` and `--aspect` specified):
   - Locate and print `<Q>/_focal/_Aspects/<aspect>/_OVERVIEW.md`.
   - If `--stage` is also specified, locate and print `<Q>/_focal/_Aspects/<aspect>/01_Diagnosis/by_Stage/<stage>/_SYNTHESIS.md`.
4. **Synthesis Layer View** (`--layer` specified):
   - Locate the target synthesis file using `resolve_output_paths` (e.g. `_Synthesis/_SHADOW_ANALYSIS.md` for `--layer shadow`).
   - Print its contents.

If the target file exists but contains a stub marker (as defined in `lib.synthesis.is_stub`), print it with a subtle yellow warning indicating it is an empty research stub.

---

### 2.2 Interactive Console: `holos explore`

An interactive terminal interface (TUI) that provides rapid, folder-free navigation of the entire Holarchical tree.

#### Key Flows:
1. **Holon Search & Selection List**:
   - Lists all 68 holons with their ID, Name, and an index number.
   - Allows typing a search query to filter the list instantly.
   - Inputting a number selects that holon.
2. **Holon Dashboard View**:
   - Displays full metadata (Scale, Type, COG, Parent).
   - Displays a progress bar of its **Synthesis Readiness** (overall percentage and per-layer scores).
   - Provides a menu of choices:
     - `[1] Read Profile (_PROFILE.md)`
     - `[2] Read Narrative Arc (_NARRATIVE.md)`
     - `[3] Inspect Quadrants (Browse Aspects)`
     - `[4] View Integration Layers (Catalyst, Shadow, Drives, etc.)`
     - `[5] Go Back / Select another holon`
3. **Quadrant Aspect Browser**:
   - Selecting a quadrant (UL, UR, LL, LR) lists all default aspects configured for that holon type.
   - Visualizes aspect coverage (completed vs stubs).
   - Selecting an aspect prints its `_OVERVIEW.md` or stage diagnosis directly in the console.

---

### 2.3 Visual Relationship Mapper: `holos graph`

Creates a fully interactive visual representation of the 68 holons using the D3 layout engine from `graphify`.

#### Path Resolution & Custom Graph Generation:
Instead of raw file parsing, we will construct a custom graph compiler:
1. Walk all discoverable holons via `discover_holons()`.
2. Create a node for each holon with metadata attributes: `scale`, `type`, `cog`, `verdict`, `overall_pct`.
3. Parse its `_meta.yaml` to extract explicit connections:
   - **Parent-Child** (Vertical scale relation).
   - **Semantic Links** (comparative pairs, related, contrasts, influences).
   - **Manifestations** (theaters and their physical instantiations).
4. Output a normalized `graphify-out/graph.json` containing nodes and edges.
5. Invoke `graphify`'s collapsible D3 tree exporter (`write_tree_html` in `graphify/tree_html.py`) to generate a visual collapsible tree of HoloOS at `graphify-out/GRAPH_TREE.html`.
6. Invoke `graphify`'s D3 network visualizer (`to_html` in `graphify/export.py`) to generate an interactive network at `graphify-out/graph.html`.

---

### 2.4 Semantic Vector Search: `holos search`

Upgrades the simple keyword-based search command to utilize ChromaDB-backed semantic search via the local `mempalace` installation.

#### New Flags:
- `--semantic`: Fires semantic vector query instead of flat term search.
- `--wing <wing>`: Restricts search to a specific wing (e.g. `civilizationos`).
- `--room <room>`: Restricts search to a specific topic folder.

#### Integration Logic:
- Resolves the local python interpreter in `.mempalace-venv/bin/python3`.
- Executes `mempalace search` under the hood:
  ```bash
  .mempalace-venv/bin/python3 -m mempalace search "<query>" --results <limit>
  ```
- Parses and formats the results beautifully inside `./holos search`, showing exact file paths, relevance context, and highlighting search terms.

---

### 2.5 Terminal Tree Enhancer: `holos tree`

Upgrades the plain text tree command to support custom styling and semantic metadata:
- Color-codes the nodes based on their validation verdict:
  - Green (`🟢 ACTIVE`)
  - Red (`🔴 STUB`)
  - Yellow (`🟡 MINIMAL` / `🟡 UNBALANCED`)
- Appends the Center of Gravity (CoG) stage directly next to the node name.

---

## 3. Implementation Blueprint

### 3.1 Files to Modify/Create

1. **`_INSTRUMENTS/cli/holos.py`**:
   - Add argument parsers for `view`, `explore`, and `graph`.
   - Register `cmd_view`, `cmd_explore`, and `cmd_graph`.
   - Upgrade `cmd_search` with `--semantic`, `--wing`, and `--room` arguments, and invoke the mempalace process.
   - Upgrade `cmd_tree` with dynamic coloring and CoG mapping.
2. **`_INSTRUMENTS/lib/graph.py`** [NEW]:
   - Handles the structured relationship parsing from `_meta.yaml` files.
   - Generates the standard nodes/edges dictionary format.
   - Interacts with the `graphify` module to output D3 HTML and D3 tree structures.

---

## 4. Verification Plan

### Automated Verification
We will verify that the new CLI options build and execute correctly by running:
- `./holos check` (ensure no lint or validation regressions).
- `./holos view H.S00.T20.universe` (verify root view output).
- `./holos view H.S00.T20.universe --quadrant UL` (verify quadrant view output).
- `./holos tree` (verify upgraded colorized output).
- `./holos graph` (verify HTML and JSON graph generation under `graphify-out/`).

### Manual Verification
- Run `./holos explore` and verify terminal menu navigation, searching, and file reading.
- Verify semantic search with `./holos search "logos awareness" --semantic`.
- Open `graphify-out/graph.html` and `GRAPH_TREE.html` in a web browser to verify interactive collapsible D3 rendering of the 68 holons.
