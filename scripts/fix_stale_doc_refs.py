#!/usr/bin/env python3
"""fix_stale_doc_refs.py — Bulk-update stale doc-number references in _THEORY/02_Ontology/.

Per the Post-Redesign Audit (08.8.5 §1.1), several docs still reference the OLD numbering
scheme (12, 13, 14, 15, 16, 17, 18, 19, 09a-09g) in their related_documents blocks and
inline citations. This script performs the mechanical find-and-replace.

Usage:
    python /home/z/my-project/HoloOS/scripts/fix_stale_doc_refs.py
"""

from pathlib import Path

ONTOLOGY_DIR = Path("/home/z/my-project/HoloOS/_THEORY/02_Ontology")

# The mapping — order matters (longest first to avoid partial matches)
REPLACEMENTS = [
    # Compound paths first (longest)
    ("05_Octave_Structure/12_Causal_Realm_Octave.md", "05.1_Causal_Realm_Octave.md"),
    ("05_Octave_Structure/13_Subtle_Realm_Octave.md", "05.2_Subtle_Realm_Octave.md"),
    ("05_Octave_Structure/14_Gross_Realm_Octave.md", "05.3_Gross_Realm_Octave.md"),
    ("06_Evolutionary_Dynamics/19_Universal_Evolutionary_Protocol.md", "06.3_Universal_Evolutionary_Protocol.md"),
    ("06_Evolutionary_Dynamics/06.1_Involution_Sequence.md", "06.1_Involution_Sequence.md"),
    ("06_Evolutionary_Dynamics/06.2_Previous_Octaves.md", "06.2_Previous_Octaves.md"),
    ("06_Evolutionary_Dynamics/06.3_Universal_Evolutionary_Protocol.md", "06.3_Universal_Evolutionary_Protocol.md"),
    ("02_Engine/06_Microcosmic_Metabolic_Architecture.md", "02.1_Microcosmic_Metabolic_Architecture.md"),
    ("02_Engine/07_Macrocosmic_Metabolic_Architecture.md", "02.2_Macrocosmic_Metabolic_Architecture.md"),
    ("01_Architecture/01_Primordial_Architecture.md", "01.1_Primordial_Architecture.md"),
    ("04_Specializations/09e_Intra_Holonic_Specialization_and_Ascension_Mechanism.md", "04.2_Intra_Holonic_Specialization.md"),

    # Standalone old numbers
    ("12_Causal_Realm_Octave.md", "05.1_Causal_Realm_Octave.md"),
    ("13_Subtle_Realm_Octave.md", "05.2_Subtle_Realm_Octave.md"),
    ("14_Gross_Realm_Octave.md", "05.3_Gross_Realm_Octave.md"),
    ("15_Causal_to_Subtle_Bridge.md", "05.4_Causal_to_Subtle_Bridge.md"),
    ("16_Subtle_to_Subatomic_Bridge.md", "05.5_Subtle_to_Gross_Bridge.md"),
    ("16_Subtle_to_Gross_Bridge.md", "05.5_Subtle_to_Gross_Bridge.md"),
    ("17_Invariant_Bridge.md", "05.5_Subtle_to_Gross_Bridge.md"),
    ("18_Involution_Sequence.md", "06.1_Involution_Sequence.md"),
    ("19_Universal_Evolutionary_Protocol.md", "06.3_Universal_Evolutionary_Protocol.md"),

    # Inline text references (in 00.md study-order table)
    ("`12_Causal`", "`05.1_Causal`"),
    ("`13_Subtle`", "`05.2_Subtle`"),
    ("`14_Gross`", "`05.3_Gross`"),
    ("`15_Causal_to_Subtle_Bridge`", "`05.4_Causal_to_Subtle_Bridge`"),
    ("`16_Subtle_to_Subatomic_Bridge`", "`05.5_Subtle_to_Gross_Bridge`"),
    ("`17_Invariant_Bridge`", "`05.5_Subtle_to_Gross_Bridge`"),
    ("`18_Involution_Sequence`", "`06.1_Involution_Sequence`"),
    ("`19_Universal_Evolutionary_Protocol`", "`06.3_Universal_Evolutionary_Protocol`"),
]


def fix_file(path: Path) -> tuple[int, list[str]]:
    text = path.read_text()
    original = text
    changes = []
    for old, new in REPLACEMENTS:
        if old in text:
            n = text.count(old)
            text = text.replace(old, new)
            changes.append(f"  {n}x: {old} -> {new}")
    if text != original:
        path.write_text(text)
        return len(changes), changes
    return 0, []


def main():
    md_files = sorted(ONTOLOGY_DIR.glob("*.md"))
    total_files_changed = 0
    total_replacements = 0
    for md in md_files:
        n, changes = fix_file(md)
        if n > 0:
            total_files_changed += 1
            total_replacements += n
            print(f"\nOK {md.name}")
            for c in changes:
                print(c)
    print(f"\n{'='*60}")
    print(f"Summary: {total_files_changed} files changed, {total_replacements} unique replacement patterns applied")


if __name__ == "__main__":
    main()
