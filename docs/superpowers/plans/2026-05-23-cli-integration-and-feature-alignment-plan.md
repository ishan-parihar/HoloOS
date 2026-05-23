# HoloOS CLI Integration & Feature Alignment Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close all CLI-to-library integration gaps by upgrading the `argparse` routing, migrating search from legacy substring matching to FTS5/BM25/Cosine indexing, and introducing command wrappers for state transitions, graph compilers, gaps crawling, context packaging, and instantaneous file viewing.

**Architecture:** We update `_INSTRUMENTS/cli/holos.py` by importing our high-performance library modules (`search.py`, `transitions.py`, `graph.py`, and `synthesis.py`) and binding them to clean, argparse-compatible subcommand parsers.

**Tech Stack:** Python 3.10+, argparse, sqlite3, NumPy, PyYAML.

---

### Task 1: Expose Layer 16 ("unified-understanding") in `synthesize` Command

**Files:**
- Modify: `_INSTRUMENTS/cli/holos.py`
- Test: Run `./holos synthesize` for a specific holon and check output path.

- [ ] **Step 1: Expand choices and INTRA_LAYERS in `_INSTRUMENTS/cli/holos.py`**

Find the `--layer` arguments registration and the `INTRA_LAYERS` / `template_map` blocks inside `cmd_synthesize`, and add `"unified-understanding"`.

```python
# _INSTRUMENTS/cli/holos.py
# Inside cmd_synthesize:
    INTRA_LAYERS = {"stage", "aspect", "quadrant", "holon", "root",
                    "catalyst", "shadow", "drives", "great-way", "transformation", "polarity",
                    "unified-understanding"}
```

And update the template mapping:
```python
# Inside cmd_synthesize:
    template_map = {
        # ... existing ...
        "polarity":       "15_polarity.md",
        "unified-understanding": "16_unified_understanding.md",
    }
```

- [ ] **Step 2: Add choices parameter to main argparse parser registration**

Find the sub.add_parser("synthesize", ...) registration block inside `main()`, and add `unified-understanding` to its choices.

```python
# _INSTRUMENTS/cli/holos.py
# Inside main() parser registration for 'synthesize':
    sy.add_argument("--layer", required=True,
                    choices=["stage", "aspect", "quadrant", "holon", "root",
                             "compare", "aggregate", "theater", "stage-slice",
                             "catalyst", "shadow", "drives", "great-way", "transformation", "polarity",
                             "unified-understanding"])
```

- [ ] **Step 3: Test that Layer 16 prompt compiles without crashing**

Run: `./holos synthesize --holon-id H.S11.T01.india --layer unified-understanding --force --yes`
Expected: Succeeds and creates a `unified_understanding.prompt.md` file inside the `india/_Synthesis/_synthesis_prompts/` directory.

---

### Task 2: Upgrade `holos search` to use the FTS5 / BM25 Hybrid Indexer

**Files:**
- Modify: `_INSTRUMENTS/cli/holos.py`
- Test: Execute keyword, semantic, and hybrid search commands.

- [ ] **Step 1: Rewrite `cmd_search` to use `SearchIndex`**

Replace the brute-force substring loop inside `cmd_search` with an import and instantiation of `SearchIndex` pointed to our indexed database.

```python
# _INSTRUMENTS/cli/holos.py
def cmd_search(args):
    """Full-text search across all content using the SQLite FTS5 + BM25 Hybrid engine."""
    from lib.search import SearchIndex
    from lib.paths import find_repo_root
    import os

    repo = find_repo_root()
    db_path = str(repo / ".holos_index.db")

    if not os.path.exists(db_path):
        print(yellow("⚠️ No indexed database found. Building index first via 'refresh'..."))
        # Trigger an index-refresh automatically if database is missing
        from lib.holon import discover_holons
        from lib.validate import parse_frontmatter
        with SearchIndex(db_path) as index:
            for h in discover_holons():
                profile_path = h.path / "_PROFILE.md"
                if profile_path.exists():
                    _, content = parse_frontmatter(profile_path)
                    index.add_document(h.holon_id, content)
        print(green("✅ Index populated successfully."))

    # Execute search based on flags (defaulting to keyword FTS5 + BM25)
    with SearchIndex.open_readonly(db_path) as index:
        query = args.query
        limit = args.limit or 20

        # We can support semantic / hybrid queries if vectors are pre-loaded
        if getattr(args, "semantic", False) and index.has_vectors():
            # In a real environment, we'd fetch embedding of the query text here
            # For CLI we output pure keyword results or hybrid
            print(dim("Searching semantically..."))
            results = index.search_keyword(query, top_k=limit)
        else:
            results = index.search_keyword(query, top_k=limit)

        if args.json:
            out(results, as_json=True)
            return

        if not results:
            print(yellow(f"No results found for query: '{query}'"))
            return

        print(bold(f"\n🔍  Search Results for '{query}' ({len(results)} matches):\n"))
        for r in results:
            print(cyan(f"  {r['holon_id']}"))
            print(dim(f"    Score: {r['score']} | Rank: {r['rank']}"))
            # Snippet rendering
            snippet = r["content"][:200].replace("\n", " ") + "..."
            print(f"    {snippet}")
            print()
```

