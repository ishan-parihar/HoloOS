---
realm: instrumentation
generated_at: 2026-07-04T04:14:27+0530
---
# Plugin Architecture Design: Generalizing HoloOS Beyond Integral Theory

> **Status**: Design Document — not yet implemented
> **Context**: The current HoloOS schema is Integral-Theory-specific (AQAL quadrants, spiral dynamics stages, shadow architecture, etc.) baked into the root `_meta.yaml` schema of every holon. To serve as a general R&D OS, HoloOS must separate **core holonomic structure** from **framework-specific interpretations**. This document designs that separation.

---

## 1. The Problem: Why Plugins Are Necessary

### 1.1 Current State

Every `_meta.yaml` currently contains Integral-locked fields:

```yaml
# CURRENT — same fields for EVERY holon
edges: ...
temporal: ...
metabolic_dynamics: ...          # Integral-specific
evolutionary_dynamics: ...       # Integral-specific
drives_and_shadows: ...          # Integral-specific
archetypal_mind: ...             # Law-of-One specific
goldilocks_zone: ...             # Integral-specific
```

A physics holon, a psychology holon, and a civilization holon all share the SAME schema. This means:
- A hydrogen atom must have `drives_and_shadows`
- A quark must have `metabolic_dynamics.contact_boundary`
- A neuroscientist must engage with shadow architecture to use HoloOS

**This is not ontology — it is framework imposition.**

### 1.2 The Correction

The [tetra-axes](../02_Ontology/02_Tetra_Axes_Coordinate_System.md) [coordinate system](../02_Ontology/02_Tetra_Axes_Coordinate_System.md) (Document 3) is the **core ontology** — it answers "what exists?" at the most fundamental level. The Integral framework (quadrants, stages, shadows, drives) is one **interpretive framework** for analyzing that ontology — powerful and comprehensive, but NOT the only valid one.

A general R&D OS needs:
- **Core**: The minimal holon structure — identity, part/whole relations, temporal existence, location in tetra-axes coordinates
- **Plugins**: Framework-specific schemas, synthesis layers, CLI commands, and validation — loaded per-holon or per-domain

### 1.3 Design Principles

1. **A holon IS a holon first** — it has identity, part/whole relations, and tetra-axes coordinates. Everything else is plugin-provided.
2. **Plugins extend, not replace** — the core defines what EVERY holon needs; plugins add domain-specific depth.
3. **Cross-plugin compatibility** through the tetra-axes coordinate system — plugins speak to each other via shared coordinates, not shared schemas.
4. **Progressive disclosure** — a holon only carries the schema weight of the plugins relevant to it.
5. **The core+plugin bundle IS the holon** — a holon is the union of its core properties and all active plugin properties.

---

## 2. The Core Schema (Every Holon)

### 2.1 Core _meta.yaml

```yaml
# CORE — every holon has these fields
holon_id: <string>                    # Unique identifier
name: <string>                        # Display name
type: <type_code>                     # From taxonomy
scale: <scale_code>                   # Organizational scale (S00-S80)

# Tetra-axes ontological coordinates (primary)
tetra_coordinates:
  ul: <01-19|00|pre-01>              # Interior-Individual level
  ur: <01-19|00|pre-01>              # Exterior-Individual level
  ll: <01-19|00|pre-01>              # Interior-Collective level
  lr: <01-19|00|pre-01>              # Exterior-Collective level

# Part/whole relations
edges:
  parent: <holon_id | null>           # Superstrate holon
  children:
    interior: [<holon_id>]            # Sub-holons (UL/UR)
    exterior: [<holon_id>]            # Sub-holons (LL/LR)
    collective: [<holon_id>]          # Collective sub-holons
  semantic:
    related: [<holon_id>]
    influences: [<holon_id>]
    influenced_by: [<holon_id>]
  bridges: [...]

# Temporal presence
temporal:
  timeline_present: <bool>
  last_event_date: <date | null>
  current_era: <string | null>

# Plugin registry
active_plugins:
  - integral                         # Integral framework plugin
  - involution                       # Primordial ontology plugin
  # ... (additional plugins as needed)

# Uncertainty marker
epistemological_access:               # Always incomplete
  confidence: 0.0-1.0                # Overall confidence in current state
  veil_status: heavy|medium|light     # How much is obscured
  open_questions: [<string>]          # Tracked unanswered questions
```

### 2.2 Core General Properties (Fully Extensible)

Every holon also has a `properties` map — a **type-unsafe key-value store** that allows adding ANY data without schema changes:

