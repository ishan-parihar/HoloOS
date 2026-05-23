#!/usr/bin/env python3
"""
CivilizationOS Holon Audit Tool
Walks the holonic tree, validates anatomy, generates _COVERAGE.md files,
and produces _GLOBAL_COVERAGE.md showing gaps across all holons.
"""

import os
import yaml
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).parent
QUADRANTS = ["LR_Systems", "LL_Culture", "UR_Behavior", "UL_Consciousness"]
STAGES = [
    "1_Beige_Survival", "2_Purple_Tribal", "3_Red_Power", "4_Blue_Order",
    "5_Orange_Achievement", "6_Green_Pluralistic", "7_Yellow_Integrative", "8_Turquoise_Holistic"
]
STAGE_SHORT = ["Beige", "Purple", "Red", "Blue", "Orange", "Green", "Yellow", "Turquoise"]
ANATOMY_FILES = ["_meta.yaml", "_PROFILE.md"]
SKIP_DIRS = {".git", ".mempalace-venv", ".memsearch", ".sisyphus", ".contexty", ".hive",
             "graphify-out", "99_ARCHIVE", "hooks", "__pycache__", "by_Stage", "_Sources"}


def count_files(path, exclude_meta=True):
    """Count content files (excluding meta/anatomy files)."""
    count = 0
    for f in path.rglob("*"):
        if f.is_file():
            if exclude_meta and f.name.startswith("_"):
                continue
            if any(skip in f.parts for skip in SKIP_DIRS):
                continue
            count += 1
    return count


def count_stages_mapped(path):
    """Check which developmental stages have content in by_Stage/ dirs."""
    mapped = []
    for domain_dir in path.iterdir():
        if not domain_dir.is_dir():
            continue
        stage_dir = domain_dir / "01_Diagnosis" / "by_Stage"
        if not stage_dir.exists():
            continue
        for stage in STAGES:
            stage_path = stage_dir / stage
            if stage_path.exists() and any(stage_path.iterdir()):
                short = STAGE_SHORT[STAGES.index(stage)]
                if short not in mapped:
                    mapped.append(short)
    return mapped


def find_holons(root):
    """Find all directories that contain _meta.yaml (= holons)."""
    holons = []
    for meta in root.rglob("_meta.yaml"):
        if not any(skip in meta.parts for skip in SKIP_DIRS):
            holons.append(meta.parent)
    return sorted(holons)


def audit_holon(holon_path):
    """Audit a single holon and return its coverage data."""
    result = {
        "path": str(holon_path.relative_to(ROOT)),
        "name": holon_path.name,
        "has_meta": (holon_path / "_meta.yaml").exists(),
        "has_profile": (holon_path / "_PROFILE.md").exists(),
        "has_relations": (holon_path / "_RELATIONS.md").exists(),
        "has_open_questions": (holon_path / "_OPEN_QUESTIONS.md").exists(),
        "quadrants": {},
        "children": {"people": 0, "places": 0, "things": 0, "orgs": 0},
        "stage": None,
        "type": None,
    }

    # Read meta
    meta_path = holon_path / "_meta.yaml"
    if meta_path.exists():
        try:
            with open(meta_path) as f:
                meta = yaml.safe_load(f)
            result["stage"] = meta.get("stage", {}).get("center_of_gravity", "Unknown")
            result["type"] = meta.get("type", "unknown")
        except Exception:
            pass

    # Count quadrant files (handle both flat and nested patterns)
    for q in QUADRANTS:
        q_path = holon_path / q
        if q_path.exists():
            result["quadrants"][q] = count_files(q_path)
        else:
            # Check nested pattern: 1_Collective/LR_Systems, 2_Individual/UR_Behavior
            alt_paths = {
                "LR_Systems": holon_path / "1_Collective" / "LR_Systems",
                "LL_Culture": holon_path / "1_Collective" / "LL_Culture",
                "UR_Behavior": holon_path / "2_Individual" / "UR_Behavior",
                "UL_Consciousness": holon_path / "2_Individual" / "UL_Consciousness",
            }
            alt = alt_paths.get(q)
            if alt and alt.exists():
                result["quadrants"][q] = count_files(alt)
            else:
                result["quadrants"][q] = 0
        # Also count 3_Manifestations as part of total
    manifest_path = holon_path / "3_Manifestations"
    if manifest_path.exists() and "3_Manifestations" not in result:
        result["quadrants"]["LR_Systems"] += count_files(manifest_path)

    # Count children
    people_dir = holon_path / "People"
    if people_dir.exists():
        result["children"]["people"] = sum(1 for d in people_dir.iterdir() if d.is_dir())
    places_dir = holon_path / "Places"
    if places_dir.exists():
        result["children"]["places"] = sum(1 for d in places_dir.rglob("_meta.yaml"))
    things_dir = holon_path / "Things"
    if things_dir.exists():
        result["children"]["things"] = sum(1 for d in things_dir.iterdir() if d.is_dir())

    return result


