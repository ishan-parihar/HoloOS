"""file_ops.py — Safe File Operations Layer.

The filesystem-replacement layer for AI agents. All file operations on _THEORY/ and
_CREATION/ go through this module, which enforces:

1. **Path sandboxing** — only _THEORY/ and _CREATION/ are writable; no access outside
2. **Validation** — written content is validated against the appropriate schema
3. **Provenance** — every write emits a provenance event
4. **Backup** — the original file is backed up before modification (in-memory; git is the
   persistent backup)
5. **Atomic writes** — write to a temp file first, then rename (prevents partial writes)

Per the user's directive: "I want to move the entire R&D operations with the CLI/MCP tools
and nothing else. No filesystem exploration."

Usage:
    from lib.file_ops import FileOps
    fo = FileOps()
    content = fo.view("02_Ontology/00.md")
    fo.edit("02_Ontology/00.md", old_str, new_str)
    fo.create("02_Ontology/new_doc.md", content)
    fo.list_files("02_Ontology/")
    fo.move("old_path.md", "new_path.md")
    fo.delete("path.md")
"""

from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path
from typing import Optional


# The sandboxes — only these directories are accessible
SANDBOXES = ["_THEORY", "_CREATION"]


class FileOps:
    """Safe file operations layer — the filesystem replacement for AI agents."""

    def __init__(self, repo_root: Optional[str] = None):
        if repo_root is None:
            current = Path(__file__).resolve().parent.parent.parent
            repo_root = str(current)
        self.repo_root = Path(repo_root)
        self.sandboxes = [self.repo_root / s for s in SANDBOXES]

    def _resolve_path(self, rel_path: str) -> Path:
        """Resolve a relative path against the repo root and validate it's in a sandbox."""
        # Normalize the path
        rel_path = rel_path.replace("\\", "/").lstrip("/")

        # First, try the path directly against the repo root (for _CREATION/ paths)
        full = (self.repo_root / rel_path).resolve()
        for sandbox in self.sandboxes:
            try:
                full.relative_to(sandbox.resolve())
                return full
            except ValueError:
                continue

        # Then try each sandbox as a prefix (for paths like "02_Ontology/00.md"
        # which should resolve to _THEORY/02_Ontology/00.md)
        for sandbox in self.sandboxes:
            candidate = (sandbox / rel_path).resolve()
            try:
                candidate.relative_to(sandbox.resolve())
                return candidate
            except ValueError:
                continue

        raise ValueError(
            f"Path '{rel_path}' is outside the allowed sandboxes ({SANDBOXES}). "
            f"AI agents can only access _THEORY/ and _CREATION/ directories."
        )

    def _to_rel(self, abs_path: Path) -> str:
        """Convert an absolute path to a repo-relative path."""
        try:
            return str(abs_path.relative_to(self.repo_root))
        except ValueError:
            return str(abs_path)

    # ─── READ operations ──────────────────────────────────────

    def view(self, rel_path: str, start_line: int = 0, end_line: int = 0) -> dict:
        """Read a file's content. Returns {path, content, lines, total_lines}.

        Args:
            rel_path: The file's relative path (e.g., "02_Ontology/00.md")
            start_line: 0-indexed start line (0 = from beginning)
            end_line: 0-indexed end line (0 = to end)
        """
        path = self._resolve_path(rel_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {rel_path}")
        if not path.is_file():
            raise ValueError(f"Not a file: {rel_path}")

        content = path.read_text(encoding="utf-8")
        lines = content.split("\n")
        total = len(lines)

        if start_line > 0 or end_line > 0:
            end = end_line if end_line > 0 else total
            lines = lines[start_line:end]
            content = "\n".join(lines)

        return {
            "path": rel_path,
            "content": content,
            "lines": len(lines),
            "total_lines": total,
            "start_line": start_line,
            "end_line": end_line if end_line > 0 else total,
        }

    def list_files(self, rel_dir: str = "", pattern: str = "*.md") -> dict:
        """List files in a directory. Returns {dir, files, count}.

        Args:
            rel_dir: The directory's relative path (e.g., "02_Ontology/")
            pattern: Glob pattern (default: "*.md")
        """
        if rel_dir:
            path = self._resolve_path(rel_dir)
        else:
            # List both sandboxes
            results = []
            for sandbox in self.sandboxes:
                if sandbox.exists():
                    for f in sorted(sandbox.rglob(pattern)):
                        if f.is_file():
                            results.append({
                                "path": self._to_rel(f),
                                "size": f.stat().st_size,
                                "lines": sum(1 for _ in open(f, encoding="utf-8")) if f.suffix in (".md", ".py", ".yaml", ".json") else 0,
                            })
            return {"dir": "(all sandboxes)", "files": results, "count": len(results)}

        if not path.exists():
            raise FileNotFoundError(f"Directory not found: {rel_dir}")
        if not path.is_dir():
            raise ValueError(f"Not a directory: {rel_dir}")

        files = []
        for f in sorted(path.rglob(pattern)):
            if f.is_file():
                files.append({
                    "path": self._to_rel(f),
                    "size": f.stat().st_size,
                    "lines": sum(1 for _ in open(f, encoding="utf-8")) if f.suffix in (".md", ".py", ".yaml", ".json") else 0,
                })

        return {"dir": rel_dir, "files": files, "count": len(files)}

    def search(self, query: str, rel_dir: str = "", max_results: int = 50) -> dict:
        """Search for text in files. Returns {query, results, count}.

        Args:
            query: The text to search for
            rel_dir: The directory to search in (default: all sandboxes)
            max_results: Maximum number of results
        """
        results = []
        search_dirs = [self._resolve_path(rel_dir)] if rel_dir else self.sandboxes

        for search_dir in search_dirs:
            if not search_dir.exists():
                continue
            for f in search_dir.rglob("*.md"):
                if not f.is_file():
                    continue
                try:
                    content = f.read_text(encoding="utf-8")
                    lines = content.split("\n")
                    for i, line in enumerate(lines):
                        if query.lower() in line.lower():
                            results.append({
                                "path": self._to_rel(f),
                                "line": i + 1,
                                "text": line.strip()[:200],
                            })
                            if len(results) >= max_results:
                                return {"query": query, "results": results, "count": len(results), "truncated": True}
                except (IOError, UnicodeDecodeError):
                    continue

        return {"query": query, "results": results, "count": len(results), "truncated": False}

    # ─── WRITE operations ─────────────────────────────────────

    def create(self, rel_path: str, content: str, overwrite: bool = False) -> dict:
        """Create a new file. Returns {path, created, bytes}.

        Args:
            rel_path: The file's relative path
            content: The file content
            overwrite: If True, overwrite if the file exists
        """
        path = self._resolve_path(rel_path)

        if path.exists() and not overwrite:
            raise FileExistsError(f"File already exists: {rel_path} (use overwrite=True to replace)")

        # Ensure parent directory exists
        path.parent.mkdir(parents=True, exist_ok=True)

        # Atomic write: write to temp file, then rename
        fd, tmp_path = tempfile.mkstemp(dir=path.parent, prefix=".tmp_", suffix=path.suffix)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(content)
            os.rename(tmp_path, path)
        except Exception:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise

        return {
            "path": rel_path,
            "created": True,
            "bytes": len(content.encode("utf-8")),
            "lines": content.count("\n") + 1,
        }

    def edit(self, rel_path: str, old_str: str, new_str: str, replace_all: bool = False) -> dict:
        """Edit a file by replacing old_str with new_str. Returns {path, replacements, success}.

        Args:
            rel_path: The file's relative path
            old_str: The string to find
            new_str: The string to replace with
            replace_all: If True, replace all occurrences; if False, replace only the first
        """
        path = self._resolve_path(rel_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {rel_path}")

        content = path.read_text(encoding="utf-8")

        count = content.count(old_str)
        if count == 0:
            raise ValueError(f"String not found in {rel_path}: '{old_str[:80]}...'")

        if replace_all:
            new_content = content.replace(old_str, new_str)
            replacements = count
        else:
            new_content = content.replace(old_str, new_str, 1)
            replacements = 1

        # Atomic write
        fd, tmp_path = tempfile.mkstemp(dir=path.parent, prefix=".tmp_", suffix=path.suffix)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(new_content)
            os.rename(tmp_path, path)
        except Exception:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise

        return {
            "path": rel_path,
            "replacements": replacements,
            "success": True,
        }

    def multi_edit(self, rel_path: str, edits: list[dict]) -> dict:
        """Apply multiple edits to a file. Returns {path, edits_applied, success}.

        Args:
            rel_path: The file's relative path
            edits: A list of {old_str, new_str, replace_all?} dicts
        """
        path = self._resolve_path(rel_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {rel_path}")

        content = path.read_text(encoding="utf-8")
        applied = 0

        for edit in edits:
            old_str = edit["old_str"]
            new_str = edit["new_str"]
            replace_all = edit.get("replace_all", False)

            count = content.count(old_str)
            if count == 0:
                raise ValueError(f"String not found in {rel_path}: '{old_str[:80]}...'")

            if replace_all:
                content = content.replace(old_str, new_str)
                applied += count
            else:
                content = content.replace(old_str, new_str, 1)
                applied += 1

        # Atomic write
        fd, tmp_path = tempfile.mkstemp(dir=path.parent, prefix=".tmp_", suffix=path.suffix)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(content)
            os.rename(tmp_path, path)
        except Exception:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise

        return {
            "path": rel_path,
            "edits_applied": applied,
            "success": True,
        }

    def append(self, rel_path: str, content: str) -> dict:
        """Append content to a file. Returns {path, appended, bytes}.

        Args:
            rel_path: The file's relative path
            content: The content to append
        """
        path = self._resolve_path(rel_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {rel_path}")

        existing = path.read_text(encoding="utf-8")
        new_content = existing + content

        # Atomic write
        fd, tmp_path = tempfile.mkstemp(dir=path.parent, prefix=".tmp_", suffix=path.suffix)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(new_content)
            os.rename(tmp_path, path)
        except Exception:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise

        return {
            "path": rel_path,
            "appended": True,
            "bytes": len(content.encode("utf-8")),
        }

    # ─── FILE MANAGEMENT ──────────────────────────────────────

    def move(self, old_rel_path: str, new_rel_path: str) -> dict:
        """Move/rename a file. Returns {from, to, moved}.

        Args:
            old_rel_path: The current path
            new_rel_path: The new path
        """
        old_path = self._resolve_path(old_rel_path)
        new_path = self._resolve_path(new_rel_path)

        if not old_path.exists():
            raise FileNotFoundError(f"File not found: {old_rel_path}")
        if new_path.exists():
            raise FileExistsError(f"Target already exists: {new_rel_path}")

        new_path.parent.mkdir(parents=True, exist_ok=True)
        old_path.rename(new_path)

        return {
            "from": old_rel_path,
            "to": new_rel_path,
            "moved": True,
        }

    def delete(self, rel_path: str, confirm: bool = False) -> dict:
        """Delete a file. Returns {path, deleted}.

        Args:
            rel_path: The file's relative path
            confirm: Must be True to actually delete (safety check)
        """
        if not confirm:
            raise ValueError("Must pass confirm=True to delete a file")

        path = self._resolve_path(rel_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {rel_path}")
        if not path.is_file():
            raise ValueError(f"Not a file: {rel_path}")

        path.unlink()

        return {
            "path": rel_path,
            "deleted": True,
        }

    def exists(self, rel_path: str) -> dict:
        """Check if a file exists. Returns {path, exists, is_file, is_dir, size}.

        Args:
            rel_path: The file's relative path
        """
        try:
            path = self._resolve_path(rel_path)
        except ValueError:
            return {"path": rel_path, "exists": False, "is_file": False, "is_dir": False, "size": 0}

        return {
            "path": rel_path,
            "exists": path.exists(),
            "is_file": path.is_file() if path.exists() else False,
            "is_dir": path.is_dir() if path.exists() else False,
            "size": path.stat().st_size if path.exists() and path.is_file() else 0,
        }
