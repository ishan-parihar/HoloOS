---
synthesis_status: canonical-hypothesis
generated_by: focal-holon-exploration-brainstorm
generated_at: 2026-07-03 00:00:00+05:30
realm: instrumentation
subtitle: 'Brainstorm: Focal-Holon-Centric CLI Design — Holographic Exploration with
  Depth Control, Output Density Scaling, and TOON Format'
scope_notice: canonical
---
# Focal-Holon-Centric CLI Design — Brainstorm

> **The user's insight:** Rather than building commands around ontological concepts (involution,
> ray, shadow), build them around the FOCAL HOLON and its holographic neighborhood. The agent
> specifies a holon and a depth (N ± 1/2/3); the CLI reveals the intra-holonic (lower
> densities, substrate) and extra-holonic (higher densities, Great Way) relationships with
> fine-tunable output density (file names for large aggregates, headings for medium, full
> dumps for small/nearby). Default output in TOON (Tree-Oriented Object Notation), with JSON
> available.

---

## 1. Why This Is Profoundly Better

### 1.1 The Problem with Concept-Centric Commands

The current CLI has separate commands per ontological concept: `holos attractor`, `holos
archetype`, `holos health`, `holos specialize`, `holos involution`, `holos ray`, `holos
shadow`. This creates 3 problems:

1. **The agent must know WHICH command to use** — but the agent doesn't always know what it's
   looking for. It wants to EXPLORE, not query a specific metric.
2. **The commands are fragmented** — to understand a holon fully, the agent must issue 5-7
   separate commands and mentally merge the outputs. This is token-expensive and error-prone.
3. **The commands don't reflect the holonic hierarchy** — they reflect the ontology's
   *concepts*, not the holon's *structure*. A holon doesn't experience itself as "attractor
   field + health + archetype loads" — it experiences itself as a focal point with substrate
   below and Great Way above.

### 1.2 The Focal-Holon-Centric Alternative

> **Build the CLI around the holon's own perspective.** The focal holon is the center; intra
> is what's BELOW (deeper, substrate, lower densities); extra is what's ABOVE (higher, Great
> Way, next density). The agent controls the DEPTH (±N) and the OUTPUT DENSITY (names vs.
> headings vs. full).

