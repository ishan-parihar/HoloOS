"""Entrypoint smoke tests.

The Jul 7 merge (b360f00092) shipped a holos.py that imported deleted lib modules,
killing every CLI subcommand while the test suite stayed green — because tests
import lib/* directly and never exercise the entrypoints. These tests close that
gap: they run the real entrypoints as subprocesses so an import-time failure can
never pass CI again.
"""

import subprocess
import sys
from pathlib import Path

INSTRUMENTS = Path(__file__).resolve().parent.parent
REPO_ROOT = INSTRUMENTS.parent


def _run(args, timeout=60):
    return subprocess.run(
        [sys.executable, *args],
        cwd=INSTRUMENTS,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


class TestCliEntrypoint:
    def test_cli_imports_and_prints_help(self):
        """holos --help must exit 0 — catches import-time breakage."""
        result = _run([str(INSTRUMENTS / "cli" / "holos.py"), "--help"])
        assert result.returncode == 0, (
            f"CLI entrypoint failed (import breakage?):\n{result.stderr[-2000:]}"
        )
        assert "holos" in result.stdout

    def test_cli_subcommand_help_smoke(self):
        """A representative subcommand must parse its own args."""
        result = _run([str(INSTRUMENTS / "cli" / "holos.py"), "status", "--help"])
        assert result.returncode == 0, result.stderr[-2000:]


class TestMcpEntrypoint:
    def test_mcp_server_imports(self):
        """mcp_server.py must be importable — catches import-time breakage."""
        result = _run(["-c", "import mcp_server"])
        assert result.returncode == 0, (
            f"MCP server import failed:\n{result.stderr[-2000:]}"
        )


class TestFrameworkLensIntegrity:
    def test_all_lens_docs_exist_on_disk(self):
        """The hardcoded Framework Lens filenames in lib/docs.py must resolve.

        Theory docs have been renumbered twice; a third renumbering would
        silently break `holos docs --lens` without this check.
        """
        sys.path.insert(0, str(INSTRUMENTS))
        from lib.docs import FRAMEWORK_LENS

        ontology = REPO_ROOT / "_THEORY" / "02_Ontology"
        missing = [
            entry["file"]
            for entry in FRAMEWORK_LENS
            if not (ontology / entry["file"]).exists()
        ]
        assert not missing, (
            f"Framework Lens docs missing from _THEORY/02_Ontology/: {missing} "
            "— lib/docs.py FRAMEWORK_LENS is out of sync with the doc tree."
        )