```yaml
properties:
  # Domain-specific data — no schema validation, pure R&D
  scientific_mass: 1.67e-27
  psychological_traits: {...}
  historical_events: [...]
  # Any future data fits here without schema migration
```

This is the **escape hatch** for data that no plugin schema covers. Schema validation applies to core + plugin fields; `properties` is always free-form.

---

## 3. Plugin Architecture

### 3.1 What a Plugin Defines

Each plugin is a **self-contained module** that extends HoloOS with:

1. **Schema Extensions** — additional fields added to `_meta.yaml` (namespaced under the plugin name)
2. **Synthesis Layers** — new layers in the synthesis pipeline
3. **Validation Rules** — cross-field coupling rules for plugin-specific fields
4. **CLI Commands** — (optional) additional CLI subcommands
5. **Templates** — (optional) synthesis templates using the plugin's schema
6. **Dependencies** — which plugins must be active first

### 3.2 Plugin Structure

```
_INSTRUMENTS/
  plugins/
    integral/
      __init__.py           # Plugin registration + metadata
      schema.py             # Schema extensions for _meta.yaml
      validation.py         # Cross-field validation rules
      layers/
        stage.py            # Stage synthesis layer
        shadow.py           # Shadow synthesis layer
        drives.py           # Drives synthesis layer
        catalyst.py
        great_way.py
        transformation.py
        polarity.py
      cli.py                # (optional) plugin-specific CLI commands
      templates/            # Jinja2 templates for synthesis

    involution/
      __init__.py
      schema.py             # Adds involution_stage, descent_level, etc.
      validation.py
      layers/
        involution.py       # Involution mapping layer
      templates/

    scientific/
      __init__.py
      schema.py             # Adds quantitative metrics, measurements
      validation.py
      layers/
        empirical.py        # Empirical verification layer
      templates/
```

### 3.3 Schema Composition (How _meta.yaml is Composed)

With two active plugins (`integral` and `involution`), the composed `_meta.yaml` looks like:

```yaml
# CORE
holon_id: H.S00.T20.universe
name: Universe
tetra_coordinates:
  ul: 01
  ur: 01
  ll: 01
  lr: 01
edges: {...}
active_plugins: [integral, involution, scientific]

# INTEGRAL PLUGIN fields (namespaced)
integral:
  metabolic_dynamics: {...}
  evolutionary_dynamics: {...}
  drives_and_shadows: {...}
  archetypal_mind: {...}
  goldilocks_zone: {...}

# INVOLUTION PLUGIN fields (namespaced)
involution:
  involution_stage: 5
  descent_level: 00
  pre_physical_exterior: false
  extra_holonic_mystery: false

# SCIENTIFIC PLUGIN fields (namespaced)
scientific:
  mass: 1.989e30
  radius_m: 6.96e8
  age_years: 1.38e10
  composition: {...}

# GENERAL PROPERTIES (fully free-form)
properties:
  nicknames: ["The Cosmos", "All That Is"]
```

### 3.4 Plugin Registry (Meta-Plugin)

A **Plugin Registry** manages:
- **Plugin discovery** — auto-discover plugins in `_INSTRUMENTS/plugins/`
- **Dependency resolution** — ensure plugins load in dependency order
- **Schema composition** — merge plugin schemas with core schema
- **Validation composition** — chain validation across all active plugins
- **CLI extensions** — register additional subcommands
- **Layer registration** — make synthesis layers visible to `holos synthesize`

### 3.5 CLI Integration

```bash
# Core CLI commands (always available)
holos status
holos check
holos query
holos tree

# Plugin-aware commands
holos list-plugins                           # List available plugins
holos activate <holon_id> --plugin integral  # Activate plugin on holon
holos deactivate <holon_id> --plugin integral
holos synthesize --plugin integral --layer shadow  # Scope to plugin

# Plugin discovery
holos plugin show <plugin_name>              # Show plugin details
holos plugin init <plugin_name>              # Scaffold a new plugin
```

---

## 4. Migration Path

The migration from the current monolithic schema to the plugin architecture MUST be gradual and non-destructive:

### Phase 1: Dual Schema (Backward Compatible)

1. Add `active_plugins` field to `_meta.yaml` — default to `[integral]`
2. Create the plugin directory structure for `integral`
3. Move Integral-specific validation to the plugin module
4. **All existing holons remain valid** — the plugin just wraps existing fields

### Phase 2: Core Extraction

