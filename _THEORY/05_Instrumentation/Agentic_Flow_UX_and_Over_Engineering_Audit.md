---
synthesis_status: canonical-hypothesis
generated_at: 2026-07-03 00:00:00+05:30
realm: instrumentation
subtitle: Agentic-Flow UX Audit + Over-Engineering Ponytail Audit
scope_notice: canonical
---
# Agentic-Flow UX Audit + Over-Engineering Audit

## Part 1: Over-Engineering Audit (ponytail pass)

> Ranked biggest cut first. Tags: delete, stdlib, native, yagni, shrink.

1. **delete** `topological_risk.py` (924 lines). Borrowed rigor (epistemology obligation 5), 0 CLI references, archived whitepaper. Replace with: nothing — if needed, re-derive from the anchor. [_INSTRUMENTS/lib/topological_risk.py]
2. **delete** `migrate_v4_populate_drives_shadows.py` (2621 lines). One-time v3→v4 migration script, already executed. Replace with: nothing — migration is complete. [_INSTRUMENTS/migrate_v4_populate_drives_shadows.py]
3. **delete** `generate_batch_synthesis.py` (894 lines). One-time batch generation script, no CLI integration. Replace with: `holos synthesize --batch` if needed. [_INSTRUMENTS/generate_batch_synthesis.py]
4. **delete** `migrate_v4_populate.py` (5841 lines total across 5 files). One-time v4 migration scripts, all executed. Replace with: nothing. [_INSTRUMENTS/migrate_v4_populate*.py, fix_boundary_depth_n.py]
5. **delete** `09_pasted_general_overview.json` (801 lines). Duplicate of `00_general_overview.json` (same source, different filename). Replace with: nothing — keep the canonical `00_general_overview.json`. [_RESEARCH/witnesses/rays/09_pasted_general_overview.json]
6. **delete** `dimension_scaling.py` (464 lines). 0 references in CLI/agent_api/exploration. Implements Doc 05 (IID) which is canonical-hypothesis but not yet operationalized. Replace with: re-add when `holos infinity` command is built. [_INSTRUMENTS/lib/dimension_scaling.py]
7. **delete** `protocol_engine.py` (410 lines). 0 references in CLI/agent_api/exploration. Implements Doc 19 (8-step protocol) but superseded by `specialization.py` which covers the mechanism. Replace with: nothing — specialization.py subsumes it. [_INSTRUMENTS/lib/protocol_engine.py]
8. **delete** `transmutation_cycle.py` (531 lines). 0 references in CLI/agent_api/exploration. Implements a 7-step catalyst processing pipeline that overlaps with specialization.py. Replace with: nothing — specialization.py covers the mechanism. [_INSTRUMENTS/lib/transmutation_cycle.py]
9. **delete** `meta_compat.py` (152 lines). 0 references in CLI/agent_api/exploration. v4/v5 compat layer — migrations are complete, compat no longer needed. Replace with: nothing. [_INSTRUMENTS/lib/meta_compat.py]
10. **shrink** `07_Cross_Domain_Integration/` (6 files, ~7000 lines). References stale "CivilizationOS" name, dated January 2026. Either archive or update. Replace with: archive to `99_ARCHIVE/` if stale; update name if active. [_THEORY/07_Cross_Domain_Integration/]
11. **shrink** `holos.py` CLI (4647 lines). 103+ subcommands, many subsumed by `holos holograph`. Consider deprecating `context`, `info`, `state`, `goldilocks` as standalone commands (keep as aliases to `holograph` with preset flags). Replace with: `holos holograph` presets. [_INSTRUMENTS/cli/holos.py]
12. **shrink** `scaffold.py` (1090 lines). ~600 lines of hardcoded research prompts using borrowed Integral/Spiral Dynamics vocabulary (epistemology violation). Replace with: derive prompts from the ontology or remove. [_INSTRUMENTS/lib/scaffold.py]
13. **shrink** `tetra_axes_levels.yaml` (1070 lines). Per-level archetype names conflict with Doc 03.2's 22-named-archetype system. Replace with: align with the canonical archetype system. [_INSTRUMENTS/schemas/taxonomy/tetra_axes_levels.yaml]

