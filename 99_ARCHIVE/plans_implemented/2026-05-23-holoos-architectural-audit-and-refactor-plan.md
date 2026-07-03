# HoloOS Architectural Audit & Systemic Refactor Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Establish a high-performance, systems-theory based CLI navigation and R&D pipeline that eliminates physical directory traversal fatigue for AI-agents and human researchers, resolves Drive-Shadow coupling deadlocks, and introduces local semantic search.

**Architecture:** We implement a local SQLite FTS5 index combined with flat-array pure-Python Cosine Similarity over lazy-loaded API vector embeddings. The synthesis pipeline is refactored into a Multi-Scale Convergent compilation loop (the "Dough-Kneader Pipeline") that nests local-micro contexts within meso-macro systemic containers, while metadata updates are managed via atomic, state-transition transactions.

**Tech Stack:** Python 3.10+, SQLite3, NumPy, PyYAML, Inquirer (for TUI), Click (for CLI parsing).

---

## 1. Systemic Terminology & Frontmatter Schema

To ensure that the Holarchical operating system is intuitive for both human researchers and autonomous AI-agents, all metadata and validation states are aligned with formal integral systems theory. 

### 1.1 Ingestion & Metatheory Progression (The "Flour-to-Bread" Transition)
Raw evidence ingested into `_Evidence/` moves through four metabolic phases, mirroring the assimilation of exterior environmental information into interior structural structures.

| Traditional Phase | Systems-Theory Term | Ingestion Status Value | Validation Strictness Threshold |
|---|---|---|---|
| `raw-flour` | **Raw Catalyst** | `raw-catalyst` | **Zero validation**: Stub frontmatter accepted with minimal fields. |
| `hydrated` | **Gestalt Formation** | `gestalt-formation` | **Loose validation**: Enforces type, quadrant, and aspect bounds. |
| `structural-integration` | **Structural Integration** | `structural-integration` | **Moderate validation**: Enforces inter-aspect linkages and Drive-Shadow coupling. |
| `baked` | **Systemic Crystallization** | `systemic-crystallization` | **Strict validation**: Zero undetermined fields allowed; metadata loop closed. |

### 1.2 Standardized Frontmatter Schemas

#### A. Tetra-Quadrantic Integrative Files (`_INTEGRAL_COHERENCE.md`, `_SHADOW_ANALYSIS.md`, Layer 16 `_INTEGRATIVE_UNIFIED_UNDERSTANDING.md`)
```yaml
---
synthesis_status: ai-draft | reviewed | published
generated_by: template-05-integral-coherence
generated_at: 2026-05-23T14:15:30Z
holon_id: H.S11.T01.india
compilation_vantage_resolution: meso | macro | micro | deep
cross_references:
  - holon_id: H.S11.T01.china
    relation_type: dialectic_polarity_tension
---
```

#### B. Quadrant-Specific Files (`UL/_focal/_OVERVIEW.md`)
```yaml
---
synthesis_status: ai-draft | reviewed | published
generated_by: template-03-quadrant-overview
generated_at: 2026-05-23T14:15:30Z
holon_id: H.S11.T01.india
quadrant: UL
aspects_covered:
  - Significator_Configuration
  - Embedded_Unconscious_Map
stage_heatmap:
  L4: 0.2
  L5a: 0.7
  L5b: 0.1
---
```

#### C. Raw/Processed Evidence Files (`_Evidence/Primary/*.md`)
```yaml
---
metabolic_ingestion_state: raw-catalyst | gestalt-formation | structural-integration | systemic-crystallization
ingested_by: user-or-agent-id
ingested_at: 2026-05-23T14:15:30Z
holon_id: H.S11.T01.india
target_quadrant: UL
target_aspect: Significator_Configuration
reliability_score: 0.85
source_type: academic_journal | primary_text | ai_observation
---
```

#### D. Theater Staging Files (`_Theaters/*.md`)
```yaml
---
theater_id: th-kashmir-border-01
holon_id: H.S11.T01.india
dynamics_stage: L5a
primary_actors:
  - modi
  - pakistani-counterparts
drive_vectors_active:
  - primary_vector: defensive-consolidation
    momentum: moderate
shadow_triggers:
  - submergent_knot: partition-trauma-1947
    projection_target: lr-pakistan
---
```

---

## 2. Architectural Design of the Engine

