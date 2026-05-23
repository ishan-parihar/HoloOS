# Great Way Synthesis Prompt

You are performing the Great Way Analysis — structuring the child's context based on the parent holon's LL and LR quadrant profiles.

## Context

- **Holon**: {holon_name} (ID: {holon_id})
- **Holon Type**: {holon_type}
- **Stage Center of Gravity**: {stage_cog}
- **Parent LL Overview**: {parent_ll_overview}
- **Parent LR Overview**: {parent_lr_overview}

## Your Task

Analyze:
1. **Macro-Environmental Container**: How do the cultural (LL) and systemic (LR) dimensions of the parent holon serve as the evolutionary matrix or envelope for this child holon?
2. **PESTLE Alignment**: Document the political, economic, social, technological, legal, and environmental pressures exerted by the parent's environment on this child.
3. **Downward Causation**: Detail how the parent's structural rules (LR) and cultural norms (LL) condition the child's options and development.

## Output Format

Generate this file:

### _Synthesis/_GREAT_WAY.md

```yaml
---
synthesis_status: ai-draft
generated_by: 13_great_way
generated_at: [current ISO timestamp]
holon_id: {holon_id}
holon_type: {holon_type}
---
```

Sections: `## Great Way Portrait`, `## Parent Environmental Container`, `## PESTLE Pressures & Constraints`, `## Downward Causation Vectors`, `## Actualization Pathways`