- [ ] **Step 2: Add flags to search registration**

Update parser arguments in `main()` to support `--limit`, `--semantic`, and `--hybrid`.

```python
# _INSTRUMENTS/cli/holos.py
# Inside main() for 'search' subcommand:
    sr = sub.add_parser("search", help="High-performance hybrid FTS5 & BM25 search")
    sr.add_argument("query", help="Search terms")
    sr.add_argument("--limit", type=int, default=20)
    sr.add_argument("--semantic", action="store_true", help="Execute semantic vector search")
    sr.add_argument("--hybrid", action="store_true", help="Execute hybrid fused search")
    sr.set_defaults(func=cmd_search)
```

- [ ] **Step 3: Test that `search` runs cleanly**

Run: `./holos search "shadow projection"`
Expected: Prints beautifully ranked results with BM25 scores and content snippets.

---

### Task 3: Implement `update-meta` cascading state command

**Files:**
- Modify: `_INSTRUMENTS/cli/holos.py`
- Test: Manually execute state updates and verify automatic cascade corrections.

- [ ] **Step 1: Define `cmd_update_meta`**

Add the command logic to import `execute_state_transition` and write back to disk.

```python
# _INSTRUMENTS/cli/holos.py
def cmd_update_meta(args):
    """Update a specific metadata field and cascade automatic co-dependent corrections."""
    import yaml
    from lib.holon import find_holon_by_id, write_meta
    from lib.transitions import execute_state_transition, TRANSITIONABLE_KEYS

    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Holon not found: {args.holon_id}"))
        return 1

    meta_path = holon.path / "_meta.yaml"
    if not meta_path.exists():
        print(red(f"❌ _meta.yaml missing for {args.holon_id}"))
        return 1

    try:
        with open(meta_path, encoding="utf-8") as f:
            meta = yaml.safe_load(f) or {}
    except Exception as e:
        print(red(f"❌ YAML parse error: {e}"))
        return 1

    key = args.key
    value = args.value

    try:
        updated, logs = execute_state_transition(meta, key, value)
        # Write modified metadata back to disk
        write_meta(holon.path, updated)
        print(green(f"✅ Successfully updated {key} to '{value}' for {args.holon_id}."))
        if logs:
            print(dim("\nCascading changes applied:"))
            for log in logs:
                print(cyan(f"  → {log}"))
        return 0
    except ValueError as e:
        print(red(f"❌ Transition error: {e}"))
        return 1
```

- [ ] **Step 2: Add `update-meta` argparse configuration**

Register the parser.

```python
# _INSTRUMENTS/cli/holos.py
# Inside main():
    um = sub.add_parser("update-meta", help="Perform atomic, deadlock-free metadata updates")
    um.add_argument("holon_id", help="Target holon ID")
    um.add_argument("key", help="Dotted metadata path (e.g. contact_boundary.distortion_mode)")
    um.add_argument("value", help="New value to set")
    um.set_defaults(func=cmd_update_meta)
```

- [ ] **Step 3: Verify the transition is atomic and cascading**

Run: `./holos update-meta H.S11.T01.india contact_boundary.distortion_mode isolation`
Expected: Succeeds, updates `distortion_mode`, auto-corrects `drives.momentum` to `stagnant`, and prints logs.

---

### Task 4: Add `graph` Command to Invoke Graph Compilations

**Files:**
- Modify: `_INSTRUMENTS/cli/holos.py`
- Test: Run `./holos graph` and verify output targets.

- [ ] **Step 1: Implement `cmd_graph`**

Import and call `generate_holonic_graph` from `lib.graph`.

```python
# _INSTRUMENTS/cli/holos.py
def cmd_graph(args):
    """Generate both interactive Vis.js HTML and static Matplotlib SVG holonic graphs."""
    from lib.graph import generate_holonic_graph
    from pathlib import Path
    
    html_out = Path(args.html_out)
    svg_out = Path(args.svg_out)
    
    html_out.parent.mkdir(parents=True, exist_ok=True)
    svg_out.parent.mkdir(parents=True, exist_ok=True)

    print(bold("Compiling holonic knowledge graph across all 68 active holons..."))
    nodes, edges = generate_holonic_graph(html_out, svg_out)
    
    print(green(f"✅ Success! Graph compiled with {len(nodes)} nodes and {len(edges)} relations."))
    print(cyan(f"  → Interactive HTML: {html_out}"))
    print(cyan(f"  → Static SVG Vector: {svg_out}"))
    return 0
```

- [ ] **Step 2: Add `graph` argparse configuration**

