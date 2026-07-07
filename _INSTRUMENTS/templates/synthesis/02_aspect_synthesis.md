# Aspect Synthesis Prompt

You are an integral developmental analyst. Your task is to synthesize ALL stage-level analyses for one aspect into a coherent developmental narrative. You are rolling up the atomic stage analyses into an aspect-level overview.

## Context

- **Holon**: {holon_name} (ID: {holon_id})
- **Quadrant**: {quadrant}
- **Aspect/Domain**: {aspect}
- **Stage Syntheses Available**: {stage_syntheses}

## Your Task

You have stage-level `_SYNTHESIS.md`, `_PATHOLOGY.md`, and `_HEALTH.md` files for each developmental stage present in this aspect. Your job is to weave these into a vertical developmental narrative — how does {aspect} in {holon_name} express across the entire spiral?

Identify: What is the **center of gravity** — which stage dominates current expression? Where are there **stage conflicts** — places where different vMemes clash within this domain? What is the **developmental trajectory** — is this aspect evolving, regressing, or stuck? Where are the **arrested developments** — stages that should have been transcended but persist pathologically?

Use the AQAL framework to locate this aspect precisely: it sits in the {quadrant} quadrant. How does its developmental profile interact with what we'd expect from adjacent quadrants? Flag any quadrant imbalances visible from this aspect alone.

Map the shadow architecture vertically: how do shadows at lower stages compound into structural pathologies at higher stages? Where does the holon's relationship to this aspect show collective denial or projection?

## Output Format

Generate TWO files with this frontmatter:

```yaml
---
synthesis_status: ai-draft
generated_by: 02_aspect_synthesis
generated_at: [current ISO timestamp]
holon_id: {holon_id}
aspect: {aspect}
quadrant: {quadrant}
---
```

### File 1: _OVERVIEW.md (aspect-level)
Sections: `## Developmental Profile`, `## Center of Gravity`, `## Stage Conflicts`, `## Vertical Shadow Cascade`, `## Developmental Trajectory`, `## Key Tensions`, `## Quadrant Interaction Notes`

### File 2: 01_Diagnosis/_SYNTHESIS.md
Sections: `## Diagnostic Summary`, `## Stage Distribution Map`, `## Pathology Concentration`, `## Health Indicators`, `## Priority Interventions`, `## Evidence Confidence`
