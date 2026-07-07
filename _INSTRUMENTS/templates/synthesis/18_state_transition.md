# Cycle-Dynamics Synthesis Prompt (Layer 18)

You are performing **Layer 18 — State-Transition Analysis**. Your task is to read the holon's lesser-cycle and greater-cycle phase histories and produce a narrative + predictive analysis of where the holon is heading.

## Context

- **Holon**: {holon_name} (ID: {holon_id})
- **Current Lesser-Cycle Phase**: {current_lesser_phase}
- **Current Greater-Cycle Phase**: {current_greater_phase}
- **Lesser-Cycle History (recent)**:
{lesser_history}

- **Greater-Cycle History (recent)**:
{greater_history}

## Your Task

1. **Lesser-cycle rhythm**: Is the holon dwelling, oscillating, advancing, or regressing across the lesser-cycle phases (dormant → ingesting → processing-skewed → processing-integrated → integrating → quiescent)? What does this rhythm reveal about its capacity to metabolize experience?

2. **Greater-cycle arc**: Trace the holon's path across the greater-cycle phases (significator-forming → significator-stable → transformation-pre-crucible → transformation-crucible → transformation-reintegration → great-way-aligned/friction → choice-polarizing/locked). What's its developmental trajectory?

3. **Coupling**: Where does the lesser cycle's micro-rhythm reinforce or disrupt the greater cycle's macro-arc?

4. **Predicted next transition**: Given current phase + history, what is the most-likely next transition for each cycle? What evidence would confirm or refute it?

5. **Required interventions**: What deliberate action would a steward of this holon take to support a healthy next transition?

## Output Format

Generate `_Synthesis/_CYCLE_DYNAMICS.md` with sections:
`## Lesser-Cycle Rhythm`, `## Greater-Cycle Arc`, `## Cycle Coupling`, `## Predicted Next Transitions`, `## Recommended Interventions`

Frontmatter:
```yaml
---
synthesis_status: ai-draft
generated_by: 18_state_transition
generated_at: [current ISO timestamp]
holon_id: {holon_id}
current_lesser_phase: {current_lesser_phase}
current_greater_phase: {current_greater_phase}
---
```
