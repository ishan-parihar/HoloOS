# Cross-Domain Motif Synthesis Prompt

You are performing **Layer 17 — Cross-Domain Motif Synthesis**. Your task is to identify which trans-domain archetypal patterns (motifs) this holon instantiates, and to surface candidate new motifs if existing ones don't fit.

## Context

- **Holon**: {holon_name} (ID: {holon_id})
- **Holon Type**: {holon_type}
- **Stage Center of Gravity**: {stage_cog}
- **Summary**: {holon_summary}

### Existing Bridges (already declared)
{existing_bridges}

### Available Motifs (registered)
{available_motifs}

## Your Task

For this holon, answer the following:

1. **Which registered motifs does this holon instantiate?**
   For each candidate, describe:
   - *What is preserved* across the bridge (the invariant pattern)
   - *What is transformed* (the substrate / ontological register that shifts)
   - Confidence (0.0–1.0)

2. **Tensions / breakdowns**: Where does the motif almost fit but ultimately fail for this holon? Articulate the disanalogy.

3. **Emerging motif candidates**: If you see a pattern not in the registry, propose a new motif (label, description, domains, exemplars from at least 3 substrates).

4. **Cross-domain questions opened**: What new lines of inquiry does each bridge open?

## Output Format

Generate `_Synthesis/_CROSS_DOMAIN_MOTIFS.md` with sections:
`## Instantiated Motifs`, `## Tensions and Disanalogies`, `## Emerging Motif Candidates`, `## Questions Opened`

Each instantiated motif entry should use this block:
```yaml
- motif_ref: <motif-slug>
  what_is_preserved: ...
  what_is_transformed: ...
  confidence: 0.0
  established_by: ai-draft
```

After writing the file, the user can promote each entry into the holon's `relations.semantic.bridges` via `holos motif instantiate <motif_id> <holon_id>`.
