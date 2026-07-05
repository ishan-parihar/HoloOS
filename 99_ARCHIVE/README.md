# 99_ARCHIVE — Historical Snapshots, Migration Artifacts & Superseded Content

> This directory preserves working documents, migration staging, and pre-refactor snapshots that have served their purpose but retain reference value. Nothing here is referenced by active code.

---

## Directory Contents

### `plans_implemented/`
Three plan documents that have been fully implemented and closed.

| File | Status |
|---|---|
| `2026-05-23-cli-integration-and-feature-alignment-plan.md` | Implemented |
| `2026-05-23-holoos-architectural-audit-and-refactor-plan.md` | Implemented |
| `2026-05-23-scale-coupling-compilation-and-graph-plan.md` | Implemented |

**Reconciliation:** Complete. Plans are superseded by the implemented features.

---

### `specs/`
Pre-refactor design specifications — kept as historical record of the architecture's evolution.

| File | Description |
|---|---|
| `2026-05-22-systems-theory-refactor-design.md` | Pre-refactor design spec for the systems-theoretic v3.0 meta-schema refactor |
| `HOLOOS_V3_AUDIT.md` | Comprehensive pre-refactor audit report (338 lines) documenting the v2→v3 gap analysis |

**Reconciliation:** Content is superseded by the active v3.0 architecture. The audit's findings have been addressed.

---

### `schemas_legacy/`
Schema files from previous versions that are no longer referenced by any code.

| File | Description |
|---|---|
| `holon_meta_v2.schema.json.legacy` | v2 meta schema (replaced by v3.0). Zero code references remain. |

**Reconciliation:** No active code references this schema. The v3.0 schema is at `_INSTRUMENTS/schemas/holon_meta_v3.schema.json`.

---

### `migration_staging_v3_2026-05-22/` (49MB, 380 files)
Staging area used during the v2→v3 migration (circa 2026-05-22). Contains theory content, holon data, theater staging, operations, and product content that was being ported from the legacy structure to the current v3.0 tree.

**Structure:**
- `00_FRAMEWORK/` — Theory content (AQAL, Spiral Dynamics, archetypes, assessment protocols). Some of this may not be fully ported to `_THEORY/`.
- `01_PLANETARY/` — Planetary-scale holon data (Earth)
- `02_CIVILIZATIONS/` — Civilization holon data (China, EU, India, Russia, USA)
- `03_ORGANIZATIONS/` — Organization staging (e.g. Epstein_Network)
- `04_INVESTIGATIONS/` — Investigation staging (Legacy_Coverups, Shadow_Finance, etc.)
- `05_CROSS_HOLON/` — Cross-holon analysis (Comparisons_Outbound, Stage_Analysis)
- `06_OPERATIONS/` — Operations content (Books_Read, Influences, Tools_Used)
- `98_PRODUCTS/` — Product content
- `entities.json` — Full entity index of the migration snapshot
- `holon_audit.py` — Migration audit script
- `normalize_graphify_chunks.py` — Chunk normalization script
- `_GLOBAL_COVERAGE.md` — Global coverage report

**Reconciliation:** The migration is complete and the v3.0 active tree is the canonical source. However, some framework/theory files in `00_FRAMEWORK/` may not have been fully ported to `_THEORY/` — a file-by-file reconciliation has NOT been performed. A source tarball of this directory also exists at `migration_staging_v3.tar.gz` for compressed preservation.

---

### `dry_run_audit_2026-05-22/` (32KB, 6 files)
One-time output from a `dry_run_audit` run that compared holon file counts and stage coverage.

| File | Content |
|---|---|
| `01_holon_audit.txt` | Holon-level structural audit |
| `02_stage_inventory.json` | Stage coverage inventory |
| `03_file_counts.txt` | File count comparison across holons |
| `04_quadrant_coverage.txt` | Quadrant-level coverage analysis |
| `05_directory_tree.txt` | Directory tree snapshot |
| `06_file_counts.txt` | Aggregate file count statistics |

**Reconciliation:** This was a one-time diagnostic. The `dry-run audit` CLI flag was a development feature. The audit functionality is now covered by `./holos check` and `./holos readiness`.

---

### `backups_pre_refactor/` (2.5MB, 62 files)
A snapshot of the codebase from February 2025, before the v3 refactor. This is from the pre-HoloOS (CivilizationOS) era.

- `backups_root/00_Context_pre_refactor_20260205/` — 7 markdown files (axioms, operational overview, mechanics, interface, R4 architecture refactor plan). Legacy format — directories were in a different namespace and schema structure.
- `backups_context/RD_Foundation_Backup_20260205_022816.tar.gz` — 1.6MB tar.gz backup of the original foundation.

**Reconciliation:** All content is superseded by the current v3.0 tree. The operational conventions, schema formats, and directory layouts from February 2025 are no longer compatible. Kept for historical reference only.

---

## Policy

- Files in `99_ARCHIVE` are **read-only references**. Do not modify them.
- If you need to restore content from an archive, first check if it already exists in the active tree (`_CREATION/`, `_THEORY/`, `_INSTRUMENTS/`, etc.).
- To discard an archive, create a tarball first (`tar czf archive_name.tar.gz archive_name/`) then remove the source directory.
