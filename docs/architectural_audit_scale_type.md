# HoloOS Architectural Audit: Scale × Type Cross-Compilation

**Date:** 2026-05-28
**Scope:** How scales and types compose into unique scalar holons, and whether the current architecture supports the full reality-mapping R&D pipeline.

---

## 1. The Cross-Compilation Problem

HoloOS holons are identified by a composite key: `H.{Sxx}.Tyy.{slug}`

This encodes two independent dimensions:
- **Scale (S-code)**: WHERE in the holarchy — organizational scope (S00 cosmic → S80 linguistic)
- **Type (T-code)**: WHAT kind of holon — ontological kind (T01 polity → T40 ecosystem)

The question: should these be orthogonal, or should one derive from the other?

---

## 2. Three Architectural Options Evaluated

### Option A: Orthogonal with Constraints (Current Design)
- Scale and Type are independent axes
- `valid_scales` in type_codes.yaml constrains which scales a type can occupy
- Lines keyed by Type, Aspects keyed by Scale Category
- **Verdict: CORRECT** — preserves the fractal property of holons

### Option B: Scale-Derived Types
- Types defined per scale (e.g., S11 has {civilization, polity}, S40 has {person})
- **Verdict: REJECTED** — creates massive duplication. "Polity" at S11 (India) and S20 (Maharashtra-as-govt) and S30 (BJP) would be different types, losing trans-scale identity.

### Option C: Type-Derived Scales
- Each type defines which scales it operates at
- **Verdict: REJECTED** — prevents the same scale from hosting different types (e.g., S70 with T03 religion AND T04 ideology AND T36 cross-domain pattern).

---

## 3. Why Orthogonal is Correct: The Fractal Property

The same type manifests at multiple scales — this is the fractal property of holons:

| Type | At S11 | At S20 | At S30 | At S70 |
|------|--------|--------|--------|--------|
| T01 Polity | India | Maharashtra (govt) | BJP | — |
| T03 Religion | — | — | RSS | Hinduism |
| T04 Ideology | — | — | — | Marxism |
| T12 Place | — | Maharashtra | — | — |
| T13 Person | — | — | — | — |
| T16 Theater | — | — | — | — |

If types were scale-derived, "Polity" at S11 and "Polity" at S20 would be different types. This breaks the analytical continuity — you can't compare governance patterns across scales.

---

## 4. The 4 Coupling Dimensions

The ideal architecture composes 4 independent dimensions at resolution time:

### Dimension 1: Scale (S-code) — WHERE
- S00-S80: organizational scope
- Determines: parent-child hierarchy position

### Dimension 2: Type (T-code) — WHAT
- T01-T40: ontological kind
- Determines: quadrant placement, valid aspects, lines of development
- Constrains: which scales are valid (via `valid_scales`)

### Dimension 3: Lines of Development — HOW
- Keyed by: Type (or type family)
- Each line references an axis (spiral_dynamics, scientific_paradigm, etc.)
- Lines are the DEVELOPMENTAL DIMENSIONS of a holon

### Dimension 4: Aspects — WHAT WE EXAMINE
- Keyed by: Scale Category × Quadrant
- Aspects are the ANALYTICAL DIMENSIONS of a holon

### Resolution Chain:
```
holon_type → type_registry → {valid_scales, quadrant, under_dir, lines}
holon_type + scale → scale_category → aspects
lines → axis → stages
```

---

## 5. Current Duplication Analysis

### Duplication Found: Type Properties Split Across Files

| Property | In type_codes.yaml | In holon_type_placement.yaml |
|----------|-------------------|------------------------------|
| Type name | ✅ | ❌ (uses holon_type key) |
| Description | ✅ | ❌ |
| Valid scales | ✅ | ❌ |
| Quadrant | ❌ | ✅ |
| Dimension | ❌ | ✅ |
| under_dir | ❌ | ✅ |
| has_theaters | ❌ | ✅ |

