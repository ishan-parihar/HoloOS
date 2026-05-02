# CivilizationOS — Agent Memory

## Repo Identity
**Content**: Strategic knowledge base (288 markdown files, 0 code). Philosophical frameworks, research streams, journalism outputs, activism interventions, and meta-systemic architecture.

**Structure**:
```
01_RESEARCH_ENGINE/       # 7-domain PESTLE research streams
02_JOURNALISM/            # Content strategy, publications, pattern recognition
03_ACTIVISM_INTERVENTIONS/ # Active systemic interventions
04_IMPACT_MEASUREMENT/    # Metrics and feedback loops
05_META_SYSTEMIC_ARCHITECTURE/ # Engineering and installation frameworks
99_operational_products/  # Sovereign Syllabus, governance services
99_ARCHIVE/               # Pre-refactor backups (reference only)
```

## Knowledge Base Tools (Integrated)

This repo has two complementary memory systems. Use both when asked to "search", "find", or "recall" information.

### 1. graphify — Knowledge Graph (structural relationships)
- **Location**: `graphify-out/graph.json` — 627 nodes, 690 edges
- **Query**: `python3 -c "import json, networkx as nx; g=nx.node_link_graph(json.load(open('graphify-out/graph.json'))); print([n for n in g.neighbors('ConceptName')])"`
- **Report**: `graphify-out/GRAPH_REPORT.md` (85 communities, god nodes)
- **Visualization**: Open `graphify-out/graph.html` in browser

### 2. mempalace — Verbatim Memory (semantic search)
- **Search**: `.mempalace-venv/bin/mempalace search --wing civilizationos --results 5 "query"`
- **Palace init**: Only needed if rebuilding from scratch
- **Hooks**: Auto-save every 15 exchanges via Stop hook; emergency save via PreCompact hook

## Key Files
| File | Purpose |
|------|---------|
| `setup.sh` | One-command bootstrap for collaborators |
| `hooks/` | Claude Code hook scripts (mempalace auto-save) |
| `mempalace.yaml` | Palace room definitions (graphify_out, general) |
| `entities.json` | Known entity types for mempalace |
| `graphify-out/graph.json` | Knowledge graph (tracked in git) |
| `graphify-out/GRAPH_REPORT.md` | Community analysis report |
| `99_KNOWLEDGE_BASE_INTEGRATION.md` | Full integration documentation |
| `.env.example` | Environment variable reference |

## Workflows

### Setup (first time or new collaborator)
```bash
./setup.sh
```

### Query the knowledge base
```bash
# Semantic search
.mempalace-venv/bin/mempalace search --wing civilizationos --results 5 "your topic"

# Graph relationships
python3 -c "
import json, networkx as nx
g = nx.node_link_graph(json.load(open('graphify-out/graph.json')))
print(list(g.neighbors('YourConcept')))
"

# Graph report
cat graphify-out/GRAPH_REPORT.md
```

### Rebuild knowledge graph (after significant document changes)
```bash
cd graphify-out && python3 regenerate.py
```

### Re-mine mempalace after document changes
```bash
cd /path/to/CivilizationOS && .mempalace-venv/bin/mempalace mine <document-dir> --mode projects
```

## Dependencies
- **graphify**: PyPI `graphifyy` (or `https://github.com/safishamsi/graphify`)
- **mempalace**: `https://github.com/MemPalace/mempalace`
- **Python 3.10+** required (chromadb compat)

## Notes
- File operations: Use Read/Write/Edit tools. No `find`/`grep`/`cat` in shell.
- git: Never commit unless requested. Never force push.
- mempalace venv is at `.mempalace-venv/` (gitignored). Hooks auto-discover it.
- graphify-out intermediates (`.graphify_*`) are gitignored; deliverables (graph.json, GRAPH_REPORT.md, graph.html) are tracked.
