"""open_joints.py — Open-Joints Kanban Library.

Parses _THEORY/02_Ontology/OPEN_JOINTS.md (the canonical source) and provides a kanban
interface for tracking R&D open joints. Supports:

- Status tracking: 🔴 OPEN / 🟡 IN PROGRESS / 🟢 RESOLVED / ⚫ SUPERSEDED
- Tags (free-form, for organizing joints by topic — e.g., 'psychology', 'body-complex')
- Linked holons (general or specific holons in the KB that the joint is relevant to)
- Priority (HIGH / MEDIUM / LOW — derived from the Priority Recommendations section)
- Same-as links (joints that are duplicates of each other)
- Resolution log (resolved joints tracked with resolving doc + date + summary)

The OPEN_JOINTS.md is the CANONICAL SOURCE — there is no separate database. Tags and
linked holons are stored in a sidecar file (_THEORY/02_Ontology/_JOINTS_META.yaml) so
the markdown table format is preserved.

Usage:
    from lib.open_joints import OpenJointsKanban
    kanban = OpenJointsKanban()
    kanban.load()
    open_joints = kanban.list_joints(status='OPEN')
    kanban.add_tag('J-STRAT-3', 'cross-octave')
    kanban.link_holon('J-STRAT-3', 'H.N.D3.S3.C9.G.india')
    kanban.save()
"""

from __future__ import annotations

import re
import yaml
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


# ─── Status constants ──────────────────────────────────────────
STATUS_OPEN = "OPEN"
STATUS_IN_PROGRESS = "IN PROGRESS"
STATUS_PARTIALLY_RESOLVED = "PARTIALLY RESOLVED"
STATUS_RESOLVED = "RESOLVED"
STATUS_SUPERSEDED = "SUPERSEDED"

ALL_STATUSES = [
    STATUS_OPEN,
    STATUS_IN_PROGRESS,
    STATUS_PARTIALLY_RESOLVED,
    STATUS_RESOLVED,
    STATUS_SUPERSEDED,
]

# Emoji → status mapping (for parsing the markdown)
EMOJI_TO_STATUS = {
    "🔴": STATUS_OPEN,
    "🟡": STATUS_IN_PROGRESS,  # also covers PARTIALLY RESOLVED
    "🟢": STATUS_RESOLVED,
    "⚫": STATUS_SUPERSEDED,
}

STATUS_TO_EMOJI = {
    STATUS_OPEN: "🔴",
    STATUS_IN_PROGRESS: "🟡",
    STATUS_PARTIALLY_RESOLVED: "🟡",
    STATUS_RESOLVED: "🟢",
    STATUS_SUPERSEDED: "⚫",
}


@dataclass
class Joint:
    """A single open joint."""
    joint_id: str  # e.g., "J-STRAT-3"
    series: str  # e.g., "J-STRAT"
    number: str  # e.g., "3"
    status: str  # one of ALL_STATUSES
    question: str  # the question text
    source: str  # the source doc reference
    series_description: str = ""  # e.g., "Intra-Holonic Stratification & General-Science Mapping — Doc 08.8.32"
    same_as: list[str] = field(default_factory=list)  # other joint IDs that are duplicates
    tags: list[str] = field(default_factory=list)  # free-form tags
    linked_holons: list[str] = field(default_factory=list)  # holon IDs in the KB
    priority: Optional[str] = None  # HIGH / MEDIUM / LOW (derived from Priority Recommendations)
    resolution: Optional[dict] = None  # {resolved_by, date, summary} if resolved

    @property
    def is_open(self) -> bool:
        return self.status in (STATUS_OPEN, STATUS_IN_PROGRESS, STATUS_PARTIALLY_RESOLVED)

    @property
    def is_resolved(self) -> bool:
        return self.status in (STATUS_RESOLVED, STATUS_SUPERSEDED)

    def to_dict(self) -> dict:
        return {
            "joint_id": self.joint_id,
            "series": self.series,
            "number": self.number,
            "status": self.status,
            "question": self.question,
            "source": self.source,
            "series_description": self.series_description,
            "same_as": self.same_as,
            "tags": self.tags,
            "linked_holons": self.linked_holons,
            "priority": self.priority,
            "resolution": self.resolution,
            "is_open": self.is_open,
            "is_resolved": self.is_resolved,
        }


