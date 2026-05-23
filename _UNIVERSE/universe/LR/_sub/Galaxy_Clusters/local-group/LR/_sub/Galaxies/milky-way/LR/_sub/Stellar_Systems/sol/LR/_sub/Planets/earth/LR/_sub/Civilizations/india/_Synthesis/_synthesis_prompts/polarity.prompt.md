# Polarity Synthesis Prompt

You are performing the Polarity Branch Aggregation — compiling and analyzing choice polarity (STO vs STS crystallization) across an entire holarchical branch.

## Context

- **Root Holon**: India (ID: H.S11.T01.india)
- **Holon Type**: civilization
- **Stage Center of Gravity**: ['L5a', 'L4']
- **Branch Polarity States**:
- India (H.S11.T01.india): COG=['L5a', 'L4'], Polarity=undetermined (ratio: 0.0)
- Constitution of India (H.S50.T08.constitution-of-india): COG=['L6a'], Polarity=undetermined (ratio: 0.0)
- UPI Architecture (H.S50.T07.upi): COG=[], Polarity=undetermined (ratio: 0.0)
- Aadhaar (H.S50.T07.aadhaar): COG=[], Polarity=undetermined (ratio: 0.0)
- Rashtriya Swayamsevak Sangh (H.S30.T03.rss): COG=['L4'], Polarity=undetermined (ratio: 0.0)
- Bharatiya Janata Party (H.S30.T01.bjp): COG=[], Polarity=undetermined (ratio: 0.0)
- Indian National Congress (H.S30.T01.inc): COG=[], Polarity=undetermined (ratio: 0.0)
- Tata Group (H.S30.T02.tata-group): COG=[], Polarity=undetermined (ratio: 0.0)
- Maharashtra (H.S20.T12.maharashtra): COG=['L5a'], Polarity=undetermined (ratio: 0.0)
- Uttar Pradesh (H.S20.T12.uttar-pradesh): COG=['L2', 'L4'], Polarity=undetermined (ratio: 0.0)
- Karnataka (H.S20.T12.karnataka): COG=[], Polarity=undetermined (ratio: 0.0)
- Tamil Nadu (H.S20.T12.tamil-nadu): COG=[], Polarity=undetermined (ratio: 0.0)
- Kerala (H.S20.T12.kerala): COG=['L5b'], Polarity=undetermined (ratio: 0.0)
- Gujarat (H.S20.T12.gujarat): COG=['L4', 'L5a'], Polarity=undetermined (ratio: 0.0)
- West Bengal (H.S20.T12.west-bengal): COG=[], Polarity=undetermined (ratio: 0.0)
- Delhi (H.S20.T12.delhi): COG=[], Polarity=undetermined (ratio: 0.0)
- Bihar (H.S20.T12.bihar): COG=['L2', 'L3'], Polarity=undetermined (ratio: 0.0)
- Rajasthan (H.S20.T12.rajasthan): COG=[], Polarity=undetermined (ratio: 0.0)
- New Delhi (H.S22.T12.new-delhi): COG=[], Polarity=undetermined (ratio: 0.0)
- Bangalore (H.S22.T12.bangalore): COG=[], Polarity=undetermined (ratio: 0.0)
- Mumbai (H.S22.T12.mumbai): COG=[], Polarity=undetermined (ratio: 0.0)
- Hindutva (H.S70.T04.hindutva): COG=['L4', 'L3'], Polarity=undetermined (ratio: 0.0)
- Narendra Modi (H.S40.T13.modi): COG=['L4', 'L5a'], Polarity=undetermined (ratio: 0.0)
- B.R. Ambedkar (H.S40.T13.ambedkar): COG=['L6a', 'L6b'], Polarity=undetermined (ratio: 0.0)
- Rahul Gandhi (H.S40.T13.rahul-gandhi): COG=['L5b', 'L5a'], Polarity=undetermined (ratio: 0.0)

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
root_holon_id: H.S11.T01.india
---
```

Sections: `## Branch Polarity Portrait`, `## Polarization Topology`, `## Cooperative vs Extractive Mapping`, `## Branch Evolutionary Vector`

## Output Targets

Write the following files (overwrite if exists, create parent dirs if needed):

- **`_RESEARCH/investigations/polarity_india_branch.md`** — Polarity branch aggregation for India

Each file must begin with this frontmatter:
```yaml
---
synthesis_status: ai-draft
generated_by: 15_polarity.md
generated_at: [current ISO timestamp]
holon_id: H.S11.T01.india
---
```
