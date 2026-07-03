"""theory_docs.py — _THEORY/ Doc Discovery, Validation, and Linting.

The canonical library for managing all markdown docs in _THEORY/ (01_Epistemology/,
02_Ontology/, 03_Witnesses/, 04_Applications/, 05_Instrumentation/, 99_ARCHIVE/).

This library lets AI agents use the CLI/MCP alone (no native read/write tools) to:
- discover all _THEORY/ docs (list)
- read a specific doc (show)
- validate the doc's YAML frontmatter against theory_doc.schema.json (validate)
- lint the doc's body for structural issues (lint)
- fix common frontmatter issues automatically (fix)

Usage:
    from lib.theory_docs import TheoryDocRegistry
    reg = TheoryDocRegistry()
    reg.load()
    docs = reg.list_docs(realm='ontological_architecture')
    doc = reg.get_doc('02_Ontology/00.md')
    issues = reg.validate_doc(doc)
    lint_issues = reg.lint_doc(doc)
"""

from __future__ import annotations

import re
import yaml
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


# ─── Constants ────────────────────────────────────────────────

THEORY_SUBDIRS = {
    "01_Epistemology": "epistemology",
    "02_Ontology": "ontological_architecture",
    "03_Witnesses": "witness",
    "04_Applications": "applications",
    "05_Instrumentation": "instrumentation",
    "99_ARCHIVE": "archive",
}

REALM_TO_SUBDIR = {v: k for k, v in THEORY_SUBDIRS.items()}

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)

# Docs that are exempt from requiring doc_id (they are reference/registry docs)
REFERENCE_DOC_EXEMPT = {
    "README.md",
    "OPEN_JOINTS.md",
    "RESTRUCTURING_AUDIT.md",
    "00_Witness_Index.md",
    "_KB_ARCHITECTURE_VALIDATION.md",
    "_KB_HOLON_SCHEMA_BRAINSTORM.md",
    "_JOINTS_META.yaml",
}

# Files that are not docs (don't validate them)
NON_DOC_FILES = {
    "_JOINTS_META.yaml",
    ".DS_Store",
    "mempalace.yaml",
}


@dataclass
class TheoryDoc:
    """A single _THEORY/ markdown doc."""
    path: Path  # absolute path
    relative_path: str  # relative to _THEORY/
    subdir: str  # e.g., "02_Ontology"
    realm: str  # e.g., "ontological_architecture" (from subdir, fallback to frontmatter)
    frontmatter: dict  # the parsed YAML frontmatter
    body: str  # the markdown body (after frontmatter)
    has_frontmatter: bool
    is_reference_doc: bool  # True if exempt from doc_id requirement
    title: str = ""  # the H1 title (first # heading in body)
    sections: list = field(default_factory=list)  # list of H2 section headings

    @property
    def doc_id(self) -> Optional[str]:
        return self.frontmatter.get("doc_id")

    @property
    def synthesis_status(self) -> Optional[str]:
        return self.frontmatter.get("synthesis_status")

    @property
    def subtitle(self) -> Optional[str]:
        return self.frontmatter.get("subtitle")

    @property
    def generated_at(self) -> Optional[str]:
        return self.frontmatter.get("generated_at")

    @property
    def holon_id(self) -> Optional[str]:
        return self.frontmatter.get("holon_id")

    @property
    def scope_notice(self) -> Optional[str]:
        return self.frontmatter.get("scope_notice")

    def to_dict(self) -> dict:
        return {
            "relative_path": self.relative_path,
            "subdir": self.subdir,
            "realm": self.realm,
            "doc_id": self.doc_id,
            "synthesis_status": self.synthesis_status,
            "subtitle": self.subtitle,
            "generated_at": self.generated_at,
            "holon_id": self.holon_id,
            "scope_notice": self.scope_notice,
            "has_frontmatter": self.has_frontmatter,
            "is_reference_doc": self.is_reference_doc,
            "title": self.title,
            "sections": self.sections,
            "frontmatter": self.frontmatter,
        }


@dataclass
class ValidationIssue:
    """A single validation issue."""
    severity: str  # "error" or "warning"
    rule: str  # the rule name (e.g., "missing-required-field")
    message: str  # human-readable message
    path: str  # the doc's relative path
    field: Optional[str] = None  # the field that has the issue (if applicable)

    def __str__(self) -> str:
        loc = f"{self.path}"
        if self.field:
            loc += f" (field: {self.field})"
        return f"[{self.severity}] {self.rule}: {self.message} — {loc}"

    def to_dict(self) -> dict:
        return {
            "severity": self.severity,
            "rule": self.rule,
            "message": self.message,
            "path": self.path,
            "field": self.field,
        }


