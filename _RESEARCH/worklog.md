# Worklog

Append-only record of agent work sessions, per AGENTS.md's Worklog Protocol. Newest entries
at the bottom.

---
Task ID: FOUNDATIONS-2026-07-08
Agent: claude-sonnet-5
Task: Investigate merge-conflict breakage of the CLI, verify _CREATION for data loss before
recreation, and set up clean foundations for R&D.

Work Log:
- Traced the broken CLI to commit b360f00092 (merge) reintroducing imports of
  lib.topological_risk / lib.dimension_scaling, deleted in c387e33abc (over-engineering
  audit). Not a merge-conflict-resolution error — parent-1 (feature branch) simply carried
  the pre-deletion holos.py forward and the merge took that side for those lines. Removed
  the dead imports, cmd_risk/cmd_iid/cmd_spectrum/cmd_simulate and their parser registrations
  (~500 lines), and the dimension_scaling call inside cmd_ontology_show.
- Added _INSTRUMENTS/tests/test_entrypoint_smoke.py: subprocess smoke tests for `holos
  --help` and `python -c "import mcp_server"`, plus a check that lib/docs.py's
  FRAMEWORK_LENS filenames exist on disk — closes the gap where the test suite stayed
  green while the CLI entrypoint was dead (tests only ever imported lib/ directly).
- Verified _CREATION/ has zero authored content before recreating: all 980 schema-6.0
  holon _kb.yaml files are byte-identical templates, evidence/synthesis/open_questions/
  dirs are empty across the board. Confirmed with the legacy _Octaves/ layer too (has real
  ai-draft narrative prose, left untouched).
- Fixed 4 real bugs surfaced by `holos validate` (7,560 errors) on the regenerated KB:
  (1) schemas/holon_meta.schema.json required a stale `relations` field for
  holon_class=specific; the codebase writes/reads `edges` (its documented replacement) —
  updated the required field. (2) tetra_coordinates schema wants 2-digit strings but the
  scaffolder wrote unpadded single digits. (3) D7's conscious_will_matrix default
  ("dissolved") wasn't in the schema enum — added it (Veil-dissolved unity-density state is
  real per the theory, not a typo). (4) Removed the deprecated quantum_isomorphism/QIM
  block from the scaffolder entirely (per 08.8.24 §2 and prior red-team: fabricated
  s/p/d/f orbital numerology) rather than patching its internal inconsistency.
- Found every one of the 980 leaf holons referenced a parent realm-holon
  (H.S{d}0.T00.{octave}-realm) that was never scaffolded. Added scaffold_realm_holon() to
  scaffold_full_kb.py — one per (octave, density), 35 total, at
  _CREATION/{octave}/D{n}/_meta.yaml, parent=null (no octave/universe-root layer invented —
  that's an ontology decision, not a scaffolding fix).
- Found and fixed a data-loss bug in scaffold_full_kb.py's fresh(): it deleted the entire
  _CREATION/ tree instead of only the 5 octave dirs it manages, wiping the legacy
  _Octaves/ narrative content and top-level docs on every --fresh run. Restored the wiped
  files via git checkout (all were tracked) and scoped fresh() to CO/LO/LiO/SO/GO only.
- Fixed lib/validate.py's validate_holon_anatomy(): it checked for the pre-6.0 anatomy
  convention (_focal/_sub/_Evidence/_Synthesis/_PROFILE.md) against schema-6.0 holons that
  correctly use quadrants/evidence/synthesis/open_questions — a permanent false-warning
  generator (4,900 hits) that would have trained agents to ignore validate output.
- Ran `holos migrate v4-to-v5 --remove-old-blocks` on the regenerated KB to consolidate the
  scaffolder's v4 flat blocks into the current archetypal_mind structure.
- Purged hardcoded /home/z/my-project/... paths (a different machine) from
  lib/witness.py (repo-root and witness-file fallbacks) and this file's own path.

Stage Summary:
- Root cause: NOT a merge-conflict-resolution error in the traditional sense — a stale
  branch carrying forward deleted code that a merge didn't reconcile. No conflict markers
  were involved; this was a silent regression.
- _CREATION/ recreation caused zero data loss: the 980-holon schema-6.0 lattice was 100%
  synthetic template with no authored content. The legacy _Octaves/ layer (which does have
  real content) was untouched by design, though it was transiently and accidentally wiped
  by the fresh() bug above, then fully restored from git.
- `holos validate` now reports 0 errors, 0 warnings on the full KB (was 7,560 errors,
  1,960+ warnings before this session).
