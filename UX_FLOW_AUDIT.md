# UX-Flow Audit — The New-Agent Simulation

> **Method:** simulated a new agent arriving at the repo, following the HANDOFF.md
> navigation guide, and attempting to perform the golden/ideal R&D trajectory.
> **Found:** 7 bugs/gaps that would block or confuse a new agent.

---

## The Golden/Ideal Trajectory

A new agent arriving at HoloOS should be able to:

1. **Orient** — read HANDOFF.md, run `holos docs --lens`, run `holos joints stats`
2. **Navigate the framework** — read key docs, browse the archetype grid, browse the theory-docs tree
3. **Identify work** — find HIGH-priority open joints, pick one to work on
4. **Process a catalyst** — record the catalyst, run the 5-phase protocol, produce a new doc or holon
5. **Scaffold a KB holon** — create a general-holon or specific-holon in `_CREATION/`
6. **Validate** — run `holos validate` to check everything is coherent
7. **Commit + push** — save the work

---

## The Findings (7 bugs/gaps, ranked by severity)

### BUG 1 — `create-holon` crashes when `--parent` is not used (LOAD-BEARING)

**What happens:** `holos create-holon universe --name Universe --type T00 --scale S00 --type-name universe` crashes with `UnboundLocalError: cannot access local variable 'sc' where it is not associated with a value`.

**Root cause:** the `sc` (scaffold module) is imported INSIDE the `elif args.parent:` branch (line 86) but is USED at line 103 (`sc.scaffold_holon(...)`) which is OUTSIDE the branch. When `--parent` is not provided (the `special == "root"` case), `sc` is never imported.

**Fix applied:** moved `from lib import scaffold as sc` to the top of `cmd_create_holon()` (line 64), before the branch logic. ✅ FIXED

**Impact:** without this fix, NO root-level holon can be created. Since the KB starts empty, the FIRST holon MUST be a root-level holon (no parent). This blocks the entire KB population workflow.

### BUG 2 — `--parent` expects a holon_id but the agent doesn't know the ID format (LOAD-BEARING)

**What happens:** after creating the universe holon, the agent tries `--parent H.S00.T00.universe` (the old format), but the scaffold generated `H.N.D7.S1.C0.RC.universe` (the new canonical format). The agent has to read the `_meta.yaml` to discover the actual holon_id.

**Root cause:** the `create-holon` command's `--parent` flag uses `find_holon_by_id()` which requires the EXACT holon_id. But the agent doesn't know the ID format — the old format (H.S00.T00.universe) and the new format (H.N.D7.S1.C0.RC.universe) coexist, and the agent doesn't know which one was generated.

**Ideal fix:** `--parent` should accept EITHER a holon_id OR a path (e.g., `_CREATION/universe`). The `find_holon_by_id()` function should fall back to a path-based search if the ID lookup fails.

**Workaround:** the agent must `cat _CREATION/universe/_meta.yaml | grep holon_id` to discover the actual ID. This is an extra step that breaks the flow.

**Impact:** the agent gets stuck after creating the root holon — can't create child holons without knowing the parent's exact ID. This blocks the KB population workflow.

### BUG 3 — `holon_type: 'General-Science'` is not in the schema's enum (MEDIUM)

**What happens:** after scaffolding a psychology holon with `--type-name "General-Science"`, `holos validate` reports: `holon_type: 'General-Science' is not one of ['aesthetic_movement', 'argument', ...]`.

**Root cause:** the `holon_meta.schema.json`'s `holon_type` enum doesn't include `General-Science` or `General-Holon`. The taxonomy (`holon_type_placement`) has these types, but the schema doesn't.

**Ideal fix:** add `General-Science`, `General-Holon`, and `Specific-Holon` to the `holon_type` enum in `holon_meta.schema.json`. Or better: make `holon_type` a free-form string (not an enum) since the taxonomy is extensible.

**Impact:** any general-science holon fails validation. The agent sees an error and doesn't know if the holon is valid or not.

### BUG 4 — The scaffolded holon has BOTH old v4 blocks AND new v2 fields (MEDIUM)

**What happens:** the scaffolded psychology holon has both the old v4 flat blocks (`metabolic_dynamics`, `evolutionary_dynamics`, `drives_and_shadows`) AND the new v2 fields (`_STRATIFIED_INFLUENCES.md`, `_SYNTHESIS_COORDINATION.md`). The validator warns: `Old v4 flat blocks present. Run 'holos migrate v4-to-v5'`.

