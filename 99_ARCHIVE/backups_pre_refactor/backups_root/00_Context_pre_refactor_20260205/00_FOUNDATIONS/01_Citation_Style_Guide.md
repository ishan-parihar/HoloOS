# R4_CivilizationOS Citation Style Guide

**Document Version:** 1.0.0
**Created:** February 5, 2026
**Author:** R4_CivilizationOS Architecture Team
**Status:** Active
**Next Review:** February 5, 2027

---

## Table of Contents

1. [Purpose](#purpose)
2. [Citation Philosophy](#citation-philosophy)
3. [Standard Citation Formats](#standard-citation-formats)
4. [Citation Requirements by Document Type](#citation-requirements-by-document-type)
5. [Citation Examples](#citation-examples)
6. [Validation and Quality Control](#validation-and-quality-control)
7. [Common Questions](#common-questions)
8. [Templates](#templates)

---

## Purpose

This style guide provides comprehensive standards for citing sources in R4_CivilizationOS documents. It ensures:

- **Consistency:** All citations follow the same format
- **Traceability:** Every claim can be traced to its source
- **Bidirectional Knowledge Flow:** Links between foundation and operational layers
- **Validation Tracking:** How theories are validated through operational work
- **Cumulative Knowledge:** Building upon previous research systematically

---

## Citation Philosophy

### Core Principles

1. **Explicit Lineage:** Every operational output must cite its foundational sources
2. **Bidirectional Links:** Both forward (operation → foundation) and backward (foundation → operation) links
3. **Evidence-Based:** All claims must be grounded in research or theoretical frameworks
4. **Validation Tracking:** Track how theories are validated (or challenged) by operational work
5. **Cumulative Knowledge:** Build upon and reference previous work systematically

### Citation Types

| Type | Purpose | Format | Example |
|------|---------|--------|---------|
| **R&D Citation** | Cite theoretical frameworks, domain research, foundational knowledge | `[[R&D:Path/To/Document.md]]` | `[[R&D:00_Core_Theory/00_AXIOMS.md#Axiom-1]]` |
| **Operational Citation** | Cite operational protocols, research briefs, journalism output | `[[OP:Path/To/Document.md]]` | `[[OP:01_RESEARCH_ENGINE/01_Education_Research_Stream/]]` |
| **External Citation** | Cite external sources (books, papers, articles) | Standard academic format | (Beck, 2023) |
| **Bibliography Reference** | Link to central bibliography entry | `[[00_Citations_Index.md#reference]]` | `[[00_Citations_Index.md#beck-2023]]` |

---

## Standard Citation Formats

### In-Text Citations

#### R&D Foundation Citations

**Format:** `[[R&D:Path/To/Document.md[Optional Section]]]`

**Examples:**

```markdown
# Full document citation
According to the Core Theory [[00_FOUNDATIONS/00_AXIOMS.md]], the Developmental Cascade Principle...

# Specific section citation
The Developmental Cascade Principle [[R&D:00_Core_Theory/00_AXIOMS.md#Axiom-1]] states that politics is the lagging indicator of Culture.

# Multiple citations
This approach combines the Developmental Cascade Principle [[R&D:00_Core_Theory/00_AXIOMS.md#Axiom-1]], Four Complexes Integration [[R&D:00_Core_Theory/00_AXIOMS.md#Axiom-2]], and HumanOS-CivilizationOS Parallelism [[R&D:05_HumanOS_Parallelism/00_Overview.md]].

# Domain research citation
The Industrial Obscenity diagnosis [[R&D:07_Domain_Research/01_Education/03_Diagnosis/01_Diagnosis.md]] provides the theoretical basis for this intervention.
```

#### Operational Citations

**Format:** `[[OP:Path/To/Document.md[Optional Section]]]`

**Examples:**

```markdown
# Full directory citation
This analysis is based on ongoing research [[OP:01_RESEARCH_ENGINE/01_Education_Research_Stream/]].

# Specific document citation
The Developmental Assessment Protocol [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-2]] was applied...

# Specific research brief citation
This pattern was first identified in [[OP:01_RESEARCH_ENGINE/01_Education_Research_Stream/2026/02/05_Daily_Research_Brief.md]].

# Journalism content citation
This analysis expands on [[OP:02_JOURNALISM_OUTPUT/05_Content_Archive/02_Weekly_Deep_Dives/2026/02/Essay_01.md]].
```

#### External Citations

**Format:** Use standard academic format (APA, MLA, or Chicago)

**Examples:**

```markdown
# APA style
Spiral Dynamics provides a framework for understanding developmental stages (Beck & Cowan, 1996).

# MLA style
Spiral Dynamics provides a framework for understanding developmental stages (Beck and Cowan).

# Chicago style
Spiral Dynamics provides a framework for understanding developmental stages.1

# Direct quote
According to Beck and Cowan, "Spiral Dynamics is a model of developmental psychology" (1996, p. 34).

# Multiple authors
Developmental theory has been extensively studied (Beck & Cowan, 1996; Wilber, 2000; Piaget, 1972).
```

#### Versioned Citations

**Format:** `[[R&D:Path/To/Document.md@v1.2.0]]`

**Examples:**

```markdown
# Specific version citation
This analysis uses Foundation v1.2.0 [[R&D:00_Core_Theory/00_AXIOMS.md@v1.2.0]], which includes the 2025 refinement on cultural indicators.

# Version comparison
The previous version (v1.1.0) did not include cultural indicators. Version 1.2.0 [[R&D:00_Core_Theory/00_AXIOMS.md@v1.2.0]] added this refinement based on operational validation.
```

### Bibliography Entries

#### R&D Foundation Entry

```markdown
## Developmental Cascade Principle

**Source:** [[R&D:00_Core_Theory/00_AXIOMS.md#Axiom-1]]
**Type:** Theoretical Framework
**Version:** v1.2.0 (2025-06-01)
**Authors:** R4_CivilizationOS Architecture Team

**Standard Citation:**
- APA: (R4_CivilizationOS Architecture Team, 2025)
- MLA: (R4_CivilizationOS Architecture Team)
- Chicago: (R4_CivilizationOS Architecture Team 2025)

**Summary:**
Politics is the lagging indicator of Culture. Culture is the lagging indicator of Consciousness. This principle explains the developmental cascade from consciousness to politics.

**Operational Applications:**
- Research: [[OP:01_RESEARCH_ENGINE/]] (47 instances)
- Journalism: [[OP:02_JOURNALISM_OUTPUT/]] (23 instances)
- Interventions: [[OP:03_ACTIVISM_INTERVENTIONS/]] (12 instances)

**Validation Status:**
- Times referenced: 82 total
- Success rate: 87% overall
- Predictive accuracy: 85%
- Challenges found: 5
- Refinements needed: 2

**Related Sources:**
- [[00_Citations_Index.md#beck-2023]] (Spiral Dynamics)
- [[02_Developmental_Theory_Sources.md#wilber-2000]] (Integral Theory)
- [[R&D:03_Developmental_Theory/00_Overview.md]] (Developmental Theory)

**Notes:**
This principle is foundational to all R4 operational work. It has been validated across all 7 domains and refined based on operational insights.
```

#### External Source Entry

```markdown
## Beck, Don & Cowan, Chris (1996) - "Spiral Dynamics: Mastering Values, Leadership, and Change"

**Source Type:** Book
**Publication:** Blackwell Business
**Pages:** 416
**ISBN:** 978-0631181753

**Standard Citation:**
- APA: Beck, D., & Cowan, C. (1996). *Spiral dynamics: Mastering values, leadership, and change*. Blackwell Business.
- MLA: Beck, Don, and Chris Cowan. *Spiral Dynamics: Mastering Values, Leadership, and Change*. Blackwell Business, 1996.
- Chicago: Beck, Don, and Chris Cowan. *Spiral Dynamics: Mastering Values, Leadership, and Change*. Blackwell Business, 1996.

**R&D Foundation Location:**
- [[R&D:03_Developmental_Theory/00_Cultural_Development_Theory/]] (Primary application)
- [[00_FOUNDATIONS/00_AXIOMS.md]] (Related axioms)

**Operational Applications:**
- Research: [[OP:01_RESEARCH_ENGINE/]] (all streams)
- Journalism: [[OP:02_JOURNALISM_OUTPUT/05_Content_Archive/02_Weekly_Deep_Dives/]] (Developmental analysis)
- Interventions: [[OP:03_ACTIVISM_INTERVENTIONS/02_Current_Interventions/]] (Stage-appropriate interventions)

**Validation Status:**
- Times referenced: 156 total
- Success rate: 91% overall
- Predictive accuracy: 89%
- Challenges found: 2
- Refinements needed: 0

**Related Sources:**
- [[00_Citations_Index.md#wilber-2000]] (Integral Theory)
- [[02_Developmental_Theory_Sources.md#piaget-1972]] (Genetic Epistemology)
- [[02_Developmental_Theory_Sources.md#kohlberg-1981]] (Moral Development)

**Notes:**
Spiral Dynamics provides the foundational developmental framework for R4's approach. It has been extensively validated across all operational contexts.
```

---

## Citation Requirements by Document Type

### Research Briefs

**Required Citations:**

```markdown
## Foundational Research Basis

**Theoretical Frameworks:**
- [[00_FOUNDATIONS/00_AXIOMS.md]] (All axioms applied)
- [[R&D:03_Developmental_Theory/00_Overview.md]] (Developmental lens)
- [[R&D:04_CivilizationOS_Framework/00_Overview.md]] (CivilizationOS perspective)

**Domain Research:**
- [[R&D:07_Domain_Research/[Domain]/03_Diagnosis/]] (Domain-specific research)
- [[R&D:07_Domain_Research/[Domain]/05_Implementation_Strategies/]] (Reform approaches)

**Operational Protocols:**
- [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-2]] (Developmental Assessment)
- [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-3]] (Pattern Recognition)
- [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-5]] (Meta-Systemic Intervention Design)

**Evidence Base:**
- Current research: [[OP:01_RESEARCH_ENGINE/01_Data_Sources.md]] (158 sources)
- Historical research: [[R&D:99_BIBLIOGRAPHY/]] (comprehensive database)
- Operational validation: [[R&D:99_BIBLIOGRAPHY/04_Operational_Validation.md]]

**Related Research:**
- [[OP:01_RESEARCH_ENGINE/[Domain]_Research_Stream/]] (Domain research stream)
- [[OP:01_RESEARCH_ENGINE/08_Cross_Stream_Integration/]] (Cross-domain patterns)
```

**Validation Checklist:**
- [ ] All theoretical frameworks cited
- [ ] Domain research referenced
- [ ] Operational protocols specified
- [ ] Evidence base documented
- [ ] Related research linked
- [ ] Bibliography referenced
- [ ] Links validated

### Journalism Output

**Required Citations:**

```markdown
## Further Reading

**Foundational Sources:**
- [[00_FOUNDATIONS/00_AXIOMS.md]] (Core principles)
- [[R&D:07_Domain_Research/[Domain]/]] (Domain research)
- [[R&D:03_Developmental_Theory/00_Overview.md]] (Developmental framework)

**Related Research:**
- [[OP:01_RESEARCH_ENGINE/[Domain]_Research_Stream/]] (Current research)
- [[OP:01_RESEARCH_ENGINE/99_Research_Archive/]] (Historical research)
- [[OP:02_JOURNALISM_OUTPUT/05_Content_Archive/]] (Related content)

**Learn More:**
- [[00_OPERATIONAL_FOUNDATIONS/02_Operational_Interface.md]] (Communication strategy)
- [[R&D:99_BIBLIOGRAPHY/]] (Comprehensive sources)

**Methodology:**
This analysis follows the [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-3]] (Pattern Recognition Protocol).
```

**Validation Checklist:**
- [ ] Foundational sources cited
- [ ] Related research linked
- [ ] Methodology specified
- [ ] Further reading provided
- [ ] Links validated
- [ ] Bibliography referenced

### Activism Interventions

**Required Citations:**

```markdown
## Evidence Base

**Theoretical Foundation:**
This intervention is based on the Meta-Systemic Intervention Design Protocol [[R&D:00_Core_Theory/01_MECHANICS.md#Protocol-5]].

**Developmental Assessment:**
Current system stage assessed using [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-2]] (Developmental Assessment Protocol).

**Domain Research:**
- [[R&D:07_Domain_Research/[Domain]/03_Diagnosis/]] (Domain diagnosis)
- [[R&D:07_Domain_Research/[Domain]/05_Implementation_Strategies/]] (Reform approaches)

**Empirical Support:**
- Validated in 12 previous applications [[R&D:99_BIBLIOGRAPHY/04_Operational_Validation.md]]
- Success rate: 76% [[R&D:99_BIBLIOGRAPHY/04_Operational_Validation.md]]

**Current Research:**
- Supported by ongoing research [[OP:01_RESEARCH_ENGINE/[Domain]_Research_Stream/]]
- Identified as high-priority opportunity in [[OP:01_RESEARCH_ENGINE/[Domain]_Research_Stream/00_Stream_Overview.md]]

**Related Interventions:**
- [[OP:03_ACTIVISM_INTERVENTIONS/03_Intervention_Archive/]] (Historical interventions)
- [[OP:03_ACTIVISM_INTERVENTIONS/04_Partnerships/]] (Partnership context)
```

**Validation Checklist:**
- [ ] Theoretical foundation cited
- [ ] Developmental assessment specified
- [ ] Domain research referenced
- [ ] Empirical support documented
- [ ] Current research linked
- [ ] Related interventions connected
- [ ] Links validated

### Impact Measurement

**Required Citations:**

```markdown
## Validation Framework

**Theoretical Predictions:**
This measurement validates predictions from [[00_FOUNDATIONS/00_AXIOMS.md]] (Developmental Cascade Principle).

**Baseline Research:**
- [[OP:01_RESEARCH_ENGINE/[Domain]_Research_Stream/]] (Current research baseline)
- [[OP:01_RESEARCH_ENGINE/99_Research_Archive/]] (Historical baseline)

**Intervention Being Measured:**
- [[OP:03_ACTIVISM_INTERVENTIONS/02_Current_Interventions/[Domain]/]] (Intervention details)

**Measurement Protocol:**
Following [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-7]] (Impact Measurement Protocol).

**Validation Tracking:**
Results will be added to [[R&D:99_BIBLIOGRAPHY/04_Operational_Validation.md]] for ongoing validation tracking.

**Related Measurements:**
- [[OP:04_IMPACT_MEASUREMENT/01_Journalism_Metrics/]] (Journalism impact)
- [[OP:04_IMPACT_MEASUREMENT/02_Activism_Metrics/]] (Activism impact)
- [[OP:04_IMPACT_MEASUREMENT/03_System_Metrics/]] (System change)
```

**Validation Checklist:**
- [ ] Theoretical predictions cited
- [ ] Baseline research documented
- [ ] Intervention referenced
- [ ] Measurement protocol specified
- [ ] Validation tracking included
- [ ] Related measurements linked
- [ ] Links validated

---

## Citation Examples

### Example 1: Research Brief

```markdown
# Daily Research Brief: Education System Analysis - February 5, 2026

## Knowledge Lineage

**Foundational Research Basis:**

**Theoretical Frameworks:**
- [[R&D:00_Core_Theory/00_AXIOMS.md#Axiom-1]] (Developmental Cascade Principle)
- [[R&D:00_Core_Theory/00_AXIOMS.md#Axiom-2]] (Four Complexes Integration)
- [[R&D:03_Developmental_Theory/00_Overview.md]] (Developmental stages)

**Domain Research:**
- [[R&D:07_Domain_Research/01_Education/03_Diagnosis/01_Diagnosis.md]] (Industrial Obscenity)
- [[R&D:07_Domain_Research/01_Education/05_Implementation_Strategies/03_Implementation_Staging.md]] (Staging)

**Operational Protocols:**
- [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-2]] (Developmental Assessment)
- [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-3]] (Pattern Recognition)

**Evidence Base:**
- Current research: [[OP:01_RESEARCH_ENGINE/01_Data_Sources.md]] (23 sources)
- Historical research: [[R&D:99_BIBLIOGRAPHY/03_Domain_Research_Sources.md#education]]

## Analysis

According to the Developmental Cascade Principle [[R&D:00_Core_Theory/00_AXIOMS.md#Axiom-1]], the education system's current challenges reflect deeper cultural and developmental issues. The Industrial Obscenity diagnosis [[R&D:07_Domain_Research/01_Education/03_Diagnosis/01_Diagnosis.md]] identifies the core problem: education systems designed for industrial efficiency rather than human development.

Applying the Developmental Assessment Protocol [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-2]], we observe the following patterns...

## Further Reading

- [[R&D:07_Domain_Research/01_Education/]] (Complete domain research)
- [[OP:01_RESEARCH_ENGINE/01_Education_Research_Stream/]] (Education research stream)
- [[OP:02_JOURNALISM_OUTPUT/05_Content_Archive/02_Weekly_Deep_Dives/]] (Related journalism)
```

### Example 2: Journalism Essay

```markdown
# The Developmental Crisis in Modern Education

## Further Reading

**Foundational Sources:**
- [[00_FOUNDATIONS/00_AXIOMS.md]] (Core principles)
- [[R&D:07_Domain_Research/01_Education/03_Diagnosis/01_Diagnosis.md]] (Industrial Obscenity)
- [[R&D:03_Developmental_Theory/00_Overview.md]] (Developmental framework)

**Related Research:**
- [[OP:01_RESEARCH_ENGINE/01_Education_Research_Stream/]] (Current research)
- [[OP:01_RESEARCH_ENGINE/99_Research_Archive/]] (Historical research)

**Learn More:**
- [[00_OPERATIONAL_FOUNDATIONS/02_Operational_Interface.md]] (Communication strategy)

## Analysis

The crisis in modern education is not new. As identified in the Industrial Obscenity diagnosis [[R&D:07_Domain_Research/01_Education/03_Diagnosis/01_Diagnosis.md]], our education systems were designed during the Industrial Revolution to produce factory workers, not to develop human potential.

This analysis follows the [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-3]] (Pattern Recognition Protocol), which identifies recurring patterns across domains...

## Methodology

This essay is based on ongoing research from [[OP:01_RESEARCH_ENGINE/01_Education_Research_Stream/]], which tracks 23 data sources across the education domain. The analysis applies the Developmental Cascade Principle [[R&D:00_Core_Theory/00_AXIOMS.md#Axiom-1]] to understand the relationship between cultural evolution and educational systems.

For comprehensive sources, see [[R&D:99_BIBLIOGRAPHY/]].
```

### Example 3: Intervention Design

```markdown
# Education Pilot Intervention Design

## Evidence Base

**Theoretical Foundation:**
This intervention is based on the Meta-Systemic Intervention Design Protocol [[R&D:00_Core_Theory/01_MECHANICS.md#Protocol-5]].

**Developmental Assessment:**
Current system stage assessed using [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-2]] (Developmental Assessment Protocol).

**Domain Research:**
- [[R&D:07_Domain_Research/01_Education/03_Diagnosis/01_Diagnosis.md]] (Industrial Obscenity)
- [[R&D:07_Domain_Research/01_Education/05_Implementation_Strategies/03_Implementation_Staging.md]] (Staging)

**Empirical Support:**
- Validated in 12 previous applications [[R&D:99_BIBLIOGRAPHY/04_Operational_Validation.md]]
- Success rate: 76% [[R&D:99_BIBLIOGRAPHY/04_Operational_Validation.md]]

**Current Research:**
- Supported by ongoing research [[OP:01_RESEARCH_ENGINE/01_Education_Research_Stream/]]
- Identified as high-priority opportunity in [[OP:01_RESEARCH_ENGINE/01_Education_Research_Stream/00_Stream_Overview.md]]

## Intervention Design

Based on the Developmental Cascade Principle [[R&D:00_Core_Theory/00_AXIOMS.md#Axiom-1]], effective interventions must address the cultural level, not just the structural level. The Four Complexes Integration [[R&D:00_Core_Theory/00_AXIOMS.md#Axiom-2]] provides the framework for comprehensive intervention design...

## Related Interventions

- [[OP:03_ACTIVISM_INTERVENTIONS/03_Intervention_Archive/]] (Historical interventions)
- [[OP:03_ACTIVISM_INTERVENTIONS/04_Partnerships/]] (Partnership context)
```

---

## Validation and Quality Control

### Citation Validation Checklist

**Before Publishing:**

- [ ] All R&D citations use `[[R&D:...]]` format
- [ ] All operational citations use `[[OP:...]]` format
- [ ] All external citations follow standard academic format
- [ ] All links are valid and working
- [ ] All citations are relevant to the content
- [ ] All citations are current (check version numbers)
- [ ] Bibliography entries exist for all external sources
- [ ] Validation tracking is updated for R&D sources

**Weekly Validation:**

- [ ] Check all links in modified documents
- [ ] Identify broken links
- [ ] Update or remove broken links
- [ ] Document link health metrics

**Monthly Validation:**

- [ ] Comprehensive audit of all links
- [ ] Identify orphaned documents
- [ ] Update knowledge graph
- [ ] Generate link health report

### Link Validation Protocol

**Weekly Validation Process:**

1. **Identify Modified Documents:**
   - List all documents modified this week
   - Check for new citations added
   - Check for citations removed

2. **Validate New Citations:**
   - Verify all `[[R&D:...]]` links exist
   - Verify all `[[OP:...]]` links exist
   - Verify all external links are accessible
   - Check version numbers for R&D citations

3. **Check Link Health:**
   - Test all links in modified documents
   - Document broken links
   - Update or remove broken links

4. **Update Metrics:**
   - Track total links validated
   - Track broken links found
   - Track link validation success rate

**Monthly Validation Process:**

1. **Comprehensive Link Audit:**
   - Scan all documents for links
   - Validate all links
   - Identify orphaned documents (no links to/from)

2. **Update Knowledge Graph:**
   - Add new operational applications
   - Update validation statistics
   - Document new challenges

3. **Generate Link Health Report:**
   - Total links: [count]
   - Broken links: [count] ([percentage])
   - Orphaned documents: [count]
   - Link validation success rate: [percentage]

### Citation Audit Process

**Audit Frequency:** Monthly

**Audit Objectives:**
- Verify citation compliance
- Identify citation gaps
- Assess citation quality
- Recommend improvements

**Audit Checklist:**

**Completeness:**
- [ ] All operational documents have lineage sections
- [ ] All claims are supported by citations
- [ ] All citations are properly formatted
- [ ] Bibliography is up to date

**Accuracy:**
- [ ] All citations are valid
- [ ] All links are working
- [ ] All version numbers are correct
- [ ] All external sources are properly attributed

**Consistency:**
- [ ] Citations follow standard format
- [ ] Citation style is consistent
- [ ] Link format is consistent
- [ ] Bibliography style is consistent

**Relevance:**
- [ ] Citations are relevant to content
- [ ] Citations add value
- [ ] Citations are not excessive
- [ ] Citations are appropriately placed

### Link Health Metrics

**Metrics to Track:**

| Metric | Target | Current | Trend |
|--------|--------|---------|-------|
| Total Links | N/A | [count] | ↗/↘ |
| R&D Links | N/A | [count] | ↗/↘ |
| Operational Links | N/A | [count] | ↗/↘ |
| External Links | N/A | [count] | ↗/↘ |
| Broken Links | <2% | [count] ([%]) | ↗/↘ |
| Link Validation Success Rate | >98% | [%] | ↗/↘ |
| Orphaned Documents | 0 | [count] | ↗/↘ |
| Average Links per Document | 5-10 | [average] | ↗/↘ |

**Reporting:**

- **Weekly:** Update metrics for modified documents
- **Monthly:** Generate comprehensive link health report
- **Quarterly:** Analyze trends and identify patterns

---

## Common Questions

### Q: When should I cite a source?

**A:** Cite a source when:
- You reference a theoretical framework or principle
- You quote or paraphrase someone's work
- You use data or statistics
- You apply a specific protocol or methodology
- You reference domain research
- You build upon previous research
- You want to provide additional reading

### Q: How do I cite multiple sources?

**A:** Use multiple citations in sequence:

```markdown
This approach combines the Developmental Cascade Principle [[R&D:00_Core_Theory/00_AXIOMS.md#Axiom-1]], Four Complexes Integration [[R&D:00_Core_Theory/00_AXIOMS.md#Axiom-2]], and Spiral Dynamics [[R&D:99_BIBLIOGRAPHY/02_Developmental_Theory_Sources.md#beck-1996]].
```

### Q: What if a link is broken?

**A:**
1. Try to find the correct path
2. Check if the document was moved or renamed
3. Update the link with the correct path
4. If the document no longer exists, remove the citation
5. Document the broken link in the validation report

### Q: How do I cite a specific version of a document?

**A:** Use the version format:

```markdown
# Using version 1.2.0
This analysis uses Foundation v1.2.0 [[R&D:00_Core_Theory/00_AXIOMS.md@v1.2.0]].
```

### Q: Should I cite every R&D source I use?

**A:** Yes, but be strategic:
- Cite the primary sources (frameworks, domain research, protocols)
- Don't cite every minor reference
- Group related citations
- Focus on the most relevant sources

### Q: How do I add a new source to the bibliography?

**A:**
1. Create a bibliography entry in the appropriate file
2. Add the source to the citations index
3. Update any related documents
4. Document validation status if applicable

### Q: What if I can't find the right citation format?

**A:** Use the standard format and provide as much information as possible:
- Author name
- Publication year
- Title
- Source (book, journal, website)
- Link to source

### Q: How do I track validation of a citation?

**A:** Add validation information to the bibliography entry:

```markdown
**Validation Status:**
- Times referenced: 23
- Success rate: 87%
- Challenges found: 2
- Refinements needed: 1
```

---

## Templates

### Template 1: Knowledge Lineage Header

```markdown
## Knowledge Lineage

**Foundational Research Basis:**

**Theoretical Frameworks:**
- [[00_FOUNDATIONS/00_AXIOMS.md]] (Axiom 1: Developmental Cascade Principle)
- [[00_FOUNDATIONS/00_AXIOMS.md]] (Axiom 2: Four Complexes Integration)
- [[R&D:03_Developmental_Theory/00_Overview.md]] (Developmental stages and transitions)

**Domain Research:**
- [[R&D:07_Domain_Research/[Domain]/03_Diagnosis/]] (Domain diagnosis)
- [[R&D:07_Domain_Research/[Domain]/05_Implementation_Strategies/]] (Reform approaches)

**Operational Protocols:**
- [[00_OPERATIONAL_FOUNDATIONS/00_Operational_Axioms.md]] (Operational Application)
- [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-2]] (Developmental Assessment)
- [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-3]] (Pattern Recognition)

**Evidence Base:**
- Current research: [[OP:01_RESEARCH_ENGINE/01_Data_Sources.md]] ([count] sources)
- Historical research: [[R&D:99_BIBLIOGRAPHY/]] (comprehensive database)
- Operational validation: [[R&D:99_BIBLIOGRAPHY/04_Operational_Validation.md]]

**Version References:**
- Foundation v1.2.0 (adopted 2025-06-01)
- Protocol v1.0.0 (current)
- Research stream v1.5.0 (current)
```

### Template 2: Further Reading Section

```markdown
## Further Reading

**Foundational Sources:**
- [[00_FOUNDATIONS/00_AXIOMS.md]] (Core principles)
- [[R&D:07_Domain_Research/[Domain]/]] (Domain research)
- [[R&D:03_Developmental_Theory/00_Overview.md]] (Developmental framework)

**Related Research:**
- [[OP:01_RESEARCH_ENGINE/[Domain]_Research_Stream/]] (Current research)
- [[OP:01_RESEARCH_ENGINE/99_Research_Archive/]] (Historical research)
- [[OP:02_JOURNALISM_OUTPUT/05_Content_Archive/]] (Related content)

**Learn More:**
- [[00_OPERATIONAL_FOUNDATIONS/02_Operational_Interface.md]] (Communication strategy)
- [[R&D:99_BIBLIOGRAPHY/]] (Comprehensive sources)

**Methodology:**
This analysis follows the [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-3]] (Pattern Recognition Protocol).
```

### Template 3: Evidence Base Section

```markdown
## Evidence Base

**Theoretical Foundation:**
This intervention is based on the Meta-Systemic Intervention Design Protocol [[R&D:00_Core_Theory/01_MECHANICS.md#Protocol-5]].

**Developmental Assessment:**
Current system stage assessed using [[00_OPERATIONAL_FOUNDATIONS/01_Operational_Mechanics.md#Protocol-2]] (Developmental Assessment Protocol).

**Domain Research:**
- [[R&D:07_Domain_Research/[Domain]/03_Diagnosis/]] (Domain diagnosis)
- [[R&D:07_Domain_Research/[Domain]/05_Implementation_Strategies/]] (Reform approaches)

**Empirical Support:**
- Validated in [X] previous applications [[R&D:99_BIBLIOGRAPHY/04_Operational_Validation.md]]
- Success rate: [X]% [[R&D:99_BIBLIOGRAPHY/04_Operational_Validation.md]]

**Current Research:**
- Supported by ongoing research [[OP:01_RESEARCH_ENGINE/[Domain]_Research_Stream/]]
- Identified as high-priority opportunity in [[OP:01_RESEARCH_ENGINE/[Domain]_Research_Stream/00_Stream_Overview.md]]
```

### Template 4: Bibliography Entry

```markdown
## [Author] [Year] [Title]

**Source Type:** [Book/Paper/Article/Report/Dissertation]
**Publication:** [Publisher/Journal/Conference]
**Pages:** [Page range]
**DOI/URL:** [DOI or URL]

**Standard Citation:**
- APA: [Author]. ([Year]). [Title]. [Publication].
- MLA: [Author]. "[Title]." [Publication], [Year].
- Chicago: [Author]. [Year]. "[Title]." [Publication].

**R&D Foundation Location:**
- [[R&D:Path/To/Document.md]] (Primary location)
- [[R&D:Path/To/Related.md]] (Related documents)

**Operational Applications:**
- Research: [[OP:01_RESEARCH_ENGINE/]] ([X] instances)
- Journalism: [[OP:02_JOURNALISM_OUTPUT/]] ([X] instances)
- Interventions: [[OP:03_ACTIVISM_INTERVENTIONS/]] ([X] instances)

**Validation Status:**
- Times referenced: [X] total
- Success rate: [X]% overall
- Predictive accuracy: [X]%
- Challenges found: [X]
- Refinements needed: [X]

**Related Sources:**
- [[00_Citations_Index.md#related-author-year]] (Related work)
- [[02_Developmental_Theory_Sources.md#related-theory]] (Related theory)

**Notes:**
[Additional notes about the source, its relevance, or usage in R4]
```

---

## Document Control

**Version History:**

| Version | Date | Changes | Author |
|---------|------|---------|--------|
| 1.0.0 | 2025-02-05 | Initial version | R4_CivilizationOS Architecture Team |

**Next Review:** 2026-02-05

**Change Requests:** Submit via [[R4_CivilizationOS Architecture Team]]