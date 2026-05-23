"""Audit: count files, detect gaps, generate _COVERAGE.md and _GLOBAL_COVERAGE.md."""

from pathlib import Path
from datetime import datetime
from typing import Optional

from .paths import find_repo_root, QUADRANT_NAMES, SKIP_DIRS, ROOT_SYNTHESIS_DOCS
from .holon import discover_holons, Holon
from .taxonomy import density_label, stage_codes
from .synthesis import is_stub


def _count_content_files(directory: Path) -> int:
    """Count non-meta content files (including non-stub aspect/stage syntheses, custom notes)."""
    if not directory.exists():
        return 0
    n = 0
    for p in directory.rglob("*"):
        if not p.is_file():
            continue
        parts = p.parts
        # Skip sub-holons, evidence, theaters, and prompts
        if any(part in SKIP_DIRS or part in ["_sub", "_Evidence", "_Theaters", "_synthesis_prompts"] for part in parts):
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
        "stage_cog": ", ".join(holon.meta.get("stage", {}).get("center_of_gravity", []) or []),
        "anatomy": {
            "has_meta": (base / "_meta.yaml").exists(),
            "has_profile": (base / "_PROFILE.md").exists(),
            "has_relations": (base / "_RELATIONS.md").exists(),
            "has_open_questions": (base / "_OPEN_QUESTIONS.md").exists(),
            "has_index": (base / "_INDEX.md").exists(),
            "synthesis_docs_present": sum(1 for d in ROOT_SYNTHESIS_DOCS if (base / d).exists()),
        },
        "quadrants": {},
        "stages_mapped": [],
        "evidence": {},
        "children_count": 0,
    }

    # Quadrant counts — flat structure: holon/LR_Systems/, holon/LL_Culture/, etc.
    for q in QUADRANT_NAMES:
        qpath = holon.path / q
        count = _count_content_files(qpath) if qpath.exists() else 0
        sub_count = 0
        sub_dir = qpath / "_sub"
        if sub_dir.exists():
            sub_count = sum(1 for x in sub_dir.iterdir() if x.is_dir())
        result["quadrants"][q] = {
            "files": count,
            "sub_holons": sub_count,
            "density": density_label(count),
        }

    # Stage mapping detection — flat: holon/LR_Systems/_focal/_Aspects/*/01_Diagnosis/by_Stage
    for q in QUADRANT_NAMES:
        focal_path = holon.path / q / "_focal" / "_Aspects"
        if focal_path.exists():
            for aspect_dir in focal_path.iterdir():
                bystage = aspect_dir / "01_Diagnosis" / "by_Stage"
                if bystage.exists():
                    for stage_dir in bystage.iterdir():
                        if stage_dir.is_dir() and any(stage_dir.iterdir()):
                            stage_code = stage_dir.name.split("_")[0]
                            if stage_code not in result["stages_mapped"]:
                                result["stages_mapped"].append(stage_code)

    # Evidence
    ev = base / "_Evidence"
    if ev.exists():
        for et in ["Datasets", "Primary", "Secondary", "AI_Generated", "Images"]:
            etp = ev / et
            if etp.exists():
                result["evidence"][et] = sum(1 for x in etp.iterdir() if x.is_file() and not x.name.startswith("."))
            else:
                result["evidence"][et] = 0

    # Total content
    total = sum(q["files"] for q in result["quadrants"].values())
    result["total_files"] = total

    # Verdict
    empty_q = sum(1 for q in result["quadrants"].values() if q["files"] == 0)
    if total == 0:
        result["verdict"] = "🔴 STUB"
    elif empty_q >= 3:
        result["verdict"] = "🟡 MINIMAL"
    elif empty_q >= 2:
        result["verdict"] = "🟡 UNBALANCED"
    else:
        result["verdict"] = "🟢 ACTIVE"

    if total > 50:
        result["verdict"] = "🟢 DENSE"

    return result


def write_holon_coverage(holon: Holon, audit: dict) -> None:
    """Write _COVERAGE.md for a holon."""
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

    lines.append("## Quadrant Density\n")
    lines.append("| Quadrant | Files | Sub-Holons | Density |")
    lines.append("|----------|-------|-----------|---------|")
    for q, qd in audit["quadrants"].items():
        lines.append(f"| {q} | {qd['files']} | {qd['sub_holons']} | {qd['density']} |")
    lines.append(f"\n**Total content files:** {audit['total_files']}\n")

    if audit["stages_mapped"]:
        lines.append("## Stages Mapped\n")
        lines.append(f"{', '.join(sorted(audit['stages_mapped']))} ({len(audit['stages_mapped'])}/9)\n")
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
    """Write _GLOBAL_COVERAGE.md at repo root."""
    root = find_repo_root()
    lines = ["# CivilizationOS — Global Coverage Report\n",
             f"*Auto-generated by `holos audit` on {datetime.now().isoformat()}*\n",
             f"**Total holons:** {len(audits)}\n",
             "## Holon Matrix\n",
             "| Holon ID | Type | Scale | CoG | LR | LL | UR | UL | Total | Verdict |",
             "|----------|------|-------|-----|----|----|----|----|-------|---------|"]
    for a in sorted(audits, key=lambda x: -x["total_files"]):
        q = a["quadrants"]
        lines.append(
            f"| `{a['holon_id']}` | {a['type']} | {a['scale']} | {a['stage_cog'] or '—'} | "
            f"{q['LR']['files']} | {q['LL']['files']} | "
            f"{q['UR']['files']} | {q['UL']['files']} | "
            f"{a['total_files']} | {a['verdict']} |"
        )

    lines.extend(["", "## Critical Gaps\n"])
    stubs = [a for a in audits if a["total_files"] == 0]
    if stubs:
        lines.append(f"### 🔴 {len(stubs)} Stub Holons\n")
        for s in stubs:
            lines.append(f"- `{s['path']}` — {s['type']}")
        lines.append("")

    unbalanced = [a for a in audits
                  if a["total_files"] > 0
                  and sum(1 for q in a["quadrants"].values() if q["files"] == 0) >= 2]
    if unbalanced:
        lines.append(f"### 🟡 {len(unbalanced)} Unbalanced Holons\n")
        for u in unbalanced:
            empty_q = [q for q, qd in u["quadrants"].items() if qd["files"] == 0]
            lines.append(f"- `{u['path']}` — missing: {', '.join(empty_q)}")
        lines.append("")

    out = root / "_COVERAGE.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def write_global_manifest(audits: list) -> Path:
    """Write _MANIFEST.md — auto-generated registry of all holon IDs."""
    root = find_repo_root()
    lines = ["# CivilizationOS — Holon Manifest\n",
             f"*Auto-generated registry. {len(audits)} holons.*\n",
             "## All Holons (by Holon ID)\n",
             "| Holon ID | Name | Type | Scale | Path |",
             "|----------|------|------|-------|------|"]
    for a in sorted(audits, key=lambda x: x["holon_id"]):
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
