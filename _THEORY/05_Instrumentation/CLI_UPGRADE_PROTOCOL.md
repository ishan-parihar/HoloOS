---
realm: instrumentation
generated_at: 2026-07-04T04:14:27+0530
---
# CLI Upgrade Protocol

> **Purpose:** This document is the mandatory protocol for ANY agent (human or AI)
> proposing, designing, or implementing upgrades to the `holos` CLI. It exists to
> prevent the failures documented in 08.8.11 (fragmented command-groups) and
> 08.8.13 (the universal-navigation refactor that corrected them).
>
> **You MUST read this document BEFORE proposing any new CLI command, flag, or
> architectural change.** If your proposal violates this protocol, it will be rejected.

---

## 0. The Origin of This Protocol

This protocol was created in response to a specific failure mode. In doc 08.8.11, an
agent proposed 8 new command-groups for the CLI (`holos law`, `holos involution`,
`holos quantum`, `holos transmute`, `holos veil`, `holos big-bang`, etc.). Each command
focused on a SPECIFIC AREA of the holonic-hierarchy (Quantum-Realm, Big Bang, Veil,
etc.) rather than acting as a universal coordinate-navigation system.

The user correctly identified this as incoherent: a holonic CLI must reflect the
holonic principle (every holon contains the whole) by having FEW universal commands
that navigate the ENTIRE hierarchy — not many fragmented commands that each navigate
a part.

Doc 08.8.13 refactored the 8 fragmented commands into 4 universal commands (3 existing
+ 1 new) with rich flags. This protocol formalizes the lesson so future agents do not
repeat the 08.8.11 failure.

---

## 1. The Universal-Navigation Principle (THE GOVERNING RULE)

> **Every CLI command must be a coordinate-navigation system for the ENTIRE holonic-
> hierarchy, from N-infinity (the indefinite past) to N+infinity (the indefinite
> future).**

This is the single governing rule. Every other rule in this protocol derives from it.

### 1.1 What "Universal" Means

A command is universal if it satisfies ALL of these:

1. **Octave-universal:** The command accepts ANY holon at ANY octave (N-∞ to N+∞) as
   input. No command may hardcode "our octave only" or "prior octaves only."

2. **Coordinate-universal:** The command composes with the 4-axis coordinate system
   (V, C, R, N — per Doc 08.8 rev 2). No command may ignore any axis.

3. **Output-universal:** The command's output is interpretable at ANY octave. No
   command may produce output that only makes sense at "our octave" or "D3."

4. **Scale-universal:** The command works for ANY holon at ANY scale (quantum to
   cosmic). No command may be "atoms only" or "civilizations only."

### 1.2 What "Navigation" Means

A command "navigates" if it does one of these:

- **EXPLORATION:** Reveals the structure of a holon at a coordinate (e.g., `holos
  holograph`)
- **PROJECTION:** Maps a holon from one coordinate to another (e.g., `holos project`)
- **CONTEXT-FETCHING:** Retrieves the intra/inter/extra/lineage context of a holon
  (e.g., `holos context`, `holos lineage`)
