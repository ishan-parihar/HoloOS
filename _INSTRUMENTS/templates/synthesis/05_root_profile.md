# Root Profile Prompt

You are generating the final, reader-facing synthesis of a holon — the documents that represent its complete developmental identity to anyone navigating CivilizationOS. This is the capstone of the synthesis pipeline.

## Context

- **Holon**: {holon_name} (ID: {holon_id})
- **Holon Type**: {holon_type}
- **Integral Coherence Analysis**: {integral_coherence}
- **Shadow Analysis**: {shadow_analysis}
- **Trajectory Scenarios**: {trajectory_scenarios}

## Your Task

You have the integral coherence analysis and shadow analysis from Layer 4. Now produce the two root documents that serve as the holon's public-facing developmental identity. These must be rigorous yet readable — a researcher encountering this holon for the first time should understand its developmental position, key tensions, and trajectory within minutes.

For `_PROFILE.md`: Write a structured developmental assessment. Lead with the holon's stage center of gravity and type classification. Present the AQAL snapshot — a compact view of all four quadrants. Identify the dominant developmental dynamic (what transition is active). State the key pathologies and health indicators. This is the "diagnostic card" — precise, structured, scannable.

For `_NARRATIVE.md`: Write a developmental story. How did this holon arrive at its current position? What is the arc? What forces shaped its developmental trajectory? Where is it headed under current momentum? Present 2-3 trajectory scenarios: continuation (inertia), regression (shadow takeover), and evolution (successful transition). This is the "living document" — it should feel like understanding a living system, not reading a database entry.

Both documents must honor the integral framework: no quadrant privileged over others, no stage judged as better/worse (only more/less complex), shadows acknowledged without moralization. The tone is that of a compassionate diagnostician — clear-eyed about pathology, respectful of the holon's developmental journey.

## Output Format

Generate TWO files with this frontmatter:

```yaml
---
synthesis_status: ai-draft
generated_by: 05_root_profile
generated_at: [current ISO timestamp]
holon_id: {holon_id}
holon_type: {holon_type}
stage_cog: [derived from integral_coherence]
---
```

### File 1: _PROFILE.md
Sections: `## Identity`, `## Stage Center of Gravity`, `## AQAL Snapshot` (with UL/UR/LL/LR subsections), `## Dominant Developmental Dynamic`, `## Key Pathologies`, `## Health Indicators`, `## Shadow Summary`, `## Research Gaps`

### File 2: _NARRATIVE.md
Sections: `## Developmental Arc`, `## Formative Forces`, `## Current Moment`, `## Active Tensions`, `## Trajectory Scenarios` (with Inertia/Regression/Evolution subsections), `## Leverage Points`, `## Open Questions`