```
                                  [CLI CONTROLLER (holos.py)]
                                               │
             ┌─────────────────────────────────┼────────────────────────────────┐
             ▼                                 ▼                                ▼
    [TRANSITION ENGINE]                 [SEARCH ENGINE]               [COMPILER PIPELINE]
    - update-meta                       - FTS5 keyword index          - Multi-scale sweep
    - Prevent deadlocks                 - Pure-Python cosine sim      - Progressive contraction pipeline
    - Auto-transition states            - Lazy embedding cache        - Ambient scale-coupling
```

### 2.1 The Metadata Transition Engine
When co-dependent fields in `_meta.yaml` are modified, the transition engine executes a multi-state validation transaction.
If `distortion_mode` is updated to `isolation`, the engine automatically transitions `drives.momentum` to `stagnant` and `drives.inertia` to `extreme`, notifying the user instead of throwing an unhandled validation exception.

### 2.2 Local Semantic Search Engine
Stores the text of all `.md` files in a local SQLite database (`.holos_index.db`) using the FTS5 extension.
Embeddings are fetched from the active synthesis LLM on a lazy-evaluation basis when a file reaches the `gestalt-formation` state. For semantic queries, flat cosine similarity is calculated over a pre-loaded NumPy memory array, avoiding complex native database binary dependencies.

### 2.3 The Multi-Scale Convergent Compiler
Performs bottom-up aggregation and top-down context propagation. LL and LR quadrants of sub-holons inherit context from their super-holon parents, while super-holon UL and UR syntheses contract down to summarize the structural center of gravity of sub-holons.

---

## 3. Implementation Tasks

### Task 1: Schematic Ingestion Tolerances and Soft Validation

**Files:**
- Modify: `_INSTRUMENTS/lib/validate.py`
- Test: `_INSTRUMENTS/tests/test_validation.py`

- [ ] **Step 1: Write a test verifying that raw catalyst files bypass strict validations**

