---
realm: instrumentation
generated_at: 2026-07-04T04:14:27+0530
---
# Holonic ID Taxonomy

The CivilizationOS identifier system assigns every holon a machine-readable, human-parseable ID that encodes its scale, type, and identity in a single string.

---

## ID Format

```
H.{scale}.{type}.{slug}
```

- **H** — Holon prefix (all entities are holons)
- **{scale}** — Scale code (S00–S80) indicating level of analysis
- **{type}** — Type code (T01–T21) indicating entity category
- **{slug}** — URL-safe unique identifier (lowercase, hyphens)

### Example IDs

```
H.S40.T01.india              ← India as a civilization-state
H.S50.T05.maharashtra        ← Maharashtra as a sub-national region
H.S60.T06.mumbai             ← Mumbai as a city
H.S40.T10.narendra-modi      ← Modi as a person (civilization-scale leader)
H.S30.T03.rss                ← RSS as an organization
H.S00.T20.gender-dynamics    ← Gender Dynamics as a planetary theater
H.S40.T15.indian-constitution ← Indian Constitution as an artifact
```

---

## Scale Codes (S00–S80)

Scale encodes the level of holonic nesting — from planetary down to individual.

| Code | Scale | Description | Example |
|------|-------|-------------|---------|
| **S00** | Planetary | Global/species-level phenomena | Earth, planetary theaters |
| **S10** | Civilizational Cluster | Multi-civilization groupings | EU, BRICS, Anglosphere |
| **S20** | Macro-Regional | Continental or large regional | South Asia, East Asia |
| **S30** | Organizational | Supra-individual institutions | RSS, WEF, Tata Group |
| **S40** | Civilization-State | Nation-state or civilization unit | India, USA, China |
| **S50** | Sub-National | States, provinces, regions | Maharashtra, Texas |
| **S60** | Urban/Local | Cities, districts, localities | Mumbai, Austin |
| **S70** | Community | Neighborhoods, villages, tribes | Dharavi, commune |
| **S80** | Individual | Single person or artifact | A leader, a document |

### Scale Nesting Rule

A holon at scale Sn can contain sub-holons at scale S(n+10) or deeper. The parent-child relationship is encoded in `_meta.yaml` via the `parent` field, not in the ID itself.

---

## Type Codes (T01–T21)

Type encodes what kind of entity the holon represents.

| Code | Type | Description |
|------|------|-------------|
| **T01** | Civilization | A civilization-state or civilizational unit |
| **T02** | Civilization-Cluster | Multi-civilization grouping (EU, ASEAN) |
| **T03** | Organization | Institution, corporation, movement, party |
| **T04** | Nation-State | Political state entity (when distinct from civilization) |
| **T05** | Region | Sub-national administrative region |
| **T06** | City | Urban center |
| **T07** | Community | Village, tribe, neighborhood, commune |
| **T08** | Network | Informal or distributed organization |
| **T09** | Movement | Social/political movement without formal structure |
| **T10** | Person | Individual human being |
| **T11** | Leader | Person in leadership role (subtype of T10) |
| **T12** | Thinker | Intellectual, philosopher, theorist |
| **T13** | Founder | Organization/movement founder |
| **T14** | Artifact-Document | Constitution, treaty, scripture, manifesto |
| **T15** | Artifact-System | Technical system, infrastructure, protocol |
| **T16** | Artifact-Institution | Formal institution (court, parliament, central bank) |
| **T17** | Artifact-Cultural | Art, literature, film, music, ritual |
| **T18** | Event | Historical event, crisis, revolution |
| **T19** | Phenomenon | Recurring pattern (corruption, brain drain) |
| **T20** | Theater | Cross-holon planetary phenomenon |
| **T21** | Domain | PESTLE domain or analytical category |

---

## Stage Codes (L1–L8)

Stage codes encode developmental altitude using the Spiral Dynamics / integral stage model.

| Code | Stage | Color | Center of Gravity |
|------|-------|-------|-------------------|
| **L1** | Beige | Beige | Survival / Instinctive |
| **L2** | Purple | Purple | Tribal / Animistic |
| **L3** | Red | Red | Power / Egocentric |
| **L4** | Blue | Blue | Order / Absolutist |
| **L5** | Orange | Orange | Achievement / Rational |
| **L6** | Green | Green | Pluralistic / Relativistic |
| **L7** | Yellow | Yellow | Integrative / Systemic |
| **L8** | Turquoise | Turquoise | Holistic / Transpersonal |

### Stage Usage

Stage codes appear in:
- `_meta.yaml` → `stage: L5` (center of gravity assessment)
- `by_Stage/` directory names → `3_Red_Power/`, `5_Orange_Achievement/`
- Cross-holon comparisons → grouping entities by developmental altitude
- Assessment results → scored stage profiles

### Stage ≠ Value Judgment

Higher stages are not "better" — they are more complex. A healthy Blue institution may serve its population better than a pathological Orange one. Stage assessment identifies the **operating logic**, not the moral worth.

---

## ID in Practice

### In `_meta.yaml`

```yaml
id: H.S40.T01.india
type: civilization
parent: H.S00.T20.planetary
stage: L4-L5  # transitional
archetype: "Awakening Giant"
```

### In `_RELATIONS.md`

```markdown
## Parent
- H.S00.T20.planetary

## Children
- H.S50.T05.maharashtra
- H.S50.T05.uttar-pradesh
- H.S30.T03.rss
- H.S40.T10.narendra-modi
```

### In Cross-Holon References

```markdown
Compare: H.S40.T01.india vs H.S40.T01.china — Stage L4→L5 transition patterns
```

---

## Design Principles

1. **Parseable** — Any ID can be split on `.` to extract scale, type, and slug
2. **Sortable** — Scale codes sort from macro to micro numerically
3. **Extensible** — New type codes can be added without breaking existing IDs
4. **Human-readable** — The slug provides immediate recognition
5. **Unique** — The combination of scale + type + slug is globally unique within the system

---

*The ID is the address. The holon is the territory.*