**Net removable: ~7,500 lines of code + ~7,000 lines of stale theory = ~14,500 lines.**
**Dependencies removable: scipy (only used by topological_risk.py).**

---

## Part 2: Agentic-Flow UX Audit

### Flow 1: Discovery (finding holons to research)

**Current UX:** `holos find`, `holos query`, `holos tree`, `holos list`, `holos search`

**Assessment:** ⚠️ **Fragmented** — 5 commands for discovery is too many. An agent doesn't know which to use.

**Gap:** No unified discovery command. `holos find` does substring search; `holos query` does multi-axis filter; `holos tree` shows hierarchy; `holos list` lists all; `holos search` does full-text. The agent must guess which to use.

**Recommendation:** Make `holos find` the unified discovery entry point with flags for each mode:
```bash
holos find <query>           # substring search (default)
holos find --filter scale=S11,type-class=sharer-sto  # multi-axis filter
holos find --tree            # hierarchy view
holos find --search "text"   # full-text search
```

### Flow 2: Context Fetch (understanding a holon)

**Current UX:** `holos holograph` (primary), `holos context` (legacy), `holos info`, `holos state`, `holos goldilocks`

**Assessment:** ✅ **OPTIMAL with `holos holograph`** — the new command is the ideal UX. The legacy commands (`context`, `info`, `state`, `goldilocks`) are now redundant.

**Gap:** The legacy commands still exist, creating confusion. An agent might use `holos context` instead of `holos holograph` and miss the shadow/ray/substrate/involution data.

**Recommendation:** Add deprecation notices to `holos context`, `holos info`, `holos state`, `holos goldilocks` pointing to `holos holograph`. Eventually remove them (or keep as thin aliases).

### Flow 3: Metabolic Computation (computing a holon's state)

**Current UX:** `holos attractor compute`, `holos health --compute`, `holos archetype show`, `holos specialize`, (no `holos shadow` or `holos ray` as standalone)

**Assessment:** ⚠️ **Incomplete** — `holos shadow` and `holos ray` don't exist as standalone commands (they're only accessible via `holos holograph`). An agent that wants JUST the shadow config or JUST the ray-center must use `holos holograph --include shadow` or `--include ray`.

**Gap:** No standalone `holos shadow <id>` or `holos ray <id>` commands. These were identified as gaps (G2, G3) in the CLI/MCP audit but were implemented only within the exploration engine, not as standalone commands.

**Recommendation:** Add `holos shadow <id>` and `holos ray <id>` as standalone commands (thin wrappers over the lib modules). This gives agents the option of targeted queries without the overhead of the full exploration.

### Flow 4: Relationship Exploration (mapping connections)

**Current UX:** `holos subgraph`, `holos bridge-list`, `holos motif`, `holos parents`, `holos children`, `holos relate`, `holos bridge`

**Assessment:** ✅ **GOOD** — the relationship commands are well-organized. `holos subgraph` is the primary exploration tool; `bridge-list`, `motif`, `parents`, `children` are targeted queries; `relate` and `bridge` are CRUD.

**Gap:** `holos subgraph` doesn't show the TOON format — it only outputs plain text or JSON. For consistency with `holos holograph`, it should support `--format toon`.

**Recommendation:** Add `--format toon` to `holos subgraph`.

### Flow 5: Synthesis (producing findings)

**Current UX:** `holos synthesize`, `holos submit-synthesis`, `holos validate`, `holos elevate`

**Assessment:** ✅ **GOOD** — the synthesis flow is well-structured. `synthesize` generates prompts; `submit-synthesis` writes + validates; `validate` re-runs gates; `elevate` is human-only.