class TheoryDocRegistry:
    """The registry of all _THEORY/ docs — discovery, validation, linting."""

    DEFAULT_THEORY_PATH = "_THEORY"
    DEFAULT_SCHEMA_PATH = "_INSTRUMENTS/schemas/theory_doc.schema.json"

    def __init__(self, repo_root: Optional[str] = None):
        if repo_root is None:
            current = Path(__file__).resolve().parent.parent.parent
            repo_root = str(current)
        self.repo_root = Path(repo_root)
        self.theory_path = self.repo_root / self.DEFAULT_THEORY_PATH
        self.schema_path = self.repo_root / self.DEFAULT_SCHEMA_PATH
        self.docs: list[TheoryDoc] = []
        self._docs_by_path: dict[str, TheoryDoc] = {}
        self._docs_by_id: dict[str, TheoryDoc] = {}
        self._docs_by_realm: dict[str, list[TheoryDoc]] = {}
        self._schema: Optional[dict] = None
        self._has_jsonschema = False
        try:
            import jsonschema
            self._has_jsonschema = True
        except ImportError:
            self._has_jsonschema = False

    # ─── Loading ──────────────────────────────────────────────

    def load(self) -> None:
        """Discover and load all _THEORY/ docs."""
        self.docs = []
        if not self.theory_path.exists():
            return
        for md_file in sorted(self.theory_path.rglob("*.md")):
            doc = self._load_doc(md_file)
            if doc:
                self.docs.append(doc)
        self._rebuild_indexes()

    def _load_doc(self, md_path: Path) -> Optional[TheoryDoc]:
        """Load a single doc from a markdown file."""
        try:
            text = md_path.read_text(encoding="utf-8")
        except (IOError, UnicodeDecodeError):
            return None

        # Determine subdir (the first path component under _THEORY/)
        try:
            rel = md_path.relative_to(self.theory_path)
        except ValueError:
            return None
        rel_str = str(rel)
        subdir = rel.parts[0] if rel.parts else ""
        realm = THEORY_SUBDIRS.get(subdir, "process_artifact")

        # Parse frontmatter
        fm_match = FRONTMATTER_RE.match(text)
        if fm_match:
            try:
                fm = yaml.safe_load(fm_match.group(1)) or {}
            except yaml.YAMLError:
                fm = {}
            body = text[fm_match.end():]
            has_fm = True
        else:
            fm = {}
            body = text
            has_fm = False

        # Determine if this is a reference doc (exempt from doc_id)
        filename = md_path.name
        is_reference = filename in REFERENCE_DOC_EXEMPT

        # Extract H1 title
        title = ""
        for line in body.splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
                break

        # Extract H2 sections
        sections = []
        for line in body.splitlines():
            if line.startswith("## "):
                sections.append(line[3:].strip())

        # The realm from frontmatter (if present) overrides the subdir-derived realm
        # but only for the doc's self-identification (not for the subdir placement)
        doc_realm = fm.get("realm", realm)

        return TheoryDoc(
            path=md_path,
            relative_path=rel_str,
            subdir=subdir,
            realm=doc_realm,
            frontmatter=fm,
            body=body,
            has_frontmatter=has_fm,
            is_reference_doc=is_reference,
            title=title,
            sections=sections,
        )

    def _rebuild_indexes(self) -> None:
        """Rebuild the lookup indexes."""
        self._docs_by_path = {d.relative_path: d for d in self.docs}
        self._docs_by_id = {}
        self._docs_by_realm = {}
        for d in self.docs:
            if d.doc_id:
                self._docs_by_id[d.doc_id] = d
            self._docs_by_realm.setdefault(d.realm, []).append(d)

    # ─── Schema ──────────────────────────────────────────────

    def load_schema(self) -> dict:
        """Load the theory_doc.schema.json."""
        if self._schema is None:
            import json
            with open(self.schema_path) as f:
                self._schema = json.load(f)
        return self._schema

    # ─── Querying ──────────────────────────────────────────────

    def list_docs(
        self,
        realm: Optional[str] = None,
        subdir: Optional[str] = None,
        status: Optional[str] = None,
        tag: Optional[str] = None,
        doc_id: Optional[str] = None,
    ) -> list[TheoryDoc]:
        """List docs matching the given filters."""
        result = self.docs
        if realm:
            result = [d for d in result if d.realm == realm]
        if subdir:
            result = [d for d in result if d.subdir == subdir]
        if status:
            result = [d for d in result if d.synthesis_status == status]
        if tag:
            result = [d for d in result if tag in d.frontmatter.get("tags", [])]
        if doc_id:
            result = [d for d in result if d.doc_id == doc_id]
        return result

    def get_doc(self, relative_path: str) -> Optional[TheoryDoc]:
        """Get a single doc by its relative path (e.g., '02_Ontology/00.md')."""
        return self._docs_by_path.get(relative_path)

    def get_doc_by_id(self, doc_id: str) -> Optional[TheoryDoc]:
        """Get a single doc by its doc_id."""
        return self._docs_by_id.get(doc_id)

    def list_realms(self) -> list[str]:
        """List all realms with doc counts."""
        return sorted(self._docs_by_realm.keys())

    def list_subdirs(self) -> list[str]:
        """List all subdirs with doc counts."""
        counts = {}
        for d in self.docs:
            counts[d.subdir] = counts.get(d.subdir, 0) + 1
        return sorted(counts.keys())

    def list_doc_ids(self) -> list[str]:
        """List all doc_ids."""
        return sorted(self._docs_by_id.keys())

    # ─── Validation ──────────────────────────────────────────────

    def validate_doc(self, doc: TheoryDoc) -> list[ValidationIssue]:
        """Validate a single doc against the schema + additional rules."""
        issues = []

        # Reference docs are exempt from doc_id requirement but still get schema validation
        # for the fields they DO have

        # Schema validation (if jsonschema is available)
        if self._has_jsonschema:
            import jsonschema
            schema = self.load_schema()
            validator = jsonschema.Draft7Validator(schema)
            for err in validator.iter_errors(doc.frontmatter):
                loc = ".".join(str(p) for p in err.absolute_path) or "(root)"
                issues.append(ValidationIssue(
                    severity="error",
                    rule="schema-violation",
                    message=f"{loc}: {err.message}",
                    path=doc.relative_path,
                    field=loc,
                ))

        # Additional rule-based validation (catches things the schema can't)

        # Rule: doc_id required for non-reference docs
        if not doc.is_reference_doc and not doc.doc_id:
            issues.append(ValidationIssue(
                severity="error",
                rule="missing-doc-id",
                message=f"Non-reference doc must have a doc_id in frontmatter",
                path=doc.relative_path,
                field="doc_id",
            ))

        # Rule: realm must match subdir
        expected_realm = THEORY_SUBDIRS.get(doc.subdir)
        if expected_realm and doc.frontmatter.get("realm") and doc.frontmatter.get("realm") != expected_realm:
            issues.append(ValidationIssue(
                severity="warning",
                rule="realm-subdir-mismatch",
                message=f"frontmatter realm '{doc.frontmatter.get('realm')}' doesn't match subdir '{doc.subdir}' (expected '{expected_realm}')",
                path=doc.relative_path,
                field="realm",
            ))

        # Rule: witness docs must have witness_sources
        if doc.realm == "witness" and not doc.frontmatter.get("witness_sources"):
            issues.append(ValidationIssue(
                severity="error",
                rule="witness-missing-sources",
                message="Witness docs must have witness_sources listing the raw artifacts they cite",
                path=doc.relative_path,
                field="witness_sources",
            ))

        # Rule: hybrid docs must have canonical_sections
        if doc.scope_notice == "hybrid" and not doc.frontmatter.get("canonical_sections"):
            issues.append(ValidationIssue(
                severity="error",
                rule="hybrid-missing-canonical-sections",
                message="Hybrid docs (scope_notice: 'hybrid') must have canonical_sections listing which sections are thesis",
                path=doc.relative_path,
                field="canonical_sections",
            ))

        # Rule: audit docs should be archived
        if doc.synthesis_status == "audit" and doc.subdir != "99_ARCHIVE":
            issues.append(ValidationIssue(
                severity="warning",
                rule="audit-not-archived",
                message="Audit docs (synthesis_status: 'audit') should be archived to 99_ARCHIVE/ (per the thesis+antithesis discipline)",
                path=doc.relative_path,
                field="synthesis_status",
            ))

        # Rule: generated_at should be a valid ISO 8601 timestamp
        if doc.generated_at:
            gen_at_str = str(doc.generated_at) if not isinstance(doc.generated_at, str) else doc.generated_at
            if not re.match(r"^\d{4}-\d{2}-\d{2}", gen_at_str):
                issues.append(ValidationIssue(
                    severity="warning",
                    rule="invalid-generated-at",
                    message=f"generated_at '{gen_at_str}' is not a valid ISO 8601 timestamp",
                    path=doc.relative_path,
                    field="generated_at",
                ))

        # Rule: related_documents paths should be valid (file exists)
        related = doc.frontmatter.get("related_documents", [])
        if related:
            doc_dir = doc.path.parent
            for rel_path in related:
                # Resolve the relative path
                target = (doc_dir / rel_path).resolve()
                if not target.exists():
                    issues.append(ValidationIssue(
                        severity="warning",
                        rule="broken-related-document-link",
                        message=f"related_documents path '{rel_path}' does not exist",
                        path=doc.relative_path,
                        field="related_documents",
                    ))

        # Rule: witness_sources paths should be valid (file exists)
        witness_sources = doc.frontmatter.get("witness_sources", [])
        if witness_sources:
            doc_dir = doc.path.parent
            for src_path in witness_sources:
                target = (doc_dir / src_path).resolve()
                if not target.exists():
                    issues.append(ValidationIssue(
                        severity="error",
                        rule="broken-witness-source-link",
                        message=f"witness_sources path '{src_path}' does not exist",
                        path=doc.relative_path,
                        field="witness_sources",
                    ))

        # Rule: linked_joints should be valid (joint exists in OPEN_JOINTS.md)
        linked_joints = doc.frontmatter.get("linked_joints", [])
        if linked_joints:
            try:
                from .open_joints import OpenJointsKanban
                k = OpenJointsKanban()
                k.load()
                for joint_id in linked_joints:
                    if not k.get_joint(joint_id):
                        issues.append(ValidationIssue(
                            severity="warning",
                            rule="broken-linked-joint",
                            message=f"linked_joints ID '{joint_id}' not found in OPEN_JOINTS.md",
                            path=doc.relative_path,
                            field="linked_joints",
                        ))
            except Exception:
                pass  # Skip if open_joints can't load

        # Rule: doc_id should be unique
        if doc.doc_id:
            for other in self.docs:
                if other.doc_id == doc.doc_id and other.relative_path != doc.relative_path:
                    issues.append(ValidationIssue(
                        severity="error",
                        rule="duplicate-doc-id",
                        message=f"doc_id '{doc.doc_id}' also used by {other.relative_path}",
                        path=doc.relative_path,
                        field="doc_id",
                    ))

        return issues

    def validate_all(self) -> dict[str, list[ValidationIssue]]:
        """Validate all docs. Returns a dict of relative_path → issues."""
        result = {}
        for doc in self.docs:
            issues = self.validate_doc(doc)
            if issues:
                result[doc.relative_path] = issues
        return result

    # ─── Linting ──────────────────────────────────────────────

    def lint_doc(self, doc: TheoryDoc) -> list[ValidationIssue]:
        """Lint a single doc for structural issues (beyond schema validation)."""
        issues = []

        # Lint: doc should have an H1 title
        if not doc.title:
            issues.append(ValidationIssue(
                severity="warning",
                rule="missing-h1-title",
                message="Doc body should start with an H1 (#) title",
                path=doc.relative_path,
            ))

        # Lint: H1 title should match subtitle (or be similar)
        if doc.title and doc.subtitle and doc.title.lower() not in doc.subtitle.lower() and doc.subtitle.lower() not in doc.title.lower():
            # This is a soft check — only warn if they're very different
            if len(doc.title) > 10 and len(doc.subtitle) > 10:
                # Check if they share any significant words
                title_words = set(re.findall(r"\w+", doc.title.lower())) - {"the", "a", "an", "of", "and", "or", "in", "on", "for", "to", "—", "-"}
                subtitle_words = set(re.findall(r"\w+", doc.subtitle.lower())) - {"the", "a", "an", "of", "and", "or", "in", "on", "for", "to", "—", "-"}
                if title_words and subtitle_words and not (title_words & subtitle_words):
                    issues.append(ValidationIssue(
                        severity="info",
                        rule="title-subtitle-mismatch",
                        message=f"H1 title '{doc.title}' and subtitle '{doc.subtitle[:60]}...' share no significant words",
                        path=doc.relative_path,
                    ))

        # Lint: doc should have at least one H2 section
        if not doc.sections:
            issues.append(ValidationIssue(
                severity="info",
                rule="no-h2-sections",
                message="Doc body has no H2 (##) sections — consider structuring the content",
                path=doc.relative_path,
            ))

        # Lint: very short docs (under 500 chars body) should be marked stub
        if len(doc.body) < 500 and doc.synthesis_status not in ("stub",):
            issues.append(ValidationIssue(
                severity="info",
                rule="short-doc-not-stub",
                message=f"Doc body is short ({len(doc.body)} chars) but synthesis_status is not 'stub'",
                path=doc.relative_path,
                field="synthesis_status",
            ))

        # Lint: docs should not have "TODO" or "FIXME" markers
        todo_count = doc.body.lower().count("todo") + doc.body.lower().count("fixme")
        if todo_count > 0:
            issues.append(ValidationIssue(
                severity="info",
                rule="todo-fixme-markers",
                message=f"Doc body contains {todo_count} TODO/FIXME marker(s)",
                path=doc.relative_path,
            ))

        # Lint: witness docs should preserve witness voice (check for blockquotes)
        if doc.realm == "witness":
            if ">" not in doc.body:
                issues.append(ValidationIssue(
                    severity="warning",
                    rule="witness-no-voice-preservation",
                    message="Witness doc has no blockquotes (>) — witness voice preservation requires direct quotes",
                    path=doc.relative_path,
                ))

        # Lint: thesis docs should have an Open Joints section
        if doc.synthesis_status in ("canonical", "canonical-hypothesis") and doc.realm == "ontological_architecture":
            if not any("open joint" in s.lower() or "open-joint" in s.lower() for s in doc.sections):
                issues.append(ValidationIssue(
                    severity="info",
                    rule="thesis-no-open-joints-section",
                    message="Thesis doc has no 'Open Joints' section — theses should register their open joints",
                    path=doc.relative_path,
                ))

        return issues

    def lint_all(self) -> dict[str, list[ValidationIssue]]:
        """Lint all docs. Returns a dict of relative_path → issues."""
        result = {}
        for doc in self.docs:
            issues = self.lint_doc(doc)
            if issues:
                result[doc.relative_path] = issues
        return result

    # ─── Auto-fix ──────────────────────────────────────────────

    def fix_doc(self, doc: TheoryDoc, dry_run: bool = False) -> list[str]:
        """Auto-fix common frontmatter issues. Returns a list of fixes applied."""
        fixes = []
        fm = dict(doc.frontmatter)

        # Fix: add realm if missing or wrong
        expected_realm = THEORY_SUBDIRS.get(doc.subdir)
        if expected_realm and fm.get("realm") != expected_realm:
            fm["realm"] = expected_realm
            fixes.append(f"set realm to '{expected_realm}'")

        # Fix: add scope_notice based on synthesis_status
        if "scope_notice" not in fm:
            status = fm.get("synthesis_status", "")
            if status == "audit":
                fm["scope_notice"] = "process-artifact"
                fixes.append("set scope_notice to 'process-artifact' (because synthesis_status is 'audit')")
            elif status in ("canonical", "canonical-hypothesis", "witness"):
                fm["scope_notice"] = "canonical"
                fixes.append(f"set scope_notice to 'canonical' (because synthesis_status is '{status}')")
            elif doc.subdir == "99_ARCHIVE":
                fm["scope_notice"] = "provenance-only"
                fixes.append("set scope_notice to 'provenance-only' (because doc is in 99_ARCHIVE/)")

        # Fix: add generated_at if missing (don't overwrite existing)
        if not fm.get("generated_at"):
            from datetime import datetime, timezone, timedelta
            ist = timezone(timedelta(hours=5, minutes=30))
            fm["generated_at"] = datetime.now(ist).strftime("%Y-%m-%dT%H:%M:%S%z")
            fixes.append(f"set generated_at to '{fm['generated_at']}'")

        # Write back if not dry-run and fixes were made
        if fixes and not dry_run:
            new_fm_text = yaml.dump(fm, sort_keys=False, default_flow_style=False, allow_unicode=True)
            new_content = f"---\n{new_fm_text}---\n{doc.body}"
            doc.path.write_text(new_content, encoding="utf-8")
            # Update the doc in memory
            doc.frontmatter = fm

        return fixes

    def fix_all(self, dry_run: bool = False) -> dict[str, list[str]]:
        """Auto-fix all docs. Returns a dict of relative_path → fixes applied."""
        result = {}
        for doc in self.docs:
            if doc.is_reference_doc:
                continue  # Don't auto-fix reference docs
            fixes = self.fix_doc(doc, dry_run=dry_run)
            if fixes:
                result[doc.relative_path] = fixes
        return result

    # ─── Statistics ──────────────────────────────────────────────

    def stats(self) -> dict:
        """Return summary statistics."""
        by_realm = {r: len(ds) for r, ds in self._docs_by_realm.items()}
        by_subdir = {}
        by_status = {}
        for d in self.docs:
            by_subdir[d.subdir] = by_subdir.get(d.subdir, 0) + 1
            status = d.synthesis_status or "(none)"
            by_status[status] = by_status.get(status, 0) + 1
        return {
            "total": len(self.docs),
            "by_realm": by_realm,
            "by_subdir": by_subdir,
            "by_status": by_status,
            "with_frontmatter": sum(1 for d in self.docs if d.has_frontmatter),
            "without_frontmatter": sum(1 for d in self.docs if not d.has_frontmatter),
            "with_doc_id": sum(1 for d in self.docs if d.doc_id),
            "doc_ids_count": len(self._docs_by_id),
        }

    # ─── Formatting ──────────────────────────────────────────────

    def format_doc(self, doc: TheoryDoc, verbose: bool = False) -> str:
        """Format a single doc for display."""
        lines = [
            f"📄 {doc.relative_path}",
            f"   Title: {doc.title or '(no H1)'}",
            f"   Subdir: {doc.subdir} (realm: {doc.realm})",
            f"   Status: {doc.synthesis_status or '(none)'}",
        ]
        if doc.doc_id:
            lines.append(f"   Doc ID: {doc.doc_id}")
        if doc.subtitle:
            lines.append(f"   Subtitle: {doc.subtitle[:80]}{'...' if len(doc.subtitle) > 80 else ''}")
        if doc.holon_id:
            lines.append(f"   Holon ID: {doc.holon_id}")
        if doc.scope_notice:
            lines.append(f"   Scope: {doc.scope_notice}")
        if doc.generated_at:
            lines.append(f"   Generated: {doc.generated_at}")
        if verbose:
            tags = doc.frontmatter.get("tags", [])
            if tags:
                lines.append(f"   Tags: {', '.join(tags)}")
            linked = doc.frontmatter.get("linked_joints", [])
            if linked:
                lines.append(f"   Linked joints: {', '.join(linked)}")
            related = doc.frontmatter.get("related_documents", [])
            if related:
                lines.append(f"   Related docs: {len(related)} link(s)")
            witness = doc.frontmatter.get("witness_sources", [])
            if witness:
                lines.append(f"   Witness sources: {len(witness)} source(s)")
            if doc.sections:
                lines.append(f"   Sections ({len(doc.sections)}): {', '.join(doc.sections[:5])}{'...' if len(doc.sections) > 5 else ''}")
            lines.append(f"   Body length: {len(doc.body)} chars")
        return "\n".join(lines)

    def format_list(self, docs: list[TheoryDoc], brief: bool = True) -> str:
        """Format a list of docs for display."""
        if not docs:
            return "(no docs match)"
        if brief:
            lines = []
            for d in docs:
                status_str = f" [{d.synthesis_status}]" if d.synthesis_status else ""
                doc_id_str = f" ({d.doc_id})" if d.doc_id else ""
                title_str = (d.title or d.subtitle or "(no title)")[:60]
                lines.append(f"📄 {d.relative_path}{status_str}{doc_id_str}: {title_str}")
            return "\n".join(lines)
        else:
            return "\n\n".join(self.format_doc(d, verbose=True) for d in docs)

    def format_validation_report(self, issues_by_doc: dict[str, list[ValidationIssue]]) -> str:
        """Format a validation report for display."""
        if not issues_by_doc:
            return "✅ All docs pass validation."
        lines = ["🚨 Validation Issues:", ""]
        total_errors = 0
        total_warnings = 0
        total_info = 0
        for doc_path, issues in sorted(issues_by_doc.items()):
            lines.append(f"📄 {doc_path}:")
            for issue in issues:
                icon = {"error": "🚨", "warning": "⚠️", "info": "ℹ️"}.get(issue.severity, "?")
                lines.append(f"   {icon} [{issue.rule}] {issue.message}")
                if issue.field:
                    lines[-1] += f" (field: {issue.field})"
                if issue.severity == "error":
                    total_errors += 1
                elif issue.severity == "warning":
                    total_warnings += 1
                else:
                    total_info += 1
            lines.append("")
        lines.append(f"Summary: {total_errors} errors, {total_warnings} warnings, {total_info} info across {len(issues_by_doc)} docs")
        return "\n".join(lines)
