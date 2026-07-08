"""witness.py — Witness Integration Layer.

Integrates the Cosmology witness (law_of_one_cosmology.json) and any future witnesses
into the CLI. Per 08.8.13 §4.3 (Upgrade 3), this module provides functions to query the
witness's stages, primal distortions, density progression, etc., and cross-reference
the witness with the ontology.

The Cosmology witness is a WITNESS (per Grounding Rule 3, Epistemology doc 1) — it
corroborates the ontology but is not its source. The ontology is derived from the
trusted anchor (the lesser-cycle metabolism, Doc 02.1).

Usage:
    from lib.witness import WitnessIntegration
    wi = WitnessIntegration()
    stages = wi.get_creative_sequence()
    distortion = wi.get_primal_distortion("first")
    mapping = wi.map_stage_to_octave(4)  # stage 4 (Light) -> Octave N-1
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional


# Default witness path (relative to repo root) — per 08.8.41, the canonical location
DEFAULT_WITNESS_PATH = "_THEORY/03_Witnesses/01_law_of_one/_raw/cosmology.json"


class WitnessIntegration:
    """Integration layer for the Cosmology witness and future witnesses.
    
    Per 08.8.13 §4.3, this module enables the CLI to reference the witness's stages,
    primal distortions, density progression, etc. It cross-references the witness with
    the ontology (e.g., mapping stage 5 to Gross.D1 per 08.8.10).
    """
    
    def __init__(self, witness_path: Optional[str] = None, repo_root: Optional[str] = None):
        """Initialize the witness integration.
        
        Args:
            witness_path: Path to the witness JSON file (default: auto-detect)
            repo_root: Path to the repo root (default: auto-detect)
        """
        if repo_root is None:
            # Auto-detect: walk up from this file to find the repo root
            current = Path(__file__).resolve().parent
            while current.parent != current:
                if (current / "AGENTS.md").exists():
                    repo_root = str(current)
                    break
                current = current.parent
            if repo_root is None:
                # AGENTS.md walk-up failed (unexpected); fall back to the
                # structural relation of this file: lib/witness.py is two
                # levels under the repo root (_INSTRUMENTS/lib/witness.py).
                repo_root = str(Path(__file__).resolve().parent.parent.parent)
        
        self.repo_root = repo_root
        self.witness_path = witness_path or str(Path(repo_root) / DEFAULT_WITNESS_PATH)
        self._witness_data = None
    
    @property
    def witness_data(self) -> dict:
        """Load and cache the witness data."""
        if self._witness_data is None:
            path = Path(self.witness_path)
            if not path.exists():
                # Fallback: try the canonical location relative to repo_root,
                # then relative to the process CWD.
                fallbacks = [
                    Path(self.repo_root) / DEFAULT_WITNESS_PATH,
                    Path(DEFAULT_WITNESS_PATH),
                ]
                for fb in fallbacks:
                    if fb.exists():
                        path = fb
                        break
            
            if not path.exists():
                raise FileNotFoundError(f"Witness file not found: {self.witness_path}")
            
            with open(path) as f:
                self._witness_data = json.load(f)
        
        return self._witness_data
    
    def get_creative_sequence(self) -> list[dict]:
        """Get the 6-stage creative sequence from the witness.
        
        Per law_of_one_cosmology.json §creative_process.sequence:
          1. Infinity
          2. Awareness (Free Will)
          3. Logos (Love)
          4. Light
          5. Dimensions and Universes
          6. Co-Creators
        
        Returns:
            List of dicts, each with 'stage', 'description', 'mechanism'/'characteristics'/'function'
        """
        return self.witness_data.get("creative_process", {}).get("sequence", [])
    
    def get_primal_distortions(self) -> dict:
        """Get the Three Primal Distortions from the witness.
        
        Returns:
            Dict with 'first_distortion', 'second_distortion', 'third_distortion'
        """
        return self.witness_data.get("creative_process", {}).get("primal_distortions", {})
    
    def get_primal_distortion(self, which: str) -> dict:
        """Get a specific Primal Distortion.
        
        Args:
            which: 'first', 'second', or 'third'
            
        Returns:
            Dict with 'name', 'nature', 'function'
        """
        key = f"{which}_distortion"
        return self.witness_data.get("creative_process", {}).get("primal_distortions", {}).get(key, {})
    
    def get_density_progression(self) -> dict:
        """Get the 8-density evolutionary progression from the witness.
        
        Returns:
            Dict mapping density names to descriptions
        """
        return self.witness_data.get("densities_and_evolution", {}).get("evolutionary_progression", {})
    
    def get_key_concepts(self) -> list[str]:
        """Get the key concepts from the witness."""
        return self.witness_data.get("key_concepts", [])
    
    def map_stage_to_octave(self, stage_num: int) -> dict:
        """Map a Cosmology witness stage to the holonic octave architecture.
        
        Per 08.8.10 §2.5 (the corrected mapping):
          Stage 1 (Infinity) -> pre-N-3 (unmodelable Absolute)
          Stage 2 (Awareness / Free Will) -> Octave N-3 (Free-Will-establishing)
          Stage 3 (Logos / Love) -> Octave N-2 (Love-establishing)
          Stage 4 (Light) -> Octave N-1 (Light-establishing)
          Stage 5 (Dimensions and Universes) -> Octave N, D1 (the Big Bang)
          Stage 6 (Co-Creators) -> Octave N, D3 (the density of choice)
        
        Args:
            stage_num: The stage number (1-6)
            
        Returns:
            Dict with 'stage', 'octave', 'density', 'what_happens'
        """
        mapping = {
            1: {
                "stage": "Infinity",
                "octave": "pre-N-3 (unmodelable Absolute)",
                "density": None,
                "what_happens": "The ground — not modeled (Grounding Rule 5). The unmanifest source.",
            },
            2: {
                "stage": "Awareness (Free Will)",
                "octave": "N-3",
                "density": "D1-D7 (full developmental arc)",
                "what_happens": "Free Will established as a Law through the complete D1->D7 arc of Octave N-3.",
            },
            3: {
                "stage": "Logos (Love)",
                "octave": "N-2",
                "density": "D1-D7",
                "what_happens": "Love established as a Law (the Logos-focusing principle) through the complete arc of N-2.",
            },
            4: {
                "stage": "Light",
                "octave": "N-1",
                "density": "D1-D7",
                "what_happens": "Light established as a Law (the building-block-of-matter principle) through the complete arc of N-1. The D7 harvest IS the Big Bang.",
            },
            5: {
                "stage": "Dimensions and Universes",
                "octave": "N (ours, Gross)",
                "density": "D1 (the Big Bang)",
                "what_happens": "Light condenses into physical spacetime — the first moment of Octave N. The Quantum-Realm emerges (Light made physical).",
            },
            6: {
                "stage": "Co-Creators",
                "octave": "N (ours, Gross)",
                "density": "D3 (the density of choice)",
                "what_happens": "Self-conscious sub-Logoi emerge; the Choice begins. This is where we are now.",
            },
        }
        return mapping.get(stage_num, {"error": f"Unknown stage {stage_num}"})
    
    def get_stage_description(self, stage_num: int) -> dict:
        """Get the witness's description of a specific stage.
        
        Args:
            stage_num: The stage number (1-6)
            
        Returns:
            The stage dict from the witness's creative_sequence
        """
        stages = self.get_creative_sequence()
        if 1 <= stage_num <= len(stages):
            return stages[stage_num - 1]
        return {"error": f"Stage {stage_num} not found"}
    
    def cross_reference_stage_with_ontology(self, stage_num: int) -> dict:
        """Cross-reference a witness stage with the ontology.
        
        Combines the witness's description with the ontology's mapping.
        
        Args:
            stage_num: The stage number (1-6)
            
        Returns:
            Dict combining witness description + ontology mapping
        """
        witness_desc = self.get_stage_description(stage_num)
        ontology_map = self.map_stage_to_octave(stage_num)
        
        return {
            "stage_number": stage_num,
            "witness_description": witness_desc,
            "ontology_mapping": ontology_map,
        }
    
    def get_fundamental_principles(self) -> dict:
        """Get the fundamental principles from the witness."""
        return self.witness_data.get("fundamental_principles", {})
    
    def get_hierarchical_organization(self) -> dict:
        """Get the hierarchical organization (Logos, Sub-Logos, Sub-Sub-Logos) from the witness."""
        return self.witness_data.get("hierarchical_organization", {})
    
    def get_time_and_space(self) -> dict:
        """Get the time/space framework from the witness."""
        return self.witness_data.get("time_and_space", {})
    
    def get_polarity(self) -> dict:
        """Get the polarity framework from the witness."""
        return self.witness_data.get("polarity", {})
    
    def get_galactic_organization(self) -> dict:
        """Get the galactic organization from the witness."""
        return self.witness_data.get("galactic_organization", {})
    
    def get_archetypical_mind(self) -> dict:
        """Get the archetypical mind framework from the witness."""
        return self.witness_data.get("archetypical_mind", {})
    
    def summary(self) -> dict:
        """Get a summary of the witness for CLI display."""
        return {
            "concept": self.witness_data.get("concept", {}),
            "creative_sequence_stages": len(self.get_creative_sequence()),
            "primal_distortions": list(self.get_primal_distortions().keys()),
            "density_count": len(self.get_density_progression()),
            "key_concept_count": len(self.get_key_concepts()),
            "witness_path": self.witness_path,
        }
    
    def format_summary(self) -> str:
        """Format the witness summary as a human-readable string."""
        s = self.summary()
        lines = [
            f"Cosmology Witness Summary",
            f"  Source: {s['witness_path']}",
            f"  Concept: {s['concept'].get('name', '?')} — {s['concept'].get('category', '?')}",
            f"  Creative sequence: {s['creative_sequence_stages']} stages",
            f"  Primal distortions: {', '.join(s['primal_distortions'])}",
            f"  Density progression: {s['density_count']} densities",
            f"  Key concepts: {s['key_concept_count']} concepts",
            "",
            "Stage -> Octave mapping (per 08.8.10):",
        ]
        for stage_num in range(1, 7):
            xref = self.cross_reference_stage_with_ontology(stage_num)
            w = xref["witness_description"]
            o = xref["ontology_mapping"]
            lines.append(f"  Stage {stage_num} ({w.get('stage', '?')}):")
            lines.append(f"    Witness: {w.get('description', '?')[:100]}...")
            lines.append(f"    Ontology: Octave {o.get('octave', '?')}, Density {o.get('density', 'N/A')}")
            lines.append(f"    What happens: {o.get('what_happens', '?')[:100]}...")
        return "\n".join(lines)