**Gap:** `holos synthesize` generates a prompt FILE (`.prompt.md`) for an external LLM — it doesn't perform synthesis itself. An MCP-connected agent (Claude Desktop) would need to read the file, perform the synthesis, then submit it. This is a 3-step process that could be streamlined.

**Recommendation:** Consider adding `holos synthesize --inline` that returns the synthesis prompt as a TOON/JSON string (for MCP consumption) instead of writing a file.

### Flow 6: CRUD (creating and modifying holons)

**Current UX:** `holos create-holon`, `holos apply`, `holos move`, `holos delete`, `holos cascade`, `holos add-aspect`, `holos upgrade`, `holos upgrade-all`

**Assessment:** ✅ **GOOD** — the CRUD commands are comprehensive and well-organized.

**Gap:** `holos create-holon` doesn't automatically compute the attractor field, health, shadow, or ray-center. The agent must create the holon, then separately run `holos attractor compute`, `holos health --compute`, etc.

**Recommendation:** Add `--compute` flag to `holos create-holon` that automatically computes all metabolic state after scaffolding.

### Flow 7: Validation (checking integrity)

**Current UX:** `holos validate`, `holos check`, `holos audit`, `holos lint`, `holos validate-meta`, `holos check-structural`

**Assessment:** ⚠️ **Fragmented** — 6 validation commands is too many. An agent doesn't know which to use.

**Gap:** `holos check` is the "all-in-one" (refresh + validate + audit + structural), but the agent might not know this. The other 5 are subsets.

**Recommendation:** Make `holos check` the primary validation entry point. Add deprecation notices to the subset commands pointing to `holos check --full`.

### Flow 8: Provenance (tracking research history)

**Current UX:** `holos kb`, `holos provenance`, `holos kb-ensure-all`

**Assessment:** ✅ **GOOD** — provenance is well-structured.

**Gap:** None significant. `holos kb` is the CRUD interface; `holos provenance` is the query interface.

---

## Part 3: Summary

### Over-Engineering Cuts (ranked)

| # | Tag | What to cut | Lines saved | Replacement |
|---|---|---|---|---|
| 1 | delete | topological_risk.py | 924 | Re-derive from anchor if needed |
| 2 | delete | migrate_v4_populate_drives_shadows.py | 2621 | Migration complete |
| 3 | delete | generate_batch_synthesis.py | 894 | holos synthesize --batch |
| 4 | delete | migrate_v4_populate*.py + fix_*.py (5 files) | 5841 | Migrations complete |
| 5 | delete | 09_pasted_general_overview.json | 801 | Keep 00_general_overview.json |
| 6 | delete | dimension_scaling.py | 464 | Re-add when holos infinity is built |
| 7 | delete | protocol_engine.py | 410 | Specialization.py subsumes |
| 8 | delete | transmutation_cycle.py | 531 | Specialization.py subsumes |
| 9 | delete | meta_compat.py | 152 | Migrations complete |
| 10 | shrink | 07_Cross_Domain_Integration/ | 7000 | Archive or update |
| 11 | shrink | scaffold.py prompts | 600 | Derive from ontology |
| **Total** | | | **~14,500** | |

### Agentic-Flow UX Gaps

| Flow | Status | Gap | Fix |
|---|---|---|---|
| Discovery | ⚠️ Fragmented | 5 commands for discovery | Unify into `holos find` with flags |
| Context fetch | ✅ Optimal | Legacy commands confusing | Deprecate `context/info/state/goldilocks` → `holograph` |
| Metabolic computation | ⚠️ Incomplete | No standalone `holos shadow` / `holos ray` | Add as thin wrappers |
| Relationship exploration | ✅ Good | No TOON format on subgraph | Add `--format toon` to subgraph |
| Synthesis | ✅ Good | synthesize writes file, not inline | Add `--inline` flag |
| CRUD | ✅ Good | No auto-compute on create | Add `--compute` to create-holon |
| Validation | ⚠️ Fragmented | 6 validation commands | Make `holos check` primary |
| Provenance | ✅ Good | None | None |
