"""Audit: count files, detect gaps, generate _COVERAGE.md and global reports for HoloOS v4.0."""

from pathlib import Path
from datetime import datetime
from typing import Optional

from .paths import find_repo_root, SKIP_DIRS, ROOT_SYNTHESIS_DOCS
from .holon import discover_holons, Holon
from .taxonomy import density_label, stage_codes, evidence_types
from .synthesis import is_stub


def _count_content_files(directory: Path) -> int:
    """Count non-meta content files (including non-stub aspect/stage syntheses, custom notes)."""
    if not directory.exists():
        return 0
    n = 0
    for p in directory.rglob("*"):
        if not p.is_file():
            continue
        # Use path relative to scan root so parent routing dirs (e.g. LR/_sub/)
        # don't cause every file in the tree to be skipped by the _sub check.
        try:
            rel_parts = p.relative_to(directory).parts
        except ValueError:
            rel_parts = p.parts
        # Skip sub-holons, evidence, theaters, and prompts
        if any(part in SKIP_DIRS or part in ["_sub", "_Evidence", "_Theaters", "_synthesis_prompts"] for part in rel_parts):
            continue
        if p.name.startswith("."):
            continue
        # If it starts with an underscore, only count if it is not a stub
        if p.name.startswith("_"):
            if not is_stub(p):
                n += 1
        else:
            # Custom research files (do not start with underscore)
            n += 1
    return n


def audit_holon(holon: Holon) -> dict:
    """Audit a single holon. Returns dict of metrics."""
    base = holon.path
    result = {
        "holon_id": holon.holon_id,
        "name": holon.name,
        "path": str(holon.relative_path),
        "type": holon.holon_type,
        "scale": holon.scale_code,
        "stage_cog": holon.meta.get("stage_of_complexity", ""),
        "anatomy": {
            "has_meta": (base / "_meta.yaml").exists(),
            "has_profile": (base / "_PROFILE.md").exists(),
            "has_relations": (base / "_RELATIONS.md").exists(),
            "has_open_questions": (base / "_OPEN_QUESTIONS.md").exists(),
            "has_index": (base / "_INDEX.md").exists(),
            "synthesis_docs_present": sum(1 for d in ROOT_SYNTHESIS_DOCS if (base / d).exists()),
        },
        "dimensions": {},
        "stages_mapped": [],
        "evidence": {},
        "children_count": 0,
    }

    # Skip general/stage/module classes from dimension auditing
    is_specific = holon.meta.get("holon_class") == "specific"

    if is_specific:
        # Dimension counts — Interior (UL+LL) and Exterior (UR+LR)
        # v4 layout: _focal/<Q>/  (canonical)
        # v3 layout: <Q>/ at holon root (legacy, still present on un-migrated holons)
        dimension_quadrants = {
            "Interior": ["UL", "LL"],
            "Exterior": ["UR", "LR"],
        }
        for d, quadrants in dimension_quadrants.items():
            count = 0
            sub_count = 0
            for q in quadrants:
                # Prefer v4 _focal/<Q>; fall back to v3 bare <Q>/
                v4_path = holon.path / "_focal" / q
                v3_path = holon.path / q
                qpath = v4_path if v4_path.exists() else v3_path
                count += _count_content_files(qpath)
                # Count sub-holons from _sub/<Q>/ (v4) or <Q>/_sub/ (v3)
                v4_sub = holon.path / "_sub" / q
                v3_sub = qpath / "_sub"
                for sub_dir in [v4_sub, v3_sub]:
                    if sub_dir.exists():
                        sub_count += sum(1 for x in sub_dir.iterdir() if x.is_dir())
            result["dimensions"][d] = {
                "files": count,
                "sub_holons": sub_count,
                "density": density_label(count),
            }

        # Stage mapping detection from _Lines/
        lines_dir = holon.path / "_Lines"
        if lines_dir.exists():
            for line_dir in lines_dir.iterdir():
                stages_root = line_dir / "_Stages"
                if stages_root.exists():
                    for stage_dir in stages_root.iterdir():
                        # If the stage module has custom non-stub files, count it as mapped
                        if stage_dir.is_dir() and any(x.is_file() and not is_stub(x) for x in stage_dir.iterdir()):
                            stage_code = stage_dir.name.split("_")[0]
                            if stage_code not in result["stages_mapped"]:
                                result["stages_mapped"].append(stage_code)

    # Evidence
    ev = base / "_Evidence"
    if ev.exists():
        for et in evidence_types():
            etp = ev / et
            if etp.exists():
                result["evidence"][et] = sum(1 for x in etp.iterdir() if x.is_file() and not x.name.startswith("."))
            else:
                result["evidence"][et] = 0

    # Total content
    total = sum(d["files"] for d in result["dimensions"].values()) if is_specific else 0
    result["total_files"] = total

    # Verdict
    if not is_specific:
        result["verdict"] = "🟢 GENERAL" if holon.meta.get("holon_class") == "general" else "🟢 MODULE"
    else:
        empty_d = sum(1 for d in result["dimensions"].values() if d["files"] == 0)
        if total == 0:
            result["verdict"] = "🔴 STUB"
        elif empty_d >= 2:
            result["verdict"] = "🟡 MINIMAL"
        elif empty_d >= 1:
            result["verdict"] = "🟡 UNBALANCED"
        else:
            result["verdict"] = "🟢 ACTIVE"

        if total > 50:
            result["verdict"] = "🟢 DENSE"

    return result