class OpenJointsKanban:
    """The open-joints kanban — parses OPEN_JOINTS.md and provides a kanban interface."""

    # Default location (relative to repo root)
    DEFAULT_OPEN_JOINTS_PATH = "_THEORY/02_Ontology/OPEN_JOINTS.md"
    DEFAULT_META_PATH = "_THEORY/02_Ontology/_JOINTS_META.yaml"

    # Regex patterns for parsing the markdown
    SERIES_HEADER_RE = re.compile(r"^###\s+(J-[A-Z]+(?:-[A-Z]+)?)\s+\((.+?)\)\s*$")
    TABLE_ROW_RE = re.compile(
        r"^\|\s*(J-[A-Z]+(?:-[A-Z]+)*-\d+)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*$"
    )
    PRIORITY_HEADER_RE = re.compile(r"^\*\*(HIGH|MEDIUM|LOW)\s+PRIORITY.*?\*\*$")
    PRIORITY_BULLET_RE = re.compile(r"^-\s+(J-[A-Z]+(?:-[A-Z]+)*-\d+)")

    def __init__(self, repo_root: Optional[str] = None):
        if repo_root is None:
            current = Path(__file__).resolve().parent.parent.parent  # lib/ → _INSTRUMENTS/ → repo_root
            repo_root = str(current)
        self.repo_root = repo_root
        self.open_joints_path = Path(repo_root) / self.DEFAULT_OPEN_JOINTS_PATH
        self.meta_path = Path(repo_root) / self.DEFAULT_META_PATH
        self.joints: list[Joint] = []
        self._joints_by_id: dict[str, Joint] = {}
        self._joints_by_series: dict[str, list[Joint]] = {}
        self._joints_by_tag: dict[str, list[Joint]] = {}
        self._joints_by_holon: dict[str, list[Joint]] = {}
        self._joints_by_priority: dict[str, list[Joint]] = {}
        self._joints_by_status: dict[str, list[Joint]] = {}
        self._last_updated: str = ""
        self._total_count: str = ""

    # ─── Loading ──────────────────────────────────────────────

    def load(self) -> None:
        """Parse OPEN_JOINTS.md + _JOINTS_META.yaml into self.joints."""
        if not self.open_joints_path.exists():
            raise FileNotFoundError(f"OPEN_JOINTS.md not found at {self.open_joints_path}")

        text = self.open_joints_path.read_text(encoding="utf-8")
        self._parse_markdown(text)
        self._load_meta()
        self._rebuild_indexes()

    def _parse_markdown(self, text: str) -> None:
        """Parse the markdown into self.joints."""
        self.joints = []
        current_series = None
        current_series_desc = None
        current_priority = None
        in_priority_section = False

        for line in text.splitlines():
            # Check for series header: "### J-INV (Involution — Doc 06.2)"
            m = self.SERIES_HEADER_RE.match(line)
            if m:
                current_series = m.group(1)
                current_series_desc = m.group(2)
                in_priority_section = False
                continue

            # Check for table row: "| J-INV-1 | 🟡 PARTIALLY RESOLVED | ... |"
            m = self.TABLE_ROW_RE.match(line)
            if m and current_series:
                joint_id = m.group(1)
                status_text = m.group(2).strip()
                question = m.group(3).strip()
                source = m.group(4).strip()

                # Parse status from emoji + text
                status = self._parse_status(status_text)

                # Detect same-as in the question (e.g., "same as J-COCA-5")
                same_as = []
                same_as_match = re.search(r"same as (J-[A-Z]+-\d+(?:,\s*J-[A-Z]+-\d+)*)", question, re.IGNORECASE)
                if same_as_match:
                    same_as = [s.strip() for s in same_as_match.group(1).split(",")]

                # Extract resolution info if resolved
                resolution = None
                if "RESOLVED" in status or "SUPERSEDED" in status:
                    resolve_match = re.search(r"RESOLVED\s*\(by\s+([^)]+)\)|SUPERSEDED", status_text, re.IGNORECASE)
                    if resolve_match:
                        resolution = {"resolved_by": resolve_match.group(1) if resolve_match.group(1) else "unknown"}

                joint = Joint(
                    joint_id=joint_id,
                    series=current_series,
                    number=joint_id.split("-")[-1],
                    status=status,
                    question=question,
                    source=source,
                    series_description=current_series_desc or "",
                    same_as=same_as,
                )
                if resolution:
                    joint.resolution = resolution
                self.joints.append(joint)
                continue

            # Check for priority section headers
            m = self.PRIORITY_HEADER_RE.match(line)
            if m:
                current_priority = m.group(1)
                in_priority_section = True
                continue

            # Check for "Resolution Log" header — end of priority section
            if line.startswith("## Resolution Log"):
                in_priority_section = False
                current_priority = None
                continue

            # Parse priority bullets
            if in_priority_section and current_priority:
                m = self.PRIORITY_BULLET_RE.match(line)
                if m:
                    joint_id = m.group(1)
                    # Mark the joint with this priority (may apply to multiple joints in a range)
                    # Handle "J-WIT-DEV-1, J-WIT-BIO-1, ..." patterns
                    for jid_match in re.finditer(r"J-[A-Z]+-\d+", line):
                        jid = jid_match.group()
                        for j in self.joints:
                            if j.joint_id == jid:
                                j.priority = current_priority
                    continue

            # Parse header metadata (last updated, total count)
            if line.startswith("> **Last updated:**"):
                self._last_updated = line
            elif line.startswith("> **Total open joints:**"):
                self._total_count = line

        # Parse the Resolution Log table for resolution details
        self._parse_resolution_log(text)

    def _parse_status(self, status_text: str) -> str:
        """Parse a status cell (emoji + text) into a canonical status."""
        # Check for emoji first
        for emoji, status in EMOJI_TO_STATUS.items():
            if emoji in status_text:
                # Distinguish PARTIALLY RESOLVED from IN PROGRESS
                if "PARTIALLY" in status_text:
                    return STATUS_PARTIALLY_RESOLVED
                if "RESOLVED" in status_text:
                    return STATUS_RESOLVED
                if "SUPERSEDED" in status_text:
                    return STATUS_SUPERSEDED
                return status
        # No emoji — try text-only
        if "RESOLVED" in status_text:
            return STATUS_RESOLVED
        if "SUPERSEDED" in status_text:
            return STATUS_SUPERSEDED
        if "PARTIALLY" in status_text:
            return STATUS_PARTIALLY_RESOLVED
        if "PROGRESS" in status_text:
            return STATUS_IN_PROGRESS
        return STATUS_OPEN

    def _parse_resolution_log(self, text: str) -> None:
        """Parse the Resolution Log table at the bottom of OPEN_JOINTS.md."""
        in_resolution_log = False
        for line in text.splitlines():
            if line.startswith("## Resolution Log"):
                in_resolution_log = True
                continue
            if in_resolution_log:
                # Skip header separator and table header
                if line.startswith("|---") or line.startswith("| Joint |"):
                    continue
                if line.startswith("---") or not line.strip():
                    if in_resolution_log and not line.strip():
                        # End of table
                        break
                    continue
                # Parse table row: "| J-INV-5 | 08.8.7 | 2026-07-03 | resolution summary |"
                m = re.match(r"^\|\s*(J-[A-Z]+-\d+)\s*\|\s*(.+?)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*(.+?)\s*\|\s*$", line)
                if m:
                    joint_id = m.group(1)
                    resolved_by = m.group(2)
                    date = m.group(3)
                    summary = m.group(4)
                    for j in self.joints:
                        if j.joint_id == joint_id:
                            j.resolution = {
                                "resolved_by": resolved_by,
                                "date": date,
                                "summary": summary,
                            }
                            break

    def _load_meta(self) -> None:
        """Load the sidecar metadata file (_JOINTS_META.yaml) for tags and linked holons."""
        if not self.meta_path.exists():
            return
        try:
            meta = yaml.safe_load(self.meta_path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError:
            return
        for joint_id, joint_meta in (meta.get("joints") or {}).items():
            joint = self._joints_by_id.get(joint_id)
            if not joint:
                # Find by ID (since _joints_by_id may not be built yet)
                for j in self.joints:
                    if j.joint_id == joint_id:
                        joint = j
                        break
            if joint:
                joint.tags = joint_meta.get("tags", []) or []
                joint.linked_holons = joint_meta.get("linked_holons", []) or []

    def _rebuild_indexes(self) -> None:
        """Rebuild all the lookup indexes."""
        self._joints_by_id = {j.joint_id: j for j in self.joints}
        self._joints_by_series = {}
        self._joints_by_tag = {}
        self._joints_by_holon = {}
        self._joints_by_priority = {}
        self._joints_by_status = {}
        for j in self.joints:
            self._joints_by_series.setdefault(j.series, []).append(j)
            for tag in j.tags:
                self._joints_by_tag.setdefault(tag, []).append(j)
            for holon_id in j.linked_holons:
                self._joints_by_holon.setdefault(holon_id, []).append(j)
            if j.priority:
                self._joints_by_priority.setdefault(j.priority, []).append(j)
            self._joints_by_status.setdefault(j.status, []).append(j)

    # ─── Saving ──────────────────────────────────────────────

    def save(self) -> None:
        """Save the sidecar metadata file. The OPEN_JOINTS.md is NOT rewritten (it is
        the canonical source — humans edit it directly). Only the sidecar _JOINTS_META.yaml
        is written by this library."""
        meta = {"joints": {}}
        for j in self.joints:
            if j.tags or j.linked_holons:
                meta["joints"][j.joint_id] = {
                    "tags": j.tags,
                    "linked_holons": j.linked_holons,
                }
        self.meta_path.parent.mkdir(parents=True, exist_ok=True)
        self.meta_path.write_text(yaml.dump(meta, sort_keys=True, default_flow_style=False), encoding="utf-8")

    # ─── Querying ──────────────────────────────────────────────

    def list_joints(
        self,
        status: Optional[str] = None,
        series: Optional[str] = None,
        tag: Optional[str] = None,
        linked_holon: Optional[str] = None,
        priority: Optional[str] = None,
    ) -> list[Joint]:
        """List joints matching the given filters."""
        result = self.joints
        if status:
            result = [j for j in result if j.status == status]
        if series:
            result = [j for j in result if j.series == series]
        if tag:
            result = [j for j in result if tag in j.tags]
        if linked_holon:
            result = [j for j in result if linked_holon in j.linked_holons]
        if priority:
            result = [j for j in result if j.priority == priority]
        return result

    def get_joint(self, joint_id: str) -> Optional[Joint]:
        """Get a single joint by ID."""
        return self._joints_by_id.get(joint_id)

    def get_same_as(self, joint_id: str) -> list[Joint]:
        """Get all joints that are 'same as' the given joint (mutual relationship)."""
        joint = self.get_joint(joint_id)
        if not joint:
            return []
        result = []
        for other_id in joint.same_as:
            other = self.get_joint(other_id)
            if other:
                result.append(other)
        # Also find joints that list this one as same-as
        for j in self.joints:
            if joint_id in j.same_as and j not in result:
                result.append(j)
        return result

    def list_series(self) -> list[str]:
        """List all joint series (e.g., J-INV, J-VERT, J-STRAT)."""
        return sorted(self._joints_by_series.keys())

    def list_tags(self) -> list[str]:
        """List all tags in use."""
        return sorted(self._joints_by_tag.keys())

    def list_linked_holons(self) -> list[str]:
        """List all holon IDs that have linked joints."""
        return sorted(self._joints_by_holon.keys())

    # ─── Modifying ──────────────────────────────────────────────

    def add_tag(self, joint_id: str, tag: str) -> bool:
        """Add a tag to a joint. Returns True if successful."""
        joint = self.get_joint(joint_id)
        if not joint:
            return False
        if tag not in joint.tags:
            joint.tags.append(tag)
            self._joints_by_tag.setdefault(tag, []).append(joint)
        return True

    def remove_tag(self, joint_id: str, tag: str) -> bool:
        """Remove a tag from a joint. Returns True if successful."""
        joint = self.get_joint(joint_id)
        if not joint:
            return False
        if tag in joint.tags:
            joint.tags.remove(tag)
            if tag in self._joints_by_tag:
                if joint in self._joints_by_tag[tag]:
                    self._joints_by_tag[tag].remove(joint)
            return True
        return False

    def link_holon(self, joint_id: str, holon_id: str) -> bool:
        """Link a joint to a holon in the KB. Returns True if successful."""
        joint = self.get_joint(joint_id)
        if not joint:
            return False
        if holon_id not in joint.linked_holons:
            joint.linked_holons.append(holon_id)
            self._joints_by_holon.setdefault(holon_id, []).append(joint)
        return True

    def unlink_holon(self, joint_id: str, holon_id: str) -> bool:
        """Unlink a joint from a holon. Returns True if successful."""
        joint = self.get_joint(joint_id)
        if not joint:
            return False
        if holon_id in joint.linked_holons:
            joint.linked_holons.remove(holon_id)
            if holon_id in self._joints_by_holon:
                if joint in self._joints_by_holon[holon_id]:
                    self._joints_by_holon[holon_id].remove(joint)
            return True
        return False

    def add_same_as(self, joint_id: str, other_id: str) -> bool:
        """Mark two joints as 'same as' each other (mutual). Returns True if successful."""
        joint = self.get_joint(joint_id)
        other = self.get_joint(other_id)
        if not joint or not other:
            return False
        if other_id not in joint.same_as:
            joint.same_as.append(other_id)
        if joint_id not in other.same_as:
            other.same_as.append(joint_id)
        return True

    # ─── Statistics ──────────────────────────────────────────────

    def stats(self) -> dict:
        """Return summary statistics."""
        by_status = {s: len(js) for s, js in self._joints_by_status.items()}
        by_priority = {p: len(js) for p, js in self._joints_by_priority.items()}
        return {
            "total": len(self.joints),
            "by_status": by_status,
            "by_priority": by_priority,
            "series_count": len(self._joints_by_series),
            "tag_count": len(self._joints_by_tag),
            "linked_holons_count": len(self._joints_by_holon),
            "last_updated": self._last_updated,
        }

    # ─── Formatting ──────────────────────────────────────────────

    def format_joint(self, joint: Joint, verbose: bool = False) -> str:
        """Format a single joint for display."""
        emoji = STATUS_TO_EMOJI.get(joint.status, "?")
        lines = [
            f"{emoji} {joint.joint_id} [{joint.status}]",
            f"   Q: {joint.question}",
            f"   Source: {joint.source}",
            f"   Series: {joint.series} ({joint.series_description})",
        ]
        if joint.priority:
            lines.append(f"   Priority: {joint.priority}")
        if joint.same_as:
            lines.append(f"   Same-as: {', '.join(joint.same_as)}")
        if joint.tags:
            lines.append(f"   Tags: {', '.join(joint.tags)}")
        if joint.linked_holons:
            lines.append(f"   Linked holons: {', '.join(joint.linked_holons)}")
        if joint.resolution:
            r = joint.resolution
            lines.append(f"   Resolution: by {r.get('resolved_by', '?')} on {r.get('date', '?')}")
            if verbose:
                lines.append(f"      Summary: {r.get('summary', '?')}")
        return "\n".join(lines)

    def format_list(self, joints: list[Joint], brief: bool = True) -> str:
        """Format a list of joints for display."""
        if not joints:
            return "(no joints match)"
        if brief:
            lines = []
            for j in joints:
                emoji = STATUS_TO_EMOJI.get(j.status, "?")
                tags_str = f" [{', '.join(j.tags)}]" if j.tags else ""
                priority_str = f" ({j.priority})" if j.priority else ""
                lines.append(f"{emoji} {j.joint_id}{priority_str}{tags_str}: {j.question[:80]}")
            return "\n".join(lines)
        else:
            return "\n\n".join(self.format_joint(j) for j in joints)

    def format_kanban(self) -> str:
        """Format as a kanban board (columns by status)."""
        lines = ["# Open-Joints Kanban", ""]
        for status in [STATUS_OPEN, STATUS_IN_PROGRESS, STATUS_PARTIALLY_RESOLVED, STATUS_RESOLVED, STATUS_SUPERSEDED]:
            joints = self._joints_by_status.get(status, [])
            if not joints:
                continue
            emoji = STATUS_TO_EMOJI.get(status, "?")
            lines.append(f"## {emoji} {status} ({len(joints)})")
            lines.append("")
            for j in joints:
                tags_str = f" [{', '.join(j.tags)}]" if j.tags else ""
                priority_str = f" **{j.priority}**" if j.priority else ""
                lines.append(f"- {j.joint_id}{priority_str}{tags_str}: {j.question[:100]}")
            lines.append("")
        return "\n".join(lines)

    def format_by_tag(self) -> str:
        """Format joints grouped by tag."""
        lines = ["# Open-Joints by Tag", ""]
        for tag in sorted(self._joints_by_tag.keys()):
            joints = self._joints_by_tag[tag]
            lines.append(f"## #{tag} ({len(joints)})")
            lines.append("")
            for j in joints:
                emoji = STATUS_TO_EMOJI.get(j.status, "?")
                lines.append(f"- {emoji} {j.joint_id}: {j.question[:80]}")
            lines.append("")
        return "\n".join(lines)

    def format_by_holon(self) -> str:
        """Format joints grouped by linked holon."""
        lines = ["# Open-Joints by Linked Holon", ""]
        for holon_id in sorted(self._joints_by_holon.keys()):
            joints = self._joints_by_holon[holon_id]
            lines.append(f"## {holon_id} ({len(joints)} joints)")
            lines.append("")
            for j in joints:
                emoji = STATUS_TO_EMOJI.get(j.status, "?")
                lines.append(f"- {emoji} {j.joint_id}: {j.question[:80]}")
            lines.append("")
        return "\n".join(lines)