1. Identify fields in `_meta.yaml` that belong in core vs. Integral plugin
2. Update `holon_meta.schema.json` to compose core + plugin schemas
3. Run `holos upgrade` to migrate existing holons to dual-format
4. All existing CLIs work unchanged

### Phase 3: Plugin Ecosystem

1. Add `involution` plugin
2. Add `scientific` plugin for testing
3. Enable per-holon plugin activation via `holos activate`
4. Extend synthesis pipeline to be plugin-aware

### Phase 4: Framework Independence

1. Remove the "Integral as default" assumption — allow holons with zero plugins
2. Create the Logos holon with only core + involution plugin
3. Demonstrate cross-framework comparison (Integral vs. Kabbalistic vs. Scientific)

---

## 5. Synthesis Pipeline Plugin Model

The current 15-layer synthesis pipeline is Integral-specific. Under the plugin model:

### 5.1 Core Synthesis Layers

These layers work on ANY holon, regardless of active plugins:
- **Layer 0: Identity** — What is this holon? (generates _PROFILE.md)
- **Layer 1: Relations** — How does it relate? (generates _RELATIONS.md)
- **Layer 2: Temporal** — What is its history? (generates _NARRATIVE.md, _TIMELINE.yaml)
- **Layer 3: Involution** — What is its involutionary depth? (if involution plugin active)

### 5.2 Plugin-Specific Synthesis Layers

Each plugin registers its layers with the pipeline:

| Plugin | Layers |
|--------|--------|
| **integral** | Stage, Aspect (13 UL aspects), Quadrant, Aggregate, Holon, Root, Catalyst, Shadow, Drives, Great Way, Transformation, Polarity |
| **involution** | Involution Mapping (the descent stages, causal/subtle/etheric mapping) |
| **scientific** | Empirical Verification, Quantitative Analysis, Data Aggregation |
| **kabbalistic** | Sefirotic Analysis, Four Worlds Mapping, Partzufim Relations |

The synthesis command becomes plugin-scoped:

```bash
holos synthesize --holon-id H.S00.T20.universe --plugin integral --layer shadow
holos synthesize --holon-id H.UL00.UR00.LL00.LR00.logos --plugin involution --layer involution
```

---

## 6. Migration Script: compose_meta.py

A utility script (`_INSTRUMENTS/plugins/compose_meta.py`) handles:

1. **Reading** the core `_meta.yaml`
2. **Identifying** active plugins
3. **Loading** each plugin's schema and validation
4. **Composing** the full schema (core + active plugins)
5. **Storing** plugin-specific data in namespaced blocks

This script is the **only code that needs to change** when adding a new plugin — the core codebase remains untouched.

---

## 7. Impact Analysis

### Benefits

| Aspect | Current (Monolithic) | Future (Plugin) |
|--------|---------------------|-----------------|
| Schema | Fixed, Integral-only | Composable, extensible |
| Validation | One schema.json | Composable per-plugins |
| Synthesis | 15 fixed layers | Core + plugin-registered |
| CLI | 52 subcommands all core | Core + plugin extensions |
| New frameworks | Modify core schema | Create new plugin |
| Pre-physical ontology | Unsupported | Involution plugin |
| Domain richness | Forced into Integral | Choose your framework |

### Risks

1. **Complexity**: Plugin composition + validation is non-trivial
2. **Migration effort**: 79 existing holons need schema updates
3. **Validation gaps**: Cross-plugin field coupling must be explicit
4. **Performance**: Plugin loading adds overhead to CLI startup

### Mitigations

1. **Default plugin**: Every existing holon auto-activates `integral` — zero behavior change
2. **Gradual migration**: `holos upgrade` handles schema migration in batches
3. **Plugin manifest**: A `plugin.yaml` in each plugin declares dependencies, conflicts
4. **Lazy loading**: Plugins load only when needed (their holons are queried)

---

## 8. Recommendation

**Immediate next steps** (after foundational documents are established):

1. Create the plugin directory structure with `integral` as the first plugin
2. Write `compose_meta.py` — the minimal composition engine
3. Migrate the Universe holon to the dual schema as a proof of concept
4. Create the Logos holon with `involution` plugin only
5. Verify `holos check` still passes with zero errors
6. Then expand to all 79 holons via `holos upgrade`

The plugin architecture is not optional for a general R&D OS. It is the **structural prerequisite** for HoloOS to map physics, medicine, economics, neurobiology, and any other domain without forcing them through the Integral lens. The tetra-axes coordinate system (Document 3) provides the shared ontology; plugins provide the interpretive frameworks.
