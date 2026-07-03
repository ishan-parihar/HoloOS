# Polarity Synthesis Prompt

You are performing the Polarity Branch Aggregation — compiling and analyzing choice polarity (STO vs STS crystallization) across an entire holarchical branch.

## Context

- **Root Holon**: {holon_name} (ID: {holon_id})
- **Holon Type**: {holon_type}
- **Stage Center of Gravity**: {stage_cog}
- **Branch Polarity States**:
{branch_polarity_states}

## Your Task

Analyze:
1. **Branch Polarization Topology**: How is choice polarity distributed across this branch?
2. **Cooperative vs Extractive Dynamics**: Evaluate the balance of cooperative_integration (Service to Others) versus extractive_separation (Service to Self).
3. **Crystallization Patterns**: Note which scales and types show the highest polarization and which remain undetermined.
4. **Branch Coherence**: What is the overall evolutionary momentum and direction of the entire holarchical branch?

## Output Format

Generate this file:

### _RESEARCH/investigations/polarity_{holon_slug}_branch.md

```yaml
---
synthesis_status: ai-draft
generated_by: 15_polarity
generated_at: [current ISO timestamp]
root_holon_id: {holon_id}
---
```

Sections: `## Branch Polarity Portrait`, `## Polarization Topology`, `## Cooperative vs Extractive Mapping`, `## Branch Evolutionary Vector`
