"""validation_gate.py — The 5-gate validation system for agent syntheses.

Implements the epistemological status-ladder enforcement specified in
Infrastructure_Audit_and_Upgrade_Plan.md §3.7.

Every agent synthesis MUST pass 5 gates before elevation:
  Gate 1 — Grounding check: cites at least one canonical anchor doc (06 or 07)?
  Gate 2 — Failure-mode check: passes the 5 QIM failure-modes + humanistic reduction?
  Gate 3 — Joint validation: inherited/introduced joints properly labeled?
  Gate 4 — Cosmological scope: invariant claims cite ≥2 scales?
  Gate 5 — Provenance completeness: _provenance block fully populated?

Elevation ladder (Epistemology Doc 0 §5):
  ai-draft (blocked) ──[auto-validate pass]──► ai-draft (passed)
  ai-draft (passed) ──[human review]──► canonical-hypothesis
  canonical-hypothesis ──[human review + joint validation]──► canonical

Auto-validation runs on submit; it moves blocked→passed but NEVER elevates
above ai-draft. Elevation is human-only.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Optional
from datetime import datetime, timezone, timedelta

# Canonical anchor docs (Epistemology Doc 1 Rule 1 — the trusted anchor)
ANCHOR_DOCS = {"06", "07"}
HYPOTHESIS_DOCS = {"05", "08", "11", "14", "18", "19", "20"}

# The 5 QIM failure-modes (Epistemology Doc 2 §2)
FAILURE_MODES = [
    "misplaced_invariant",
    "orthogonality_violation",
    "numerology_not_isomorphism",
    "borrowed_rigor",
    "unexamined_flagship_analogy",
]
# Plus the cross-cutting 6th check (Rule 4)
HUMANISTIC_REDUCTION = "humanistic_reduction"

_IST = timezone(timedelta(hours=5, minutes=30))


# ─── Dataclasses ──────────────────────────────────────────────────────────

@dataclass
class GateResult:
    """The result of a single validation gate."""
    gate: str
    passed: bool
    blocked: bool = False
    reason: str = ""
    details: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ValidationReport:
    """The full validation report for a synthesis submission."""
    synthesis_id: str = ""
    overall_status: str = "blocked"  # blocked | passed | failed
    gates: list[GateResult] = field(default_factory=list)
    validated_at: str = ""
    can_elevate_to: str = "ai-draft"  # ai-draft | canonical-hypothesis | canonical

    def to_dict(self) -> dict:
        return {
            "synthesis_id": self.synthesis_id,
            "overall_status": self.overall_status,
            "gates": [g.to_dict() for g in self.gates],
            "validated_at": self.validated_at,
            "can_elevate_to": self.can_elevate_to,
        }

    @property
    def all_passed(self) -> bool:
        return all(g.passed for g in self.gates)


# ─── The 5 Gates ──────────────────────────────────────────────────────────

def gate1_grounding_check(provenance: dict) -> GateResult:
    """Gate 1 — Does the synthesis cite at least one canonical anchor doc?

    Per Epistemology Doc 1 Rule 1: every claim must reduce to the trusted anchor.
    """
    anchor = provenance.get("anchor", {}) or {}
    docs = anchor.get("docs", []) or []
    canonical_docs = [d for d in docs if d in ANCHOR_DOCS]
    if not canonical_docs:
        return GateResult(
            gate="grounding_check", passed=False, blocked=True,
            reason="No canonical anchor doc (06 or 07) cited in _provenance.anchor.docs",
            details={"cited_docs": docs, "required_one_of": list(ANCHOR_DOCS)},
        )
    return GateResult(
        gate="grounding_check", passed=True,
        reason=f"Grounded in canonical anchor: {canonical_docs}",
        details={"anchor_docs": canonical_docs},
    )


def gate2_failure_mode_check(provenance: dict, synthesis_text: str = "") -> GateResult:
    """Gate 2 — Failure-mode check (5 QIM modes + humanistic reduction).

    Per Epistemology Doc 2 §2. Programmatic checks where possible; the rest
    returns a structured prompt for a red-team LLM (not invoked here).
    """
    details = {"checks": {}, "red_team_prompt": None}
    hits = []

    # Programmatic checks:
    # 1. Borrowed rigor: check if synthesis cites external formalism without derivation
    derivation = provenance.get("derivation", {}) or {}
    pattern = derivation.get("derivation_pattern", "none")
    if pattern == "none" and synthesis_text:
        # Heuristic: if text contains math symbols but no derivation pattern declared
        if any(sym in synthesis_text for sym in ["∫", "∑", "∇", "∂", "α", "β"]):
            hits.append("borrowed_rigor")
            details["checks"]["borrowed_rigor"] = "Math symbols present but no derivation_pattern declared"

    # 2. Orthogonality violation: Type derived from Stage?
    # (Check if type_class and stage are used as the same axis — heuristic)
    if "type_class" in synthesis_text and "stage" in synthesis_text:
        if "type_class is determined by stage" in synthesis_text.lower():
            hits.append("orthogonality_violation")
            details["checks"]["orthogonality_violation"] = "Type claimed as derived from Stage (Type⊥Stage violation)"

    # 3. Numerology: matched cardinalities passed as structure?
    if "elements" in synthesis_text and "matches" in synthesis_text:
        details["checks"]["numerology_not_isomorphism"] = "Flagged for LLM review: 'elements match' phrasing"

    # 4. Humanistic reduction: cosmological function collapsed to human psychology?
    humanistic_terms = ["trauma", "ego", "rumination", "psychotherapy", "fragile"]
    if any(term in synthesis_text.lower() for term in humanistic_terms):
        if not derivation.get("invariant_claimed"):
            hits.append(HUMANISTIC_REDUCTION)
            details["checks"][HUMANISTIC_REDUCTION] = "Humanistic terms used without explicit invariant claim"

    # Generate red-team prompt for cases requiring LLM judgment
    details["red_team_prompt"] = (
        "Red-team this synthesis against the 5 QIM failure-modes + humanistic reduction. "
        "For each mode, state PASS/FAIL with one-sentence justification. "
        f"Synthesis: {synthesis_text[:500]}..."
    ) if synthesis_text else None

    if hits:
        return GateResult(
            gate="failure_mode_check", passed=False, blocked=True,
            reason=f"Failure-modes detected: {hits}",
            details=details,
        )
    return GateResult(
        gate="failure_mode_check", passed=True,
        reason="No failure-modes detected programmatically (LLM review recommended)",
        details=details,
    )


def gate3_joint_validation(provenance: dict) -> GateResult:
    """Gate 3 — Joint validation: inherited/introduced joints properly labeled?

    Per Epistemology Doc 2 §3: a candidate is not admitted whole; each joint
    validated independently.
    """
    derivation = provenance.get("derivation", {}) or {}
    inherited = derivation.get("open_joints_inherited", []) or []
    introduced = derivation.get("open_joints_introduced", []) or []
    claimed_status = provenance.get("validation", {}).get("status", "blocked")

    # If introduced joints exist, they must be registered before admission
    if introduced:
        return GateResult(
            gate="joint_validation", passed=False, blocked=True,
            reason=f"New open joints introduced: {introduced}. Must be registered before admission.",
            details={"inherited": inherited, "introduced": introduced},
        )

    # If inheriting hypothesis-graded joints, synthesis must NOT claim canonical
    if inherited and claimed_status == "canonical":
        return GateResult(
            gate="joint_validation", passed=False, blocked=True,
            reason=f"Claims canonical status on hypothesis-graded joints: {inherited}. Must be canonical-hypothesis.",
            details={"inherited": inherited, "claimed_status": claimed_status},
        )

    return GateResult(
        gate="joint_validation", passed=True,
        reason=f"Joints properly handled (inherited: {inherited}, introduced: {introduced})",
        details={"inherited": inherited, "introduced": introduced},
    )


def gate4_cosmological_scope_check(provenance: dict) -> GateResult:
    """Gate 4 — Cosmological scope: invariant claims cite ≥2 scales?

    Per Epistemology Doc 1 Rule 4: every claim must hold across all scales.
    """
    derivation = provenance.get("derivation", {}) or {}
    invariant = derivation.get("invariant_claimed", "")
    witnesses = provenance.get("witnesses", []) or []

    if not invariant:
        return GateResult(
            gate="cosmological_scope_check", passed=True,
            reason="No invariant claimed (decoration only) — scope check not applicable",
            details={"invariant_claimed": False},
        )

    # Collect unique scales from witnesses
    scales = set()
    for w in witnesses:
        s = w.get("scale") or w.get("scale_code")
        if s:
            scales.add(s)

    if len(scales) < 2:
        return GateResult(
            gate="cosmological_scope_check", passed=False, blocked=True,
            reason=f"Invariant claim requires ≥2 scales; found {len(scales)}. "
                   "If single-scale, relabel as decoration.",
            details={"invariant": invariant, "witness_scales": list(scales)},
        )

    return GateResult(
        gate="cosmological_scope_check", passed=True,
        reason=f"Invariant claim backed by {len(scales)} scales: {scales}",
        details={"invariant": invariant, "witness_scales": list(scales)},
    )


def gate5_provenance_completeness(provenance: dict) -> GateResult:
    """Gate 5 — Provenance completeness: _provenance block fully populated?

    Per Epistemology Doc 0 §4: the system retains the memory of its own derivation.
    """
    required_fields = ["anchor", "witnesses", "derivation", "agent"]
    missing = []
    for f in required_fields:
        if f not in provenance or not provenance[f]:
            missing.append(f)

    # Check anchor sub-fields
    anchor = provenance.get("anchor", {}) or {}
    if not anchor.get("docs"):
        missing.append("anchor.docs")
    if not anchor.get("derivation_pattern"):
        missing.append("anchor.derivation_pattern")

    # Check witnesses have required sub-fields
    witnesses = provenance.get("witnesses", []) or []
    for i, w in enumerate(witnesses):
        if not w.get("holon_id"):
            missing.append(f"witnesses[{i}].holon_id")
        if not w.get("evidence_paths"):
            missing.append(f"witnesses[{i}].evidence_paths")

    # Check derivation sub-fields
    derivation = provenance.get("derivation", {}) or {}
    if not derivation.get("pattern"):
        missing.append("derivation.pattern")

    # Check agent sub-fields
    agent = provenance.get("agent", {}) or {}
    if not agent.get("name"):
        missing.append("agent.name")

    if missing:
        return GateResult(
            gate="provenance_completeness", passed=False, blocked=True,
            reason=f"Missing required provenance fields: {missing}",
            details={"missing": missing},
        )

    return GateResult(
        gate="provenance_completeness", passed=True,
        reason="Provenance block complete",
        details={"fields_present": required_fields, "witness_count": len(witnesses)},
    )


# ─── The full validation runner ───────────────────────────────────────────

def validate_synthesis(synthesis_id: str, provenance: dict,
                        synthesis_text: str = "") -> ValidationReport:
    """Run all 5 validation gates on a synthesis submission.

    Returns a ValidationReport. If all gates pass, overall_status="passed" and
    can_elevate_to="ai-draft" (elevation above ai-draft is human-only).
    """
    report = ValidationReport(
        synthesis_id=synthesis_id,
        validated_at=datetime.now(_IST).isoformat(timespec="seconds"),
    )

    report.gates = [
        gate1_grounding_check(provenance),
        gate2_failure_mode_check(provenance, synthesis_text),
        gate3_joint_validation(provenance),
        gate4_cosmological_scope_check(provenance),
        gate5_provenance_completeness(provenance),
    ]

    blocked = [g for g in report.gates if g.blocked]
    if blocked:
        report.overall_status = "blocked"
        report.can_elevate_to = "ai-draft"  # cannot elevate while blocked
    elif all(g.passed for g in report.gates):
        report.overall_status = "passed"
        report.can_elevate_to = "ai-draft"  # auto-pass only; human review for higher
    else:
        report.overall_status = "failed"
        report.can_elevate_to = "ai-draft"

    return report


# ─── Elevation (human-only) ───────────────────────────────────────────────

# Valid status transitions per Epistemology Doc 0 §5
VALID_ELEVATIONS = {
    ("ai-draft", "canonical-hypothesis"): True,
    ("canonical-hypothesis", "canonical"): True,
    ("canonical", "superseded"): True,
    ("ai-draft", "superseded"): True,
    ("canonical-hypothesis", "superseded"): True,
}


def can_elevate(current_status: str, target_status: str,
                validation_report: Optional[ValidationReport] = None) -> tuple[bool, str]:
    """Check if a status elevation is valid.

    Elevation to canonical-hypothesis or canonical is human-only (returns True
    if the transition is structurally valid; the human must still authorize it).
    """
    key = (current_status, target_status)
    if key not in VALID_ELEVATIONS:
        return False, f"Invalid transition: {current_status} → {target_status}"

    # If elevating to canonical, require all validation gates passed
    if target_status == "canonical" and validation_report:
        if validation_report.overall_status != "passed":
            return False, f"Cannot elevate to canonical: validation status is '{validation_report.overall_status}'"
        if validation_report.gates:
            blocked = [g for g in validation_report.gates if g.blocked]
            if blocked:
                return False, f"Cannot elevate: gates blocked: {[g.gate for g in blocked]}"

    return True, "Elevation valid (requires human authorization)"