def density_label(count):
    if count == 0:
        return "❌ EMPTY"
    elif count <= 3:
        return "⚠️ SPARSE"
    elif count <= 10:
        return "📄 MODERATE"
    else:
        return "✅ DENSE"


def generate_coverage_md(holon_path, audit_data):
    """Generate _COVERAGE.md for a single holon."""
    lines = [f"# Coverage — {audit_data['name']}\n"]
    lines.append(f"**Type:** {audit_data['type']}  ")
    lines.append(f"**Stage:** {audit_data['stage']}  ")
    lines.append(f"**Path:** `{audit_data['path']}`\n")

    # Anatomy completeness
    lines.append("## Anatomy Completeness\n")
    checks = [
        ("_meta.yaml", audit_data["has_meta"]),
        ("_PROFILE.md", audit_data["has_profile"]),
        ("_RELATIONS.md", audit_data["has_relations"]),
        ("_OPEN_QUESTIONS.md", audit_data["has_open_questions"]),
    ]
    for name, present in checks:
        lines.append(f"- {'✅' if present else '❌'} {name}")
    lines.append("")

    # Quadrant density
    lines.append("## Quadrant Density\n")
    lines.append("| Quadrant | Files | Density |")
    lines.append("|----------|-------|---------|")
    total = 0
    for q in QUADRANTS:
        count = audit_data["quadrants"].get(q, 0)
        total += count
        lines.append(f"| {q} | {count} | {density_label(count)} |")
    lines.append(f"\n**Total content files:** {total}\n")

    # Children
    children = audit_data["children"]
    if any(v > 0 for v in children.values()):
        lines.append("## Children Holons\n")
        lines.append(f"- People: {children['people']}")
        lines.append(f"- Places: {children['places']}")
        lines.append(f"- Things: {children['things']}")
        lines.append("")

    # Stage coverage (if LR_Systems has by_Stage)
    lr_path = holon_path / "LR_Systems"
    if lr_path.exists():
        stages_mapped = count_stages_mapped(lr_path)
        if stages_mapped:
            lines.append("## Developmental Stages Mapped (LR_Systems)\n")
            lines.append(f"**Mapped:** {', '.join(stages_mapped)} ({len(stages_mapped)}/8)")
            unmapped = [s for s in STAGE_SHORT if s not in stages_mapped]
            if unmapped:
                lines.append(f"  \n**GAPS:** {', '.join(unmapped)}")
            lines.append("")

    # Verdict
    lines.append("## Verdict\n")
    empty_quads = [q for q in QUADRANTS if audit_data["quadrants"].get(q, 0) == 0]
    if empty_quads:
        lines.append(f"**⚠️ Empty quadrants:** {', '.join(empty_quads)}")
    if total == 0:
        lines.append("**🔴 STUB HOLON — no content yet**")
    elif total < 5:
        lines.append("**🟡 MINIMAL — needs significant research**")
    elif len(empty_quads) >= 2:
        lines.append("**🟡 UNBALANCED — quadrant asymmetry detected**")
    else:
        lines.append("**🟢 ACTIVE — research in progress**")

    return "\n".join(lines) + "\n"