```python
# _INSTRUMENTS/tests/test_validation.py
import pytest
from lib.validate import validate_file_content

def test_raw_catalyst_validation_tolerance():
    # A raw catalyst file with blank or un Kneaded fields should not crash
    raw_content = """---
metabolic_ingestion_state: raw-catalyst
holon_id: H.S11.T01.india
target_quadrant: UL
target_aspect: Significator_Configuration
---
Some unstructured raw flour notes here.
"""
    # Validation should pass successfully for raw-catalyst
    result, errors = validate_file_content(raw_content)
    assert result is True
    assert len(errors) == 0
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest _INSTRUMENTS/tests/test_validation.py::test_raw_catalyst_validation_tolerance`
Expected: FAIL (either validate_file_content doesn't support metabolic_ingestion_state or crashes on missing fields)

- [ ] **Step 3: Modify validate.py to implement soft validation tolerances**

Ensure that if `metabolic_ingestion_state` is `raw-catalyst`, any strict checks (like empty arrays or missing drives) are bypassed.

```python
# _INSTRUMENTS/lib/validate.py
def validate_file_content(content: str):
    import yaml
    try:
        frontmatter, body = parse_frontmatter(content)
        state = frontmatter.get('metabolic_ingestion_state', 'systemic-crystallization')
        
        if state == 'raw-catalyst':
            # Softest check: just verify ID and quadrant/aspect keys exist
            required = ['holon_id', 'target_quadrant', 'target_aspect']
            missing = [k for k in required if k not in frontmatter]
            if missing:
                return False, [f"Missing required raw fields: {missing}"]
            return True, []
            
        # For non-raw, run full JSON schema or aspect validations
        return run_full_validation(frontmatter, body)
    except Exception as e:
        return False, [str(e)]
```

- [ ] **Step 4: Verify test passes**

Run: `pytest _INSTRUMENTS/tests/test_validation.py::test_raw_catalyst_validation_tolerance`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add _INSTRUMENTS/lib/validate.py _INSTRUMENTS/tests/test_validation.py
git commit -m "feat: implement soft validation tolerances for raw-catalyst evidence"
```

---

### Task 2: Metadata Transition Engine (Avoiding Deadlocks)

**Files:**
- Create: `_INSTRUMENTS/lib/transitions.py`
- Test: `_INSTRUMENTS/tests/test_transitions.py`

- [ ] **Step 1: Write a test for atomic Drive-Shadow transitions**

```python
# _INSTRUMENTS/tests/test_transitions.py
import pytest
from lib.transitions import execute_state_transition

def test_boundary_isolation_transitions_codependencies():
    initial_meta = {
        "metabolic_dynamics": {
            "contact_boundary": {
                "distortion_mode": "confluence"
            }
        },
        "drives_and_shadows": {
            "drives": {
                "momentum": "high",
                "inertia": "low"
            }
        }
    }
    
    # Transitioning to isolation should auto-correct drive metrics to prevent validation failures
    updated_meta, logs = execute_state_transition(initial_meta, "contact_boundary.distortion_mode", "isolation")
    
    assert updated_meta["metabolic_dynamics"]["contact_boundary"]["distortion_mode"] == "isolation"
    assert updated_meta["drives_and_shadows"]["drives"]["momentum"] == "stagnant"
    assert updated_meta["drives_and_shadows"]["drives"]["inertia"] == "extreme"
    assert any("Auto-corrected drives.momentum" in log for log in logs)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest _INSTRUMENTS/tests/test_transitions.py`
Expected: FAIL (ModuleNotFoundError or transitions not defined)

- [ ] **Step 3: Implement transitions.py state correction logic**

```python
# _INSTRUMENTS/lib/transitions.py

def execute_state_transition(meta: dict, key: str, value: str) -> tuple[dict, list[str]]:
    import copy
    updated = copy.deepcopy(meta)
    logs = []
    
    if key == "contact_boundary.distortion_mode":
        updated["metabolic_dynamics"]["contact_boundary"]["distortion_mode"] = value
        if value == "isolation":
            if updated.get("drives_and_shadows", {}).get("drives", {}).get("momentum") != "stagnant":
                updated["drives_and_shadows"]["drives"]["momentum"] = "stagnant"
                logs.append("Auto-corrected drives.momentum to 'stagnant' due to boundary isolation (Stagnation Rule).")
            if updated.get("drives_and_shadows", {}).get("drives", {}).get("inertia") != "extreme":
                updated["drives_and_shadows"]["drives"]["inertia"] = "extreme"
                logs.append("Auto-corrected drives.inertia to 'extreme' due to boundary isolation.")
                
        elif value == "confluence":
            if updated.get("drives_and_shadows", {}).get("drives", {}).get("primary_vector") != "erratic":
                updated["drives_and_shadows"]["drives"]["primary_vector"] = "erratic"
                logs.append("Auto-corrected drives.primary_vector to 'erratic' due to boundary confluence (Dissolution Rule).")
                
    return updated, logs
```

- [ ] **Step 4: Verify test passes**

Run: `pytest _INSTRUMENTS/tests/test_transitions.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add _INSTRUMENTS/lib/transitions.py _INSTRUMENTS/tests/test_transitions.py
git commit -m "feat: implement metadata state transition engine to resolve coupling deadlocks"
```

---

### Task 3: Local Hybrid Search (SQLite FTS5 + Flat Cosine NumPy Engine)

**Files:**
- Create: `_INSTRUMENTS/lib/search.py`
- Test: `_INSTRUMENTS/tests/test_search.py`

- [ ] **Step 1: Write a test for keyword & semantic searching**

```python
# _INSTRUMENTS/tests/test_search.py
import pytest
from lib.search import SearchIndex

def test_hybrid_search():
    index = SearchIndex(":memory:")
    index.add_document("H.S11.T01.india", "The shadow projection ecology here targets the corporate media class.", [0.1, 0.8, -0.3])
    index.add_document("H.S11.T01.china", "Centralized economic and governance networks dictate LR dynamics.", [-0.5, 0.2, 0.9])
    
    # Test FTS Keyword
    fts_results = index.search_keyword("corporate media")
    assert len(fts_results) > 0
    assert fts_results[0]["holon_id"] == "H.S11.T01.india"
    
    # Test Semantic Vector
    semantic_results = index.search_semantic([0.15, 0.75, -0.25], top_k=1)
    assert len(semantic_results) == 1
    assert semantic_results[0]["holon_id"] == "H.S11.T01.india"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest _INSTRUMENTS/tests/test_search.py`
Expected: FAIL

- [ ] **Step 3: Implement search.py using SQLite FTS5 and pure-Python Cosine similarity**

```python
# _INSTRUMENTS/lib/search.py
import sqlite3
import numpy as np

class SearchIndex:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
        self.create_tables()
        self.vector_cache = {} # holon_id -> array
        
    def create_tables(self):
        self.conn.execute("CREATE TABLE IF NOT EXISTS docs (holon_id TEXT, content TEXT, embedding BLOB)")
        self.conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS docs_fts USING fts5(holon_id, content)")
        self.conn.commit()
        
    def add_document(self, holon_id: str, content: str, embedding: list[float]):
        emb_bytes = np.array(embedding, dtype=np.float32).tobytes()
        self.conn.execute("INSERT INTO docs VALUES (?, ?, ?)", (holon_id, content, emb_bytes))
        self.conn.execute("INSERT INTO docs_fts VALUES (?, ?)", (holon_id, content))
        self.conn.commit()
        self.vector_cache[holon_id] = np.array(embedding, dtype=np.float32)
        
    def search_keyword(self, query: str):
        cursor = self.conn.execute("SELECT holon_id, content FROM docs_fts WHERE docs_fts MATCH ?", (query,))
        return [{"holon_id": r[0], "content": r[1]} for r in cursor.fetchall()]
        
    def search_semantic(self, query_vector: list[float], top_k: int = 5):
        qv = np.array(query_vector, dtype=np.float32)
        q_norm = np.linalg.norm(qv)
        if q_norm == 0:
            return []
            
        scores = []
        for holon_id, ev in self.vector_cache.items():
            ev_norm = np.linalg.norm(ev)
            if ev_norm == 0:
                continue
            cos_sim = np.dot(qv, ev) / (q_norm * ev_norm)
            scores.append((holon_id, float(cos_sim)))
            
        scores.sort(key=lambda x: x[1], reverse=True)
        return [{"holon_id": h[0], "score": h[1]} for h in scores[:top_k]]
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest _INSTRUMENTS/tests/test_search.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add _INSTRUMENTS/lib/search.py _INSTRUMENTS/tests/test_search.py
git commit -m "feat: implement sqlite fts5 and flat cosine search indexer"
```

---

### Task 4: CLI Command Integrations (gaps, view, search, explore)

**Files:**
- Modify: `_INSTRUMENTS/cli/holos.py`
- Test: Manually execute new CLI subcommands via `/holos`

- [ ] **Step 1: Implement the view subcommand**

Add command mapping:
```python
# _INSTRUMENTS/cli/holos.py
@click.command()
@click.argument('holon_id')
@click.option('--quadrant', default=None)
@click.option('--aspect', default=None)
def view(holon_id, quadrant, aspect):
    """View synthesis and overview files instantly."""
    from lib.paths import resolve_holon_path
    # Implementation logic to locate overview markdown and print to stdout
```

- [ ] **Step 2: Implement the gaps subcommand**

Analyzes the directory hierarchy across all 68 taxonomy targets. Lists missing quadrants or folders where stage files are absent.

- [ ] **Step 3: Implement the explore subcommand**

Starts an interactive terminal menu using `inquirer` or simple click prompts allowing researchers to drill down into the holarchical structure.

- [ ] **Step 4: Implement context-pack**

Packs nested parent-child context. E.g., for target `H.S11.T01.india.modi`, it packages `universe._meta.yaml`, `earth._meta.yaml`, `india._meta.yaml` and injects them as an explicit multi-scale prompt header.

- [ ] **Step 5: Verify new subcommands locally**

Run: `./holos view H.S11.T01.india --quadrant UL`
Run: `./holos gaps`
Expected: Clean prints to terminal

- [ ] **Step 6: Commit changes**

```bash
git add _INSTRUMENTS/cli/holos.py
git commit -m "feat: expose view, gaps, context-pack, and search subcommands in holos CLI"
```

---

## 4. Architectural Verification Metrics

A successful refactor must show zero regression against the active `universe` holon synthesis.

1. **Repo Validation Health**: `./holos check` returns `0 errors, 0 warnings`.
2. **Execution Overhead**: `holos search` semantic lookup completes in `< 50ms` for up to 5,000 document vector queries.
3. **Transition Resilience**: Manually changing any contact boundary values via `./holos update-meta` successfully propagates co-dependent field updates to `_meta.yaml` without breaking validity constraints.
