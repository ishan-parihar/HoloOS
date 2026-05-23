# HoloOS

> **Research OS for collective actualization — mapping the developmental trajectory of holons across the meta-systemic reality.**

See [HOLOOS.md](HOLOOS.md) for the full identity document.

## Quick Start

```bash
./holos check                          # Validate all 68+ holons
./holos readiness                      # Synthesis readiness dashboard
./holos agenda H.S11.T01.india         # Research agenda for a holon
./holos synthesize --holon-id H.S11.T01.india --layer quadrant --quadrant UL
```

## Architecture

```
_UNIVERSE/     ← Holarchical tree (Universe → Civilization → State → City → Person)
_THEORY/       ← AQAL, Spiral Dynamics, Shadow Architecture, Archetypal Mind
_RESEARCH/     ← Active investigations, briefings, stage-slices, comparisons
_INSTRUMENTS/  ← CLI (./holos), libraries, taxonomy, manifests, synthesis templates
```

## The Four Quadrants

| Quadrant | Focus | Primary Aspects |
|---|---|---|
| **UL** | Interior consciousness | Significator, Shadow, Atman Project, Jonah Complex, Veil |
| **UR** | Observable behavior | Decision patterns, crisis responses, performance metrics |
| **LL** | Intersubjective field | vMeme map, projection ecology, contact boundary, trauma |
| **LR** | Systemic position | PESTLE, governance, economics, infrastructure |

## CLI Reference

```bash
./holos create-holon --type civilization --scale S11 --slug china --name "China" --parent H.S03.T12.earth
./holos apply _INSTRUMENTS/manifests/india_full.yaml
./holos upgrade-all
./holos ingest <file> --holon-id H.S11.T01.india --quadrant LR --aspect Governance
./holos readiness H.S11.T01.india
./holos synthesize --holon-id H.S11.T01.india --layer compare --compare-with H.S11.T01.china
./holos agenda H.S11.T01.india
./holos brief H.S11.T01.india
./holos query "collective shadow projection"
```

*HoloOS: The structure is the map. The interior is the territory. The gaps are the research agenda.*
