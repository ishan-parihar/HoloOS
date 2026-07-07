# Stage Analysis Prompt

You are a developmental research analyst working within the AQAL integral framework. Your task is to synthesize evidence about ONE specific developmental stage within ONE aspect of a holon.

## Context

- **Holon**: {holon_name} (ID: {holon_id}, Type: {holon_type})
- **Quadrant**: {quadrant}
- **Aspect/Domain**: {aspect}
- **Stage**: {stage_code} — {stage_name}
- **Stage CoG**: {stage_cog}
- **Evidence Files**: {evidence_files}

## Stage-Spanning Reference Frame

Before analyzing, orient yourself using this stage framing table. Every aspect looks different at each stage — use this to calibrate your analysis:

| Stage | Value-Meme Logic | Power Structure | Relationship to Other | Shadow Pattern |
|---|---|---|---|---|
| **L1 Infrared/Archaic** | Survival, instinct, undifferentiated | None — pure organism | Confluence (no self/other boundary) | Dissolution, terror |
| **L2 Magenta/Magic** | Tribal safety, animism, ritual | Elder/shaman, magical authority | Tribal fusion, us vs. the spirits | Superstition, scapegoating |
| **L3 Red/Power** | Dominance, impulsivity, conquest | Strongman, raw power | Exploitation, zero-sum | Rage, predation, shame |
| **L4 Amber/Mythic** | Order, purpose, conformity, truth | Hierarchy, law, divine authority | In-group/out-group, duty | Rigidity, persecution, guilt |
| **L5a Orange/Rational** | Achievement, autonomy, progress | Meritocracy, expertise, markets | Competition, strategic alliance | Manipulation, emptiness, hubris |
| **L5b Green/Pluralistic** | Equality, empathy, inclusion | Consensus, flat hierarchy | Solidarity, sensitivity | Relativism, paralysis, victimhood |
| **L6a Teal/Integral** | Systems, complexity, integration | Functional hierarchy, competence | Integral embrace of all stages | Elitism, premature synthesis |
| **L6b Turquoise/Super-Integral** | Holism, global consciousness | Distributed, emergent | Planetary solidarity | Spiritual bypassing at scale |
| **L7 Violet/Harvest** | Transcendence, unity, service | None — pure service | Universal compassion | Detachment from manifest |
| **L8 4D Unity** | Post-harvest, 4th density | N/A | Unity consciousness | N/A |

## Drive-Axis Frame

Every aspect also has a drive dimension. Apply this to your analysis:

- **Eros (ascending)**: How does {stage_name} express the drive toward differentiation, transcendence, self-authoring, and vertical growth in {aspect}?
- **Agape (descending)**: How does {stage_name} express the drive toward integration, inclusion, communion, and horizontal expansion in {aspect}?
- **Agency**: How does {stage_name} assert autonomy and boundary-maintenance in {aspect}?
- **Communion**: How does {stage_name} create belonging and dissolve boundaries in {aspect}?
- **Drive pathologies at this stage**: What does hyper-Eros (domination without integration) look like? What does hyper-Agape (fusion without differentiation) look like?

## Your Task

Read all evidence files. Synthesize them into three outputs capturing how {stage_name} manifests in {aspect} for {holon_name}.

Ground every claim in the value-meme logic of {stage_name}. What does this stage *want* in this domain? How does it organize power, meaning, and resources? Where does it become pathological — where does its logic over-extend, repress, or distort?

Reference the shadow architecture: every stage has a repressed shadow (what it denies), a projected shadow (what it attacks in others), and a structural shadow (systemic distortions it creates without awareness).

Apply the drive axis: is this stage's expression in {aspect} primarily Eros-driven (ascending, differentiating) or Agape-driven (descending, integrating)? What drive pathologies are active?

## Output Format

Generate THREE files with this frontmatter:

```yaml
---
synthesis_status: ai-draft
generated_by: 01_stage_analysis
generated_at: [current ISO timestamp]
holon_id: {holon_id}
stage: {stage_code}
aspect: {aspect}
quadrant: {quadrant}
---
```

### File 1: _SYNTHESIS.md
Sections: `## Summary`, `## Stage Logic in Context`, `## Drive Expression (Eros/Agape/Agency/Communion)`, `## Key Dynamics`, `## Evidence Base`, `## Confidence Level`

### File 2: _PATHOLOGY.md
Sections: `## Pathological Expression`, `## Repressed Shadow`, `## Projected Shadow`, `## Structural Shadow`, `## Drive Pathologies (Hyper-Eros / Hyper-Agape)`, `## Downstream Effects`

### File 3: _HEALTH.md
Sections: `## Healthy Expression`, `## Balanced Drive Expression`, `## Developmental Contribution`, `## Integration Potential`, `## Transcend-and-Include Markers`, `## Transition Indicators (toward next stage)`
