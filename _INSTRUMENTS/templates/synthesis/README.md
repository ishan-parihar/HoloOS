# Synthesis Prompt Templates

## Overview

These templates define the **synthesis pipeline** — a bottom-up integration process that transforms raw evidence into coherent developmental profiles. Each template is a prompt that an AI agent executes at one layer of the holonic hierarchy.

## Pipeline Architecture

```
Layer 1: Stage Analysis        (atomic unit — one aspect, one stage)
    ↓ rolls up into
Layer 2: Aspect Synthesis      (all stages for one aspect)
    ↓ rolls up into
Layer 3: Quadrant Synthesis    (all aspects within one quadrant)
    ↓ rolls up into
Layer 4: Holon Synthesis       (cross-quadrant integral coherence)
    ↓ rolls up into
Layer 5: Root Profile          (final _PROFILE.md and _NARRATIVE.md)
```

## Template Files

| # | File | Input | Output |
|---|------|-------|--------|
| 1 | `01_stage_analysis.md` | Evidence files for one stage | `_SYNTHESIS.md`, `_PATHOLOGY.md`, `_HEALTH.md` |
| 2 | `02_aspect_synthesis.md` | All stage syntheses for one aspect | `_OVERVIEW.md`, `01_Diagnosis/_SYNTHESIS.md` |
| 3 | `03_quadrant_synthesis.md` | All aspect overviews in one quadrant | `_focal/_OVERVIEW.md` |
| 4 | `04_holon_synthesis.md` | All four quadrant overviews | `_Synthesis/_INTEGRAL_COHERENCE.md`, `_Synthesis/_SHADOW_ANALYSIS.md` |
| 5 | `05_root_profile.md` | Integral coherence + shadow + trajectories | `_PROFILE.md`, `_NARRATIVE.md` |

## Context Variables

Templates use `{variable_name}` placeholders. The orchestrator replaces these with actual content before passing the prompt to the AI agent. These are NOT Jinja2 — they are simple string substitution markers.

## Frontmatter Convention

All generated synthesis files must include:

```yaml
---
synthesis_status: ai-draft
generated_by: [template_name]
generated_at: [ISO timestamp]
holon_id: [holon_id]
---
```

## Execution

The orchestrator (in `_INSTRUMENTS/scripts/`) handles:
1. Gathering context variables from the holon's file tree
2. Substituting variables into the template
3. Passing the assembled prompt to the AI agent
4. Writing outputs to the correct locations
5. Updating `_meta.yaml` synthesis timestamps
