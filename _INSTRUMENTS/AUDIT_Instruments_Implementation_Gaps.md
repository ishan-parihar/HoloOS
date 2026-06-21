# AUDIT: _INSTRUMENTS CLI Implementation Gaps for 5-Octave Model

**Date:** 2026-06-21  
**Schema Target:** v6.0 (5-octave _CREATION)  
**Current State:** Mixed — lib/ updated, CLI partially updated, scaffold_full_kb.py ready but not run, live data still v4.0-era 3-octave + XO

---

## Executive Summary

The _INSTRUMENTS codebase is in a **split-brain state**: `lib/paths.py` and `scaffold_full_kb.py` correctly define the 5-octave model (CO/LO/LiO/SO/GO), but the core orchestration module `lib/octave_scaffold.py` and the CLI (`cli/holos.py`) are still hardcoded for the old 3-octave model (causal/subtle/gross) plus XO. The full-kb scaffold script has never been run against the live vault. This means **you cannot yet recreate _CREATION with the 5-octave model using the CLI**.

---

## 1. Critical Blockers (CLI will crash or produce wrong results)

### 1.1 `scaffold octave list` crashes with KeyError

```
KeyError: 'tetra_coordinates'
```

**File:** `_INSTRUMENTS/cli/holos.py:3740`  
**Cause:** `cmd_scaffold_octave` calls `list_octaves()` and then accesses `o['tetra_coordinates']` and `o['levels']`, but `list_octaves()` in `octave_scaffold.py` returns dicts with keys `{name, densities, sub_densities, level_positions, realm}` — no `tetra_coordinates` or `levels` key.  
**Impact:** The `scaffold octave list` command is completely broken.

### 1.2 `scaffold_both_octaves` does not exist

**File:** `_INSTRUMENTS/cli/holos.py:3750`  
**Code:** `results = osf.scaffold_both_octaves(repo_root, dry_run)`  
**Cause:** `octave_scaffold.py` has no function named `scaffold_both_octaves`. It only has `scaffold_causal_octave`, `scaffold_subtle_octave`, `scaffold_gross_octave`, and `scaffold_all_octaves`.  
**Impact:** Running `scaffold octave both` will crash with `AttributeError`.

### 1.3 CLI help says "causal, subtle, both" — not the 5-octave codes

**File:** `_INSTRUMENTS/cli/holos.py:5486`  
**Help text:** `Octave name: causal, subtle, both, or 'list' to show available`  
**Should be:** `Octave name: CO, LO, LiO, SO, GO, all, or 'list'`  
**Impact:** Users have no way to know the new octave codes exist.

### 1.4 `create-holon --octave-id` help says "causal, subtle, gross"

**File:** `_INSTRUMENTS/cli/holos.py:5476`  
**Code:** `help="Octave identifier (causal, subtle, gross)"`  
**Impact:** Misleading — should list all 5 octave codes.

---

## 2. Core Module Gaps

### 2.1 `octave_scaffold.py` defines only 3 octaves, not 5

**File:** `_INSTRUMENTS/lib/octave_scaffold.py:318-349`  

```python
OCTAVE_DEFS = {
    "causal": { ... },   # old names
    "subtle": { ... },
    "gross":  { ... },
}
```

**Missing:** `LO` (Love Octave), `LiO` (Light Octave) density definitions entirely.  
**Also:** Uses old internal names (`causal`, `subtle`, `gross`) instead of the 5-octave codes (`CO`, `LO`, `LiO`, `SO`, `GO`).  

The density definitions exist for 3 octaves:
- `CAUSAL_DENSITIES` (lines 30–160)
- `SUBTLE_DENSITIES` (lines 162–270)
- `GROSS_DENSITIES` (lines 272–314)

**Missing entirely:**
- `LOVE_DENSITIES` — no density definitions for the Love Octave
- `LIGHT_DENSITIES` — no density definitions for the Light Octave

**Impact:** The CLI's `scaffold octave` can only scaffold causal/subtle/gross. LO and LiO cannot be scaffolded through the CLI at all.

### 2.2 `scaffold_all_octaves()` only calls 3 octave functions

**File:** `_INSTRUMENTS/lib/octave_scaffold.py:417-421`

```python
def scaffold_all_octaves(...):
    results = scaffold_causal_octave(...)
    results += scaffold_subtle_octave(...)
    results += scaffold_gross_octave(...)
    return results
```

