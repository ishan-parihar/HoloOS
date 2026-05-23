"""Tests for the metadata state transition engine in ``lib.transitions``."""

import copy

import pytest

from lib.transitions import execute_state_transition, TRANSITIONABLE_KEYS


# ─── transition key validation ─────────────────────────────────


class TestTransitionKeyValidation:
    """``execute_state_transition`` must reject unknown transition keys."""

    def test_unknown_key_raises_value_error(self):
        """An unregistered dotted key should raise ValueError."""
        meta: dict = {}
        with pytest.raises(ValueError, match="Unknown transition key"):
            execute_state_transition(meta, "nonexistent.field", "foo")

    def test_transitionable_keys_contains_distortion_mode(self):
        """The known transitionable key is registered."""
        assert "contact_boundary.distortion_mode" in TRANSITIONABLE_KEYS


# ─── boundary isolation → stagnation correction ────────────────


class TestBoundaryIsolationTransitions:
    """When distortion_mode transitions to isolation, Stagnation Rule fires."""

    def test_isolation_corrects_momentum_to_stagnant(self):
        """momentum becomes 'stagnant' when transitioning to isolation."""
        meta = {
            "metabolic_dynamics": {
                "contact_boundary": {"distortion_mode": "confluence"}
            },
            "drives_and_shadows": {
                "drives": {"momentum": "high", "inertia": "low"}
            },
        }
        updated, logs = execute_state_transition(
            meta, "contact_boundary.distortion_mode", "isolation"
        )

        assert (
            updated["metabolic_dynamics"]["contact_boundary"]["distortion_mode"]
            == "isolation"
        )
        assert updated["drives_and_shadows"]["drives"]["momentum"] == "stagnant"
        assert updated["drives_and_shadows"]["drives"]["inertia"] == "extreme"

    def test_isolation_logs_auto_correction_messages(self):
        """Log messages describe each auto-correction made."""
        meta = {
            "metabolic_dynamics": {
                "contact_boundary": {"distortion_mode": "confluence"}
            },
            "drives_and_shadows": {
                "drives": {"momentum": "high", "inertia": "low"}
            },
        }
        _, logs = execute_state_transition(
            meta, "contact_boundary.distortion_mode", "isolation"
        )

        log_text = " ".join(logs)
        assert "momentum" in log_text
        assert "stagnant" in log_text
        assert "inertia" in log_text
        assert "extreme" in log_text

    def test_isolation_does_not_overwrite_already_correct_values(self):
        """If momentum is already 'stagnant', it's not redundantly updated."""
        meta = {
            "metabolic_dynamics": {
                "contact_boundary": {"distortion_mode": "projection"}
            },
            "drives_and_shadows": {
                "drives": {"momentum": "stagnant", "inertia": "extreme"}
            },
        }
        updated, logs = execute_state_transition(
            meta, "contact_boundary.distortion_mode", "isolation"
        )

        assert updated["drives_and_shadows"]["drives"]["momentum"] == "stagnant"
        assert updated["drives_and_shadows"]["drives"]["inertia"] == "extreme"
        # There should be NO auto-correction log lines (old value already correct)
        auto_logs = [l for l in logs if l.startswith("Auto-corrected")]
        assert len(auto_logs) == 0

    def test_isolation_creates_missing_dicts(self):
        """If drives_and_shadows is missing, the engine creates it safely."""
        meta = {
            "metabolic_dynamics": {
                "contact_boundary": {"distortion_mode": "confluence"}
            }
        }
        updated, _ = execute_state_transition(
            meta, "contact_boundary.distortion_mode", "isolation"
        )

        assert (
            updated["drives_and_shadows"]["drives"]["momentum"] == "stagnant"
        )
        assert updated["drives_and_shadows"]["drives"]["inertia"] == "extreme"


# ─── boundary confluence → dissolution correction ──────────────


