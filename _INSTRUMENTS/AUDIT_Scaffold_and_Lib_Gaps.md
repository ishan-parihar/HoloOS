# Audit: Scaffold Script & lib/ Module Gaps for 5-Octave _CREATION KB

**Date:** 2026-06-21  
**Scope:** `scaffold_full_kb.py` + all `_INSTRUMENTS/lib/*.py` modules  
**Goal:** Identify every gap preventing a clean rebuild of _CREATION with the 5-octave model (CO, LO, LiO, SO, GO — 980 holons).

---

## 1. Scaffold Script: `scaffold_full_kb.py` — Assessment

### ✅ What's CORRECT
| Check | Status | Detail |
|-------|--------|--------|
| Creates 5 octaves | ✅ | `OCTAVES` dict defines CO, LO, LiO, SO, GO |
| 196 holons per octave | ✅ | 7 densities × 7 sub-densities × 4 quadrants = 196 |
| 980 total holons | ✅ | `total_holons = 7 * 7 * 4 * 5` (line 1096) |
| Schema 6.0 | ✅ | `_kb.yaml` sets `schema_version: "6.0"` (line 805) |
| XO removed from OCTAVES | ✅ | XO not in the OCTAVES dict |
| XO removed from loop | ✅ | `octave_order = ["CO", "LO", "LiO", "SO", "GO"]` (line 1083) |
| Correct holon ID format | ✅ | `H.{scale_code}.{type_code}.{slug}` (line 870) |
| Correct directory structure | ✅ | `_CREATION/{octave}/D{d}/S{s}/{quadrant}` (line 1035) |
| Per-holon files created | ✅ | `_meta.yaml`, `_kb.yaml`, 8 archetype states, 4 quadrant YAMLs, evidence/synthesis/open_questions dirs |
| XO comment | ✅ | Line 317-318: "XO structural holons and motifs removed" |

### ❌ What's BROKEN / MISSING

#### CRITICAL: No `--fresh` / Delete Mode
**Problem:** The script has NO option to delete existing _CREATION content before rebuilding.  
**Impact:** 
- `_yaml_write()` at line 332 **skips if file exists** — it's idempotent but NOT overwriting.
- Existing holons with wrong prefixes (e.g., `cosmic-d1-s1-ul`) will be SKIPPED, leaving corrupted data in place.
- You cannot get a clean rebuild without manually deleting `_CREATION/` first.

**Fix needed:** Add `--fresh` flag that does `shutil.rmtree(_VAULT / octave)` before scaffolding, or at minimum delete the octave dirs being rebuilt.

#### CRITICAL: Existing CO/SO/GO Holons Have Wrong Prefixes
**Current state of `_CREATION/`:**
```
CREATION/
  CO/    — 196 holons, slug prefix "cosmic" (WRONG — should be "causal")
  GO/    — some holons, slug prefix probably "cosmic" or old
  SO/    — some holons, slug prefix probably "cosmic" or old
  LiO/   — EMPTY (size 0)
  LO/    — EMPTY (size 0)
  XO/    — has motifs (should be REMOVED)
```

**Evidence from `CO/D1/S1/UL/_meta.yaml`:**
```yaml
holon_id: H.S11.T01.cosmic-d1-s1-ul    # ← "cosmic" prefix, NOT "causal"
slug: cosmic-d1-s1-ul
parent: H.S10.T00.cosmic-realm          # ← "cosmic-realm", NOT "causal-realm"
```

**But scaffold_full_kb.py would generate:**
```yaml
holon_id: H.S11.T01.causal-d1-s1-ul    # ← "causal" prefix
slug: causal-d1-s1-ul
parent: H.S10.T00.causal-realm          # ← "causal-realm"
```

**Root cause:** The existing holons were created by the OLD `octave_scaffold.py` which used `OCTAVE_DEFS` with lowercase keys (`causal`, `subtle`, `gross`) — but the slug_prefix there was "causal" for causal. The "cosmic" prefix must have come from an even older version. The current `octave_scaffold.py` has `OCTAVE_DEFS` that only defines `causal`, `subtle`, `gross` — NOT `love` or `light`.

