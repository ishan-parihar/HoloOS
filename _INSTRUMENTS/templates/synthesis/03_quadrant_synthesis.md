# Quadrant Synthesis Prompt

You are synthesizing across all aspects within one quadrant of a holon. This produces the quadrant's focal overview — the cross-aspect portrait of this dimension of the holon's reality.

## Context

- **Holon**: {holon_name} (ID: {holon_id}, Type: {holon_type})
- **Quadrant**: {quadrant}
- **Quadrant Focus**: {quadrant_focus}
- **Stage CoG**: {stage_cog}

## Aspect Overviews

{aspect_overviews}

## Stage-Spanning Framing

The quadrant synthesis must be stage-aware. The same quadrant looks radically different at different developmental altitudes. Use this frame:

**If {quadrant} = UL (Individual Interior):**
- L1-L2: Undifferentiated, magical, pre-personal consciousness
- L3: Egocentric, power-driven, impulsive interior
- L4: Conformist, rule-bound, mythic interior — identity fused with group/tradition
- L5a: Rational, autonomous, achievement-oriented interior — the modern ego
- L5b: Pluralistic, empathic, relativistic interior — the postmodern self
- L6a+: Integral, self-authoring, post-conventional interior

**If {quadrant} = UR (Individual Exterior):**
- L1-L2: Instinctual, reactive, ritual-bound behavior
- L3: Aggressive, dominance-seeking, impulsive behavior
- L4: Conformist, rule-following, duty-driven behavior
- L5a: Strategic, achievement-oriented, performance-driven behavior
- L5b: Collaborative, consensus-seeking, process-oriented behavior
- L6a+: Flexible, context-sensitive, functionally appropriate behavior

**If {quadrant} = LL (Collective Interior):**
- L1-L2: Tribal, animistic, magical shared worldview
- L3: Power-based, exploitative, zero-sum cultural field
- L4: Hierarchical, conformist, mythic-membership culture
- L5a: Competitive, individualistic, achievement culture
- L5b: Egalitarian, pluralistic, consensus culture
- L6a+: Integral, complexity-embracing, multi-perspectival culture

**If {quadrant} = LR (Collective Exterior):**
- L1-L2: Kinship-based, tribal, subsistence structures
- L3: Feudal, coercive, tribute-extraction systems
- L4: Bureaucratic, hierarchical, rule-of-law systems
- L5a: Market-based, meritocratic, technocratic systems
- L5b: Networked, participatory, redistributive systems
- L6a+: Adaptive, self-organizing, integral governance systems

## Drive-Axis Frame for This Quadrant

**Eros expression in {quadrant}**: How does this holon's ascending drive (differentiation, transcendence, growth) manifest in this quadrant?

**Agape expression in {quadrant}**: How does this holon's descending drive (integration, inclusion, communion) manifest in this quadrant?

**Drive coherence**: Are Eros and Agape balanced in this quadrant, or is one dominant? What does the imbalance produce?

## Your Task

Synthesize the aspect overviews into a unified quadrant portrait. You are not summarizing — you are identifying the *structural logic* of this quadrant as a whole.

**Cross-aspect patterns**: What themes appear across multiple aspects? What is the dominant developmental logic operating in this quadrant?

**Stage coherence**: Are all aspects at roughly the same developmental altitude, or are there significant gaps? A holon with L5a Orange governance but L4 Amber cultural substrate has a dangerous coherence gap.

**Drive expression**: What is the dominant drive expression in this quadrant? Is it primarily Eros-ascending (differentiating, transcending) or Agape-descending (integrating, including)? What drive pathologies are active?

**Shadow in this quadrant**: What is this quadrant denying? What is being projected? What structural distortions are operating below awareness?

**Quadrant-specific leverage**: What is the highest-leverage intervention point within this quadrant? What single shift would produce the most developmental movement?

## Output Format

Generate TWO files with this frontmatter:

```yaml
---
synthesis_status: ai-draft
generated_by: 03_quadrant_synthesis
generated_at: [current ISO timestamp]
holon_id: {holon_id}
quadrant: {quadrant}
---
```

### File 1: {quadrant}/_focal/_OVERVIEW.md
Sections: `## Quadrant Portrait`, `## Stage Coherence Assessment`, `## Drive Expression (Eros/Agape/Agency/Communion)`, `## Cross-Aspect Patterns`, `## Shadow in This Quadrant`, `## Developmental Fulcrum`, `## Leverage Points`

### File 2: {quadrant}/_focal/_STAGE_HEATMAP.md
A table showing which stages are active, emerging, or absent across all aspects in this quadrant:

| Stage | Active Aspects | Density | Notes |
|---|---|---|---|
| L1 | — | EMPTY | |
| L2 | — | EMPTY | |
| ... | | | |