class TestBoundaryConfluenceTransitions:
    """When distortion_mode transitions to confluence, Dissolution Rule fires."""

    def test_confluence_corrects_primary_vector_to_erratic(self):
        """primary_vector becomes 'erratic' when transitioning to confluence."""
        meta = {
            "metabolic_dynamics": {
                "contact_boundary": {"distortion_mode": "isolation"}
            },
            "drives_and_shadows": {
                "drives": {"primary_vector": "eros", "momentum": "stagnant"}
            },
        }
        updated, logs = execute_state_transition(
            meta, "contact_boundary.distortion_mode", "confluence"
        )

        assert (
            updated["metabolic_dynamics"]["contact_boundary"]["distortion_mode"]
            == "confluence"
        )
        assert (
            updated["drives_and_shadows"]["drives"]["primary_vector"] == "erratic"
        )

    def test_confluence_logs_dissolution_message(self):
        """Logs mention the dissolution rule."""
        meta = {
            "metabolic_dynamics": {
                "contact_boundary": {"distortion_mode": "isolation"}
            },
            "drives_and_shadows": {
                "drives": {"primary_vector": "eros"}
            },
        }
        _, logs = execute_state_transition(
            meta, "contact_boundary.distortion_mode", "confluence"
        )

        log_text = " ".join(logs)
        assert "primary_vector" in log_text
        assert "erratic" in log_text
        assert "Dissolution" in log_text or "confluence" in log_text

    def test_confluence_does_not_overwrite_already_correct_primary_vector(self):
        """If primary_vector is already 'erratic', no redundant update."""
        meta = {
            "metabolic_dynamics": {
                "contact_boundary": {"distortion_mode": "projection"}
            },
            "drives_and_shadows": {
                "drives": {"primary_vector": "erratic"}
            },
        }
        updated, logs = execute_state_transition(
            meta, "contact_boundary.distortion_mode", "confluence"
        )

        assert (
            updated["drives_and_shadows"]["drives"]["primary_vector"] == "erratic"
        )
        auto_logs = [l for l in logs if l.startswith("Auto-corrected")]
        assert len(auto_logs) == 0

    def test_confluence_creates_missing_dicts(self):
        """If drives_and_shadows is missing, engine creates it safely for confluence."""
        meta = {
            "metabolic_dynamics": {
                "contact_boundary": {"distortion_mode": "isolation"}
            }
        }
        updated, _ = execute_state_transition(
            meta, "contact_boundary.distortion_mode", "confluence"
        )

        assert (
            updated["drives_and_shadows"]["drives"]["primary_vector"] == "erratic"
        )


# ─── immutability guarantee ────────────────────────────────────


class TestImmutability:
    """The engine must not mutate the input dict."""

    def test_original_meta_is_not_mutated(self):
        """The ``meta`` argument should remain unchanged after transition."""
        original = {
            "metabolic_dynamics": {
                "contact_boundary": {"distortion_mode": "confluence"}
            },
            "drives_and_shadows": {
                "drives": {"momentum": "high", "inertia": "low"}
            },
        }
        snapshot = copy.deepcopy(original)

        execute_state_transition(
            original, "contact_boundary.distortion_mode", "isolation"
        )

        assert original == snapshot


# ─── other distortion_mode values ──────────────────────────────


class TestOtherDistortionModes:
    """retroflection / projection should NOT trigger corrections."""

    @pytest.mark.parametrize("mode", ["retroflection", "projection"])
    def test_non_isolation_or_confluence_no_auto_correction(self, mode):
        """Transitioning to retroflection or projection has no cascade."""
        meta = {
            "metabolic_dynamics": {
                "contact_boundary": {"distortion_mode": "confluence"}
            },
            "drives_and_shadows": {
                "drives": {"momentum": "high", "inertia": "low"}
            },
        }
        updated, logs = execute_state_transition(
            meta, "contact_boundary.distortion_mode", mode
        )

        assert (
            updated["metabolic_dynamics"]["contact_boundary"]["distortion_mode"]
            == mode
        )
        # Drives should remain untouched
        assert updated["drives_and_shadows"]["drives"]["momentum"] == "high"
        assert updated["drives_and_shadows"]["drives"]["inertia"] == "low"

        auto_logs = [l for l in logs if l.startswith("Auto-corrected")]
        assert len(auto_logs) == 0


# ─── log structure ─────────────────────────────────────────────


class TestLogStructure:
    """The returned log list must always contain the primary transition."""

    def test_primary_transition_logged_first(self):
        """The first log entry should describe the distortion_mode change."""
        meta = {
            "metabolic_dynamics": {
                "contact_boundary": {"distortion_mode": "confluence"}
            },
            "drives_and_shadows": {"drives": {}},
        }
        _, logs = execute_state_transition(
            meta, "contact_boundary.distortion_mode", "isolation"
        )

        assert "distortion_mode" in logs[0]
        assert "confluence" in logs[0]
        assert "isolation" in logs[0]