**Result:** Running `scaffold_full_kb.py` on the existing _CREATION will:
1. ✅ Create LO and LiO directories (they're empty)
2. ❌ SKIP all existing CO/SO/GO holons (they already have `_meta.yaml`)
3. ❌ Leave old "cosmic" prefixed holons in CO/SO/GO
4. ❌ NOT remove XO directory

#### CRITICAL: XO Directory Still Exists and Is Not Cleaned Up
**Problem:** The script creates `CO/`, `LO/`, `LiO/`, `SO/`, `GO/` but never removes `XO/`.  
**Impact:** `_CREATION/XO/motifs/` still exists with 4 motifs (hero's-journey, transcend-and-include, veil-and-revelation, fractal-recursion). This stale directory will confuse tools and audits.

#### MODERATE: No Validation Step After Scaffold
**Problem:** The script has `--dry-run` but no post-scaffold validation.  
**Impact:** You can't verify all 980 holons were created correctly without running a separate audit.

#### MODERATE: `--dry-run` Returns 0 for Everything
**Problem:** `scaffold_holon()` returns 0 immediately in dry-run mode (line 794).  
**Impact:** The dry-run summary always shows `0 files created` even though it's printing what would happen. Not useful for counting.

---

## 2. lib/ Module Gaps — Old Octave Structure References

### 2.1 `lib/octave_scaffold.py` — STALE (3-octave model)

**Status:** 🔴 SEVERELY OUTDATED

This file still uses the OLD 3-octave model:

```python
# Line 7:
"Total across 3 octaves: 588 level-positions."

# Line 318-349: OCTAVE_DEFS only has 3 entries:
OCTAVE_DEFS = {
    "causal":  {...},
    "subtle":  {...},
    "gross":   {...},
}

# Line 354: scaffold_octave() accepts only "causal", "subtle", or "gross"
# Line 363: docstring says: octave_name: "causal", "subtle", or "gross"

# Line 417-421: scaffold_all_octaves() only scaffolds 3:
def scaffold_all_octaves(...):
    results = scaffold_causal_octave(...)
    results += scaffold_subtle_octave(...)
    results += scaffold_gross_octave(...)
```

**Missing:** `love` and `light` octave definitions. The file needs LO and LiO entries added to `OCTAVE_DEFS`, plus their `CAUSAL_DENSITIES`-equivalent definitions.

### 2.2 `lib/bridges.py` — XO Path Hardcoded

**Status:** 🔴 BROKEN

Three references to the old XO directory:

```python
# Line 32:
def motifs_root() -> Path:
    return find_repo_root() / "_CREATION" / "XO" / "motifs"

# Line 36:
"""List all motif holons under _CREATION/XO/motifs/."""

# Line 204:
"""Create a new motif holon under _CREATION/XO/motifs/<slug>/ from seed parameters."""
```

**Impact:** Any call to `motifs_root()`, `discover_motifs()`, or `scaffold_motif()` will point to the deleted/nonexistent `XO/motifs/` directory. In the 5-octave model, motifs need a new home (or XO/motifs should be preserved as a special cross-domain directory).

**Fix needed:** Either:
- (a) Keep `_CREATION/XO/motifs/` as a special cross-domain directory (separate from octave structure), or
- (b) Move motifs to `_CREATION/_motifs/` or similar, or
- (c) Update `motifs_root()` to point to new location.

### 2.3 `lib/harness.py` — Old Octave Tetra Bases

**Status:** 🟡 PARTIALLY STALE

```python
# Lines 34-39:
OCTAVE_TETRA_BASES: dict[str, Optional[dict]] = {
    "causal":       {"UL": "01", "UR": "01", "LL": "01", "LR": "01"},
    "subtle":       {"UL": "03", "UR": "03", "LL": "03", "LR": "03"},
    "gross":        None,  # Dynamic — varies per level
    "trans-gross":  None,  # Not yet derived
}
```

**Missing:** `love` and `light` entries. The `scaffold_octave_levels()` function will fail with `ValueError` for these new octaves.

### 2.4 `lib/attractor.py` — 3-Dimension Model

**Status:** 🟡 STALE

```python
# Line 20:
def _default_depth() -> dict[str, int]:
    return {"causal": 1, "subtle": 1, "gross": 1}

# Line 38:
actualized_depth: Per-dimension depth already traversed
    (causal, subtle, gross).

# Line 114:
for dim in ("causal", "subtle", "gross")

# Line 141:
ray_map = {"causal": "D7", "subtle": "D5", "gross": f"D{min(max(octave_level, 1), 7)}"}

# Line 146:
actualized_depth: dict[str, int] = {"causal": 1, "subtle": 1, "gross": 1}

# Lines 147-152: Only handles causal/subtle/gross
```

**Missing:** `love` and `light` dimensions. The attractor field model assumes 3 dimensions; needs 5 for the 5-octave model.

### 2.5 `lib/vault.py` — 3-Octave Results Dict

**Status:** 🟡 STALE

```python
# Line 92:
results: dict = {"primordial": [], "causal_octave": [], "subtle_octave": [], "gross_octave": []}

# Lines 137-144: Only scaffolds causal, subtle, gross
results["causal_octave"] = scaffold_octave("causal", ...)
results["subtle_octave"] = scaffold_octave("subtle", ...)
results["gross_octave"] = scaffold_octave("gross", ...)
```

**Missing:** `love_octave` and `light_octave` entries. `init_full_vault()` only builds 3 octaves.

### 2.6 `lib/ontology.py` — Docstring References 3 Octaves

**Status:** 🟡 COSMETIC

```python
# Line 14 (docstring):
octave_id="subtle", octave_level=5
```

Only cosmetic, but the `OntologicalPosition` class may need to support the new octave IDs in its derivation logic.

### 2.7 `lib/archetype_lens.py` — Minor References

**Status:** 🟢 MINOR

3 references to `"causal"`, `"subtle"`, `"gross"` — likely in octave-related logic that needs updating.

### 2.8 `lib/dimension_scaling.py` — "cosmic" in Descriptions

**Status:** 🟢 COSMETIC

```python
# Line 427:
'description': '99% autonomous — cosmic trajectory drives evolution'

# Lines 437-438:
"red": "99% autonomous — the cosmic trajectory drives evolution",
"orange": "85% autonomous — life emerges, but flow is still cosmic-driven",
```

These are description strings for Spiral Dynamics rays, not octave references. The word "cosmic" here is metaphorical (cosmic trajectory = the universal evolutionary drive), not referencing the old XO/Cosmic octave. **No fix needed.**

### 2.9 `lib/scaffold.py` — Scale Code Comment

**Status:** 🟢 COSMETIC

```python
# Line 743:
# Scale S00 = pre-physical primordial (00), S01-S03 = causal/subtle (01-03), S04+ = gross (scaled)
```

Comment references old mapping. The scaffold_full_kb.py now uses `S{d}{s}` format (e.g., S11 for D1/S1). Not a functional issue but misleading.

### 2.10 `scripts/scaffold_general_holons.py` — References `_UNIVERSE`

**Status:** 🟢 STALE (legacy script)

References `_UNIVERSE` directory which was the old name before `_CREATION`. This script is from the v4.0 era and shouldn't be used for the 5-octave rebuild.

### 2.11 `scripts/scaffold_lines.py` — References `_UNIVERSE`

**Status:** 🟢 STALE (legacy script)

Same issue — references `_UNIVERSE` instead of `_CREATION`.

---

## 3. Summary: Blocking Issues for 5-Octave Rebuild

### 🔴 MUST FIX Before Running Scaffold

| # | Issue | File(s) | Severity |
|---|-------|---------|----------|
| 1 | No `--fresh` mode to delete old content before rebuild | `scaffold_full_kb.py` | CRITICAL |
| 2 | Existing CO/SO/GO holons have wrong "cosmic" prefix — scaffold will skip them | `scaffold_full_kb.py` | CRITICAL |
| 3 | XO directory not removed by scaffold | `scaffold_full_kb.py` | CRITICAL |
| 4 | `lib/octave_scaffold.py` only defines 3 octaves (missing LO, LiO) | `lib/octave_scaffold.py` | HIGH |
| 5 | `lib/bridges.py` hardcodes `XO/motifs/` path | `lib/bridges.py` | HIGH |
| 6 | `lib/harness.py` OCTAVE_TETRA_BASES missing love/light | `lib/harness.py` | HIGH |
| 7 | `lib/attractor.py` only models 3 dimensions | `lib/attractor.py` | MEDIUM |
| 8 | `lib/vault.py` init_full_vault only builds 3 octaves | `lib/vault.py` | MEDIUM |

### 🟡 SHOULD FIX (Correctness / Consistency)

| # | Issue | File(s) |
|---|-------|---------|
| 9 | No post-scaffold validation | `scaffold_full_kb.py` |
| 10 | dry-run always shows 0 files | `scaffold_full_kb.py` |
| 11 | Old scale code comment | `lib/scaffold.py` |
| 12 | Legacy scripts reference `_UNIVERSE` | `scripts/scaffold_general_holons.py`, `scripts/scaffold_lines.py` |
| 13 | ontology.py docstrings reference 3 octaves | `lib/ontology.py` |

---

## 4. Recommended Rebuild Procedure

Given the gaps, the cleanest path to a 5-octave _CREATION is:

### Step 1: Preserve XO motifs
```bash
cp -r _CREATION/XO/motifs /tmp/holoos_motifs_backup
```

### Step 2: Delete _CREATION entirely
```bash
rm -rf _CREATION
```

### Step 3: Fix scaffold_full_kb.py
Add `--fresh` flag or make it always clean before building. Ensure LO/LiO slug prefixes are correct.

### Step 4: Fix lib/ modules
Update `bridges.py`, `harness.py`, `attractor.py`, `vault.py`, `octave_scaffold.py` to support 5 octaves.

### Step 5: Run scaffold
```bash
python3 _INSTRUMENTS/scaffold_full_kb.py
```

### Step 6: Restore motifs
```bash
mkdir -p _CREATION/_motifs  # or keep XO/motifs as special
cp -r /tmp/holoos_motifs_backup/* _CREATION/_motifs/
```

### Step 7: Validate
Run audit to confirm 980 holons, all with correct prefixes.

---

## 5. Files Audited

| File | Lines | Status |
|------|-------|--------|
| `_INSTRUMENTS/scaffold_full_kb.py` | 1107 | 🔴 Missing --fresh, stale existing data |
| `_INSTRUMENTS/lib/paths.py` | 165 | ✅ Already updated (5 octaves in OCTAVE_CODES) |
| `_INSTRUMENTS/lib/holon.py` | 541 | ✅ No octave assumptions |
| `_INSTRUMENTS/lib/octave_scaffold.py` | 437 | 🔴 Only 3 octaves |
| `_INSTRUMENTS/lib/bridges.py` | 257 | 🔴 XO hardcoded |
| `_INSTRUMENTS/lib/harness.py` | 177 | 🔴 Missing tetra bases for LO/LiO |
| `_INSTRUMENTS/lib/attractor.py` | 338 | 🟡 3-dimension model |
| `_INSTRUMENTS/lib/vault.py` | 145 | 🟡 3-octave init_full_vault |
| `_INSTRUMENTS/lib/ontology.py` | 888 | 🟡 Cosmetic docstring refs |
| `_INSTRUMENTS/lib/archetype_lens.py` | — | 🟢 Minor refs |
| `_INSTRUMENTS/lib/dimension_scaling.py` | 464 | ✅ "cosmic" is metaphorical, not structural |
| `_INSTRUMENTS/lib/scaffold.py` | 1188 | 🟢 Cosmetic comment |
| `_INSTRUMENTS/lib/taxonomy.py` | 321 | ✅ No octave assumptions |
| `_INSTRUMENTS/lib/validate.py` | 930 | ✅ No octave assumptions |
| `_INSTRUMENTS/lib/audit.py` | 263 | ✅ No octave assumptions |
| `_INSTRUMENTS/scripts/scaffold_general_holons.py` | 91 | 🟢 Legacy, references _UNIVERSE |
| `_INSTRUMENTS/scripts/scaffold_lines.py` | 131 | 🟢 Legacy, references _UNIVERSE |
