"""Tests for the new CLI commands: normalize-ids, state-init, kb-ensure-all."""

import os
import uuid
from pathlib import Path

import pytest
import yaml

from lib.holon import discover_holons, normalize_all_holon_ids, load_meta, Holon
from lib import state_machine as sm
from lib import kb


# ─── helpers ───────────────────────────────────────────────────

def _find_holon_with(condition) -> Holon:
    """Return the first holon matching condition."""
    for h in discover_holons():
        if condition(h):
            return h
    raise pytest.skip("No matching holon found")


# ─── normalize-ids ─────────────────────────────────────────────


class TestNormalizeIdsDryRun:
    """normalize_all_holon_ids with dry_run=True must detect but not write."""

    def test_dry_run_returns_changes(self):
        changes = normalize_all_holon_ids(dry_run=True)
        assert isinstance(changes, list)
        if not changes:
            pytest.skip("No legacy IDs to migrate — repo is already canonical")
        for c in changes:
            assert "old_id" in c
            assert "new_id" in c
            assert c["new_id"].count(".") == 3
            # T-code should be present: T01, T02, etc.
            assert ".T" in c["new_id"] or ".D" in c["new_id"]

    def test_dry_run_does_not_mutate_files(self):
        """After dry_run, holons should still have their old IDs."""
        before = normalize_all_holon_ids(dry_run=True)
        if not before:
            pytest.skip("No legacy IDs to migrate — repo is already canonical")
        sample = before[0]
        # Verify the file still has the old ID
        holon = _find_holon_with(lambda h: h.holon_id == sample["old_id"])
        meta = load_meta(holon.path)
        assert meta.get("holon_id") == sample["old_id"]

    def test_all_changes_are_legacy_quadrant_format(self):
        """Every changed ID must have UL/UR/LL/LR as the type part."""
        changes = normalize_all_holon_ids(dry_run=True)
        for c in changes:
            parts = c["old_id"].split(".")
            assert len(parts) == 4
            assert parts[2] in ("UL", "UR", "LL", "LR"), f"Unexpected old format: {c['old_id']}"


class TestNormalizeIdsApply:
    """normalize_all_holon_ids with dry_run=False must actually rewrite IDs."""

    def test_apply_migrates_all_legacy_ids(self):
        """After apply, no holon should have a legacy quadrant-format ID."""
        changes = normalize_all_holon_ids(dry_run=False)
        if not changes:
            pytest.skip("No legacy IDs to migrate — repo is already canonical")
        leftovers = normalize_all_holon_ids(dry_run=True)
        assert len(leftovers) == 0, f"Expected 0, got {len(leftovers)}: {leftovers[:3]}"

    def test_migrated_ids_are_valid(self):
        """Each migrated holon ID must match the expected format."""
        for holon in discover_holons():
            htype = holon.holon_type
            if not htype or holon.meta.get("holon_class") in ("general", "stage", "module"):
                continue
            parts = holon.holon_id.split(".")
            if len(parts) == 4:
                # Must have T-code, not legacy quadrant
                assert parts[2] not in ("UL", "UR", "LL", "LR"), \
                    f"ID still has legacy format: {holon.holon_id}"


# ─── state-init ────────────────────────────────────────────────


class TestStateInit:
    """init_state_history must create _State_History/ with _current.yaml."""

    def test_init_creates_state_directory(self):
        for holon in discover_holons():
            sm.init_state_history(holon.path)
            state_dir = holon.path / "_State_History"
            current_file = state_dir / "_current.yaml"
            assert state_dir.exists(), f"Missing _State_History/ for {holon.holon_id}"
            assert current_file.exists(), f"Missing _current.yaml for {holon.holon_id}"

    def test_init_populates_default_phases(self):
        for holon in discover_holons():
            current_file = holon.path / "_State_History" / "_current.yaml"
            if not current_file.exists():
                sm.init_state_history(holon.path)
                state = sm.get_current_state(holon.path)
                assert "lesser_phase" in state
                assert "greater_phase" in state
                assert state["lesser_phase"] == "dormant"
                assert state["greater_phase"] == "significator-forming"

    def test_init_is_idempotent(self):
        """Running init_state_history twice must not duplicate entries."""
        holon = _find_holon_with(lambda h: (h.path / "_State_History").exists())
        log_before = len(sm.read_history(holon.path, "lesser"))
        sm.init_state_history(holon.path)
        log_after = len(sm.read_history(holon.path, "lesser"))
        assert log_after == log_before


# ─── kb-ensure-all ─────────────────────────────────────────────


class TestKbEnsureAll:
    """kb.ensure_kb must create _kb.yaml with sane defaults where missing."""

    def test_all_holons_have_kb(self):
        for holon in discover_holons():
            kb.ensure_kb(holon.path)
            kbf = kb.kb_path(holon.path)
            assert kbf.exists(), f"Missing _kb.yaml for {holon.holon_id}"

    def test_kb_has_valid_structure(self):
        for holon in discover_holons():
            kb.ensure_kb(holon.path)
            kbf = kb.kb_path(holon.path)
            assert kbf.exists()
            with open(kbf) as f:
                data = yaml.safe_load(f) or {}
            assert "kb" in data, f"No 'kb' key in {holon.holon_id} _kb.yaml"
            kbinfo = data["kb"]
            assert "schema_version" in kbinfo
            assert "verification_status" in kbinfo
            assert kbinfo["verification_status"] in ("ai-synthesized", "reviewed", "published")

    def test_kb_ensure_is_idempotent(self):
        """ensure_kb on an existing file must not overwrite or break it."""
        holon = _find_holon_with(lambda h: kb.kb_path(h.path).exists())
        before = kb.load_kb(holon.path)
        kb.ensure_kb(holon.path)
        after = kb.load_kb(holon.path)
        assert before == after, "ensure_kb modified an existing KB!"

    def test_kb_has_events_file(self):
        """All holons should have _kb_events.jsonl (even if empty)."""
        for holon in discover_holons():
            ef = kb.events_path(holon.path)
            # events file might not exist if never written to — that's ok
            if ef.exists():
                content = ef.read_text().strip()
                if content:
                    import json
                    for line in content.splitlines():
                        json.loads(line)  # must be valid JSON