**Missing:** Calls to LO and LiO scaffold functions (which don't exist yet).  
**Impact:** Even if called, `scaffold_all_octaves` would only create 3 × 196 = 588 holons, not 5 × 196 = 980.

### 2.3 `scaffold_octave()` docstring says "causal, subtle, or gross"

**File:** `_INSTRUMENTS/lib/octave_scaffold.py:363`  
**Impact:** Minor but indicates the function wasn't updated for the 5-octave model.

---

## 3. Filesystem State vs. CLI Expectations

### 3.1 Live vault has 6 octaves (including XO), not 5

| Directory | Holons | Schema | Status |
|-----------|--------|--------|--------|
| `CO/` | 196 | v6.0 | ✅ Correct octave, v4 blocks need migration |
| `SO/` | 196 | v4.0 | ⚠️ Old schema, old octave structure |
| `GO/` | 196 | v4.0 | ⚠️ Old schema, old octave structure |
| `LO/` | 0 (empty) | — | ❌ Never scaffolded |
| `LiO/` | 0 (empty) | — | ❌ Never scaffolded |
| `XO/` | 19 (structural) | v4.0 | ⚠️ Should be removed per 5-octave plan |

**Total:** 607 holons (CO: 196 + SO: 196 + GO: 196 + XO: 19)  
**Expected for 5-octave:** 980 holons (5 × 196)

### 3.2 Status command doesn't show octave breakdown

**File:** `_INSTRUMENTS/cli/holos.py:320-341`  
The `cmd_status` function groups by `scale_code` and `holon_type` only. It does **not** show:
- By octave (CO/LO/LiO/SO/GO/XO counts)
- Whether LO/LiO exist
- Schema version distribution

**Impact:** No way to see the 5-octave structure from `holos status`.

### 3.3 Schema validation shows 607 meta-schema failures

All 607 holons fail `meta-schema` validation (the JSON schema doesn't match the v4 flat blocks present in the data). The XO holons have the worst validation: they use `octave: XO` which isn't in `OCTAVE_CODES` (`["CO", "LO", "LiO", "SO", "GO"]`).

---

## 4. Stale Hardcoded XO References

### 4.1 `bridges.py` — Motifs hardcoded to XO path

**File:** `_INSTRUMENTS/lib/bridges.py:32`

```python
def motifs_root() -> Path:
    return find_repo_root() / "_CREATION" / "XO" / "motifs"
```

**Also:** Lines 36 and 204 reference `_CREATION/XO/motifs/`.  
**Impact:** All motif operations point to the XO directory. If XO is removed, motifs break entirely. Motifs should live in a new location (perhaps `_CREATION/_motifs/` or `_THEORY/_motifs/`).

### 4.2 `holos.py` — Motif seed help says XO

**File:** `_INSTRUMENTS/cli/holos.py:5767`

```python
mtsub.add_parser("seed", help="Scaffold all 11 seed motifs into _CREATION/XO/motifs/")
```

**Impact:** Misleading help text.

### 4.3 `scaffold_full_kb.py` — XO explicitly removed (correct)

**File:** `_INSTRUMENTS/scaffold_full_kb.py:317-318`

```python
# XO structural holons and motifs removed — XO octave replaced by the
# 5-octave structure: CO, LO, LiO, SO, GO.
```

**This is correct** — the scaffold_full_kb.py is the only script that properly reflects the 5-octave intent. But it hasn't been run against the live vault.

---

## 5. Schema & Migration Gaps

### 5.1 JSON Schema doesn't match v4 flat blocks

**File:** `_INSTRUMENTS/schemas/holon_meta.schema.json`  
The schema claims to be v5.0+ but the live data has `metabolic_dynamics`, `evolutionary_dynamics`, and `drives_and_shadows` as top-level keys (v4 flat blocks) that the schema rejects. Every holon fails validation.

### 5.2 `v4-to-v5` migration exists but hasn't been run

**File:** `_INSTRUMENTS/cli/holos.py:1492-1506`  
The migration command exists (`holos migrate v4-to-v5`) and imports from `lib/migration_v5.py`. But:
- The `__pycache__` for `migration_v5.py` exists (`.cpython-314.pyc`), so it was imported at some point
- The 607 schema-v4-blocks warnings confirm it was never successfully run on the live data

### 5.3 Schema version in live data is `6.0` but schema file is `5.0`

The `_meta.yaml` files have `schema_version: '6.0'` in their `kb` block, but the JSON schema file (`holon_meta.schema.json`) description says "v5.0". This version mismatch may cause validation issues.

---

## 6. The `scaffold_full_kb.py` — Ready But Never Run

This standalone script (`_INSTRUMENTS/scaffold_full_kb.py`, 1107 lines) is the **only component** that correctly implements the full 5-octave scaffold:

- Defines all 5 octaves with `OCTAVES = { "CO": ..., "LO": ..., "LiO": ..., "SO": ..., "GO": ... }`
- Creates 7×7×4 = 196 holons per octave = 980 total
- Generates schema v6.0 `_meta.yaml` with `archetypal_mind` blocks (no v4 flat blocks)
- Creates quadrant YAML files, evidence directories, synthesis directories

**Why it's not integrated:**
- It's a standalone script, not wired into `holos.py scaffold`
- `octave_scaffold.py` is the CLI-integrated version but only supports 3 octaves
- Running it would overwrite the existing CO/ (which has some real content) and SO/GO (which have old data)

---

## 7. What Works vs. What's Broken

| Component | Status | Details |
|-----------|--------|---------|
| `holos status` | ⚠️ Partial | Shows 607 holons by scale, no octave breakdown |
| `holos validate` | ⚠️ Partial | Runs but 607 meta-schema failures |
| `holos scaffold octave list` | ❌ Broken | KeyError on `tetra_coordinates` |
| `holos scaffold octave <name>` | ❌ Broken | Only accepts causal/subtle/gross, not CO/LO/LiO/SO/GO |
| `holos scaffold octave both` | ❌ Broken | `scaffold_both_octaves` doesn't exist |
| `holos scaffold octave all` | ❌ Broken | Not recognized as a valid octave name |
| `holos migrate v4-to-v5` | ⚠️ Unrun | Command exists, migration module exists, never executed |
| `holos lens <id>` | ✅ Works | But fails for XO holons with old schema |
| `holos motif seed` | ❌ Broken | Points to `_CREATION/XO/motifs/` which may be removed |
| `holos bridge-list` | ⚠️ Fragile | Depends on XO motif path |
| `holos status --json` | ⚠️ Partial | Returns counts, no octave dimension |
| `lib/paths.py` | ✅ Correct | Has all 5 octave codes defined |
| `lib/octave_scaffold.py` | ❌ Outdated | Only 3 octaves, missing LO/LiO densities |
| `lib/bridges.py` | ❌ Stale | Hardcoded to XO motif path |
| `lib/graph.py` | ✅ Works | Agnostic to octaves, discovers holons generically |
| `lib/metrics.py` | ✅ Works | Operates on meta fields, not octave-specific |
| `lib/holon.py` | ✅ Works | Discovers holons by directory walk, not octave |
| `scaffold_full_kb.py` | ✅ Ready | Complete 5-octave scaffold, never integrated |

---

## 8. Recommended Fix Sequence

### Phase 1: Fix CLI crashes (quick wins)
1. **Fix `cmd_scaffold_octave` KeyError** — `list_octaves()` returns dicts without `tetra_coordinates`; update either the function or the CLI caller
2. **Remove or implement `scaffold_both_octaves`** — the "both" concept is obsolete in 5-octave
3. **Update help text** in `holos.py:5486` and `holos.py:5476`

### Phase 2: Add LO/LiO to octave_scaffold.py
4. **Define `LOVE_DENSITIES`** — density/sub-density names for the Love Octave
5. **Define `LIGHT_DENSITIES`** — density/sub-density names for the Light Octave
6. **Add `"LO"` and `"LiO"` entries to `OCTAVE_DEFS`**
7. **Add `scaffold_lo_octave()` and `scaffold_lio_octave()` functions**
8. **Update `scaffold_all_octaves()`** to call all 5
9. **Update CLI octave names** from `causal/subtle/gross` → `CO/LO/LiO/SO/GO`

### Phase 3: Wire scaffold_full_kb.py into CLI
10. **Decide:** Either integrate `scaffold_full_kb.py` as `holos scaffold full` or rewrite `octave_scaffold.py` to match its 5-octave logic
11. **Add `holos scaffold full --dry-run`** command that runs the full 5-octave scaffold

### Phase 4: Clean up XO
12. **Relocate motifs** from `_CREATION/XO/motifs/` to `_CREATION/_motifs/` or `_THEORY/_motifs/`
13. **Update `bridges.py:32`** to use new motif path
14. **Archive or remove `_CREATION/XO/`** directory

### Phase 5: Run migrations
15. **Run `holos migrate v4-to-v5`** to consolidate v4 flat blocks into `archetypal_mind`
16. **Scaffold LO/ and LiO/** directories with their 196 holons each
17. **Run `holos validate`** to confirm clean validation

### Phase 6: Enhance status
18. **Add `by_octave` breakdown** to `cmd_status`
19. **Add schema version counts** to status output

---

## 9. File-by-File Change Summary

| File | Changes Needed |
|------|---------------|
| `_INSTRUMENTS/lib/octave_scaffold.py` | Add LO/LiO densities, update OCTAVE_DEFS, add scaffold functions, fix `list_octaves()` return format |
| `_INSTRUMENTS/cli/holos.py:3730-3768` | Fix `cmd_scaffold_octave` KeyError, update octave names in help text and validation |
| `_INSTRUMENTS/cli/holos.py:320-341` | Add `by_octave` to `cmd_status` |
| `_INSTRUMENTS/cli/holos.py:5476` | Update `--octave-id` help |
| `_INSTRUMENTS/cli/holos.py:5486` | Update scaffold octave help |
| `_INSTRUMENTS/cli/holos.py:5767` | Update motif seed help path |
| `_INSTRUMENTS/lib/bridges.py:32,36,204` | Remove XO hardcoding for motif path |
| `_INSTRUMENTS/scaffold_full_kb.py` | No changes needed — already correct |