- **LIFECYCLE:** Tracks the holon's metabolic state and transitions (e.g., `holos
  health`, `holos specialize`)

A command that does NOT navigate (e.g., a command that just LISTS something, like
`holos taxonomy` or `holos joints`) is a UTILITY, not a navigation command. Utilities
are allowed but must be clearly distinguished from navigation commands.

---

## 2. The Pre-Proposal Checklist (MANDATORY)

Before proposing any new CLI command or major flag, you MUST answer these 7 questions
IN WRITING. If any answer is "no" or "I'm not sure," DO NOT propose the command — go
back to the drawing board.

### Q1 — Is this command universal? (Octave-universal)

Does this command work for ANY holon at ANY octave (N-∞ to N+∞)?

- If NO: The command is area-specific. Refactor it as a FLAG of a universal command.
- If YES: Proceed to Q2.

### Q2 — Does this command compose with the 4-axis coordinate (V, C, R, N)?

Can the command's behavior be modified by specifying any of the 4 axes (Verticality,
Collectivity, Realm-Placement, Nesting)?

- If NO: The command ignores coordinate axes. Refactor it to accept coordinate flags.
- If YES: Proceed to Q3.

### Q3 — Is this command's output interpretable at ANY octave?

Does the output make sense whether the holon is at Octave N, N-3, or N+5?

- If NO: The command's output is octave-specific. Refactor it to be octave-agnostic.
- If YES: Proceed to Q4.

### Q4 — Could this command be expressed as a FLAG of an existing universal command?

Specifically, could it be a flag of `holos holograph`, `holos project`, `holos context`,
or `holos lineage`?

- If YES: It MUST be a flag, not a new command. Do not propose a new command.
- If NO: Proceed to Q5 (with caution — most "no" answers are wrong).

### Q5 — Does this command navigate a NEW axis that the existing universal commands
don't cover?

The existing universal commands cover:
- `holos holograph` — exploration (within-octave, with nesting)
- `holos project` — projection (across coordinate axes)
- `holos context` — context-fetching (intra/inter/extra/lineage)
- `holos lineage` — cross-octave ancestry/descent

Does your command navigate a DIFFERENT axis (e.g., temporal, motif, bridge)?

- If NO: The command is redundant with an existing universal command. Refactor as a
  flag.
- If YES: Proceed to Q6.

### Q6 — Is this command a UTILITY (not navigation)?

Is the command a LISTING, STATUS, or TRACKING command (e.g., `holos taxonomy`, `holos
joints`, `holos status`)?

- If YES: It's a utility. Label it clearly as a utility (not a navigation command).
  Proceed to Q7.
- If NO: Proceed to Q7.

### Q7 — Does this command honor the holonic principle?

Does the command reflect the principle that "every holon contains the whole"? A
command that treats some holons as "special" (e.g., "Quantum-Realm only," "Big Bang
only") violates this principle.

- If NO: Refactor to be holonic-principle-honoring.
- If YES: The command passes the checklist. Proceed to §3 (the proposal format).

---

## 3. The Proposal Format (MANDATORY)

Every CLI upgrade proposal MUST be a document with these sections:

### 3.1 Section 1: The Proposal Summary

State in 1-2 paragraphs:
- What is being proposed (new command, new flag, architectural upgrade)
- Why it is needed (the research gap it fills)
- Which universal command(s) it relates to (or why it's a new universal command)

### 3.2 Section 2: The Pre-Proposal Checklist Answers

Answer Q1-Q7 from §2, in writing, with justification for each.

### 3.3 Section 3: The Command Specification

For each proposed command/flag:
- The command signature (e.g., `holos holograph <id> --law`)
- The flags and their semantics
- The output format (with a worked example)
- The lib module(s) it depends on

### 3.4 Section 4: The Universality Justification

Explain HOW the command is universal (per §1.1). Specifically:
- How it works at any octave
- How it composes with the 4-axis coordinate
- How its output is interpretable at any octave
- How it honors the holonic principle

### 3.5 Section 5: The Alternatives Considered

Document the alternatives that were REJECTED (e.g., "I considered a `holos quantum`
command but rejected it because it's area-specific; the `--quantum` flag of `holos
holograph` is universal."). This prevents future agents from re-proposing the rejected
alternatives.

### 3.6 Section 6: The Implementation Plan

The phases, the lib modules, the tests, the documentation. Per the Active Refactor
Methodology (Epistemology doc 5), the plan should follow the 5-act pattern:
Audit → Articulate → Reconcile → Apply → Document.

---

## 4. The Anti-Patterns (REJECTED DESIGNS)

These are the CLI design anti-patterns that this protocol forbids. Each was observed
in 08.8.11 or in similar failures.

### 4.1 Anti-Pattern 1: The Area-Specific Command

**Definition:** A command that focuses on a specific area of the holonic-hierarchy
(e.g., `holos quantum`, `holos big-bang`, `holos veil`) rather than navigating the
whole.

**Why it's rejected:** It violates the holonic principle. It treats some holons as
"special." It fragments the CLI.

**The fix:** Refactor as a FLAG of a universal command. E.g., `holos quantum <id>`
becomes `holos holograph <id> --quantum`.

### 4.2 Anti-Pattern 2: The Octave-Specific Command

**Definition:** A command that hardcodes a specific octave (e.g., "this command only
works for Octave N" or "this command only works for prior octaves").

**Why it's rejected:** It violates octave-universality. It cannot navigate the full
hierarchy.

**The fix:** Make the command accept an `--octave <O>` flag that defaults to the holon's
current octave but allows navigation to any octave.

### 4.3 Anti-Pattern 3: The Density-Specific Command

**Definition:** A command that hardcodes a specific density (e.g., "this command only
works at D3" or "this command only works at the Quantum-Realm / D1").

**Why it's rejected:** It violates scale-universality. It cannot navigate across
densities.

**The fix:** Make the command accept a `--density <D>` flag (or `--to-density <D>` for
projection) that allows navigation to any density.

### 4.4 Anti-Pattern 4: The Realm-Specific Command

**Definition:** A command that hardcodes a specific realm (e.g., "this command only
works in the Gross realm" or "this command only works in the Causal realm").

**Why it's rejected:** It violates coordinate-universality (the R axis). It cannot
navigate across realms.

**The fix:** Make the command accept a `--realm <R>` flag that allows navigation to any
realm.

### 4.5 Anti-Pattern 5: The Non-Composable Command

**Definition:** A command that cannot be combined with other flags (e.g., a command
whose semantics break when `--realm` and `--intra` are both specified).

**Why it's rejected:** It violates coordinate-universality. The 4 axes (V, C, R, N)
MUST compose; a command that breaks composition is broken.

**The fix:** Refactor the command to support composition. The R × N composition matrix
(Doc 08.8.4 §3.2) is the model — any flag combination should produce a meaningful
output.

### 4.6 Anti-Pattern 6: The Output-Format-as-Command

**Definition:** A command whose only purpose is to produce a specific output format
(e.g., `holos law` whose only purpose is to show "which Law each substrate-layer
carries").

**Why it's rejected:** Output formats should be FLAGS (output-modes) of navigation
commands, not separate commands.

**The fix:** Refactor as `--<output-mode>` flag. E.g., `holos law <id>` becomes `holos
holograph <id> --law`.

### 4.7 Anti-Pattern 7: The Borrowed-Rigor Command

**Definition:** A command that imports formalism from another domain (e.g., physics,
psychology) without deriving it from the trusted anchor (the lesser-cycle metabolism,
Doc 02.1).

**Why it's rejected:** This is the QIM failure-mode (Doc 02.2 §2.4 — borrowed rigor)
applied to CLI design. The CLI must reflect the ONTOLOGY, not borrowed apparatus.

**The fix:** Re-derive the command's semantics from the trusted anchor. If the
semantics cannot be derived, the command should not exist.

---

## 5. The Approved Patterns (ACCEPTED DESIGNS)

These are the CLI design patterns that this protocol approves. Each is exemplified by
an existing command or a refactored proposal.

### 5.1 Pattern 1: The Universal Navigation Command

**Definition:** A command that navigates the holonic-hierarchy via the 4-axis coordinate
(V, C, R, N), accepting any holon at any octave.

**Examples:** `holos holograph`, `holos project`, `holos context`, `holos lineage`.

**The rule:** These are the ONLY kind of commands that may be ADDED to the CLI. New
universal commands must justify why they navigate a NEW axis (per Q5 in §2).

### 5.2 Pattern 2: The Output-Mode Flag

**Definition:** A flag that changes WHAT a universal command shows, without changing
WHERE it navigates.

**Examples:** `--law`, `--quantum`, `--veil`, `--big-bang`, `--transmute`, `--joints`
(all flags of `holos holograph` or `holos project` or `holos lineage`).

**The rule:** Output-modes are the PREFERRED way to add new functionality. A new
output-mode does NOT require a new command; it requires a new flag on an existing
universal command.

### 5.3 Pattern 3: The Coordinate-Axis Flag

**Definition:** A flag that changes WHERE a universal command navigates, by specifying
a coordinate-axis value.

**Examples:** `--octave <O>`, `--density <D>`, `--sub-density <S>`, `--collectivity
<C>`, `--realm <R>`, `--intra <N>`, `--extra <N>`.

**The rule:** Coordinate-axis flags are the UNIVERSAL NAVIGATION mechanism. Every
universal command should accept as many coordinate-axis flags as make sense for its
function.

### 5.4 Pattern 4: The Utility Command

**Definition:** A command that LISTS, TRACKS, or REPORTS — not navigates. Utilities do
not take a holon ID as input (they operate on the whole KB).

**Examples:** `holos taxonomy`, `holos joints`, `holos status`, `holos audit`.

**The rule:** Utilities are allowed but must be clearly distinguished from navigation
commands. They should be FEW in number (the KB has limited need for non-navigation
commands).

### 5.5 Pattern 5: The Lifecycle Command

**Definition:** A command that tracks a holon's metabolic state or transitions (the
dual metabolism's operation on the holon).

**Examples:** `holos health`, `holos attractor`, `holos archetype`, `holos specialize`,
`holos shadow`, `holos ray`.

**The rule:** Lifecycle commands are a special case — they navigate the holon's
METABOLIC state (not the 4-axis coordinate). They are universal if they work for any
holon at any octave (most do).

---

## 6. The Review Process

Every CLI upgrade proposal must go through this review process:

### 6.1 Step 1: Self-Review (by the proposing agent)

The proposing agent completes the Pre-Proposal Checklist (§2) and writes the Proposal
Format (§3). If any checklist answer is "no," the agent refactors the proposal before
submitting.

### 6.2 Step 2: Ontology-Alignment Review

The proposal is checked against the current ontology (especially the 08.8.x series:
08.8 rev 2 for the coordinate system, 08.8.7 for the Primal Distortion Genesis
Theorem, 08.8.12 for the Big Bang, 08.8.13 for the universal-navigation refactor). If
the proposal contradicts the ontology, it is rejected.

### 6.3 Step 3: Universality Review

The proposal is checked against the Universal-Navigation Principle (§1). If the
proposal introduces an anti-pattern (§4), it is rejected.

### 6.4 Step 4: Human Steward Approval

The proposal is submitted to the human steward for approval. The steward may:
- Approve (the proposal proceeds to implementation)
- Request revision (the agent refactors per the steward's feedback)
- Reject (the proposal is abandoned; the rejection is documented in the worklog)

### 6.5 Step 5: Implementation (after approval)

Implementation follows the Active Refactor Methodology (Epistemology doc 5):
Audit → Articulate → Reconcile → Apply → Document. The implementation MUST be tested
(per the existing test suite + new tests for the proposal) and committed with a
descriptive message.

### 6.6 Step 6: Post-Implementation Audit

After implementation, the proposal is audited: does the implemented command/flag
actually satisfy the universality principle in practice? If not, it is refactored.

---

## 7. The Standing Rules for CLI Upgrades

1. **Read this protocol first.** Before proposing ANY CLI upgrade, read this document
   in full.

2. **Complete the Pre-Proposal Checklist.** Answer Q1-Q7 in writing. If any answer is
   "no," refactor before submitting.

3. **Prefer flags over commands.** A new flag on an existing universal command is
   almost always better than a new command.

4. **Honor the holonic principle.** Every holon contains the whole. The CLI must
   reflect this — few universal commands, not many fragmented ones.

5. **No area-specific commands.** Commands like `holos quantum` or `holos big-bang`
   are forbidden. Use `--quantum` or `--big-bang` flags on universal commands instead.

6. **No octave-specific commands.** Commands that hardcode "our octave only" are
   forbidden. Use `--octave <O>` flags instead.

7. **Document the alternatives rejected.** Every proposal must include the alternatives
   that were considered and rejected (per §3.5). This prevents future agents from
   re-proposing them.

8. **Test for universality.** When implementing, test the command/flag at multiple
   octaves, densities, realms. If it only works at one, it's not universal.

9. **Maintain CLI/MCP parity.** Per AGENTS.md Standing Rule 6, if you update the CLI,
   update the MCP server in the same commit. The MCP tools must also honor the
   universal-navigation principle.

10. **Update this protocol if needed.** If a new failure mode is discovered, add it to
    §4 (the anti-patterns) and update §2 (the checklist) accordingly. This protocol is
    living — it evolves as the CLI evolves.

---

## 8. The Reference Documents

When proposing a CLI upgrade, consult these documents:

| Document | What it provides |
|---|---|
| `_THEORY/02_Ontology/08.8_Redesigned_Coordinate_System.md` | The 4-axis coordinate system (V, C, R, N) |
| `_THEORY/02_Ontology/08.8.7_Primal_Distortion_Genesis_Theorem.md` | The Three Distortions + two modes (developmental/structural) |
| `_THEORY/02_Ontology/08.8.10_Dimensions_Universes_Ontological_Clarity.md` | The Big Bang as Gross.D1, the timeline from Big Bang to existential-reality |
| `_THEORY/02_Ontology/08.8.12_BigBang_Phenomenological_Fracture.md` | The Big Bang as N-1's harvest, the Great Way as container |
| `_THEORY/02_Ontology/08.8.13_Universal_CLI_Navigation_Refactor.md` | The universal-navigation refactor (the corrected 08.8.11) |
| `_THEORY/01_Epistemology/5_Active_Refactor_Methodology.md` | The 5-act pattern for refactoring (Audit → Articulate → Reconcile → Apply → Document) |
| `AGENTS.md` | The operational guide for AI agents (including CLI/MCP parity, standing rules) |

---

## 9. The Quick-Reference Decision Tree

```
I want to add a CLI feature. What should I do?

  ├── Is it a new COMMAND or a new FLAG?
  │
  ├── FLAG → Can it be a flag of an existing universal command
  │          (holograph, project, context, lineage)?
  │          ├── YES → Use the flag. Complete the checklist (§2). Done.
  │          └── NO  → Complete the checklist. If it passes, propose the flag
  │                    with justification for why no existing command fits.
  │
  └── COMMAND → Complete the Pre-Proposal Checklist (§2).
                ├── Q1 (universal?): NO  → REFACTOR as a flag.
                ├── Q2 (4-axis compose?): NO → REFACTOR to accept coordinate flags.
                ├── Q3 (output universal?): NO → REFACTOR output.
                ├── Q4 (could be a flag?): YES → REFACTOR as a flag.
                ├── Q5 (new axis?):     NO  → REFACTOR as a flag.
                ├── Q6 (utility?):      YES → Label as utility. Proceed.
                └── Q7 (holonic principle?): NO → REFACTOR.
                
                If ALL pass → Write the Proposal Format (§3). Submit for review (§6).
```

---

## 10. The Protocol in One Paragraph

> *Every CLI command must be a coordinate-navigation system for the entire holonic-
> hierarchy, from N-infinity to N+infinity. Before proposing any command, complete the
> 7-question Pre-Proposal Checklist. Prefer flags over commands. Reject area-specific,
> octave-specific, density-specific, realm-specific, non-composable, output-format-as-
> command, and borrowed-rigor anti-patterns. Honor the holonic principle: every holon
> contains the whole, so the CLI should have FEW universal commands, not many fragmented
> ones. Document the alternatives rejected. Test for universality. Maintain CLI/MCP
> parity. Update this protocol if new failure modes are discovered.*