This mirrors how a holon actually works:
- **Intra-holonic** = the substrate-layers below: lower densities, sub-holons, the
  specialization compartments, the embedded unconscious (prior octaves' signatures)
- **Extra-holonic** = the environment above: parent holon, Great Way, higher densities, the
  emergent unconscious (future density potential)
- **Focal** = the holon itself: its attractor field, health, archetypal loads, ray-center,
  shadow config, Choice, density, stage

### 1.3 Why This Maps to the Ontology

The holonic architecture IS a focal-holon-centric structure:
- Every holon has a **lesser cycle** (intra-holonic — processes its own substrate)
- Every holon has a **greater cycle** (extra-holonic — relates to its Great Way)
- The **contact boundary** (Transformation) is the membrane between them
- The ±N depth parameter IS the holarchic distance — how many levels up/down to explore

The concept-centric commands (attractor, archetype, health, etc.) are *projections* of the
focal holon's state. The focal-holon-centric command *includes all of them* in one structured
output, organized by the holon's own topology.

---

## 2. The Proposed Command Architecture

### 2.1 The Primary Command: `holos explore`

```
holos explore <holon_id>
    [--intra N]          # depth to explore BELOW (substrate, lower densities). Default: 1
    [--extra N]          # depth to explore ABOVE (parent, Great Way, higher densities). Default: 1
    [--density auto]     # output density: auto | names | headings | full. Default: auto
    [--format toon]      # output format: toon | json. Default: toon
    [--include items]    # comma-separated: attractor,health,archetype,shadow,specialize,ray,substrate,involution,great_way
    [--exclude items]    # comma-separated items to exclude
    [--token-budget N]   # max tokens for output (truncates cheapest-to-lose first)
```

**The `--intra N` and `--extra N` parameters:**

| Parameter | What it explores | N=0 | N=1 | N=2 | N=3 |
|---|---|---|---|---|---|
| `--intra N` | Below the focal holon | (nothing) | immediate substrate-layers + sub-holons | + their substrate-layers + sub-holons | + theirs |
| `--extra N` | Above the focal holon | (nothing) | immediate parent + Great Way | + grandparent + parent's Great Way | + great-grandparent |

**The `--density auto` scaling:**

| Aggregate size | Density | What's shown |
|---|---|---|
| **100+ holons** | `names` | File names / holon IDs only — no content |
| **10-25 holons** | `headings` | Holon ID + section headings + key metrics (type_class, G_z, P_z, ray_center) |
| **< 10 holons** | `full` | Complete documented notes — full _meta.yaml blocks, synthesis docs, archetype loads, etc. |
| **auto** (default) | Scales automatically based on the aggregate size at each depth level |

**The `--include` / `--exclude` parameters:**

These control which ontological projections to include in the focal holon's section. By
default, ALL are included. The agent can exclude items it doesn't need for token optimization:

```bash
# Full exploration, depth ±2, everything included
holos explore H.S11.T01.india --intra 2 --extra 2

# Just the attractor field and health, depth ±1, headings only
holos explore H.S11.T01.india --intra 1 --extra 1 --include attractor,health --density headings

# Substrate exploration only (no extra-holonic), full density
holos explore H.S11.T01.india --intra 3 --extra 0 --density full

# Great Way exploration only (no intra-holonic), names only for large aggregates
holos explore H.S11.T01.india --intra 0 --extra 3 --density names
```

### 2.2 The Output Structure (TOON Format)

**TOON (Tree-Oriented Object Notation)** is a structured, indented, status-tagged format
designed for LLM consumption. It's more readable than JSON (no curly braces, no quotes) but
more structured than plain markdown (explicit hierarchy, status tags, section delimiters).

**Example output** (`holos explore H.S11.T01.india --intra 1 --extra 1 --density headings`):

```
╔══ HOLOGRAPHIC EXPLORATION ════════════════════════════════════════╗
║ Focal: H.S11.T01.india  [canonical-hypothesis]                    ║
║ Depth: intra=1, extra=1  |  Density: headings                     ║
║ Token budget: 4000 (used: ~1200)                                   ║
╚════════════════════════════════════════════════════════════════════╝

┌─ EXTRA-HOLONIC (above, depth=1) ──────────────────────────────────┐
│                                                                    │
│  ├── PARENT: H.S03.T12.earth [canonical-hypothesis]               │
│  │   type: planet  |  scale: S03  |  ray: D2-Orange               │
│  │   G_z: 65.2 (sub-optimal)  |  P_z: 12.3 (moderate)            │
│  │   type_class: sharer-sto  |  basin: sto-delocalized            │
│  │   relationship: parent → india (provides environmental context)│
│  │                                                                  │
│  ├── GREAT WAY: H.S03.T12.earth                                    │
│  │   delivery_surface: STO-permeable                               │
│  │   A_G: magnitude=0.7, polarity=STO                             │
│  │   coupling: parent's Potentiator = india's Great Way            │
│  │   catalyst_shape: environmental-pressure (climate, resources)   │
│  │                                                                  │
│  └── SIBLINGS (same parent, same scale):                           │
│      ├── H.S11.T01.china  [sharer-sto]  G_z=68.1  P_z=15.2       │
│      ├── H.S11.T01.usa  [weak-donor-sto]  G_z=72.5  P_z=58.3     │
│      └── H.S11.T01.brazil  [sharer-sto]  G_z=61.0  P_z=8.1       │
│                                                                    │
└────────────────────────────────────────────────────────────────────┘

┌─ FOCAL HOLON: H.S11.T01.india ────────────────────────────────────┐
│                                                                    │
│  IDENTITY:                                                         │
│  ├── holon_id: H.S11.T01.india                                     │
│  ├── name: India                                                   │
│  ├── type: civilization  |  scale: S11  |  density: D3 (Yellow)  │
│  ├── stage: L3 = D3  |  ray_center: Yellow (D3)                   │
│  ├── type_class: sharer-sto  |  basin: sto-delocalized            │
│  └── synthesis_status: canonical-hypothesis                        │
│                                                                    │
│  ATTRACTOR FIELD A(H):                                             │
│  ├── A_M: mag=0.72, sign=0 (neutral)  → sharer-capable            │
│  ├── A_P: mag=0.58, sign=0 (neutral)  → balanced potential        │
│  ├── A_G: mag=0.65, polarity=STO      → delocalized coupling      │
│  ├── Γ: Ag=0.6, Cm=0.4, Er=0.7, Agp=0.5  → balance=0.83         │
│  ├── π: +0.22 (weak STO)                                          │
│  ├── choice_flag: null (not noble)                                 │
│  └── stability: self_consistent ✓, bondable ✓, persistent ✓       │
│                                                                    │
│  HEALTH:                                                           │
│  ├── G_z: 72.5 [optimal]  → polarity-reconciliation efficient     │
│  ├── P_z: 22.1 [moderate]  → Choice-driven trajectory building    │
│  ├── A_z: 68.3  |  C_z: 65.1  |  B_H: 0.95  |  B_V: 0.78        │
│  ├── ∇Ψ: 0.15  |  θ_alignment: 0.3 rad (partially aligned)       │
│  ├── total_health: 1603.0                                          │
│  └── feedback_loop: coherent (G_z↔P_z coupling stable)            │
│                                                                    │
│  ARCHETYPAL LOADS:                                                 │
│  ├── Loop A (Lesser): M=0.72, C=0.45, P=0.58, E=0.50             │
│  │   throughput: 0.56  |  status: balanced                        │
│  ├── Loop B (Greater): S=0.81, T=0.30, G=0.65, Ch=0.22           │
│  │   pressure: 0.50  |  status: building                          │
│  ├── dominant_role: S (Significator)  → identity-accumulation     │
│  └── weakest_role: T (Transformation)  → not yet transmuting      │
│                                                                    │
│  SHADOW CONFIG:                                                    │
│  ├── dark: addiction=0.2, allergy=0.3  → A_M sign=0 (balanced)   │
│  ├── golden: addiction=0.1, allergy=0.2  → A_P sign=0 (balanced) │
│  ├── shadow→sign: balanced → sharer-type                          │
│  └── specialization_trigger: low (shadows not yet causing         │
│       catalytic interference — G_z still optimal)                  │
│                                                                    │
│  RAY CENTER:                                                       │
│  ├── current_ray: Yellow (D3)  |  crystallization: 72% (G_z)      │
│  ├── transmutation_phase: Phase 1 (Crystallization)               │
│  │   (not yet saturated; not yet approaching Phase 3 interference)│
│  ├── sub-density: D3.3 (middle of 3rd density)                   │
│  └── veil_status: ACTIVE (involution ground present, free choice) │
│                                                                    │
│  SPECIALIZATION:                                                   │
│  ├── Step 1 (Interference): NOT detected (G_z deficit < 10)       │
│  ├── Step 2 (Membranes): 0 (no interference → no membranes)       │
│  ├── Step 3 (Sub-holons): 0                                       │
│  ├── Step 4 (Integration): significator=0.81, transformation=N/A │
│  └── Step 5 (Coherence): 1.0 (no fragmentation risk — no sub-holons)│
│                                                                    │
│  DENSITY / SUBSTRATE:                                              │
│  ├── holonic_density: 3 (3 substrate-layers integrated)           │
│  ├── stage = density: L3 ≡ D3 (per 01.4 §2.5.1)                   │
│  ├── Layer 1 (D1/Red): elemental substrate — octave N-4 signature │
│  ├── Layer 2 (D2/Orange): growth substrate — octave N-2 signature │
│  ├── Layer 3 (D3/Yellow): self-conscious substrate — octave N-1   │
│  └── involution_ground: 4 octaves (N-4, N-3, N-2, N-1)            │
│                                                                    │
│  CHOICE / DOMINANT-MODAL:                                          │
│  ├── dominant_modal: STO (weak — π=+0.22)                        │
│  ├── choice_strength: 22% (below 51% harvest threshold)           │
│  ├── trajectory_alignment: 0.3 rad (partially aligned)            │
│  ├── great_way_shape: STO_collective                              │
│  ├── potentiator_config: service_possibilities                     │
│  └── catalyst_shape: other_selves_needs                           │
│                                                                    │
└────────────────────────────────────────────────────────────────────┘

┌─ INTRA-HOLONIC (below, depth=1) ──────────────────────────────────┐
│                                                                    │
│  ├── SUB-HOLON: H.S20.T12.maharashtra [ai-draft]                  │
│  │   type: state  |  scale: S20  |  ray: D3-Yellow                │
│  │   G_z: 68.0  |  P_z: 18.5  |  type_class: sharer-sto          │
│  │   relationship: child ← india (provides governance substrate)  │
│  │                                                                  │
│  ├── SUB-HOLON: H.S20.T12.uttar-pradesh [ai-draft]                │
│  │   type: state  |  scale: S20  |  ray: D3-Yellow                │
│  │   G_z: 61.0  |  P_z: 12.0  |  type_class: weak-acceptor-sto   │
│  │   relationship: child ← india                                   │
│  │                                                                  │
│  ├── SUB-HOLON: H.S40.T13.modi [ai-draft]                         │
│  │   type: person  |  scale: S40  |  ray: D3-Yellow               │
│  │   G_z: 75.0  |  P_z: 45.0  |  type_class: strong-donor-sto    │
│  │   relationship: child ← india (person-in-civilization)         │
│  │                                                                  │
│  └── SUBSTRATE LAYERS (the 3-layer composition):                   │
│      ├── Layer 1 (D1/Red): earth, water, fire, air                │
│      │   → octave N-4 signature: foundational depth                │
│      │   → accessible at: D6 (indigo) — not yet                    │
│      ├── Layer 2 (D2/Orange): biological growth, movement          │
│      │   → octave N-2 signature: specialization mechanism          │
│      │   → accessible at: D3-D4 (yellow-green) — partially         │
│      └── Layer 3 (D3/Yellow): self-conscious choice                │
│          → octave N-1 signature: creative intention                │
│          → accessible at: D3 (yellow) — CURRENTLY ACTIVE           │
│                                                                    │
└────────────────────────────────────────────────────────────────────┘
```

### 2.3 The JSON Format

For programmatic consumption, the same data is available as JSON:

```bash
holos explore H.S11.T01.india --intra 1 --extra 1 --format json
```

```json
{
  "focal": {
    "holon_id": "H.S11.T01.india",
    "name": "India",
    "type": "civilization",
    "scale": "S11",
    "density": 3,
    "ray_center": "Yellow",
    "type_class": "sharer-sto",
    "synthesis_status": "canonical-hypothesis",
    "attractor_field": { "A_M": {...}, "A_P": {...}, "A_G": {...}, "Gamma": {...}, "pi": 0.22 },
    "health": { "G_z": 72.5, "P_z": 22.1, "gz_state": "optimal", "pz_state": "moderate" },
    "archetypal_loads": { "M": 0.72, "P": 0.58, "C": 0.45, "E": 0.50, "S": 0.81, "T": 0.30, "G": 0.65, "Ch": 0.22 },
    "shadow_config": { "dark": {"addiction": 0.2, "allergy": 0.3}, "golden": {"addiction": 0.1, "allergy": 0.2} },
    "ray_center_detail": { "current_ray": "Yellow", "crystallization": 0.72, "transmutation_phase": "crystallization", "sub_density": "D3.3" },
    "specialization": { "interference_detected": false, "membrane_count": 0, "sub_holon_count": 0, "coherence": 1.0 },
    "substrate_composition": { "holonic_density": 3, "layers": [...] },
    "involution_ground": { "octaves": ["N-4", "N-3", "N-2", "N-1"], "veil_status": "active" },
    "choice": { "dominant_modal": "STO", "strength": 0.22, "alignment": 0.3 }
  },
  "extra": {
    "parent": { "holon_id": "H.S03.T12.earth", ... },
    "great_way": { "delivery_surface": "STO-permeable", "A_G": {...}, "coupling": "parent's Potentiator" },
    "siblings": [ { "holon_id": "H.S11.T01.china", ... }, ... ]
  },
  "intra": {
    "sub_holons": [ { "holon_id": "H.S20.T12.maharashtra", ... }, ... ],
    "substrate_layers": [ { "layer": 1, "density": "D1", ... }, ... ]
  }
}
```

---

## 3. The TOON Format Specification

**TOON (Tree-Oriented Object Notation)** is designed specifically for LLM consumption of
holonic data. It has 5 design principles:

### 3.1 Design Principles

1. **Hierarchical indentation** — the tree structure is visible at a glance; no parsing needed
2. **Status tags** — every claim carries its `synthesis_status` inline (`[canonical]`,
   `[canonical-hypothesis]`, `[ai-draft]`) — programmatic enforcement of epistemology Rule 5
3. **Section delimiters** — `┌─` and `└─` clearly separate intra/focal/extra; no cross-contamination
4. **Token-efficient** — no JSON overhead (no braces, quotes, commas); uses indentation + pipes
5. **Fine-tunable density** — the `--density` parameter controls how much content per node

### 3.2 TOON Grammar

```
SECTION HEADER:  ┌─ SECTION_NAME (metadata) ─────────┐
SECTION END:     └───────────────────────────────────┘
NODE:            ├── KEY: value  [status_tag]
NESTED NODE:     │   ├── KEY: value
KEY-VALUE:       │   │   key: value
RELATIONSHIP:    │   │   relationship: description
COMMENT:         │   │   (parenthetical note)
```

### 3.3 Why TOON Over JSON as Default

| | TOON | JSON |
|---|---|---|
| **Token efficiency** | ~40% fewer tokens (no braces/quotes/commas) | Standard |
| **LLM readability** | High — hierarchical, status-tagged, section-delimited | Medium — structural but verbose |
| **Cross-contamination prevention** | Section delimiters (`┌─`/`└─`) create hard boundaries | Requires parsing to distinguish sections |
| **Status visibility** | Inline `[status]` tags on every claim | Requires a `synthesis_status` field per object |
| **Density scaling** | Natural — shallow depth = fewer lines; deep = more | Same structure regardless of depth |
| **Programmatic use** | Requires TOON parser (simple) | Native parsing |

**The default is TOON** because the primary consumers are AI-agents (LLMs) that benefit from
token efficiency and structured readability. JSON is available for programmatic pipelines.

---

## 4. The Depth Map (N ± 1/2/3)

### 4.1 What Each Depth Level Reveals

| Depth | Intra (below) | Extra (above) |
|---|---|---|
| **±0** | (focal holon only — full detail) | (focal holon only) |
| **±1** | Immediate substrate-layers + sub-holons | Parent + Great Way + siblings |
| **±2** | + sub-holons' sub-holons + their substrate | + grandparent + parent's Great Way + parent's siblings |
| **±3** | + sub-sub-holons (deep specialization) | + great-grandparent (approaching octave boundary) |

### 4.2 The Octave Boundary

At depth ±3, the exploration approaches the **octave boundary** — the point where the
parent/child relationship crosses into a different density or octave. The CLI should mark
this:

```
├── PARENT (depth=3): H.S00.T20.universe [canonical]
│   ⚠ OCTAVE BOUNDARY — this is the root holon; above is the next octave
│   type: universe  |  scale: S00  |  ray: Violet (D7)
│   ...
```

### 4.3 The Density/Stage Axis

The depth map also reveals the density/stage axis. As the agent explores deeper intra
(depth +1, +2, +3), it encounters lower densities (D2, D1, sub-atomic). As it explores
higher extra (depth -1, -2, -3), it encounters higher densities (D4, D5, D6+).

```
EXTRA depth=3: D6+ (indigo/violet — unity, completion)
EXTRA depth=2: D5 (blue — wisdom, co-Creator)
EXTRA depth=1: D4 (green — love, SMC)
FOCAL:         D3 (yellow — choice) ← THE AGENT IS HERE
INTRA depth=1: D2 (orange — growth, movement)
INTRA depth=2: D1 (red — awareness, elements)
INTRA depth=3: sub-D1 (sub-atomic — quantum field)
```

---

## 5. The Output Density Scaling

### 5.1 The Auto-Scaling Logic

When `--density auto` (default), the CLI auto-scales based on the number of holons at each
depth level:

```
depth_level_aggregate_size = count of holons at this depth

if aggregate_size > 100:
    density = "names"      # holon IDs only
elif aggregate_size > 10:
    density = "headings"   # holon ID + key metrics
else:
    density = "full"       # complete documented notes
```

### 5.2 What Each Density Level Shows

| Density | Per-holon content | Token cost | When to use |
|---|---|---|---|
| **names** | `H.S11.T01.india [sharer-sto]` | ~10 tokens | Large aggregates (100+); scanning for patterns |
| **headings** | ID + type + scale + ray + G_z + P_z + type_class + relationship | ~50 tokens | Medium aggregates (10-25); comparing holons |
| **full** | Complete _meta.yaml + attractor field + health + archetype + shadow + ray + specialization + substrate + involution + choice | ~500-2000 tokens | Small aggregates (<10); deep research |

### 5.3 Mixed Density (Per-Depth Scaling)

Different depth levels may have different aggregate sizes, so the density can vary per level:

```
EXTRA depth=1: 4 holons → density=full (parent, Great Way, 2 siblings)
EXTRA depth=2: 15 holons → density=headings (grandparent's children)
EXTRA depth=3: 200 holons → density=names (great-grandparent's descendants)
```

This is automatic with `--density auto`. The agent can override with `--density full` to
force full content at all depths (token-expensive but complete).

---

## 6. The Cross-Contamination Prevention

### 6.1 The Problem

When an AI-agent explores a holonic neighborhood, it must not confuse the focal holon's
state with its parent's or child's state. For example, India's G_z is 72.5; Maharashtra's
(a sub-holon) G_z is 68.0. The agent must not attribute Maharashtra's G_z to India.

### 6.2 The Solution: Hard Section Boundaries

TOON's section delimiters (`┌─`/`└─`) create **hard boundaries** between holons:

```
┌─ FOCAL: H.S11.T01.india ──────┐
│  G_z: 72.5                     │  ← This is INDIA's G_z
└────────────────────────────────┘

┌─ INTRA (depth=1) ─────────────┐
│  ├── H.S20.T12.maharashtra     │
│  │   G_z: 68.0                 │  ← This is MAHARASHTRA's G_z
└────────────────────────────────┘
```

The agent can parse these boundaries programmatically (the section headers are consistent)
and must not cross-contaminate data between sections.

### 6.3 The Relationship Labels

Every node in the intra/extra sections carries a **relationship label** that specifies HOW
it relates to the focal holon:

```
relationship: parent → india (provides environmental context)
relationship: child ← india (provides governance substrate)
relationship: sibling ↔ india (same parent, same scale)
relationship: great_way = india's Great Way (parent's Potentiator)
relationship: substrate_layer_1 → india (D1 elemental foundation)
```

These labels prevent the agent from confusing a parent's attributes with the focal holon's
attributes.

---

## 7. The Ideal UX for AI-Agents

### 7.1 The Exploration Workflow

```
Step 1: ORIENT
    holos explore H.S11.T01.india --intra 0 --extra 0 --density headings
    → Quick orientation: who is this holon? What's its type_class, G_z, P_z, ray_center?

Step 2: EXPAND
    holos explore H.S11.T01.india --intra 1 --extra 1 --density headings
    → Immediate neighborhood: parent, siblings, sub-holons, Great Way

Step 3: DEEPEN (if something interesting found)
    holos explore H.S11.T01.india --intra 2 --extra 1 --density full --include attractor,health,shadow
    → Deep dive into substrate: what are the sub-holons' attractor fields? What shadows drive them?

Step 4: AGGREGATE (if cross-scale patterns emerge)
    holos explore H.S11.T01.india --intra 3 --extra 0 --density names
    → Wide scan: all sub-sub-holons by name only (looking for type-class patterns)

Step 5: COMPARE (if a specific comparison is needed)
    holos explore H.S11.T01.india --extra 1 --density full --include attractor,health
    holos explore H.S11.T01.china --extra 1 --density full --include attractor,health
    → Compare India and China's extra-holonic contexts
```

### 7.2 The Token-Optimization Strategy

The agent manages its token budget by adjusting depth and density:

| Research phase | Depth | Density | Token cost | Purpose |
|---|---|---|---|---|
| Orientation | ±0 | headings | ~200 tokens | Quick identity check |
| Neighborhood scan | ±1 | headings | ~800 tokens | See immediate relationships |
| Deep dive | ±1 | full | ~2000 tokens | Full detail on focal + immediate neighbors |
| Wide scan | ±3 | names | ~500 tokens | Pattern recognition across many holons |
| Targeted comparison | ±0 | full | ~1000 tokens | Compare two specific holons |

### 7.3 The MCP Integration

The MCP tool `holos_explore` wraps the same functionality:

```json
{
  "holon_id": "H.S11.T01.india",
  "intra_depth": 1,
  "extra_depth": 1,
  "density": "auto",
  "format": "toon",
  "include": ["attractor", "health", "archetype", "shadow", "ray", "specialize", "substrate", "involution", "great_way", "choice"],
  "token_budget": 4000
}
```

The MCP tool returns the TOON string directly (or JSON if requested). The LLM consumes it
as context for synthesis.

---

## 8. How This Replaces the Concept-Centric Commands

### 8.1 The Mapping

| Current command | Replaced by `holos explore` with... |
|---|---|
| `holos attractor show <id>` | `holos explore <id> --intra 0 --extra 0 --include attractor --density full` |
| `holos health <id>` | `holos explore <id> --intra 0 --extra 0 --include health --density full` |
| `holos archetype show <id>` | `holos explore <id> --intra 0 --extra 0 --include archetype --density full` |
| `holos specialize <id>` | `holos explore <id> --intra 1 --extra 0 --include specialize --density full` |
| `holos involution <id>` (proposed) | `holos explore <id> --intra 3 --extra 0 --include substrate,involution --density headings` |
| `holos ray <id>` (proposed) | `holos explore <id> --intra 0 --extra 0 --include ray --density full` |
| `holos shadow <id>` (proposed) | `holos explore <id> --intra 0 --extra 0 --include shadow --density full` |
| `holos context <id>` | `holos explore <id> --intra 1 --extra 1 --density auto` (the default exploration) |
| `holos subgraph --from <id>` | `holos explore <id> --intra N --extra N --density names` (the topology view) |

### 8.2 The Concept-Centric Commands Still Exist (for Specificity)

The concept-centric commands (`holos attractor`, `holos health`, etc.) should still exist for
**targeted queries** — when the agent knows exactly what it wants. But `holos explore` is the
**primary exploration interface** — when the agent is discovering, not querying.

**The UX principle:** `holos explore` is the default; the specific commands are shortcuts
for agents that know what they're looking for.

---

## 9. Implementation Plan

### 9.1 New Module: `lib/exploration.py`

The core module that implements the holographic exploration:

```python
class HolographicExplorer:
    def explore(self, holon_id: str, intra_depth: int = 1, extra_depth: int = 1,
                density: str = "auto", include: list[str] = None,
                token_budget: int = None) -> str:
        """Explore the holographic neighborhood of a focal holon.
        Returns TOON by default, JSON if requested.
        """
        # 1. Fetch the focal holon's full state (attractor, health, archetype, shadow, ray, etc.)
        # 2. Explore intra (below): substrate layers, sub-holons at depth N
        # 3. Explore extra (above): parent, Great Way, siblings at depth N
        # 4. Auto-scale density per depth level based on aggregate size
        # 5. Render as TOON (or JSON)
        # 6. Apply token-budget truncation (cheapest-to-lose first)
```

### 9.2 New CLI Command: `holos explore`

```bash
holos explore <holon_id> [--intra N] [--extra N] [--density auto|names|headings|full]
                          [--format toon|json] [--include items] [--exclude items]
                          [--token-budget N]
```

### 9.3 New MCP Tool: `holos_explore`

```json
{
  "name": "holos_explore",
  "description": "Explore the holographic neighborhood of a focal holon. THE PRIMARY RESEARCH TOOL for AI-agents. Reveals intra-holonic (lower densities, substrate) and extra-holonic (higher densities, Great Way) relationships with fine-tunable output density. Default output: TOON format.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "holon_id": {"type": "string"},
      "intra_depth": {"type": "integer", "default": 1},
      "extra_depth": {"type": "integer", "default": 1},
      "density": {"type": "string", "enum": ["auto", "names", "headings", "full"], "default": "auto"},
      "format": {"type": "string", "enum": ["toon", "json"], "default": "toon"},
      "include": {"type": "array", "items": {"type": "string"}},
      "token_budget": {"type": "integer", "default": 4000}
    },
    "required": ["holon_id"]
  }
}
```

### 9.4 ContextPack Replacement

The `holos explore` command effectively **replaces and extends** the ContextPack. Instead
of the current ContextPack structure (intra/inter/extra as flat dicts), the exploration
produces a **depth-structured, density-scaled, TOON-formatted** output that is:
- More complete (includes shadow, ray, substrate, involution, choice)
- More structured (hard section boundaries prevent cross-contamination)
- More token-efficient (density scaling + TOON format)
- More flexible (depth control + include/exclude)

The existing `holos context` command can be deprecated in favor of `holos explore` (or kept
as a shortcut for `holos explore --intra 1 --extra 1 --density auto`).

---

## 10. Assessment: How Relevant Is This?

> **This is the single most important CLI design insight in the entire project.** It
> transforms the CLI from a collection of concept-centric commands into a unified
> holographic exploration interface that mirrors how holons actually work.

**Why it's highly relevant:**

1. **It mirrors the ontology.** The holonic architecture IS focal-holon-centric — every holon
   has intra (lesser cycle, substrate) and extra (greater cycle, Great Way). The CLI should
   mirror this structure, not the ontology's *concept categories*.

2. **It's token-optimal.** The depth + density parameters give the agent fine-grained control
   over token consumption. The TOON format is ~40% more efficient than JSON. The auto-scaling
   density prevents token blowup on large aggregates.

3. **It prevents cross-contamination.** The hard section boundaries in TOON ensure the agent
   doesn't confuse the focal holon's state with its parent's or child's state. This is
   critical for accurate synthesis.

4. **It's universal.** One command (`holos explore`) works for ANY research question —
   involution tracing (deep intra), emergent density prediction (deep extra), cross-scale
   homology (wide scan with names), targeted comparison (full density on two holons).

5. **It's the right default.** TOON as the default format, `auto` density, ±1 depth —
   this gives the agent a quick, readable, token-efficient neighborhood scan without
   requiring it to know which specific concept to query.

**What the ideal UX looks like:**

The agent's workflow becomes:
1. `holos explore <id>` — orient (who is this holon?)
2. `holos explore <id> --intra 2 --extra 1` — expand (what's below and above?)
3. `holos explore <id> --intra 1 --extra 1 --density full --include attractor,health,shadow` — deepen (what's the metabolic state?)
4. `holos explore <id> --intra 3 --density names` — aggregate (what patterns emerge across many sub-holons?)
5. Submit synthesis via `holos submit-synthesis`

This is the holonic research loop (08.6 §4.1) made operational.