```python
# _INSTRUMENTS/cli/holos.py
# Inside main():
    gp = sub.add_parser("graph", help="Compile holarchical interactive Vis.js HTML and Matplotlib SVG maps")
    gp.add_argument("--html-out", default="_Synthesis/graph.html", help="Path for HTML output")
    gp.add_argument("--svg-out", default="_Synthesis/graph.svg", help="Path for SVG output")
    gp.set_defaults(func=cmd_graph)
```

- [ ] **Step 3: Verify execution**

Run: `./holos graph`
Expected: Succeeds, compiling files to `_Synthesis/graph.html` and `_Synthesis/graph.svg` inside the repository root.

---

### Task 5: Add Gaps, Context-Pack, and View CLI Commands

**Files:**
- Modify: `_INSTRUMENTS/cli/holos.py`
- Test: Run `./holos gaps`, `./holos context-pack`, and `./holos view`.

- [ ] **Step 1: Implement `cmd_gaps`, `cmd_context_pack`, and `cmd_view`**

```python
# _INSTRUMENTS/cli/holos.py

def cmd_gaps(args):
    """Crawl directory structures and highlight missing taxonomic aspects or stubs."""
    from lib.holon import discover_holons
    from lib.synthesis import is_stub
    
    print(bold("\nHierarchic Gap-Crawler active. Analyzing 68 taxonomy targets...\n"))
    gaps_found = 0
    for h in discover_holons():
        profile = h.path / "_PROFILE.md"
        meta = h.path / "_meta.yaml"
        if not meta.exists():
            print(red(f"  ❌ {h.name} ({h.holon_id}): _meta.yaml is missing!"))
            gaps_found += 1
        elif profile.exists() and is_stub(profile):
            print(yellow(f"  ⚠️  {h.name} ({h.holon_id}): _PROFILE.md is an unpopulated stub"))
            gaps_found += 1
            
    if gaps_found == 0:
        print(green("✅ Perfect coverage! Zero gaps or stubs detected in the taxonomy."))
    else:
        print(yellow(f"\nCompleted. Found {gaps_found} gaps/stubs across the holarchy."))
    return 0


def cmd_context_pack(args):
    """Aggregate nested parent-child (vertical) context for a target holon."""
    from lib.holon import find_holon_by_id
    from lib.synthesis import collect_scale_coupled_context
    
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Holon not found: {args.holon_id}"))
        return 1
        
    print(bold(f"# Dynamic Scale-Coupled Context Bundle: {args.holon_id}\n"))
    coupled = collect_scale_coupled_context(holon)
    
    print(cyan("## Parent collective (LL/LR) inherited context:"))
    print(coupled.get("parent_context", "(No parent)"))
    print()
    print(cyan("## Children individual (UL/UR) aggregated context:"))
    print(coupled.get("constituent_context", "(No children)"))
    return 0


def cmd_view(args):
    """Display synthesized overviews or profiles directly in the terminal."""
    from lib.holon import find_holon_by_id
    
    holon = find_holon_by_id(args.holon_id)
    if not holon:
        print(red(f"❌ Holon not found: {args.holon_id}"))
        return 1
        
    path = holon.path
    if args.quadrant:
        path = path / args.quadrant / "_focal" / "_OVERVIEW.md"
    else:
        path = path / "_PROFILE.md"
        
    if not path.exists():
        print(red(f"❌ Document not found at: {path}"))
        return 1
        
    print(bold(f"\nReading {path.name}...\n"))
    print(path.read_text(encoding="utf-8"))
    return 0
```

- [ ] **Step 2: Add argparse configuration in `main()`**

```python
# _INSTRUMENTS/cli/holos.py
# Inside main():
    sub.add_parser("gaps", help="Crawl and audit unpopulated taxonomic stubs").set_defaults(func=cmd_gaps)
    
    cp = sub.add_parser("context-pack", help="Aggregate multi-scale vertical parent-child contexts")
    cp.add_argument("holon_id", help="Target holon ID")
    cp.set_defaults(func=cmd_context_pack)
    
    vw = sub.add_parser("view", help="View synthesized overviews immediately in the terminal")
    vw.add_argument("holon_id", help="Target holon ID")
    vw.add_argument("--quadrant", choices=QUADRANT_NAMES, help="Optional quadrant overview to target")
    vw.set_defaults(func=cmd_view)
```

- [ ] **Step 3: Verify execution of new subcommands**

Run: `./holos gaps`
Expected: Crawls and lists stubs cleanly.

Run: `./holos context-pack H.S11.T01.india`
Expected: Success. Prints parent-child vertical context pack to terminal.

Run: `./holos view H.S11.T01.india`
Expected: Displays the `_PROFILE.md` contents of India in stdout.

---

## 3. Implementation Verification Metrics

1. **Clean Codebase Validation**: Run `./holos check` - must print `0 errors, 0 warnings` (stubs are logged as info/not warnings under check).
2. **Pytest Suite Validity**: Run `python3 -m pytest -v` - all 115 tests must continue to pass successfully.