**Root cause:** the scaffold generates the v4 `_meta.yaml` (from `scaffold.py`'s `meta_dict`) AND the v2 templates (`_STRATIFIED_INFLUENCES.md`, `_SYNTHESIS_COORDINATION.md`). The two are not integrated — the v4 `_meta.yaml` is the bloated 39-property version, while the v2 templates are the clean holonic version.

**Ideal fix:** implement the v6.0 → v2.0 schema migration (J-KBHOLON-1) so the scaffold generates the v2 `_meta.yaml` (the clean ~15-property version per 08.8.35), not the v4 bloated version.

**Impact:** every scaffolded holon has inconsistent metadata — the `_meta.yaml` is v4 (bloated), while the `_STRATIFIED_INFLUENCES.md` and `_SYNTHESIS_COORDINATION.md` are v2 (clean). The agent doesn't know which to trust.

### BUG 5 — `theory-docs lineage` returns only the anchor (no derivation chain) (LOW)

**What happens:** `holos theory-docs lineage 02_Ontology/08.8.40_The_Archetypal_Mind_Correlation.md` returns only the doc itself as the anchor — no derivation chain. The lineage shows `🏛️ [anchor] 02_Ontology/08.8.40...` with no parent docs.

**Root cause:** the `get_lineage()` function follows `derives_from` and `derivation_parent` edges in the typed-edge graph. But the docs use `related_documents` (the v1 schema's flat list), not the v2 schema's `bridges` with `type: derives_from`. The lineage function can't find any `derives_from` edges because the docs don't have them.

**Ideal fix:** either (a) migrate the docs to the v2 schema (J-TDHOLON-1) so the `bridges` are populated, or (b) enhance the lineage function to INFER the derivation chain from the `related_documents` list (treating all `related_documents` as `references` edges, which it already does, but also inferring `derives_from` from the doc's frontmatter).

**Impact:** the agent can't trace the derivation lineage from any doc back to the trusted anchor. This breaks the epistemological-grounding workflow.

### BUG 6 — J-ARCH-6 is marked OPEN but the `holos archetypes` CLI IS implemented (LOW)

**What happens:** `holos joints show J-ARCH-6` shows `🔴 J-ARCH-6 [OPEN]: The holos archetypes CLI command`. But the CLI IS implemented (`holos archetypes` works with 8 subcommands).

**Root cause:** the joint was registered before the implementation. The OPEN_JOINTS.md hasn't been updated to mark J-ARCH-6 as RESOLVED.

**Ideal fix:** mark J-ARCH-6 as 🟢 RESOLVED in OPEN_JOINTS.md.

**Impact:** the agent sees J-ARCH-6 as open work and might re-implement it. Minor confusion, not a blocker.

### BUG 7 — The HANDOFF.md says "287 joints across 33 series" but the actual count is different (LOW)

**What happens:** the HANDOFF.md says "287 joints across 33 series" but `holos joints stats` reports "287 joints, 33 series" — so this is actually correct. However, the HANDOFF.md also says "148 docs" but `holos theory-docs` reports "148 docs" — also correct. The issue is that the HANDOFF.md was written BEFORE the ponytail audit (which deleted files), so the counts might be stale.

**Root cause:** the HANDOFF.md is a snapshot — it was accurate when written but may not reflect the latest state.

**Ideal fix:** the HANDOFF.md should include a "last verified" timestamp and instruct the agent to run `holos joints stats` and `holos theory-docs` to get the current counts.

**Impact:** minor — the agent should run the commands anyway per the HANDOFF.md's navigation guide.

---

## The Golden Trajectory vs. The Actual Experience

| Step | Golden Trajectory | Actual Experience | Gap? |
|---|---|---|---|
| 1. Orient (read HANDOFF, run lens, run joints stats) | ✅ Works perfectly | ✅ Works perfectly | None |
| 2. Navigate (read docs, browse archetypes, browse tree) | ✅ Works perfectly | ✅ Works perfectly | None |
| 3. Identify work (find HIGH-priority joints) | ✅ Works perfectly | ✅ Works perfectly | None |
| 4. Process a catalyst (record + 5-phase protocol) | ❌ `holos catalyst` not implemented | ❌ Not possible — J-RND-1 is still OPEN | **BLOCKER** |
| 5. Scaffold a KB holon | ✅ `holos create-holon` works (after BUG 1 fix) | ⚠️ Works but parent ID format is confusing (BUG 2) + validation fails (BUG 3) + metadata inconsistent (BUG 4) | **PARTIAL** |
| 6. Validate | ✅ `holos validate` works | ⚠️ Works but reports errors for valid holons (BUG 3) | **PARTIAL** |
| 7. Commit + push | ✅ Standard git | ✅ Standard git | None |

---

## The Critical Blockers (what prevents the agent from proceeding)

**BLOCKER 1: `holos catalyst` is not implemented (J-RND-1).** The agent cannot process an incoming catalyst through the 5-phase protocol. This is the ENTRY POINT for the entire R&D workflow — without it, the agent can only read docs and browse the framework, not DO R&D.

**BLOCKER 2: `holos optimize` is not implemented (J-RND-2).** The agent cannot run the 5-phase protocol on a specific holon. This is the OPERATIONAL FORM of the protocol — without it, the protocol is theoretical.

**BLOCKER 3: The KB scaffold produces inconsistent metadata (BUG 4).** The scaffolded holon has v4 `_meta.yaml` (bloated) alongside v2 templates (clean). The agent doesn't know which to trust. The v6.0 → v2.0 schema migration (J-KBHOLON-1) is not implemented.

---

## Recommended Fixes (priority order)

1. **Fix BUG 1** (sc import) — DONE ✅
2. **Implement J-RND-1** (`holos catalyst --intake`) — the R&D workflow entry point
3. **Implement J-RND-2** (`holos optimize <holon_id>`) — the 5-phase protocol operational form
4. **Fix BUG 2** (parent ID format) — make `--parent` accept paths OR IDs
5. **Fix BUG 3** (holon_type enum) — add General-Science to the schema
6. **Fix BUG 4** (v4/v2 inconsistency) — implement the v6.0 → v2.0 migration (J-KBHOLON-1)
7. **Fix BUG 5** (lineage) — infer derivation chains from related_documents
8. **Fix BUG 6** (J-ARCH-6 status) — mark as RESOLVED in OPEN_JOINTS.md
9. **Fix BUG 7** (HANDOFF staleness) — add "last verified" timestamp