def generate_global_coverage(all_audits):
    """Generate _GLOBAL_COVERAGE.md comparing all holons."""
    lines = ["# CivilizationOS — Global Coverage Report\n"]
    lines.append(f"*Auto-generated by `holon_audit.py`*\n")
    lines.append(f"**Total holons detected:** {len(all_audits)}\n")

    # Summary table
    lines.append("## Holon Coverage Matrix\n")
    lines.append("| Holon | Type | Stage | LR | LL | UR | UL | Total | Verdict |")
    lines.append("|-------|------|-------|----|----|----|----|-------|---------|")

    for audit in sorted(all_audits, key=lambda a: -sum(a["quadrants"].values())):
        q = audit["quadrants"]
        total = sum(q.values())
        empty = sum(1 for v in q.values() if v == 0)
        if total == 0:
            verdict = "🔴 STUB"
        elif empty >= 3:
            verdict = "🟡 MINIMAL"
        elif empty >= 2:
            verdict = "🟡 UNBALANCED"
        else:
            verdict = "🟢 ACTIVE"
        lines.append(
            f"| {audit['name']} | {audit['type']} | {audit['stage']} | "
            f"{q.get('LR_Systems', 0)} | {q.get('LL_Culture', 0)} | "
            f"{q.get('UR_Behavior', 0)} | {q.get('UL_Consciousness', 0)} | "
            f"{total} | {verdict} |"
        )
    lines.append("")

    # Gap analysis
    lines.append("## Critical Gaps\n")
    stubs = [a for a in all_audits if sum(a["quadrants"].values()) == 0]
    if stubs:
        lines.append(f"### 🔴 Stub Holons ({len(stubs)} — structure exists, no content)\n")
        for s in stubs:
            lines.append(f"- `{s['path']}` ({s['type']})")
        lines.append("")

    unbalanced = [a for a in all_audits
                  if sum(a["quadrants"].values()) > 0
                  and sum(1 for v in a["quadrants"].values() if v == 0) >= 2]
    if unbalanced:
        lines.append(f"### 🟡 Unbalanced Holons ({len(unbalanced)} — quadrant asymmetry)\n")
        for u in unbalanced:
            empty_qs = [q for q in QUADRANTS if u["quadrants"].get(q, 0) == 0]
            lines.append(f"- `{u['path']}`: missing {', '.join(empty_qs)}")
        lines.append("")

    # Anatomy violations
    lines.append("## Anatomy Violations\n")
    missing_profile = [a for a in all_audits if not a["has_profile"]]
    if missing_profile:
        lines.append(f"**Missing _PROFILE.md:** {len(missing_profile)} holons")
        for m in missing_profile[:10]:
            lines.append(f"- `{m['path']}`")
    lines.append("")

    return "\n".join(lines) + "\n"


def main():
    print("🔍 CivilizationOS Holon Audit")
    print("=" * 50)

    holons = find_holons(ROOT)
    print(f"Found {len(holons)} holons with _meta.yaml\n")

    all_audits = []
    for holon_path in holons:
        audit = audit_holon(holon_path)
        all_audits.append(audit)

        # Generate per-holon _COVERAGE.md
        coverage = generate_coverage_md(holon_path, audit)
        coverage_path = holon_path / "_COVERAGE.md"
        with open(coverage_path, "w") as f:
            f.write(coverage)
        total = sum(audit["quadrants"].values())
        print(f"  {'✅' if total > 0 else '⬜'} {audit['path']} ({total} files)")

    # Generate global coverage
    global_coverage = generate_global_coverage(all_audits)
    global_path = ROOT / "_GLOBAL_COVERAGE.md"
    with open(global_path, "w") as f:
        f.write(global_coverage)

    print(f"\n{'=' * 50}")
    print(f"✅ Generated {len(all_audits)} _COVERAGE.md files")
    print(f"✅ Generated _GLOBAL_COVERAGE.md")
    print(f"\nRun: cat _GLOBAL_COVERAGE.md")


if __name__ == "__main__":
    main()
