"""placement — UL/UR/LL/LR quadrant resolution for the holarchical tree.

Core insight:
  UL (Interior-Individual) and UR (Exterior-Individual) are LOCAL quadrants —
  they contain sub-holons of the substrate (people, roles, investigations).

  LL (Interior-Collective) and LR (Exterior-Collective) are DERIVED from the
  superstrate — a holon's collective context comes from its parent/ancestor holons
  in the hierarchy.

Usage:
    from lib.placement import resolve_placement
    info = resolve_placement(holon)
    # info.quadrants['UL'].origin == 'local'
    # info.quadrants['LL'].origin == 'derived'
    # info.quadrants['LL'].source_holon == 'H.S11.T01.india'
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class QuadrantPlacement:
    """Placement info for a single quadrant."""
    quadrant: str                # 'UL' | 'UR' | 'LL' | 'LR'
    origin: str                  # 'local' | 'derived' | 'universe_root'
    path: Path                   # Resolved filesystem path
    source_holon_id: str = ""    # Holon ID that owns this content (self for local)
    source_holon_name: str = ""  # Human-readable name of source holon


@dataclass
class HolonPlacement:
    """Complete placement resolution for a holon."""
    holon_id: str
    holon_name: str
    holon_type: str
    primary_quadrant: str        # The holon type's natural quadrant from taxonomy
    quadrants: dict = field(default_factory=dict)  # 'UL'|'UR'|'LL'|'LR' -> QuadrantPlacement

    def collapsed_quadrants(self) -> list[QuadrantPlacement]:
        """Return quadrants sorted: local first, derived last."""
        return sorted(self.quadrants.values(), key=lambda q: (1 if q.origin == 'derived' else 0, q.quadrant))

    def summary(self) -> str:
        """Human-readable one-line summary."""
        parts = []
        for q in ('UL', 'UR', 'LL', 'LR'):
            info = self.quadrants.get(q)
            if info:
                tag = f"{'◉' if info.origin == 'local' else '◎'} "
                tag += f"{q}:{info.origin}"
                if info.source_holon_id and info.source_holon_id != self.holon_id:
                    tag += f" ← {info.source_holon_id}"
                parts.append(tag)
        return f"{self.holon_id} ({self.holon_name})\n  " + "\n  ".join(parts)

    def detailed(self) -> str:
        """Multi-line detailed view."""
        lines = [f"HOLON: {self.holon_id}  {self.holon_name}  ({self.holon_type})",
                 f"Primary quadrant: {self.primary_quadrant}"]
        for q_name in ('UL', 'UR', 'LL', 'LR'):
            info = self.quadrants.get(q_name)
            if not info:
                continue
            origin_sym = {'local': '◉ LOCAL', 'derived': '◎ DERIVED', 'universe_root': '◆ ROOT'}
            tag = origin_sym.get(info.origin, info.origin)
            lines.append(f"  {q_name}: {tag}")
            lines.append(f"         path: {info.path}")
            if info.source_holon_id and info.source_holon_id != self.holon_id:
                lines.append(f"         from: {info.source_holon_id} ({info.source_holon_name})")
        return "\n".join(lines)


# ── Public API ─────────────────────────────────────────────────

def resolve_placement(holon) -> HolonPlacement:
    """Resolve quadrant placement for a holon.

    Determines which quadrants are local (UL/UR — substrate directories)
    and which are derived from the superstrate (LL/LR).
    """
    from .taxonomy import get_placement as type_placement
    from .holon import find_holon_by_id

    tp = type_placement(holon.holon_type)
    primary_q = tp.get("quadrant", "LR")

    self_path = holon.path

    # Start: all quadrants are local by default
    result = HolonPlacement(
        holon_id=holon.holon_id,
        holon_name=holon.name,
        holon_type=holon.holon_type,
        primary_quadrant=primary_q,
    )

    # universe is the root — no derivation possible
    if tp.get("special") == "root":
        for q_name in ('UL', 'UR', 'LL', 'LR'):
            result.quadrants[q_name] = QuadrantPlacement(
                quadrant=q_name, origin='universe_root',
                path=self_path / q_name,
                source_holon_id=holon.holon_id,
                source_holon_name=holon.name,
            )
        return result

    # UL/UR are always local
    for q_name in ('UL', 'UR'):
        result.quadrants[q_name] = QuadrantPlacement(
            quadrant=q_name, origin='local',
            path=self_path / q_name,
            source_holon_id=holon.holon_id,
            source_holon_name=holon.name,
        )

    # For interior-collective (LL) and exterior-collective (LR) holons:
    # the *opposite* collective quadrant is derived from the superstrate chain.
    #   - An LL holon (religion, ideology): LL is local, LR is derived
    #   - An LR holon (state, civilization): LR is local, LL is derived
    #   - A UL holon (person): both LL and LR are derived
    #   - A UR holon (investigation): both LL and LR are derived

    # Which collective quadrants need derivation?
    derive_collective = []
    if primary_q in ('UL', 'UR'):
        derive_collective = ['LL', 'LR']
    elif primary_q == 'LL':
        derive_collective = ['LR']
    elif primary_q == 'LR':
        derive_collective = ['LL']

    # Walk up the canonical parent chain to resolve derived quadrants
    visited = set()
    current_id = holon.canonical_parent

    for q_name in ('LL', 'LR'):
        if q_name in derive_collective:
            # Mark as derived — we'll find the nearest ancestor that owns it locally
            result.quadrants[q_name] = QuadrantPlacement(
                quadrant=q_name, origin='derived',
                path=self_path / q_name,  # fallback path
                source_holon_id=holon.holon_id,
                source_holon_name=holon.name,
            )

    # Walk up to resolve derived quadrant sources
    walk_id = holon.canonical_parent
    while walk_id and walk_id not in visited:
        visited.add(walk_id)
        ancestor = find_holon_by_id(walk_id)
        if not ancestor:
            break
        ancestor_tp = type_placement(ancestor.holon_type)
        ancestor_q = ancestor_tp.get("quadrant", "LR")

        for q_name in derive_collective:
            info = result.quadrants.get(q_name)
            if info and info.origin == 'derived' and info.source_holon_id == holon.holon_id:
                # Still using self as source — check if this ancestor owns this quadrant
                if ancestor_q == q_name:
                    info.source_holon_id = ancestor.holon_id
                    info.source_holon_name = ancestor.name
                    info.path = ancestor.path / q_name
                    # Found source, no need to walk further for this quadrant
                elif ancestor_q in ('UL', 'UR') and q_name in ('LL', 'LR'):
                    # UL/UR ancestors still have LL/LR as local (they ARE the substrate)
                    # Keep walking up
                    pass
                elif tp.get("special") == "root":
                    # Root ancestor — all quadrants are local there
                    info.source_holon_id = ancestor.holon_id
                    info.source_holon_name = ancestor.name
                    info.path = ancestor.path / q_name

        walk_id = ancestor.canonical_parent

    # Ensure LL/LR are filled for derived cases even if no ancestor was found
    for q_name in ('LL', 'LR'):
        if q_name not in result.quadrants:
            result.quadrants[q_name] = QuadrantPlacement(
                quadrant=q_name, origin='local',
                path=self_path / q_name,
                source_holon_id=holon.holon_id,
                source_holon_name=holon.name,
            )
        elif q_name not in derive_collective and q_name not in result.quadrants:
            result.quadrants[q_name] = QuadrantPlacement(
                quadrant=q_name, origin='local',
                path=self_path / q_name,
                source_holon_id=holon.holon_id,
                source_holon_name=holon.name,
            )

    return result