def write_holon_coverage(holon: Holon, audit: dict) -> None:
    """Write _COVERAGE.md for a holon."""
    # Only write coverage for specific and general classes
    if holon.meta.get("holon_class") not in ["specific", "general"]:
        return
        
    lines = [f"# Coverage — {audit['name']}\n"]
    lines.append(f"**Holon ID:** `{audit['holon_id']}`")
    lines.append(f"**Type:** {audit['type']} | **Scale:** {audit['scale']}")
    lines.append(f"**Stage CoG:** {audit['stage_cog'] or '—'}\n")

    lines.append("## Anatomy Completeness\n")
    a = audit["anatomy"]
    lines.append(f"- {'✅' if a['has_meta'] else '❌'} `_meta.yaml`")
    lines.append(f"- {'✅' if a['has_profile'] else '❌'} `_PROFILE.md`")
    lines.append(f"- {'✅' if a['has_relations'] else '❌'} `_RELATIONS.md`")
    lines.append(f"- {'✅' if a['has_open_questions'] else '❌'} `_OPEN_QUESTIONS.md`")
    lines.append(f"- Synthesis docs present: **{a['synthesis_docs_present']}/{len(ROOT_SYNTHESIS_DOCS)}**\n")

    if holon.meta.get("holon_class") == "specific":
        lines.append("## Dimension Density\n")
        lines.append("| Dimension | Files | Sub-Holons | Density |")
        lines.append("|-----------|-------|-----------|---------|")
        for d, dd in audit["dimensions"].items():
            lines.append(f"| {d} | {dd['files']} | {dd['sub_holons']} | {dd['density']} |")
        lines.append(f"\n**Total content files:** {audit['total_files']}\n")

        if audit["stages_mapped"]:
            lines.append("## Stages Mapped\n")
            lines.append(f"{', '.join(sorted(audit['stages_mapped']))} ({len(audit['stages_mapped'])}/13)\n")
            all_stages = list(stage_codes().keys())
            unmapped = [s for s in all_stages if s not in audit["stages_mapped"]]
            if unmapped:
                lines.append(f"**Gaps:** {', '.join(unmapped)}\n")

    if audit["evidence"]:
        lines.append("## Evidence\n")
        for et, count in audit["evidence"].items():
            lines.append(f"- {et}: {count}")
        lines.append("")

    lines.append(f"## Verdict: {audit['verdict']}\n")
    (holon.path / "_COVERAGE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_global_coverage(audits: list) -> Path:
    """Write _GLOBAL_COVERAGE.md at repo root (representing all specific/general holons)."""
    root = find_repo_root()
    # Filter to only general and specific holons
    relevant_audits = [a for a in audits if a.get("verdict") not in ["🟢 MODULE"]]
    
    lines = ["# CivilizationOS — Global Coverage Report\n",
             f"*Auto-generated by `holos audit` on {datetime.now().isoformat()}*\n",
             f"**Total holons:** {len(relevant_audits)}\n",
             "## Holon Matrix\n",
             "| Holon ID | Type | Scale | CoG | Exterior | Interior | Total | Verdict |",
             "|----------|------|-------|-----|----------|----------|-------|---------|"]
             
    for a in sorted(relevant_audits, key=lambda x: -x["total_files"]):
        d = a.get("dimensions", {})
        ext_files = d.get("Exterior", {}).get("files", 0)
        int_files = d.get("Interior", {}).get("files", 0)
        lines.append(
            f"| `{a['holon_id']}` | {a['type']} | {a['scale']} | {a['stage_cog'] or '—'} | "
            f"{ext_files} | {int_files} | "
            f"{a['total_files']} | {a['verdict']} |"
        )

    lines.extend(["", "## Critical Gaps\n"])
    stubs = [a for a in relevant_audits if a["total_files"] == 0 and a["verdict"] == "🔴 STUB"]
    if stubs:
        lines.append(f"### 🔴 {len(stubs)} Stub Holons\n")
        for s in stubs:
            lines.append(f"- `{s['path']}` — {s['type']}")
        lines.append("")

    unbalanced = [a for a in relevant_audits
                  if a["total_files"] > 0
                  and a.get("verdict") == "🟡 UNBALANCED"]
    if unbalanced:
        lines.append(f"### 🟡 {len(unbalanced)} Unbalanced Holons\n")
        for u in unbalanced:
            empty_d = [dim for dim, dd in u.get("dimensions", {}).items() if dd["files"] == 0]
            lines.append(f"- `{u['path']}` — missing: {', '.join(empty_d)}")
        lines.append("")

    out = root / "_COVERAGE.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def write_global_manifest(audits: list) -> Path:
    """Write _MANIFEST.md — auto-generated registry of all holon IDs."""
    root = find_repo_root()
    # Filter to only specific and general holons
    relevant_audits = [a for a in audits if a.get("verdict") not in ["🟢 MODULE"]]
    
    lines = ["# CivilizationOS — Holon Manifest\n",
             f"*Auto-generated registry. {len(relevant_audits)} holons.*\n",
             "## All Holons (by Holon ID)\n",
             "| Holon ID | Name | Type | Scale | Path |",
             "|----------|------|------|-------|------|"]
    for a in sorted(relevant_audits, key=lambda x: x["holon_id"]):
        lines.append(f"| `{a['holon_id']}` | {a['name']} | {a['type']} | {a['scale']} | `{a['path']}` |")

    out = root / "_MANIFEST.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def run_audit(write_per_holon: bool = True) -> list:
    """Run full audit. Returns list of audit dicts."""
    audits = []
    for holon in discover_holons():
        a = audit_holon(holon)
        audits.append(a)
        if write_per_holon:
            write_holon_coverage(holon, a)
    return audits