**Fix:** Merge holon_type_placement.yaml fields INTO type_codes.yaml. Remove holon_type_placement.yaml.

### No Duplication: Lines → Axes → Stages

Lines reference axes correctly. The chain is:
```
lines_of_development.civilization[0].axis = spiral_dynamics
developmental_axes.spiral_dynamics.stages = [L1, L2, ..., L8]
```

This is correct — no duplication.

### Partial Overlap: Aspects

`default_aspects.yaml` and `aspect_categories.yaml` both list aspect names but organize differently:
- default_aspects: by scale_category × quadrant (what to scaffold)
- aspect_categories: by analytical category (UL_SHADOW, UL_DARK_SHADOW, etc.)

This is acceptable — different views on the same data.

---

## 6. Bugs Caused by Architectural Misalignment

### Bug 1: scaffold.py:888 — Lines as Dicts
**Root cause:** `lines_for_holon_type()` returns `list[dict]` but scaffold treats them as strings.
**Fix:** Extract `name` from each line dict: `line_dir = holon_path / "_Lines" / line["name"]`

### Bug 2: scaffold.py:880 — Wrong Key Lookup
**Root cause:** Code looks for `typology_specific` key which doesn't exist. The actual keys are `civilization`, `person`, etc.
**Fix:** Use `lines_for_holon_type()` directly instead of manual key lookup.

### Bug 3: synthesis.py:576 — NoneType Path
**Root cause:** `quadrant` parameter is None when `--layer stage` is called without `--quadrant`.
**Fix:** Validate quadrant is not None before path construction.

### Bug 4: Earth Meta — Orphan References
**Root cause:** Earth's `children.exterior` uses old LR-format IDs (e.g., `H.S10.LR.islamic-world`) instead of T-code IDs (e.g., `H.S10.T05.islamic-world`).
**Fix:** Update all references to use correct T-code format.

---

## 7. Scale Category Resolution

The `default_aspects.yaml` uses scale categories (cosmic, galactic, civilization, person, etc.) but there's no function to resolve a scale code to its category. This is needed for:
- Aspect resolution during scaffold
- Aspect resolution during synthesis

### Proposed Scale Categories:

| Category | Scales | Description |
|----------|--------|-------------|
| cosmic | S00, S01, S02 | Cosmic/Galactic/Stellar |
| planetary | S03, S04 | Planetary/Biospheric |
| societal | S10, S11, S12, S13, S20, S21, S22, S23, S30, S31, S32 | Civilizational/Organizational |
| individual | S40, S41 | Person/Sub-Individual |
| artifactual | S50 | Documents/Technology |
| phenomenal | S60 | Crises/Theaters |
| conceptual | S70, S80 | Ideas/Languages |

---

## 8. Implementation Plan

### Phase 1: Fix Critical Bugs (Immediate)
1. Fix scaffold.py — extract `name` from line dicts
2. Fix synthesis.py — validate quadrant before path
3. Fix Earth meta — update orphan references

### Phase 2: Merge Type Registries
1. Add placement fields to type_codes.yaml
2. Update taxonomy.py type_codes() to include placement
3. Remove holon_type_placement.yaml
4. Update all consumers

### Phase 3: Add Scale Category Resolution
1. Add `scale_category()` function to taxonomy.py
2. Update default_aspects.yaml to use consistent categories
3. Update scaffold.py to resolve aspects via scale_category

### Phase 4: Validate Cross-Compilation
1. Test create-holon for all v5 types (T22-T40)
2. Test scaffold generates correct _Lines/ for each type
3. Test synthesis pipeline for stage/aspect/quadrant layers
4. Validate no duplication in the (scale × type) matrix

---

## 9. Verdict

**Orthogonal with constraints (Option A) is the correct architecture.** Types are trans-scale — they represent ontological kinds that can manifest at multiple organizational levels. This is the fractal property of holons.

The fix is to properly compose the 4 independent dimensions at resolution time, not to merge them. The current bugs are implementation errors, not architectural flaws.
