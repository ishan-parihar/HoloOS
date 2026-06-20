---
synthesis_status: ai-draft
generated_by: epistemological-lens-plan
generated_at: 2026-06-20
---

# Plan of Action: The Epistemological Lens

## The Objective

Build a functional R&D instrument — a microscope/telescope for ontological
reality — where:

- **_THEORY** is the lens (the abstract framework that sees all structure)
- **_CREATION** is the observation field (where findings are recorded as holons)
- **_INSTRUMENTS** is the mechanism (the CLI that applies the lens to data)

Domain-specific truth emerges from USING the system, not from pre-writing
about domains. The instrument must be general enough to investigate any
subject — quantum mechanics, healing, consciousness, astrophysics —
by applying the same holonic architecture to each.

## Current State

### What EXISTS (functional):
- _THEORY: 22+ documents with complete mathematical core (Doc 22)
- _CREATION: Directory template with 8 archetype state files per holon
- _INSTRUMENTS: 96 CLI commands (mix of legacy + new)
- metrics.py: Gz, Pz, Az, Cz, Bh, Bv, nabla_psi all implemented
- New commands: introspect, flow, topography, harmonize
- Scaffold: creates holons with archetype state files

### What's BROKEN or MISSING:
1. The 96 legacy commands don't use the new archetype state files
2. No comparison engine across holons
3. No synthesis pipeline (ingest → compute → synthesize)
4. No domain-agnostic analysis commands
5. The old _Archetypes/*.md format conflicts with new *_state.yaml
6. No evidence-to-metric pipeline (raw data → archetype state → Gz/Pz)
7. No cross-holonic pattern detection

## The Three Phases

### Phase 1: BRIDGE (old system → new architecture)
**Goal:** Make the legacy CLI work with the new archetype state files.

1. **Unify archetype formats**
   - Old: _Archetypes/matrix.md (markdown prose per role)
   - New: matrix_state.yaml (structured state per role)
   - Action: Create migration command that converts old → new format
   - Command: `holos migrate-archetypes <holon_id>`

2. **Wire legacy commands to new state files**
   - `holos state` should read *_state.yaml, not just _meta.yaml
   - `holos goldilocks` should compute Gz from archetype states
   - `holos metrics` should compute all metrics from archetype states
   - Action: Update state.py, goldilocks.py, metrics.py to use new format

3. **Update scaffold to use new architecture**
   - Existing holons need archetype state files
   - Action: `holos scaffold-archetypes <holon_id>` — creates 8 *_state.yaml
     for any existing holon

### Phase 2: INSTRUMENT (the research mechanism)
**Goal:** Build the commands that make the system usable for R&D.

4. **Evidence Ingestion Pipeline**
   - User has a paper, observation, or data about a domain
   - System ingests it into a holon's _Evidence/ directory
   - System infers archetype state changes from the evidence
   - Commands:
     - `holos ingest-evidence <holon_id> <source>` — ingest data
     - `holos infer-from-evidence <holon_id>` — update archetype states

5. **Analysis Engine**
   - Given a holon with populated archetype states, apply the lens
   - Commands:
     - `holos introspect <id>` — show all archetype states (EXISTS)
     - `holos flow <id>` — trace currency flows (EXISTS)
     - `holos topography <id>` — show attractor position (EXISTS)
     - `holos harmonize <id>` — check drive balance (EXISTS)
     - `holos shadows <id>` — analyze shadow conditions (NEW)
     - `holos evolution <id>` — show evolutionary trajectory (NEW)
     - `holos octave <id>` — show dimensional position (NEW)

6. **Comparison Engine**
   - Compare archetype states across holons
   - Commands:
     - `holos compare <id1> <id2>` — compare two holons
     - `holos compare-batch <query>` — compare multiple holons
     - `holos pattern <query>` — find patterns across holons

7. **Synthesis Engine**
   - Aggregate findings across holons into higher-order insights
   - Commands:
     - `holos synthesize <domain>` — synthesize all holons in a domain
     - `holos cross-domain <query>` — find cross-domain patterns
     - `holos report <holon_id>` — generate research report

### Phase 3: INVESTIGATE (the R&D workflow)
**Goal:** The complete workflow from question to insight.

8. **The Investigation Workflow**
   ```
   User Question → Scaffold Holon → Ingest Evidence → Compute Metrics
   → Analyze Archetypes → Compare Across Holons → Synthesize Findings
   → Record Insight → Update Theory
   ```

9. **Domain Templates**
   - Not domain-specific documents, but SCAFFOLDING PRESETS
   - When user creates a holon for "quantum measurement," the scaffold
     pre-populates archetype states with domain-appropriate defaults
   - Action: Create domain preset files in _INSTRUMENTS/presets/
   - Presets: quantum, biological, psychological, social, cosmic

10. **The Lens Commands**
    - Commands that apply the holonic lens to ANY domain:
    - `holos lens <domain> <question>` — apply holonic lens to a question
    - `holos derive <holon_id> <archetype>` — derive new understanding
    - `holos predict <holon_id>` — predict next evolutionary step
    - `holos validate <holon_id>` — check predictions against evidence

## Implementation Order

### Immediate (unblocks all other work):
1. `holos scaffold-archetypes` — create archetype states for existing holons
2. `holos migrate-archetypes` — convert old format → new format
3. Wire metrics.py to read from *_state.yaml files

### Next (makes the system usable for R&D):
4. `holos shadows` — shadow analysis command
5. `holos compare` — cross-holonic comparison
6. `holos synthesize` — domain synthesis
7. Domain presets (quantum, biological, psychological, social, cosmic)

### Then (completes the instrument):
8. `holos lens` — the master investigation command
9. `holos predict` — evolutionary prediction
10. `holos validate` — prediction validation
11. Cross-domain pattern detection

## Key Design Principles

1. **DOMAIN-AGNOSTIC:** Every command works for ANY domain. The lens doesn't
   care whether you're investigating quantum mechanics or consciousness.

2. **EVIDENCE-DRIVEN:** All conclusions come from evidence ingested into
   holons, not from pre-written theory documents. The theory provides the
   lens; the evidence provides the data.

3. **COMPUTABLE:** Every metric (Gz, Pz, Ez, Γ, etc.) must be computable
   from archetype state files. No black boxes.

4. **FRACTAL:** The same analysis works at every scale. A quantum holon
   and a civilization holon are analyzed by the SAME commands.

5. **EMERGENT:** Domain-specific insights EMERGE from the analysis, they
   are not pre-programmed. The lens reveals; it does not assert.

## What This Does NOT Include

- Domain-specific theory documents (the lens handles this)
- Pre-written domain applications (the research produces these)
- Specific scientific claims (the R&D derives these)

The instrument is GENERAL. The research is SPECIFIC. The instrument
enables the research; it does not replace it.
