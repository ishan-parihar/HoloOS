# CivilizationOS Knowledge Base Integration

## Overview

CivilizationOS now operates with a **dual-memory architecture**:

| System | Type | Strength | Use Case |
|--------|------|----------|----------|
| **graphify** | Knowledge Graph (NetworkX) | Structural relationships, community detection, surprising connections | Understanding *how concepts connect*, finding hidden relationships, exploring thematic clusters |
| **mempalace** | Verbatim AI Memory (ChromaDB + SQLite KG) | Exact text retrieval, hybrid search, semantic similarity | Finding *exact passages*, recalling specific facts, semantic search across documents |

Both systems are integrated into the OpenCode/Claude Code workflow via hooks and skills.

---

## graphify: Knowledge Graph

### Artifacts
- **graph.json** — NetworkX node-link JSON (627 nodes, 690 edges, 48 hyperedges)
- **GRAPH_REPORT.md** — 85 communities with god nodes, surprising connections, cohesion scores
- **graph.html** — Interactive vis.js visualization (open in browser)
- **graphify-out/.graphify_chunk_*.json** — 36 normalized chunk files

### Key Capabilities
- **Community Detection**: 85 thematic clusters identified via Leiden algorithm
- **God Nodes**: Top 10 most central/connecting concepts
- **Surprising Connections**: 10 unexpected cross-community links
- **Cohesion Scoring**: Per-community density metrics
- **Query**: NetworkX shortest path, neighborhood exploration

### CLI Access
```bash
# From project root
cd graphify-out
python regenerate.py        # Rebuild graph + reports
graphify query "node_name"  # Query specific node
graphify cluster-only .     # Re-cluster
```

### Python API
```python
import json, networkx as nx
from pathlib import Path

# Load graph
g = nx.node_link_graph(json.load(open("graphify-out/graph.json")))

# Explore
list(nx.neighbors(g, "some_node_label"))
nx.shortest_path(g, "source", "target")
```

---

## mempalace: Verbatim Memory

### Artifacts
- **~/.mempalace/wings/civilizationos/** — ChromaDB + SQLite KG
- **~/.mempalace/wings/civilizationos/kg.db** — Knowledge graph
- **~/.mempalace/wings/civilizationos/chroma/** — Vector embeddings

### Key Capabilities
- **Hybrid Search**: BM25 + vector similarity (96.6% R@5)
- **Wake-Up Stack**: 4-layer relevance surfacing
- **Agent Diary**: Per-session memory tracking
- **MCP Tools**: 29 tools for palace read/write/search

### CLI Access (via venv)
```bash
# Activate venv first
source .mempalace-venv/bin/activate

# Search
mempalace search civilizationos "query here"

# Wake-up (get relevant context)
mempalace wake-up civilizationos

# Mine new documents
mempalace mine civilizationos /path/to/new/docs
```

---

## Integration Workflows

### Workflow 1: Deep Research → Synthesis
1. **Start with mempalace** to find all relevant passages on a topic
2. **Use graphify** to see how those concepts connect structurally
3. **Cross-reference**: Check if mempalace's top results appear as god nodes or in dense communities in graphify

### Workflow 2: Discovery → Verification
1. **Start with graphify** to find surprising connections or explore communities
2. **Use mempalace** to retrieve the exact text that justifies those connections
3. **Verify**: Does the verbatim text support the structural relationship?

### Workflow 3: Writing with Context
1. **mempalace wake-up** to get relevant past context before writing
2. **graphify query** to understand thematic landscape
3. Write, then **mempalace save** to store new content

---

## Hook Integration

### Claude Code Hooks
Located at `~/.claude/hooks/`:
- **mempal_save_hook.sh** — Runs on Stop event (every 15 messages), saves conversation
- **mempal_precompact_hook.sh** — Runs on PreCompact, compresses memory

### OpenCode Integration
- graphify skill installed at `~/.claude/skills/graphify/`
- mempalace MCP server provides 29 tools
- Both accessible via agent skills system

---

## Cross-System Queries

### Find Exact Text for Graph Relationships
```bash
# 1. Find interesting connection in graphify
graphify query "Surprising Connection Node"

# 2. Retrieve exact text in mempalace
source .mempalace-venv/bin/activate
mempalace search civilizationos "Surprising Connection Node"
```

### Validate mempalace Results with Graph Structure
```bash
# 1. Search mempalace for topic
mempalace search civilizationos "topic"

# 2. Check if results are well-connected in graphify
python -c "
import json, networkx as nx
g = nx.node_link_graph(json.load(open('graphify-out/graph.json')))
# Check node degree, community membership
"
```

---

## Maintenance

### Updating graphify
After significant content changes:
```bash
cd graphify-out
python regenerate.py  # Rebuilds graph + reports
```

### Updating mempalace
After adding new documents:
```bash
source .mempalace-venv/bin/activate
mempalace mine civilizationos /path/to/new/content
```

### Both Systems
Both are automatically updated by Claude Code hooks during normal use. Manual updates only needed for bulk imports.

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    CivilizationOS Workspace                  │
│  288 markdown files + 164 directories                        │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
   ┌─────────┐   ┌──────────┐   ┌──────────┐
   │ graphify│   │mempalace │   │  Hooks   │
   │  (KG)   │   │ (Memory) │   │(Auto-save│
   └────┬────┘   └────┬─────┘   │ & sync)  │
        │             │         └──────────┘
        ▼             ▼
   graph.json    ChromaDB
   GRAPH_REPORT  SQLite KG
   graph.html    4059 drawers
   85 communities 131 files
   627 nodes
        │             │
        └──────┬──────┘
               │
               ▼
        ┌──────────────┐
        │  OpenCode /  │
        │ Claude Code  │
        │  (Agent)     │
        └──────────────┘
```

---

## Stats

| Metric | graphify | mempalace |
|--------|----------|-----------|
| Nodes/Entries | 627 | 4059 drawers |
| Edges/Links | 690 + 48 hyperedges | SQLite KG |
| Communities | 85 | 2 rooms |
| Files Indexed | 36 chunks (~288 docs) | 131 processed |
| Coverage | All markdown + images | All text files |
| Search Type | Structural/Graph | Semantic/Hybrid |
| Update Trigger | Manual (regenerate.py) | Auto (hooks) + Manual |

---

*Last updated: 2026-05-02*
