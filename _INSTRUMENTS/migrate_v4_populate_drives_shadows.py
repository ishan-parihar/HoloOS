#!/usr/bin/env python3
"""Migrate v4.0+ fields: populate drives, shadows, metabolic & evolutionary dynamics.

Populates undetermined drives_and_shadows, metabolic_dynamics, and
evolutionary_dynamics blocks with holon-type-specific heuristics.

Design principles:
  - Values are determined by holon_type (25+ types) — not random, not uniform
  - Only undetermined/empty/zero fields are updated (preserving existing work)
  - Shadows are realistic (not just empty lists)
  - Metabolic states reflect the holon's scale and nature
  - Evolutionary dynamics align with the holon's developmental trajectory

Usage:
  python3 _INSTRUMENTS/migrate_v4_populate_drives_shadows.py [--dry-run]
  python3 _INSTRUMENTS/migrate_v4_populate_drives_shadows.py --dry-run -v
"""

import sys
import json
from pathlib import Path
from datetime import datetime, timezone

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "_INSTRUMENTS"))

import yaml


# ═══════════════════════════════════════════════════════════════════
# TYPE-SPECIFIC HEURISTICS
# ═══════════════════════════════════════════════════════════════════

# Each entry maps a holon_type to a dict of heuristic values.
# Setting None means "skip this field" (leave as-is).
# Values defined here are only applied when the field is
# undetermined/empty/zero.

Heuristics = dict  # shorthand


# ─── PRIMARY VECTOR (drives.primary_vector) ────────────────────
# agency: self-assertion, control, boundary
# communion: participation, belonging, connection
# eros: creative expression, reaching out, desire
# agape: transcendent service, compassion, surrender

PRIMARY_VECTOR = {
    # Physical/natural — fundamental interaction & coherence
    "universe": "communion",
    "galaxy_cluster": "communion",
    "galaxy": "communion",
    "stellar_structure": "communion",
    "stellar_system": "communion",
    "planetary_system": "communion",
    "planet": "agape",
    "biosphere": "agape",
    "ecosystem": "agape",
    "population": "eros",
    "multicellular_organism": "eros",
    "eukaryotic_cell": "eros",
    "prokaryotic_cell": "communion",
    "atom": "communion",
    "molecule": "communion",
    "sub_atomic_particle": "communion",
    "organic_chemistry": "eros",
    # Social/political
    "civilization_bloc": "eros",
    "civilization": "eros",
    "state": "agency",
    "city": "eros",
    "village": "communion",
    "foraging_band": "communion",
    "tribe": "communion",
    "chiefdom": "agency",
    "empire": "agency",
    "nation_state": "agency",
    "ancient_empire": "agency",
    "city_state": "eros",
    # Organizational
    "network": "communion",
    "inter_govt_org": "communion",
    "trans_national": "agency",
    "organization": "agency",
    # Cultural/ideological
    "religion": "agape",
    "ideology": "agency",
    "cross_domain_pattern": "agape",
    "concept": "communion",
    "technology": "agency",
    "legal_document": "agency",
    "religious_figure": "agape",
    "artistic_movement": "eros",
    "philosophical_system": "agape",
    # Individual
    "person": "eros",
    # Special
    "theater": "eros",
    "cross_domain_pattern": "agape",
}


# ─── MOMENTUM (drives.momentum) ────────────────────────────────
# accelerating, fast, steady, stagnant, erratic

MOMENTUM = {
    "universe": "steady",
    "galaxy_cluster": "steady",
    "galaxy": "steady",
    "stellar_structure": "steady",
    "stellar_system": "steady",
    "planetary_system": "steady",
    "planet": "steady",
    "biosphere": "steady",
    "ecosystem": "steady",
    "population": "fast",
    "multicellular_organism": "steady",
    "eukaryotic_cell": "steady",
    "prokaryotic_cell": "steady",
    "atom": "steady",
    "molecule": "steady",
    "sub_atomic_particle": "steady",
    "organic_chemistry": "fast",
    "civilization_bloc": "accelerating",
    "civilization": "fast",
    "state": "stagnant",
    "city": "fast",
    "village": "stagnant",
    "foraging_band": "steady",
    "tribe": "stagnant",
    "chiefdom": "fast",
    "empire": "fast",
    "nation_state": "steady",
    "ancient_empire": "stagnant",
    "city_state": "fast",
    "network": "accelerating",
    "inter_govt_org": "stagnant",
    "trans_national": "accelerating",
    "organization": "fast",
    "religion": "steady",
    "ideology": "accelerating",
    "cross_domain_pattern": "steady",
    "concept": "steady",
    "technology": "accelerating",
    "legal_document": "steady",
    "religious_figure": "fast",
    "artistic_movement": "fast",
    "philosophical_system": "steady",
    "person": "fast",
    "theater": "erratic",
}


# ─── INERTIA (drives.inertia) ──────────────────────────────────
# high, medium, low

INERTIA = {
    "universe": "low",
    "galaxy_cluster": "low",
    "galaxy": "low",
    "stellar_structure": "low",
    "stellar_system": "low",
    "planetary_system": "low",
    "planet": "medium",
    "biosphere": "medium",
    "ecosystem": "medium",
    "population": "low",
    "multicellular_organism": "medium",
    "eukaryotic_cell": "low",
    "prokaryotic_cell": "low",
    "atom": "low",
    "molecule": "low",
    "sub_atomic_particle": "low",
    "organic_chemistry": "low",
    "civilization_bloc": "high",
    "civilization": "high",
    "state": "high",
    "city": "medium",
    "village": "high",
    "foraging_band": "low",
    "tribe": "high",
    "chiefdom": "medium",
    "empire": "medium",
    "nation_state": "high",
    "ancient_empire": "high",
    "city_state": "medium",
    "network": "low",
    "inter_govt_org": "high",
    "trans_national": "low",
    "organization": "medium",
    "religion": "high",
    "ideology": "medium",
    "cross_domain_pattern": "low",
    "concept": "low",
    "technology": "low",
    "legal_document": "high",
    "religious_figure": "medium",
    "artistic_movement": "low",
    "philosophical_system": "low",
    "person": "medium",
    "theater": "medium",
}


# ─── EROS-AGAPE BALANCE (drives.eros_agape_balance) ────────────
# 0.0 = pure eros (reaching, desiring, creating)
# 1.0 = pure agape (transcendent love, service, surrender)

EROS_AGAPE = {
    "universe": 0.6,
    "galaxy_cluster": 0.5,
    "galaxy": 0.5,
    "stellar_structure": 0.5,
    "stellar_system": 0.5,
    "planetary_system": 0.5,
    "planet": 0.7,
    "biosphere": 0.7,
    "ecosystem": 0.6,
    "population": 0.5,
    "multicellular_organism": 0.5,
    "eukaryotic_cell": 0.5,
    "prokaryotic_cell": 0.5,
    "atom": 0.5,
    "molecule": 0.5,
    "sub_atomic_particle": 0.5,
    "organic_chemistry": 0.4,
    "civilization_bloc": 0.4,
    "civilization": 0.4,
    "state": 0.3,
    "city": 0.4,
    "village": 0.6,
    "foraging_band": 0.5,
    "tribe": 0.6,
    "chiefdom": 0.3,
    "empire": 0.2,
    "nation_state": 0.3,
    "ancient_empire": 0.2,
    "city_state": 0.4,
    "network": 0.6,
    "inter_govt_org": 0.7,
    "trans_national": 0.4,
    "organization": 0.4,
    "religion": 0.8,
    "ideology": 0.4,
    "cross_domain_pattern": 0.7,
    "concept": 0.6,
    "technology": 0.3,
    "legal_document": 0.4,
    "religious_figure": 0.8,
    "artistic_movement": 0.3,
    "philosophical_system": 0.7,
    "person": 0.4,
    "theater": 0.3,
}


# ─── AGENCY-COMMUNION BALANCE (drives.agency_communion_balance) ─
# 0.0 = pure agency (self-assertion, independence)
# 1.0 = pure communion (participation, belonging)

AGENCY_COMMUNION = {
    "universe": 0.7,
    "galaxy_cluster": 0.6,
    "galaxy": 0.6,
    "stellar_structure": 0.5,
    "stellar_system": 0.6,
    "planetary_system": 0.6,
    "planet": 0.7,
    "biosphere": 0.8,
    "ecosystem": 0.7,
    "population": 0.6,
    "multicellular_organism": 0.6,
    "eukaryotic_cell": 0.5,
    "prokaryotic_cell": 0.5,
    "atom": 0.5,
    "molecule": 0.5,
    "sub_atomic_particle": 0.5,
    "organic_chemistry": 0.5,
    "civilization_bloc": 0.5,
    "civilization": 0.5,
    "state": 0.3,
    "city": 0.4,
    "village": 0.7,
    "foraging_band": 0.6,
    "tribe": 0.8,
    "chiefdom": 0.3,
    "empire": 0.2,
    "nation_state": 0.3,
    "ancient_empire": 0.2,
    "city_state": 0.4,
    "network": 0.8,
    "inter_govt_org": 0.8,
    "trans_national": 0.4,
    "organization": 0.3,
    "religion": 0.8,
    "ideology": 0.4,
    "cross_domain_pattern": 0.7,
    "concept": 0.6,
    "technology": 0.2,
    "legal_document": 0.3,
    "religious_figure": 0.6,
    "artistic_movement": 0.5,
    "philosophical_system": 0.7,
    "person": 0.3,
    "theater": 0.4,
}


# ─── DISTORTION FACTORS (drives.distortion_factors) ──────────

DISTORTION_FACTORS = {
    "universe": [],
    "galaxy_cluster": ["gravitational_lensing", "dark_matter_anomaly"],
    "galaxy": ["rotational_anomaly", "galactic_cannibalism"],
    "stellar_structure": ["plasma_instability", "magnetic_reconnection"],
    "stellar_system": ["orbital_resonance_drift", "perturbation_cascades"],
    "planetary_system": ["orbital_decay", "tidal_locking_drift"],
    "planet": ["geological_stasis", "atmospheric_escape"],
    "biosphere": ["extinction_cascade", "trophic_collapse"],
    "ecosystem": ["invasive_feedback_loop", "nutrient_cycle_disruption"],
    "population": ["genetic_bottleneck", "reproductive_suppression"],
    "multicellular_organism": ["homeostatic_drift", "cellular_senescence"],
    "eukaryotic_cell": ["mitochondrial_dysfunction", "replicative_senescence"],
    "prokaryotic_cell": ["mutation_meltdown", "plasmid_transfer_chaos"],
    "atom": [],
    "molecule": [],
    "sub_atomic_particle": ["quantum_decoherence"],
    "organic_chemistry": ["racemic_crystallization", "autocatalytic_runaway"],
    "civilization_bloc": ["hegemonic_overreach", "civilizational_rigidity"],
    "civilization": ["bureaucratic_sclerosis", "cultural_narcissism"],
    "state": ["institutional_capture", "power_concentration"],
    "city": ["infrastructure_overload", "segregation_reinforcement"],
    "village": ["economic_isolation", "cultural_erosion"],
    "foraging_band": ["resource_depletion_cycle", "social_fragmentation"],
    "tribe": ["honor_escalation", "xenophobic_closure"],
    "chiefdom": ["succession_crisis", "redistribution_capture"],
    "empire": ["overextension_syndrome", "center_periphery_exploitation"],
    "nation_state": ["bureaucratic_inertia", "nationalism_distortion"],
    "ancient_empire": ["imperial_overstretch", "legitimacy_decay"],
    "city_state": ["mercantile_capture", "oligarchic_entrenchment"],
    "network": ["information_cascade", "echo_chamber_reinforcement"],
    "inter_govt_org": ["consensus_paralysis", "mandate_drift"],
    "trans_national": ["regulatory_arbitrage", "cultural_homogenization"],
    "organization": ["mission_drift", "hierarchical_distortion"],
    "religion": ["dogmatic_fixation", "ritual_hollowing"],
    "ideology": ["doctrinal_rigidity", "utopian_bypass"],
    "cross_domain_pattern": ["pattern_reification", "context_collapse"],
    "concept": ["concept_reification", "semantic_drift"],
    "technology": ["lock_in_trap", "unintended_consequence_cascade"],
    "legal_document": ["interpretation_drift", "originalism_paradox"],
    "religious_figure": ["charisma_routinization", "projection_magnet"],
    "artistic_movement": ["avant_garde_ossification", "commercial_cooptation"],
    "philosophical_system": ["scholastic_fixation", "paradigm_lock"],
    "person": ["ego_defensiveness", "cognitive_dissonance_aversion"],
    "theater": ["escalation_trap", "catharsis_avoidance"],
}


# ═══════════════════════════════════════════════════════════════════
# SHADOW HEURISTICS
# ═══════════════════════════════════════════════════════════════════

# submergent_structural_fractures: historical/structural wounds that
#   the holon has repressed or integrated poorly

FRACTURES = {
    "universe": [],
    "galaxy_cluster": [],
    "galaxy": [],
    "stellar_structure": [],
    "stellar_system": [],
    "planetary_system": [],
    "planet": [],
    "biosphere": [
        "mass_extinction_memory",
        "oxygenation_trauma",
    ],
    "ecosystem": [
        "keystone_collapse",
        "edge_fragmentation",
    ],
    "population": [
        "founder_effect_bottleneck",
        "inbreeding_depression",
    ],
    "multicellular_organism": [],
    "eukaryotic_cell": [],
    "prokaryotic_cell": [],
    "atom": [],
    "molecule": [],
    "sub_atomic_particle": [],
    "organic_chemistry": [],
    "civilization_bloc": [
        "civilizational_trauma",
        "imperial_fracture",
    ],
    "civilization": [
        "historical_injustice_legacy",
        "collective_trauma_repression",
    ],
    "state": [
        "founding_violence",
        "unresolved_civil_conflict",
    ],
    "city": [
        "infrastructure_injustice",
        "segregation_legacy",
    ],
    "village": [
        "land_dispossession",
        "intergenerational_poverty",
    ],
    "foraging_band": [
        "territorial_displacement_memory",
        "resource_scarcity_trauma",
    ],
    "tribe": [
        "intertribal_feud_legacy",
        "blood_guilt_cycle",
    ],
    "chiefdom": [
        "succession_violence",
        "lineage_splitting",
    ],
    "empire": [
        "conquest_trauma",
        "center_periphery_wound",
    ],
    "nation_state": [
        "national_founding_trauma",
        "unresolved_regional_divide",
    ],
    "ancient_empire": [
        "collapse_trauma",
        "civilizational_amnesia",
    ],
    "city_state": [
        "oligarchic_fracture",
        "class_warfare_legacy",
    ],
    "network": [
        "trust_erosion",
        "fragmentation_trauma",
    ],
    "inter_govt_org": [
        "collective_action_failure",
        "mandate_betrayal",
    ],
    "trans_national": [
        "rootlessness_anxiety",
        "cultural_erasure",
    ],
    "organization": [
        "founding_scandal",
        "restructuring_trauma",
    ],
    "religion": [
        "schism_wound",
        "sacred_violation",
    ],
    "ideology": [
        "historical_betrayal",
        "purge_trauma",
    ],
    "cross_domain_pattern": [],
    "concept": [],
    "technology": [
        "existential_risk_legacy",
        "unintended_harm_memory",
    ],
    "legal_document": [
        "interpretation_conflict_legacy",
        "enforcement_failure",
    ],
    "religious_figure": [
        "persecution_trauma",
        "projection_burden",
    ],
    "artistic_movement": [
        "suppression_memory",
        "avant_garde_rejection",
    ],
    "philosophical_system": [
        "refutation_wound",
        "cooptation_legacy",
    ],
    "person": [
        "attachment_wound",
        "developmental_arrest",
    ],
    "theater": [
        "conflict_crystallization",
        "unresolved_stalemate",
    ],
}


# emergent_potential_horizon: golden shadow — blocked higher capacities

GOLDEN_HORIZON = {
    "universe": [],
    "galaxy_cluster": [],
    "galaxy": [],
    "stellar_structure": [],
    "stellar_system": [],
    "planetary_system": [],
    "planet": [],
    "biosphere": [
        "symbiotic_consciousness",
        "planetary_self_regulation",
    ],
    "ecosystem": [
        "adaptive_resilience",
        "cross_species_cooperation",
    ],
    "population": [
        "collective_intelligence",
        "adaptive_plasticity",
    ],
    "multicellular_organism": [],
    "eukaryotic_cell": [],
    "prokaryotic_cell": [],
    "atom": [],
    "molecule": [],
    "sub_atomic_particle": [],
    "organic_chemistry": [],
    "civilization_bloc": [
        "planetary_citizenship",
        "post_scarcity_organization",
    ],
    "civilization": [
        "integral_governance",
        "collective_wisdom_capacity",
    ],
    "state": [
        "participatory_governance",
        "distributed_sovereignty",
    ],
    "city": [
        "regenerative_urbanism",
        "cosmopolitan_inclusion",
    ],
    "village": [
        "self_sufficient_resilience",
        "bioregional_stewardship",
    ],
    "foraging_band": [],
    "tribe": [
        "cross_tribal_solidarity",
        "ecological_wisdom",
    ],
    "chiefdom": [
        "distributed_leadership",
        "participatory_decision_making",
    ],
    "empire": [
        "pluralistic_federation",
        "cosmopolitan_harmony",
    ],
    "nation_state": [
        "transnational_cooperation",
        "multilateral_governance",
    ],
    "ancient_empire": [],
    "city_state": [
        "direct_democracy",
        "civic_virtue",
    ],
    "network": [
        "collective_intelligence",
        "decentralized_coordination",
    ],
    "inter_govt_org": [
        "global_governance",
        "planetary_stewardship",
    ],
    "trans_national": [
        "cosmopolitan_identity",
        "global_citizenship",
    ],
    "organization": [
        "steward_leadership",
        "regenerative_operation",
    ],
    "religion": [
        "universal_compassion",
        "mystical_unity_consciousness",
    ],
    "ideology": [
        "integrative_synthesis",
        "dialogical_openness",
    ],
    "cross_domain_pattern": [
        "meta_integration",
        "universal_pattern_recognition",
    ],
    "concept": [
        "paradigm_transcendence",
        "aperspectival_awareness",
    ],
    "technology": [
        "wisdom_aligned_innovation",
        "regenerative_design",
    ],
    "legal_document": [
        "living_interpretation",
        "equitable_evolution",
    ],
    "religious_figure": [
        "collective_awakening",
        "egoless_agency",
    ],
    "artistic_movement": [
        "transformative_culture",
        "participatory_aesthetics",
    ],
    "philosophical_system": [
        "integral_meta_paradigm",
        "dialectical_transcendence",
    ],
    "person": [
        "self_actualization",
        "authentic_expression",
    ],
    "theater": [
        "creative_resolution",
        "transformative_catharsis",
    ],
}


# substitute_transcendence_mechanisms: Atman-project patterns —
#   substitute gratifications for genuine transcendence

SUBSTITUTE_TRANSCENDENCE = {
    "universe": [],
    "galaxy_cluster": [],
    "galaxy": [],
    "stellar_structure": [],
    "stellar_system": [],
    "planetary_system": [],
    "planet": [],
    "biosphere": [],
    "ecosystem": [],
    "population": [],
    "multicellular_organism": [],
    "eukaryotic_cell": [],
    "prokaryotic_cell": [],
    "atom": [],
    "molecule": [],
    "sub_atomic_particle": [],
    "organic_chemistry": [],
    "civilization_bloc": [
        "technocratic_salvation",
        "cultural_hegemony_as_meaning",
    ],
    "civilization": [
        "economic_growth_as_progress",
        "technological_messianism",
    ],
    "state": [
        "national_grandeur_as_transcendence",
        "bureaucratic_perfectionism",
    ],
    "city": [
        "consumer_paradise_myth",
        "architectural_monumentalism",
    ],
    "village": [
        "traditionalist_idealization",
        "autarkic_isolation",
    ],
    "foraging_band": [],
    "tribe": [
        "ancestor_worship_as_bypass",
        "ritual_performance_substitute",
    ],
    "chiefdom": [
        "chiefly_potlatch_as_transcendence",
        "lineage_mystique",
    ],
    "empire": [
        "imperial_mission_civilisatrice",
        "universal_monarchy_myth",
    ],
    "nation_state": [
        "national_exceptionalism",
        "military_prowess_as_virtue",
    ],
    "ancient_empire": [
        "divine_kingship",
        "monumental_immortality",
    ],
    "city_state": [
        "civic_glory_as_transcendence",
        "oligarchic_refinement",
    ],
    "network": [
        "digital_connection_as_communion",
        "information_accumulation_as_wisdom",
    ],
    "inter_govt_org": [
        "process_perfectionism",
        "consensus_as_truth",
    ],
    "trans_national": [
        "market_freedom_as_liberation",
        "cosmopolitan_detachment",
    ],
    "organization": [
        "growth_as_purpose",
        "efficiency_obsession",
    ],
    "religion": [
        "dogma_as_truth",
        "spiritual_materialism",
        "ritual_as_transformation",
    ],
    "ideology": [
        "utopian_final_solution",
        "ideological_purity_as_salvation",
    ],
    "cross_domain_pattern": [
        "pattern_fetishism",
        "abstraction_escapism",
    ],
    "concept": [
        "intellectualization_defense",
        "system_building_as_awakening",
    ],
    "technology": [
        "solutionism_delusion",
        "efficiency_as_good",
    ],
    "legal_document": [
        "legalism_as_justice",
        "proceduralism_as_morality",
    ],
    "religious_figure": [
        "spiritual_celebrity",
        "guru_idealization",
    ],
    "artistic_movement": [
        "art_for_arts_sake_escapism",
        "provocation_as_liberation",
    ],
    "philosophical_system": [
        "abstraction_as_transcendence",
        "rationalism_as_enlightenment",
    ],
    "person": [
        "material_success_as_fulfillment",
        "relationship_as_completion",
        "achievement_as_worth",
    ],
    "theater": [
        "drama_as_substitute_for_resolution",
        "conflict_reenactment_as_catharsis",
    ],
}


# actualization_resistance: Jonah Complex patterns — resisting
#   genuine growth toward higher stages

ACTUALIZATION_RESISTANCE = {
    "universe": [],
    "galaxy_cluster": [],
    "galaxy": [],
    "stellar_structure": [],
    "stellar_system": [],
    "planetary_system": [],
    "planet": [],
    "biosphere": [],
    "ecosystem": [],
    "population": [],
    "multicellular_organism": [],
    "eukaryotic_cell": [],
    "prokaryotic_cell": [],
    "atom": [],
    "molecule": [],
    "sub_atomic_particle": [],
    "organic_chemistry": [],
    "civilization_bloc": [
        "fear_of_complexity_collapse",
        "attachment_to_sovereignty",
    ],
    "civilization": [
        "resistance_to_post_national_identity",
        "fear_of_civilizational_decline",
    ],
    "state": [
        "sovereignty_defensiveness",
        "resistance_to_distributed_governance",
    ],
    "city": [
        "fear_of_cosmopolitan_loss",
        "resistance_to_demographic_change",
    ],
    "village": [
        "fear_of_outside_contamination",
        "resistance_to_change",
    ],
    "foraging_band": [],
    "tribe": [
        "xenophobic_resistance",
        "tradition_boundedness",
    ],
    "chiefdom": [
        "power_hoarding_resistance",
        "status_quo_defense",
    ],
    "empire": [
        "resistance_to_decolonization",
        "superiority_defense",
    ],
    "nation_state": [
        "resistance_to_supranational_authority",
        "national_identity_defensiveness",
    ],
    "ancient_empire": [],
    "city_state": [
        "autonomy_defensiveness",
        "elite_capture_resistance",
    ],
    "network": [
        "resistance_to_formalization",
        "anonymity_as_avoidance",
    ],
    "inter_govt_org": [
        "resistance_to_structural_reform",
        "veto_player_paralysis",
    ],
    "trans_national": [
        "resistance_to_accountability",
        "rootlessness_avoidance",
    ],
    "organization": [
        "resistance_to_organizational_learning",
        "hierarchical_defense",
    ],
    "religion": [
        "revelation_closure",
        "resistance_to_paradigm_evolution",
        "fear_of_sacred_profanity",
    ],
    "ideology": [
        "resistance_to_falsification",
        "cognitive_closure_rigidity",
    ],
    "cross_domain_pattern": [
        "pattern_reification_defense",
    ],
    "concept": [
        "concept_attachment",
        "abstraction_seduction",
    ],
    "technology": [
        "resistance_to_appropriate_technology",
        "path_dependency_lock",
    ],
    "legal_document": [
        "originalist_resistance",
        "precedent_rigidity",
    ],
    "religious_figure": [
        "resistance_to_humanization",
        "perfection_compulsion",
    ],
    "artistic_movement": [
        "resistance_to_popular_accessibility",
        "purity_defense",
    ],
    "philosophical_system": [
        "system_closure_defense",
        "resistance_to_integration",
    ],
    "person": [
        "fear_of_greatness",
        "comfort_zone_defense",
        "identity_rigidity",
    ],
    "theater": [
        "resistance_to_resolution",
        "drama_identity_attachment",
    ],
}


# projection_ecology: who gets the dark shadow (blame/scapegoating)
#   and who gets the golden shadow (idealization)

PROJECTION_DARK = {
    "universe": [],
    "galaxy_cluster": [],
    "galaxy": [],
    "stellar_structure": [],
    "stellar_system": [],
    "planetary_system": [],
    "planet": [],
    "biosphere": [],
    "ecosystem": [],
    "population": [],
    "multicellular_organism": [],
    "eukaryotic_cell": [],
    "prokaryotic_cell": [],
    "atom": [],
    "molecule": [],
    "sub_atomic_particle": [],
    "organic_chemistry": [],
    "civilization_bloc": ["rival_civilizations", "internal_other"],
    "civilization": ["neighbor_civilizations", "minority_groups", "external_threats"],
    "state": ["neighboring_states", "immigrant_populations", "internal_dissenters"],
    "city": ["suburbs", "rival_cities", "marginalized_districts"],
    "village": ["outside_world", "neighboring_villages"],
    "foraging_band": ["neighboring_bands", "predator_species"],
    "tribe": ["enemy_tribes", "outsiders"],
    "chiefdom": ["rival_chiefdoms", "lower_castes"],
    "empire": ["barbarians", "rebels", "subjugated_peoples"],
    "nation_state": ["rival_nations", "foreign_agents", "minorities"],
    "ancient_empire": ["foreign_invaders", "internal_rebels"],
    "city_state": ["rival_city_states", "tyrants"],
    "network": ["outsiders", "centralized_authorities"],
    "inter_govt_org": ["non_signatory_states", "rogue_actors"],
    "trans_national": ["nation_state_regulation", "civil_society_critics"],
    "organization": ["competitors", "regulators", "whistleblowers"],
    "religion": ["heresies", "secular_forces", "other_religions"],
    "ideology": ["opposing_ideologies", "the_unconverted"],
    "cross_domain_pattern": [],
    "concept": [],
    "technology": ["obsolete_systems", "luddites"],
    "legal_document": ["violators", "interpretive_adversaries"],
    "religious_figure": ["detractors", "institutional_authorities"],
    "artistic_movement": ["academic_traditionalists", "commercial_art"],
    "philosophical_system": ["opposing_paradigms", "anti_intellectualism"],
    "person": ["parental_figures", "authority_figures", "intimate_partners"],
    "theater": ["adversaries", "mediators", "the_audience"],
}

PROJECTION_GOLDEN = {
    "universe": [],
    "galaxy_cluster": [],
    "galaxy": [],
    "stellar_structure": [],
    "stellar_system": [],
    "planetary_system": [],
    "planet": [],
    "biosphere": [],
    "ecosystem": [],
    "population": [],
    "multicellular_organism": [],
    "eukaryotic_cell": [],
    "prokaryotic_cell": [],
    "atom": [],
    "molecule": [],
    "sub_atomic_particle": [],
    "organic_chemistry": [],
    "civilization_bloc": ["enlightened_civilizations", "utopian_future"],
    "civilization": ["idealized_ancestral_past", "advanced_civilizations"],
    "state": ["idealized_ally_nations", "future_self"],
    "city": ["global_cities", "utopian_urban_visions"],
    "village": ["ancestral_tradition", "idealized_past"],
    "foraging_band": [],
    "tribe": ["ancestral_spirits", "mythic_heroes"],
    "chiefdom": ["legendary_predecessors", "divine_ancestors"],
    "empire": ["golden_age_predecessors", "civilizing_mission"],
    "nation_state": ["founding_fathers", "national_heroes"],
    "ancient_empire": ["mythic_founders", "gods"],
    "city_state": ["founders", "patron_deities"],
    "network": ["tech_visionaries", "decentralized_future"],
    "inter_govt_org": ["enlightened_states", "future_world_order"],
    "trans_national": ["innovation_hubs", "future_citizens"],
    "organization": ["founders", "industry_leaders"],
    "religion": ["founders_prophets", "saints_adepts"],
    "ideology": ["theoretical_founders", "idealized_future_society"],
    "cross_domain_pattern": [],
    "concept": [],
    "technology": ["future_breakthroughs", "ideal_users"],
    "legal_document": ["framers", "ideal_interpreters"],
    "religious_figure": ["founder", "divine_source"],
    "artistic_movement": ["pioneers", "future_artists"],
    "philosophical_system": ["foundational_thinkers", "future_synthesizers"],
    "person": ["mentors", "role_models", "idealized_partners"],
    "theater": ["saviors", "resolvers", "idealized_mediators"],
}


# quadrant_expressions: how the shadow manifests in each quadrant

QUADRANT_EXPRESSIONS = {
    "universe": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "galaxy_cluster": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "galaxy": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "stellar_structure": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "stellar_system": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "planetary_system": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "planet": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "biosphere": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "ecosystem": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "population": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "multicellular_organism": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "eukaryotic_cell": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "prokaryotic_cell": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "atom": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "molecule": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "sub_atomic_particle": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "organic_chemistry": {"UL": "undetermined", "UR": "undetermined", "LL": "undetermined", "LR": "undetermined"},
    "civilization_bloc": {
        "UL": "collective_anxiety_about_identity_dissolution",
        "UR": "bureaucratic_overcompensation_and_surveillance",
        "LL": "cultural_supremacy_narrative_defensiveness",
        "LR": "imperial_infrastructure_overextension",
    },
    "civilization": {
        "UL": "civilizational_existential_anxiety_and_narcissism",
        "UR": "institutional_rigidity_and_control_compulsion",
        "LL": "othering_dynamics_and_cultural_superiority",
        "LR": "systemic_inequality_reinforcement_and_extractive_logics",
    },
    "state": {
        "UL": "power_anxiety_and_legitimacy_insecurity",
        "UR": "bureaucratic_proliferation_and_surveillance_expansion",
        "LL": "nationalist_defensiveness_and_identity_policing",
        "LR": "structural_inequality_and_institutional_capture",
    },
    "city": {
        "UL": "cosmopolitan_anxiety_and_belonging_crisis",
        "UR": "infrastructure_strain_and_spatial_inequality",
        "LL": "cultural_fragmentation_and_segregation_norms",
        "LR": "uneven_development_and_resource_hoarding",
    },
    "village": {
        "UL": "insular_anxiety_and_change_resistance",
        "UR": "economic_constraint_and_migration_pressure",
        "LL": "tradition_rigidity_and_gatekeeping",
        "LR": "infrastructure_scarcity_and_extractive_economy",
    },
    "foraging_band": {
        "UL": "survival_anxiety_and_nomadic_restlessness",
        "UR": "resource_tracking_compulsion",
        "LL": "tribal_othering_and_territorial_defensiveness",
        "LR": "carrying_capacity_pressure_and_seasonal_scarcity",
    },
    "tribe": {
        "UL": "honor_anxiety_and_shame_sensitivity",
        "UR": "ritual_observance_compulsion",
        "LL": "blood_guilt_cycle_and_feud_escalation",
        "LR": "territorial_defense_and_resource_competition",
    },
    "chiefdom": {
        "UL": "status_anxiety_and_lineage_legitimacy_concern",
        "UR": "redistribution_control_and_patronage_compulsion",
        "LL": "hierarchical_legitimacy_narrative_and_lineage_mystique",
        "LR": "redistribution_inefficiency_and_succession_instability",
    },
    "empire": {
        "UL": "dominance_anxiety_and_legitimacy_haunting",
        "UR": "military_overextension_and_bureaucratic_bloat",
        "LL": "civilizing_mission_narrative_and_cultural_erasure",
        "LR": "center_periphery_exploitation_and_extractive_drain",
    },
    "nation_state": {
        "UL": "sovereignty_anxiety_and_exceptionalism_defense",
        "UR": "security_state_expansion_and_bureaucratic_growth",
        "LL": "national_identity_defensiveness_and_othering_dynamics",
        "LR": "structural_debt_and_inequality_reproduction",
    },
    "ancient_empire": {
        "UL": "divine_legitimacy_anxiety",
        "UR": "monumental_overreach_and_administrative_strain",
        "LL": "imperial_cult_and_conquest_justification",
        "LR": "tribute_dependency_and_infrastructure_decay",
    },
    "city_state": {
        "UL": "civic_pride_defensiveness_and_autonomy_anxiety",
        "UR": "mercantile_competition_and_naval_buildup",
        "LL": "citizen_other_distinction_and_slave_legitimation",
        "LR": "trade_dependency_and_oligarchic_concentration",
    },
    "network": {
        "UL": "connection_addiction_and_validation_dependency",
        "UR": "information_overload_and_attention_fragmentation",
        "LL": "echo_chamber_reinforcement_and_groupthink",
        "LR": "platform_capture_and_surveillance_infrastructure",
    },
    "inter_govt_org": {
        "UL": "collective_action_anxiety_and_legitimacy_fragility",
        "UR": "process_proliferation_and_bureaucratic_inertia",
        "LL": "consensus_culture_and_conflict_avoidance",
        "LR": "mandate_drift_and_resource_inefficiency",
    },
    "trans_national": {
        "UL": "rootlessness_anxiety_and_identity_diffusion",
        "UR": "regulatory_arbitrage_and_legal_fluidity",
        "LL": "cultural_homogenization_and_local_erasure",
        "LR": "global_supply_chain_fragility_and_tax_avoidance",
    },
    "organization": {
        "UL": "performance_anxiety_and_impostor_syndrome_at_scale",
        "UR": "process_rigidity_and_innovation_stifling",
        "LL": "culture_defensiveness_and_groupthink",
        "LR": "growth_compulsion_and_resource_misallocation",
    },
    "religion": {
        "UL": "faith_doubt_anxiety_and_revelation_closure",
        "UR": "ritual_performance_compulsion_and_orthodoxy_enforcement",
        "LL": "sectarian_defensiveness_and_exclusivism",
        "LR": "institutional_capture_and_worldly_power_corruption",
    },
    "ideology": {
        "UL": "certainty_compulsion_and_doubt_suppression",
        "UR": "doctrinal_enforcement_and_purity_policing",
        "LL": "in_group_out_group_rigidification_and_othering",
        "LR": "institutional_capture_and_implementation_distortion",
    },
    "cross_domain_pattern": {
        "UL": "abstraction_trap_and_detachment_from_embodiment",
        "UR": "pattern_matching_compulsion",
        "LL": "elite_discourse_capture",
        "LR": "application_failure_and_practical_irrelevance",
    },
    "concept": {
        "UL": "certainty_trap_and_concept_reification",
        "UR": "definitional_battles_and_semantic_policing",
        "LL": "dogmatic_adherence_and_paradigm_lock",
        "LR": "practical_disconnect_and_implementation_gap",
    },
    "technology": {
        "UL": "solutionism_delusion_and_control_fantasy",
        "UR": "unintended_consequence_cascade_and_technical_debt",
        "LL": "access_inequality_and_digital_divide",
        "LR": "infrastructure_lock_in_and_planned_obsolescence",
    },
    "legal_document": {
        "UL": "legal_anxiety_and_interpretation_insecurity",
        "UR": "procedural_proliferation_and_formalism",
        "LL": "originalism_vs_living_constitution_divide",
        "LR": "enforcement_inequality_and_access_barriers",
    },
    "religious_figure": {
        "UL": "projection_burden_and_authenticity_anxiety",
        "UR": "public_performance_compulsion",
        "LL": "followership_dynamics_and_cult_potential",
        "LR": "institutional_cooptation_and_legacy_capture",
    },
    "artistic_movement": {
        "UL": "authenticity_anxiety_and_novelty_compulsion",
        "UR": "technique_obsession_and_formal_experimentation",
        "LL": "scene_politics_and_purity_defensiveness",
        "LR": "commercial_cooptation_and_institutional_capture",
    },
    "philosophical_system": {
        "UL": "certainty_compulsion_and_system_closure",
        "UR": "argumentative_rigidity_and_scholasticism",
        "LL": "school_loyalty_and_paradigm_defensiveness",
        "LR": "academic_capture_and_practical_irrelevance",
    },
    "person": {
        "UL": "ego_defensiveness_and_self_deception_patterns",
        "UR": "performance_compulsion_and_impression_management",
        "LL": "belonging_anxiety_and_social_conformity",
        "LR": "system_navigation_and_resources_anxiety",
    },
    "theater": {
        "UL": "drama_addiction_and_crisis_identity",
        "UR": "conflict_reenactment_compulsion",
        "LL": "polarization_entrenchment_and_tribe_warfare",
        "LR": "resource_depletion_in_conflict and system_destabilization",
    },
}


# ═══════════════════════════════════════════════════════════════════
# METABOLIC DYNAMICS HEURISTICS
# ═══════════════════════════════════════════════════════════════════

# conscious_will_matrix: awake, dreaming, deep_sleep, void, emerging
MATRIX_STATE = {
    "universe": "deep_sleep",
    "galaxy_cluster": "deep_sleep",
    "galaxy": "deep_sleep",
    "stellar_structure": "void",
    "stellar_system": "deep_sleep",
    "planetary_system": "deep_sleep",
    "planet": "dreaming",
    "biosphere": "dreaming",
    "ecosystem": "dreaming",
    "population": "dreaming",
    "multicellular_organism": "dreaming",
    "eukaryotic_cell": "void",
    "prokaryotic_cell": "void",
    "atom": "void",
    "molecule": "void",
    "sub_atomic_particle": "void",
    "organic_chemistry": "void",
    "civilization_bloc": "dreaming",
    "civilization": "dreaming",
    "state": "dreaming",
    "city": "dreaming",
    "village": "dreaming",
    "foraging_band": "dreaming",
    "tribe": "dreaming",
    "chiefdom": "dreaming",
    "empire": "dreaming",
    "nation_state": "dreaming",
    "ancient_empire": "deep_sleep",
    "city_state": "dreaming",
    "network": "awake",
    "inter_govt_org": "dreaming",
    "trans_national": "awake",
    "organization": "awake",
    "religion": "dreaming",
    "ideology": "awake",
    "cross_domain_pattern": "awake",
    "concept": "awake",
    "technology": "awake",
    "legal_document": "deep_sleep",
    "religious_figure": "awake",
    "artistic_movement": "awake",
    "philosophical_system": "awake",
    "person": "awake",
    "theater": "awake",
}

# latent_emergent_potential: active, dormant, emerging, blocked
POTENTIAL = {
    "universe": "dormant",
    "galaxy_cluster": "dormant",
    "galaxy": "dormant",
    "stellar_structure": "dormant",
    "stellar_system": "dormant",
    "planetary_system": "dormant",
    "planet": "active",
    "biosphere": "active",
    "ecosystem": "active",
    "population": "active",
    "multicellular_organism": "active",
    "eukaryotic_cell": "active",
    "prokaryotic_cell": "active",
    "atom": "dormant",
    "molecule": "dormant",
    "sub_atomic_particle": "dormant",
    "organic_chemistry": "emerging",
    "civilization_bloc": "emerging",
    "civilization": "active",
    "state": "blocked",
    "city": "emerging",
    "village": "blocked",
    "foraging_band": "active",
    "tribe": "blocked",
    "chiefdom": "active",
    "empire": "active",
    "nation_state": "blocked",
    "ancient_empire": "dormant",
    "city_state": "active",
    "network": "emerging",
    "inter_govt_org": "blocked",
    "trans_national": "emerging",
    "organization": "active",
    "religion": "active",
    "ideology": "active",
    "cross_domain_pattern": "emerging",
    "concept": "active",
    "technology": "emerging",
    "legal_document": "dormant",
    "religious_figure": "active",
    "artistic_movement": "emerging",
    "philosophical_system": "active",
    "person": "active",
    "theater": "active",
}

# catalyst_ingestion_rate: high, moderate, low, overwhelmed, minimal
CATALYST_RATE = {
    "universe": "minimal",
    "galaxy_cluster": "minimal",
    "galaxy": "minimal",
    "stellar_structure": "minimal",
    "stellar_system": "minimal",
    "planetary_system": "minimal",
    "planet": "low",
    "biosphere": "moderate",
    "ecosystem": "moderate",
    "population": "high",
    "multicellular_organism": "moderate",
    "eukaryotic_cell": "moderate",
    "prokaryotic_cell": "moderate",
    "atom": "minimal",
    "molecule": "minimal",
    "sub_atomic_particle": "minimal",
    "organic_chemistry": "low",
    "civilization_bloc": "high",
    "civilization": "high",
    "state": "overwhelmed",
    "city": "high",
    "village": "low",
    "foraging_band": "moderate",
    "tribe": "low",
    "chiefdom": "moderate",
    "empire": "high",
    "nation_state": "overwhelmed",
    "ancient_empire": "low",
    "city_state": "moderate",
    "network": "overwhelmed",
    "inter_govt_org": "low",
    "trans_national": "high",
    "organization": "high",
    "religion": "moderate",
    "ideology": "high",
    "cross_domain_pattern": "moderate",
    "concept": "moderate",
    "technology": "high",
    "legal_document": "low",
    "religious_figure": "high",
    "artistic_movement": "high",
    "philosophical_system": "moderate",
    "person": "high",
    "theater": "overwhelmed",
}

# processing_quality: optimal, adequate, poor, fragmented
PROCESSING_QUALITY = {
    "universe": "optimal",
    "galaxy_cluster": "adequate",
    "galaxy": "adequate",
    "stellar_structure": "optimal",
    "stellar_system": "adequate",
    "planetary_system": "adequate",
    "planet": "adequate",
    "biosphere": "optimal",
    "ecosystem": "adequate",
    "population": "fragmented",
    "multicellular_organism": "optimal",
    "eukaryotic_cell": "adequate",
    "prokaryotic_cell": "adequate",
    "atom": "optimal",
    "molecule": "optimal",
    "sub_atomic_particle": "optimal",
    "organic_chemistry": "adequate",
    "civilization_bloc": "fragmented",
    "civilization": "fragmented",
    "state": "poor",
    "city": "fragmented",
    "village": "adequate",
    "foraging_band": "adequate",
    "tribe": "adequate",
    "chiefdom": "adequate",
    "empire": "fragmented",
    "nation_state": "poor",
    "ancient_empire": "poor",
    "city_state": "adequate",
    "network": "fragmented",
    "inter_govt_org": "poor",
    "trans_national": "fragmented",
    "organization": "adequate",
    "religion": "fragmented",
    "ideology": "fragmented",
    "cross_domain_pattern": "adequate",
    "concept": "adequate",
    "technology": "adequate",
    "legal_document": "adequate",
    "religious_figure": "fragmented",
    "artistic_movement": "adequate",
    "philosophical_system": "adequate",
    "person": "fragmented",
    "theater": "fragmented",
}

# integration_trajectory: ascending, stable, descending, erratic
INTEGRATION_TRAJECTORY = {
    "universe": "stable",
    "galaxy_cluster": "stable",
    "galaxy": "stable",
    "stellar_structure": "stable",
    "stellar_system": "stable",
    "planetary_system": "stable",
    "planet": "stable",
    "biosphere": "stable",
    "ecosystem": "stable",
    "population": "ascending",
    "multicellular_organism": "stable",
    "eukaryotic_cell": "stable",
    "prokaryotic_cell": "stable",
    "atom": "stable",
    "molecule": "stable",
    "sub_atomic_particle": "stable",
    "organic_chemistry": "ascending",
    "civilization_bloc": "ascending",
    "civilization": "ascending",
    "state": "descending",
    "city": "ascending",
    "village": "descending",
    "foraging_band": "stable",
    "tribe": "descending",
    "chiefdom": "ascending",
    "empire": "erratic",
    "nation_state": "stable",
    "ancient_empire": "descending",
    "city_state": "ascending",
    "network": "ascending",
    "inter_govt_org": "stable",
    "trans_national": "ascending",
    "organization": "ascending",
    "religion": "stable",
    "ideology": "ascending",
    "cross_domain_pattern": "stable",
    "concept": "stable",
    "technology": "ascending",
    "legal_document": "stable",
    "religious_figure": "ascending",
    "artistic_movement": "ascending",
    "philosophical_system": "stable",
    "person": "ascending",
    "theater": "erratic",
}

# permeability_state: open, selective, closed, dissolved, porous, brittle
PERMEABILITY = {
    "universe": "open",
    "galaxy_cluster": "open",
    "galaxy": "open",
    "stellar_structure": "open",
    "stellar_system": "open",
    "planetary_system": "open",
    "planet": "selective",
    "biosphere": "selective",
    "ecosystem": "selective",
    "population": "porous",
    "multicellular_organism": "selective",
    "eukaryotic_cell": "selective",
    "prokaryotic_cell": "open",
    "atom": "open",
    "molecule": "open",
    "sub_atomic_particle": "open",
    "organic_chemistry": "open",
    "civilization_bloc": "brittle",
    "civilization": "selective",
    "state": "brittle",
    "city": "porous",
    "village": "closed",
    "foraging_band": "selective",
    "tribe": "closed",
    "chiefdom": "selective",
    "empire": "brittle",
    "nation_state": "brittle",
    "ancient_empire": "closed",
    "city_state": "selective",
    "network": "porous",
    "inter_govt_org": "brittle",
    "trans_national": "porous",
    "organization": "selective",
    "religion": "selective",
    "ideology": "brittle",
    "cross_domain_pattern": "open",
    "concept": "open",
    "technology": "porous",
    "legal_document": "brittle",
    "religious_figure": "selective",
    "artistic_movement": "porous",
    "philosophical_system": "selective",
    "person": "selective",
    "theater": "brittle",
}

# distortion_mode: confluence, isolation, retroflection, projection
DISTORTION_MODE = {
    "universe": "confluence",
    "galaxy_cluster": "confluence",
    "galaxy": "confluence",
    "stellar_structure": "confluence",
    "stellar_system": "confluence",
    "planetary_system": "confluence",
    "planet": "isolation",
    "biosphere": "isolation",
    "ecosystem": "isolation",
    "population": "retroflection",
    "multicellular_organism": "isolation",
    "eukaryotic_cell": "isolation",
    "prokaryotic_cell": "confluence",
    "atom": "confluence",
    "molecule": "confluence",
    "sub_atomic_particle": "confluence",
    "organic_chemistry": "confluence",
    "civilization_bloc": "projection",
    "civilization": "projection",
    "state": "projection",
    "city": "retroflection",
    "village": "isolation",
    "foraging_band": "isolation",
    "tribe": "isolation",
    "chiefdom": "projection",
    "empire": "projection",
    "nation_state": "projection",
    "ancient_empire": "isolation",
    "city_state": "projection",
    "network": "retroflection",
    "inter_govt_org": "retroflection",
    "trans_national": "projection",
    "organization": "retroflection",
    "religion": "projection",
    "ideology": "projection",
    "cross_domain_pattern": "isolation",
    "concept": "isolation",
    "technology": "retroflection",
    "legal_document": "isolation",
    "religious_figure": "projection",
    "artistic_movement": "retroflection",
    "philosophical_system": "isolation",
    "person": "retroflection",
    "theater": "projection",
}

# dominant_unfinished_business: one-liner per type
UNFINISHED_BUSINESS = {
    "universe": "undetermined",
    "galaxy_cluster": "undetermined",
    "galaxy": "undetermined",
    "stellar_structure": "undetermined",
    "stellar_system": "undetermined",
    "planetary_system": "undetermined",
    "planet": "undetermined",
    "biosphere": "undetermined",
    "ecosystem": "undetermined",
    "population": "undetermined",
    "multicellular_organism": "undetermined",
    "eukaryotic_cell": "undetermined",
    "prokaryotic_cell": "undetermined",
    "atom": "undetermined",
    "molecule": "undetermined",
    "sub_atomic_particle": "undetermined",
    "organic_chemistry": "undetermined",
    "civilization_bloc": "unresolved_identity_and_purpose_conflict",
    "civilization": "historical_injustice_integration_and_identity_reconciliation",
    "state": "legitimacy_crisis_and_governance_trust_deficit",
    "city": "spatial_justice_and_belonging_for_all_residents",
    "village": "economic_sustainability_and_cultural_preservation_tension",
    "foraging_band": "territorial_security_and_resource_sufficiency_cycle",
    "tribe": "historical_feuds_and_intertribal_reconciliation",
    "chiefdom": "succession_stability_and_legitimate_authority_transfer",
    "empire": "center_periphery_relationship_and_legitimacy_of_dominance",
    "nation_state": "identity_coherence_and_inclusive_governance",
    "ancient_empire": "civilizational_legacy_integration_and_collapse_meaning_making",
    "city_state": "autonomy_maintenance_and_regional_cooperation",
    "network": "trust_and_coordination_without_hierarchy",
    "inter_govt_org": "collective_action_effectiveness_despite_sovereignty",
    "trans_national": "legitimacy_and_accountability_to_local_communities",
    "organization": "purpose_fidelity_versus_adaptation_to_environment",
    "religion": "revelation_reconciliation_with_evolving_human_consciousness",
    "ideology": "purity_versus_practical_effectiveness_tension",
    "cross_domain_pattern": "embodied_application_of_abstract_insights",
    "concept": "translation_from_abstraction_to_practice",
    "technology": "responsibility_for_unintended_consequences",
    "legal_document": "interpretive_fidelity_versus_adaptability",
    "religious_figure": "human_limitations_versus_spiritual_aspiration_integration",
    "artistic_movement": "authenticity_versus_accessibility_and_commercial_viability",
    "philosophical_system": "systemic_closure_versus_open_ended_inquiry",
    "person": "self_acceptance_and_authentic_expression_in_relationship",
    "theater": "pattern_recognition_and_break_from_reenactment_cycle",
}


# ═══════════════════════════════════════════════════════════════════
# EVOLUTIONARY DYNAMICS HEURISTICS
# ═══════════════════════════════════════════════════════════════════

# crystallization_degree: crystallized, forming, fluid, fragmented, dissolving
CRYSTALLIZATION = {
    "universe": "crystallized",
    "galaxy_cluster": "crystallized",
    "galaxy": "crystallized",
    "stellar_structure": "forming",
    "stellar_system": "crystallized",
    "planetary_system": "crystallized",
    "planet": "crystallized",
    "biosphere": "fluid",
    "ecosystem": "fluid",
    "population": "fluid",
    "multicellular_organism": "crystallized",
    "eukaryotic_cell": "crystallized",
    "prokaryotic_cell": "crystallized",
    "atom": "crystallized",
    "molecule": "crystallized",
    "sub_atomic_particle": "fluid",
    "organic_chemistry": "forming",
    "civilization_bloc": "fluid",
    "civilization": "crystallized",
    "state": "crystallized",
    "city": "forming",
    "village": "crystallized",
    "foraging_band": "fluid",
    "tribe": "crystallized",
    "chiefdom": "forming",
    "empire": "crystallized",
    "nation_state": "crystallized",
    "ancient_empire": "crystallized",
    "city_state": "crystallized",
    "network": "fluid",
    "inter_govt_org": "forming",
    "trans_national": "fluid",
    "organization": "crystallized",
    "religion": "crystallized",
    "ideology": "crystallized",
    "cross_domain_pattern": "fluid",
    "concept": "fluid",
    "technology": "forming",
    "legal_document": "crystallized",
    "religious_figure": "crystallized",
    "artistic_movement": "fluid",
    "philosophical_system": "crystallized",
    "person": "fluid",
    "theater": "fragmented",
}

# transition_state: stable, transitioning, threshold, crisis, transforming
TRANSITION_STATE = {
    "universe": "stable",
    "galaxy_cluster": "stable",
    "galaxy": "stable",
    "stellar_structure": "stable",
    "stellar_system": "stable",
    "planetary_system": "stable",
    "planet": "stable",
    "biosphere": "threshold",
    "ecosystem": "crisis",
    "population": "transitioning",
    "multicellular_organism": "stable",
    "eukaryotic_cell": "stable",
    "prokaryotic_cell": "stable",
    "atom": "stable",
    "molecule": "stable",
    "sub_atomic_particle": "stable",
    "organic_chemistry": "transitioning",
    "civilization_bloc": "transitioning",
    "civilization": "threshold",
    "state": "crisis",
    "city": "transitioning",
    "village": "crisis",
    "foraging_band": "stable",
    "tribe": "crisis",
    "chiefdom": "transitioning",
    "empire": "transitioning",
    "nation_state": "crisis",
    "ancient_empire": "stable",
    "city_state": "stable",
    "network": "transforming",
    "inter_govt_org": "crisis",
    "trans_national": "transforming",
    "organization": "transitioning",
    "religion": "threshold",
    "ideology": "transitioning",
    "cross_domain_pattern": "stable",
    "concept": "stable",
    "technology": "transforming",
    "legal_document": "stable",
    "religious_figure": "transitioning",
    "artistic_movement": "transitioning",
    "philosophical_system": "stable",
    "person": "transitioning",
    "theater": "crisis",
}

# crucible_intensity: none, low, medium, high, extreme
CRUCIBLE = {
    "universe": "none",
    "galaxy_cluster": "none",
    "galaxy": "none",
    "stellar_structure": "none",
    "stellar_system": "none",
    "planetary_system": "none",
    "planet": "low",
    "biosphere": "medium",
    "ecosystem": "high",
    "population": "medium",
    "multicellular_organism": "none",
    "eukaryotic_cell": "none",
    "prokaryotic_cell": "none",
    "atom": "none",
    "molecule": "none",
    "sub_atomic_particle": "none",
    "organic_chemistry": "low",
    "civilization_bloc": "high",
    "civilization": "high",
    "state": "high",
    "city": "medium",
    "village": "medium",
    "foraging_band": "low",
    "tribe": "medium",
    "chiefdom": "medium",
    "empire": "high",
    "nation_state": "high",
    "ancient_empire": "none",
    "city_state": "low",
    "network": "medium",
    "inter_govt_org": "medium",
    "trans_national": "medium",
    "organization": "medium",
    "religion": "high",
    "ideology": "high",
    "cross_domain_pattern": "low",
    "concept": "low",
    "technology": "medium",
    "legal_document": "low",
    "religious_figure": "high",
    "artistic_movement": "medium",
    "philosophical_system": "low",
    "person": "high",
    "theater": "extreme",
}

# self-pattern descriptions
SELF_DESCRIPTION = {
    "universe": "undetermined",
    "galaxy_cluster": "undetermined",
    "galaxy": "undetermined",
    "stellar_structure": "undetermined",
    "stellar_system": "undetermined",
    "planetary_system": "undetermined",
    "planet": "undetermined",
    "biosphere": "undetermined",
    "ecosystem": "undetermined",
    "population": "undetermined",
    "multicellular_organism": "undetermined",
    "eukaryotic_cell": "undetermined",
    "prokaryotic_cell": "undetermined",
    "atom": "undetermined",
    "molecule": "undetermined",
    "sub_atomic_particle": "undetermined",
    "organic_chemistry": "undetermined",
    "civilization_bloc": "emergent_supra_civilizational_identity",
    "civilization": "civilizational_self_concept_with_historical_depth",
    "state": "territorial_sovereignty_based_identity",
    "city": "urban_cosmopolitan_identity_in_formation",
    "village": "traditional_place_based_identity",
    "foraging_band": "nomadic_group_identity_through_kinship",
    "tribe": "lineage_and_ancestral_kinship_identity",
    "chiefdom": "hierarchical_chief_centric_collective_identity",
    "empire": "universal_imperial_identity_with_center_periphery",
    "nation_state": "nation_state_identity_with_civic_and_ethnic_layers",
    "ancient_empire": "divine_kingship_centered_civilizational_identity",
    "city_state": "civic_republican_identity_with_autonomy_emphasis",
    "network": "distributed_relational_identity",
    "inter_govt_org": "consensus_based_collective_mandate_identity",
    "trans_national": "globalized_market_facing_identity",
    "organization": "mission_and_brand_centered_corporate_identity",
    "religion": "transcendent_sacred_tradition_identity",
    "ideology": "doctrinal_worldview_identity",
    "cross_domain_pattern": "meta_pattern_recognizer_identity",
    "concept": "abstract_self_consistent_definitional_identity",
    "technology": "instrumental_solution_provider_identity",
    "legal_document": "authoritative_interpretive_framework_identity",
    "religious_figure": "spiritual_archetype_and_human_vehicle_dialectic",
    "artistic_movement": "aesthetic_innovation_and_expression_identity",
    "philosophical_system": "comprehensive_explanatory_framework_identity",
    "person": "narrative_self_identity_under_construction",
    "theater": "conflict_field_identity_dissolving_under_pressure",
}

# teleological polarity: STO, STS, undetermined
TELEOLOGICAL_POLARITY = {
    "universe": "STO",
    "galaxy_cluster": "STO",
    "galaxy": "STO",
    "stellar_structure": "STO",
    "stellar_system": "STO",
    "planetary_system": "STO",
    "planet": "STO",
    "biosphere": "STO",
    "ecosystem": "STO",
    "population": "STO",
    "multicellular_organism": "STO",
    "eukaryotic_cell": "STO",
    "prokaryotic_cell": "STO",
    "atom": "STO",
    "molecule": "STO",
    "sub_atomic_particle": "STO",
    "organic_chemistry": "STO",
    "civilization_bloc": "undetermined",
    "civilization": "undetermined",
    "state": "STS",
    "city": "undetermined",
    "village": "undetermined",
    "foraging_band": "STO",
    "tribe": "undetermined",
    "chiefdom": "STS",
    "empire": "STS",
    "nation_state": "STS",
    "ancient_empire": "STS",
    "city_state": "undetermined",
    "network": "STO",
    "inter_govt_org": "STO",
    "trans_national": "STS",
    "organization": "STS",
    "religion": "STO",
    "ideology": "STS",
    "cross_domain_pattern": "STO",
    "concept": "undetermined",
    "technology": "STS",
    "legal_document": "undetermined",
    "religious_figure": "STO",
    "artistic_movement": "undetermined",
    "philosophical_system": "STO",
    "person": "undetermined",
    "theater": "undetermined",
}

# crystallization_ratio: 0.0-1.0
POLARITY_RATIO = {
    "universe": 0.95,
    "galaxy_cluster": 0.90,
    "galaxy": 0.90,
    "stellar_structure": 0.85,
    "stellar_system": 0.85,
    "planetary_system": 0.85,
    "planet": 0.80,
    "biosphere": 0.75,
    "ecosystem": 0.70,
    "population": 0.60,
    "multicellular_organism": 0.80,
    "eukaryotic_cell": 0.80,
    "prokaryotic_cell": 0.80,
    "atom": 0.95,
    "molecule": 0.90,
    "sub_atomic_particle": 0.90,
    "organic_chemistry": 0.50,
    "civilization_bloc": 0.20,
    "civilization": 0.25,
    "state": 0.60,
    "city": 0.30,
    "village": 0.40,
    "foraging_band": 0.30,
    "tribe": 0.50,
    "chiefdom": 0.60,
    "empire": 0.70,
    "nation_state": 0.60,
    "ancient_empire": 0.80,
    "city_state": 0.50,
    "network": 0.20,
    "inter_govt_org": 0.30,
    "trans_national": 0.40,
    "organization": 0.50,
    "religion": 0.70,
    "ideology": 0.80,
    "cross_domain_pattern": 0.30,
    "concept": 0.30,
    "technology": 0.40,
    "legal_document": 0.60,
    "religious_figure": 0.60,
    "artistic_movement": 0.30,
    "philosophical_system": 0.60,
    "person": 0.20,
    "theater": 0.10,
}

# epistemological_veil_status: heavy, moderate, light, thin, transparent
VEIL_STATUS = {
    "universe": "heavy",
    "galaxy_cluster": "heavy",
    "galaxy": "heavy",
    "stellar_structure": "heavy",
    "stellar_system": "heavy",
    "planetary_system": "heavy",
    "planet": "heavy",
    "biosphere": "heavy",
    "ecosystem": "heavy",
    "population": "heavy",
    "multicellular_organism": "heavy",
    "eukaryotic_cell": "heavy",
    "prokaryotic_cell": "heavy",
    "atom": "heavy",
    "molecule": "heavy",
    "sub_atomic_particle": "heavy",
    "organic_chemistry": "heavy",
    "civilization_bloc": "moderate",
    "civilization": "moderate",
    "state": "heavy",
    "city": "moderate",
    "village": "heavy",
    "foraging_band": "heavy",
    "tribe": "heavy",
    "chiefdom": "heavy",
    "empire": "heavy",
    "nation_state": "heavy",
    "ancient_empire": "heavy",
    "city_state": "moderate",
    "network": "light",
    "inter_govt_org": "moderate",
    "trans_national": "moderate",
    "organization": "moderate",
    "religion": "moderate",
    "ideology": "moderate",
    "cross_domain_pattern": "light",
    "concept": "moderate",
    "technology": "moderate",
    "legal_document": "heavy",
    "religious_figure": "light",
    "artistic_movement": "moderate",
    "philosophical_system": "light",
    "person": "moderate",
    "theater": "heavy",
}

# ─── PESTLE alignment ──────────────────────────────────────────
# Each entry is a 6-tuple ordered: (political, economic, social, tech, legal, env)
# Valid values: aligned, misaligned, neutral, volatile

PESTLE = {
    "universe": ("neutral", "neutral", "neutral", "neutral", "neutral", "aligned"),
    "galaxy_cluster": ("neutral", "neutral", "neutral", "neutral", "neutral", "aligned"),
    "galaxy": ("neutral", "neutral", "neutral", "neutral", "neutral", "aligned"),
    "stellar_structure": ("neutral", "neutral", "neutral", "neutral", "neutral", "aligned"),
    "stellar_system": ("neutral", "neutral", "neutral", "neutral", "neutral", "aligned"),
    "planetary_system": ("neutral", "neutral", "neutral", "neutral", "neutral", "aligned"),
    "planet": ("neutral", "neutral", "neutral", "neutral", "neutral", "aligned"),
    "biosphere": ("neutral", "neutral", "aligned", "neutral", "neutral", "aligned"),
    "ecosystem": ("neutral", "neutral", "aligned", "neutral", "neutral", "aligned"),
    "population": ("neutral", "aligned", "aligned", "neutral", "neutral", "neutral"),
    "multicellular_organism": ("neutral", "neutral", "neutral", "neutral", "neutral", "neutral"),
    "eukaryotic_cell": ("neutral", "neutral", "neutral", "neutral", "neutral", "neutral"),
    "prokaryotic_cell": ("neutral", "neutral", "neutral", "neutral", "neutral", "neutral"),
    "atom": ("neutral", "neutral", "neutral", "neutral", "neutral", "neutral"),
    "molecule": ("neutral", "neutral", "neutral", "neutral", "neutral", "neutral"),
    "sub_atomic_particle": ("neutral", "neutral", "neutral", "neutral", "neutral", "neutral"),
    "organic_chemistry": ("neutral", "aligned", "neutral", "aligned", "neutral", "neutral"),
    "civilization_bloc": ("volatile", "aligned", "misaligned", "aligned", "misaligned", "volatile"),
    "civilization": ("volatile", "aligned", "misaligned", "aligned", "misaligned", "volatile"),
    "state": ("volatile", "neutral", "misaligned", "neutral", "aligned", "misaligned"),
    "city": ("misaligned", "aligned", "aligned", "aligned", "neutral", "volatile"),
    "village": ("neutral", "misaligned", "aligned", "misaligned", "neutral", "aligned"),
    "foraging_band": ("aligned", "neutral", "aligned", "neutral", "aligned", "aligned"),
    "tribe": ("aligned", "neutral", "aligned", "neutral", "aligned", "aligned"),
    "chiefdom": ("aligned", "aligned", "aligned", "neutral", "neutral", "neutral"),
    "empire": ("aligned", "aligned", "misaligned", "aligned", "aligned", "misaligned"),
    "nation_state": ("volatile", "aligned", "misaligned", "aligned", "aligned", "misaligned"),
    "ancient_empire": ("aligned", "aligned", "misaligned", "neutral", "aligned", "misaligned"),
    "city_state": ("aligned", "aligned", "aligned", "neutral", "aligned", "neutral"),
    "network": ("volatile", "volatile", "volatile", "aligned", "volatile", "neutral"),
    "inter_govt_org": ("volatile", "neutral", "aligned", "neutral", "aligned", "aligned"),
    "trans_national": ("volatile", "aligned", "volatile", "aligned", "volatile", "volatile"),
    "organization": ("neutral", "aligned", "neutral", "aligned", "neutral", "neutral"),
    "religion": ("misaligned", "neutral", "aligned", "misaligned", "misaligned", "aligned"),
    "ideology": ("volatile", "aligned", "aligned", "neutral", "volatile", "neutral"),
    "cross_domain_pattern": ("neutral", "neutral", "neutral", "neutral", "neutral", "neutral"),
    "concept": ("neutral", "neutral", "neutral", "neutral", "neutral", "neutral"),
    "technology": ("neutral", "aligned", "volatile", "aligned", "volatile", "volatile"),
    "legal_document": ("aligned", "neutral", "neutral", "neutral", "aligned", "neutral"),
    "religious_figure": ("volatile", "neutral", "aligned", "neutral", "volatile", "aligned"),
    "artistic_movement": ("neutral", "misaligned", "volatile", "aligned", "neutral", "neutral"),
    "philosophical_system": ("neutral", "neutral", "aligned", "neutral", "neutral", "neutral"),
    "person": ("neutral", "neutral", "volatile", "aligned", "neutral", "volatile"),
    "theater": ("volatile", "neutral", "volatile", "neutral", "volatile", "volatile"),
}

PESTLE_KEYS = ("political", "economic", "social", "technological", "legal", "environmental")


# ═══════════════════════════════════════════════════════════════════
# V4 SCHEMA COMPLIANCE LAYER
# ═══════════════════════════════════════════════════════════════════
# Remaps heuristic values to schema-compliant enums.
# The heuristic tables above use intuitive/readable values;
# these maps convert them to what holon_meta.schema.json accepts.

# metabolic_dynamics.conscious_will_matrix
# Schema: ['conditioned', 'hijacked', 'clarified', 'undetermined']
MATRIX_MAP = {
    "deep_sleep": "conditioned",
    "void": "conditioned",
    "dreaming": "hijacked",
    "awake": "clarified",
}

# metabolic_dynamics.latent_emergent_potential
# Schema: ['blocked', 'partial', 'open', 'undetermined']
POTENTIAL_MAP = {
    "dormant": "blocked",
    "active": "open",
    "emerging": "partial",
    "blocked": "blocked",
}

# metabolic_dynamics.environmental_inputs.catalyst_ingestion_rate
# Schema: ['stagnant', 'low', 'optimal', 'excessive', 'undetermined']
CATALYST_MAP = {
    "minimal": "stagnant",
    "low": "low",
    "moderate": "optimal",
    "high": "excessive",
    "overwhelmed": "excessive",
}

# metabolic_dynamics.environmental_inputs.processing_quality
# Schema: ['skewed', 'partial', 'integrated', 'undetermined']
PROCESS_MAP = {
    "optimal": "integrated",
    "adequate": "partial",
    "poor": "skewed",
    "fragmented": "skewed",
}

# metabolic_dynamics.environmental_inputs.integration_trajectory
# Schema: ['heal_evolve', 'evolve_heal', 'arrested', 'regressing', 'undetermined']
TRAJECTORY_MAP = {
    "stable": "heal_evolve",
    "ascending": "evolve_heal",
    "descending": "regressing",
    "erratic": "arrested",
}

# metabolic_dynamics.contact_boundary.permeability_state
# Schema: ['permeable', 'rigid', 'collapsed', 'distorted', 'healthy', 'undetermined']
PERMEABILITY_MAP = {
    "open": "permeable",
    "selective": "healthy",
    "closed": "rigid",
    "porous": "permeable",
    "brittle": "collapsed",
}

# metabolic_dynamics.contact_boundary.distortion_mode
# Schema: ['confluence', 'isolation', 'retroflection', 'projection', 'none', 'undetermined']
# Already correct — no map needed.

# evolutionary_dynamics.persistent_self_pattern.crystallization_degree
# Schema: ['low', 'medium', 'high', 'undetermined']
CRYSTAL_MAP = {
    "forming": "low",
    "crystallized": "high",
    "fluid": "medium",
    "fragmented": "low",
}

# evolutionary_dynamics.structural_frame_change_status.transition_state
# Schema: ['stable', 'disequilibrium', 'phase_transition', 'reintegration', 'undetermined']
TRANSITION_MAP = {
    "stable": "stable",
    "transitioning": "disequilibrium",
    "threshold": "phase_transition",
    "crisis": "disequilibrium",
    "transforming": "phase_transition",
}

# evolutionary_dynamics.structural_frame_change_status.crucible_intensity
# Schema: ['low', 'moderate', 'acute', 'undetermined']
CRUCIBLE_MAP = {
    "none": "low",
    "low": "low",
    "medium": "moderate",
    "high": "acute",
    "extreme": "acute",
}

# evolutionary_dynamics.teleological_polarity.dominant_orientation
# Schema: ['cooperative_integration', 'extractive_separation', 'balanced', 'undetermined']
POLARITY_MAP = {
    "STO": "cooperative_integration",
    "STS": "extractive_separation",
    "undetermined": "undetermined",
}

# evolutionary_dynamics.epistemological_veil_status
# Schema: ['heavy', 'thinning', 'translucent', 'lifted', 'undetermined']
VEIL_MAP = {
    "heavy": "heavy",
    "moderate": "thinning",
    "light": "translucent",
    "thin": "translucent",
    "transparent": "lifted",
}

# drives_and_shadows.drives.momentum
# Schema: ['stagnant', 'low', 'moderate', 'high', 'undetermined']
MOMENTUM_MAP = {
    "steady": "moderate",
    "fast": "high",
    "stagnant": "stagnant",
    "accelerating": "high",
    "erratic": "low",
}

# drives_and_shadows.drives.inertia
# Schema: ['low', 'moderate', 'high', 'extreme', 'undetermined']
INERTIA_MAP = {
    "low": "low",
    "medium": "moderate",
    "high": "high",
}

# drives_and_shadows.drives.eros_agape_balance
# Schema: ['ascending_dominant', 'descending_dominant', 'balanced', 'undetermined']
# Original was float 0.0-1.0 where <0.5 = more eros, >0.5 = more agape
EROS_MAP = {}
for k, v in EROS_AGAPE.items():
    if isinstance(v, str) and v in ("undetermined",):
        EROS_MAP[k] = v
    elif isinstance(v, (int, float)):
        if v < 0.45:
            EROS_MAP[k] = "ascending_dominant"
        elif v > 0.55:
            EROS_MAP[k] = "descending_dominant"
        else:
            EROS_MAP[k] = "balanced"
    else:
        EROS_MAP[k] = "balanced"

# drives_and_shadows.drives.agency_communion_balance
# Schema: ['agency_dominant', 'communion_dominant', 'balanced', 'undetermined']
# Original was float 0.0-1.0 where <0.5 = more agency, >0.5 = more communion
AGENCY_MAP = {}
for k, v in AGENCY_COMMUNION.items():
    if isinstance(v, str) and v in ("undetermined",):
        AGENCY_MAP[k] = v
    elif isinstance(v, (int, float)):
        if v < 0.45:
            AGENCY_MAP[k] = "agency_dominant"
        elif v > 0.55:
            AGENCY_MAP[k] = "communion_dominant"
        else:
            AGENCY_MAP[k] = "balanced"
    else:
        AGENCY_MAP[k] = "balanced"


# Shadow object builders
# Schema requires submergent_structural_fractures items to be objects:
#   {id, originating_stage, distortion_type, repressed_content}
# Schema requires emergent_potential_horizon items to be objects:
#   {id, target_stage, resistance_mechanism, potential_capacity}

def _default_stage(holon_type: str) -> str:
    """Return a reasonable originating/target stage for a holon type."""
    stage_map = {
        "universe": "L8", "galaxy_cluster": "L7", "galaxy": "L7",
        "stellar_structure": "L6", "stellar_system": "L6",
        "planetary_system": "L6", "planet": "L5b",
        "biosphere": "L5a", "ecosystem": "L4",
        "population": "L4", "multicellular_organism": "L4",
        "eukaryotic_cell": "L3", "prokaryotic_cell": "L2",
        "atom": "L1", "molecule": "L2", "sub_atomic_particle": "L1",
        "organic_chemistry": "L2",
        "civilization_bloc": "L5a", "civilization": "L5a",
        "state": "L4", "city": "L4", "village": "L3",
        "foraging_band": "L2", "tribe": "L3", "chiefdom": "L3",
        "empire": "L4", "nation_state": "L4", "ancient_empire": "L4",
        "city_state": "L4", "network": "L5a",
        "inter_govt_org": "L5a", "trans_national": "L5a",
        "organization": "L4", "religion": "L4",
        "ideology": "L4", "cross_domain_pattern": "L5a",
        "concept": "L4", "technology": "L4",
        "legal_document": "L4", "religious_figure": "L4",
        "artistic_movement": "L4", "philosophical_system": "L4",
        "person": "L4", "theater": "L4",
    }
    return stage_map.get(holon_type, "L3")


def _id_to_repressed(id_str: str) -> str:
    """Convert a shadow item id to a readable repressed_content description."""
    return id_str.replace("_", " ").title()


def build_fractures(raw_list: list, holon_type: str) -> list:
    """Convert string list to schema-compliant object list."""
    stage = _default_stage(holon_type)
    return [
        {
            "id": item,
            "originating_stage": stage,
            "distortion_type": "undetermined",
            "repressed_content": _id_to_repressed(item),
        }
        for item in raw_list
    ]


def build_golden(raw_list: list, holon_type: str) -> list:
    """Convert string list to schema-compliant golden shadow objects."""
    stage = _default_stage(holon_type)
    # Golden shadows target a higher stage
    target_map = {"L2": "L3", "L3": "L4", "L4": "L5a", "L5a": "L5b",
                  "L5b": "L6", "L6": "L7", "L7": "L8", "L8": "L8",
                  "L1": "L2"}
    target = target_map.get(stage, "L5a")
    return [
        {
            "id": item,
            "target_stage": target,
            "resistance_mechanism": "undetermined",
            "potential_capacity": _id_to_repressed(item),
        }
        for item in raw_list
    ]


def schema_compliant_value(heuristic_name: str, value, holon_type: str):
    """Convert a heuristic value to a schema-compliant value.
    
    heuristic_name: name of the original heuristic dict (e.g., 'MATRIX_STATE')
    value: the raw heuristic value
    holon_type: used for shadow object construction
    """
    if heuristic_name == "MATRIX_STATE":
        return MATRIX_MAP.get(value, "undetermined")
    elif heuristic_name == "POTENTIAL":
        return POTENTIAL_MAP.get(value, "undetermined")
    elif heuristic_name == "CATALYST_RATE":
        return CATALYST_MAP.get(value, "undetermined")
    elif heuristic_name == "PROCESSING_QUALITY":
        return PROCESS_MAP.get(value, "undetermined")
    elif heuristic_name == "INTEGRATION_TRAJECTORY":
        return TRAJECTORY_MAP.get(value, "undetermined")
    elif heuristic_name == "PERMEABILITY":
        return PERMEABILITY_MAP.get(value, "undetermined")
    elif heuristic_name == "DISTORTION_MODE":
        return value  # already correct
    elif heuristic_name == "CRYSTALLIZATION":
        return CRYSTAL_MAP.get(value, "undetermined")
    elif heuristic_name == "TRANSITION_STATE":
        return TRANSITION_MAP.get(value, "undetermined")
    elif heuristic_name == "CRUCIBLE":
        return CRUCIBLE_MAP.get(value, "undetermined")
    elif heuristic_name == "TELEOLOGICAL_POLARITY":
        return POLARITY_MAP.get(value, "undetermined")
    elif heuristic_name == "VEIL_STATUS":
        return VEIL_MAP.get(value, "undetermined")
    elif heuristic_name == "MOMENTUM":
        return MOMENTUM_MAP.get(value, "undetermined")
    elif heuristic_name == "INERTIA":
        return INERTIA_MAP.get(value, "undetermined")
    elif heuristic_name == "EROS_AGAPE":
        return EROS_MAP.get(holon_type, "balanced")
    elif heuristic_name == "AGENCY_COMMUNION":
        return AGENCY_MAP.get(holon_type, "balanced")
    elif heuristic_name == "FRACTURES":
        return build_fractures(value, holon_type)
    elif heuristic_name == "GOLDEN_HORIZON":
        return build_golden(value, holon_type)
    else:
        return value


# ═══════════════════════════════════════════════════════════════════
# INFRASTRUCTURE
# ═══════════════════════════════════════════════════════════════════

def get_heuristic(hmap: dict, holon_type: str, default=None):
    """Look up a heuristic value, returning default if type not in map."""
    return hmap.get(holon_type, default)


def is_undetermined(value) -> bool:
    """Check if a field should be updated (undetermined, empty, or zero)."""
    if value is None:
        return True
    if isinstance(value, str) and value in ("undetermined", ""):
        return True
    if isinstance(value, list) and len(value) == 0:
        return True
    if isinstance(value, (int, float)) and value == 0:
        return True
    if isinstance(value, dict):
        # Check if all values are undetermined/empty
        all_undet = True
        for v in value.values():
            if isinstance(v, dict):
                # Recurse for nested dicts (like quadrant_expressions)
                for vv in v.values():
                    if not (isinstance(vv, str) and vv in ("undetermined", "")):
                        all_undet = False
            elif not (isinstance(v, str) and v in ("undetermined", "")):
                all_undet = False
        return all_undet
    return False


def set_if_undetermined(meta, path: str, value):
    """Set a nested field if it's undetermined/empty.
    path = "drives.primary_vector" etc.
    Returns True if changed.
    """
    parts = path.split(".")
    obj = meta
    for i, part in enumerate(parts[:-1]):
        if not isinstance(obj, dict):
            return False
        if part not in obj:
            obj[part] = {}
        obj = obj[part]
    if not isinstance(obj, dict):
        return False
    key = parts[-1]
    if key not in obj or is_undetermined(obj[key]):
        if isinstance(value, dict):
            current = obj.get(key, {})
            for k, v in value.items():
                if k not in current or is_undetermined(current.get(k)):
                    if not isinstance(current, dict):
                        current = {}
                    current[k] = v
            obj[key] = current
        else:
            obj[key] = value
        return True
    return False


def set_compliance_value(meta, path: str, value):
    """Always set a field to its schema-compliant value through the compliance layer.
    Unlike set_if_undetermined, this overwrites non-compliant values from the
    first migration pass. Returns True if changed.
    """
    parts = path.split(".")
    obj = meta
    for i, part in enumerate(parts[:-1]):
        if not isinstance(obj, dict):
            return False
        if part not in obj:
            obj[part] = {}
        obj = obj[part]
    if not isinstance(obj, dict):
        return False
    key = parts[-1]
    current = obj.get(key)
    if current == value:
        return False
    obj[key] = value
    return True


def apply_holon_heuristics(meta: dict) -> list:
    """Apply type-specific heuristics to a holon's meta dict.
    Returns list of change descriptions.
    """
    holon_type = meta.get("holon_type")
    if not holon_type:
        return []

    changes = []

    # ── Drives ──────────────────────────────────────────────────
    drives = meta.get("drives_and_shadows", {}).get("drives", {})
    shadows = meta.get("drives_and_shadows", {}).get("shadows", {})

    # Ensure drives_and_shadows exists
    if "drives_and_shadows" not in meta:
        meta["drives_and_shadows"] = {}
    if "drives" not in meta["drives_and_shadows"]:
        meta["drives_and_shadows"]["drives"] = {}
    if "shadows" not in meta["drives_and_shadows"]:
        meta["drives_and_shadows"]["shadows"] = {}

    # Drives scalar fields
    drive_fields = [
        ("drives_and_shadows.drives.primary_vector", PRIMARY_VECTOR, None),
        ("drives_and_shadows.drives.momentum", MOMENTUM, "MOMENTUM"),
        ("drives_and_shadows.drives.inertia", INERTIA, "INERTIA"),
        ("drives_and_shadows.drives.eros_agape_balance", EROS_AGAPE, "EROS_AGAPE"),
        ("drives_and_shadows.drives.agency_communion_balance", AGENCY_COMMUNION, "AGENCY_COMMUNION"),
    ]
    for path, hmap, compliance_key in drive_fields:
        val = get_heuristic(hmap, holon_type)
        if val is not None:
            if compliance_key:
                val = schema_compliant_value(compliance_key, val, holon_type)
            if set_compliance_value(meta, path, val):
                changes.append(f"{path}: → {val}")

    # Drives distortion_factors (list)
    dist = get_heuristic(DISTORTION_FACTORS, holon_type, [])
    if set_compliance_value(meta, "drives_and_shadows.drives.distortion_factors", dist):
        changes.append(f"drives_and_shadows.drives.distortion_factors: → {dist}")

    # ── Shadows ─────────────────────────────────────────────────
    # Submergent fractures (converted to objects)
    fracs_raw = get_heuristic(FRACTURES, holon_type, [])
    if fracs_raw:
        fracs = schema_compliant_value("FRACTURES", fracs_raw, holon_type)
        if set_compliance_value(meta, "drives_and_shadows.shadows.submergent_structural_fractures", fracs):
            changes.append(f"drives_and_shadows.shadows.submergent_structural_fractures: → {len(fracs)} item(s)")

    # Golden horizon (converted to objects)
    golden_raw = get_heuristic(GOLDEN_HORIZON, holon_type, [])
    if golden_raw:
        golden = schema_compliant_value("GOLDEN_HORIZON", golden_raw, holon_type)
        if set_compliance_value(meta, "drives_and_shadows.shadows.emergent_potential_horizon", golden):
            changes.append(f"drives_and_shadows.shadows.emergent_potential_horizon: → {len(golden)} item(s)")

    # Substitute transcendence
    subst = get_heuristic(SUBSTITUTE_TRANSCENDENCE, holon_type, [])
    if set_if_undetermined(meta, "drives_and_shadows.shadows.substitute_transcendence_mechanisms", subst):
        changes.append(f"drives_and_shadows.shadows.substitute_transcendence_mechanisms: → {len(subst)} item(s)")

    # Actualization resistance
    resist = get_heuristic(ACTUALIZATION_RESISTANCE, holon_type, [])
    if set_if_undetermined(meta, "drives_and_shadows.shadows.actualization_resistance", resist):
        changes.append(f"drives_and_shadows.shadows.actualization_resistance: → {len(resist)} item(s)")

    # Projection ecology
    dark = get_heuristic(PROJECTION_DARK, holon_type, [])
    golden_t = get_heuristic(PROJECTION_GOLDEN, holon_type, [])
    proj_eco = {"dark_targets": dark, "golden_targets": golden_t}
    if set_if_undetermined(meta, "drives_and_shadows.shadows.projection_ecology", proj_eco):
        changes.append(f"drives_and_shadows.shadows.projection_ecology: → {len(dark)} dark, {len(golden_t)} golden")

    # Quadrant expressions
    qe = get_heuristic(QUADRANT_EXPRESSIONS, holon_type)
    if qe is not None and set_if_undetermined(meta, "drives_and_shadows.shadows.quadrant_expressions", qe):
        changes.append("drives_and_shadows.shadows.quadrant_expressions: → populated")

    # ── Metabolic Dynamics ─────────────────────────────────────
    if "metabolic_dynamics" not in meta:
        meta["metabolic_dynamics"] = {}

    md = meta["metabolic_dynamics"]

    if set_compliance_value(meta, "metabolic_dynamics.conscious_will_matrix",
                            schema_compliant_value("MATRIX_STATE", get_heuristic(MATRIX_STATE, holon_type, "undetermined"), holon_type)):
        changes.append(f"metabolic_dynamics.conscious_will_matrix: → {md.get('conscious_will_matrix')}")

    if set_compliance_value(meta, "metabolic_dynamics.latent_emergent_potential",
                            schema_compliant_value("POTENTIAL", get_heuristic(POTENTIAL, holon_type, "undetermined"), holon_type)):
        changes.append(f"metabolic_dynamics.latent_emergent_potential: → {md.get('latent_emergent_potential')}")

    # Environmental inputs sub-fields
    if "environmental_inputs" not in md:
        md["environmental_inputs"] = {}

    if set_compliance_value(meta, "metabolic_dynamics.environmental_inputs.catalyst_ingestion_rate",
                            schema_compliant_value("CATALYST_RATE", get_heuristic(CATALYST_RATE, holon_type, "undetermined"), holon_type)):
        changes.append(f"metabolic_dynamics.environmental_inputs.catalyst_ingestion_rate: → {md.get('environmental_inputs', {}).get('catalyst_ingestion_rate')}")

    if set_compliance_value(meta, "metabolic_dynamics.environmental_inputs.processing_quality",
                            schema_compliant_value("PROCESSING_QUALITY", get_heuristic(PROCESSING_QUALITY, holon_type, "undetermined"), holon_type)):
        changes.append(f"metabolic_dynamics.environmental_inputs.processing_quality: → {md.get('environmental_inputs', {}).get('processing_quality')}")

    if set_compliance_value(meta, "metabolic_dynamics.environmental_inputs.integration_trajectory",
                            schema_compliant_value("INTEGRATION_TRAJECTORY", get_heuristic(INTEGRATION_TRAJECTORY, holon_type, "undetermined"), holon_type)):
        changes.append(f"metabolic_dynamics.environmental_inputs.integration_trajectory: → {md.get('environmental_inputs', {}).get('integration_trajectory')}")

    # Contact boundary sub-fields
    if "contact_boundary" not in md:
        md["contact_boundary"] = {}

    if set_compliance_value(meta, "metabolic_dynamics.contact_boundary.permeability_state",
                            schema_compliant_value("PERMEABILITY", get_heuristic(PERMEABILITY, holon_type, "undetermined"), holon_type)):
        changes.append(f"metabolic_dynamics.contact_boundary.permeability_state: → {md.get('contact_boundary', {}).get('permeability_state')}")

    if set_compliance_value(meta, "metabolic_dynamics.contact_boundary.distortion_mode",
                            schema_compliant_value("DISTORTION_MODE", get_heuristic(DISTORTION_MODE, holon_type, "undetermined"), holon_type)):
        changes.append(f"metabolic_dynamics.contact_boundary.distortion_mode: → {md.get('contact_boundary', {}).get('distortion_mode')}")

    if set_if_undetermined(meta, "metabolic_dynamics.contact_boundary.dominant_unfinished_business",
                           get_heuristic(UNFINISHED_BUSINESS, holon_type, "undetermined")):
        changes.append(f"metabolic_dynamics.contact_boundary.dominant_unfinished_business: → {md.get('contact_boundary', {}).get('dominant_unfinished_business')}")

    # ── Evolutionary Dynamics ──────────────────────────────────
    if "evolutionary_dynamics" not in meta:
        meta["evolutionary_dynamics"] = {}

    ed = meta["evolutionary_dynamics"]

    # persistent_self_pattern
    if "persistent_self_pattern" not in ed:
        ed["persistent_self_pattern"] = {}
    desc = get_heuristic(SELF_DESCRIPTION, holon_type, "undetermined")
    if set_if_undetermined(meta, "evolutionary_dynamics.persistent_self_pattern.description", desc):
        changes.append(f"evolutionary_dynamics.persistent_self_pattern.description: → {desc[:30]}...")

    crystal = schema_compliant_value("CRYSTALLIZATION", get_heuristic(CRYSTALLIZATION, holon_type, "undetermined"), holon_type)
    if set_compliance_value(meta, "evolutionary_dynamics.persistent_self_pattern.crystallization_degree", crystal):
        changes.append(f"evolutionary_dynamics.persistent_self_pattern.crystallization_degree: → {crystal}")

    # structural_frame_change_status
    if "structural_frame_change_status" not in ed:
        ed["structural_frame_change_status"] = {}

    ts = schema_compliant_value("TRANSITION_STATE", get_heuristic(TRANSITION_STATE, holon_type, "undetermined"), holon_type)
    if set_compliance_value(meta, "evolutionary_dynamics.structural_frame_change_status.transition_state", ts):
        changes.append(f"evolutionary_dynamics.structural_frame_change_status.transition_state: → {ts}")

    ci = schema_compliant_value("CRUCIBLE", get_heuristic(CRUCIBLE, holon_type, "undetermined"), holon_type)
    if set_compliance_value(meta, "evolutionary_dynamics.structural_frame_change_status.crucible_intensity", ci):
        changes.append(f"evolutionary_dynamics.structural_frame_change_status.crucible_intensity: → {ci}")

    # macro_environmental_container → pestle_alignment
    pestle_vals = get_heuristic(PESTLE, holon_type)
    if pestle_vals is not None:
        pa = ed.get("macro_environmental_container", {}).get("pestle_alignment", {})
        if "macro_environmental_container" not in ed:
            ed["macro_environmental_container"] = {}
        if "pestle_alignment" not in ed["macro_environmental_container"]:
            ed["macro_environmental_container"]["pestle_alignment"] = {}

        pestle_changes = []
        for i, key in enumerate(PESTLE_KEYS):
            path = f"evolutionary_dynamics.macro_environmental_container.pestle_alignment.{key}"
            if set_if_undetermined(meta, path, pestle_vals[i]):
                pestle_changes.append(key)
        if pestle_changes:
            changes.append(f"evolutionary_dynamics.macro_environmental_container.pestle_alignment: → {', '.join(pestle_changes)}")

    # teleological_polarity
    if "teleological_polarity" not in ed:
        ed["teleological_polarity"] = {}

    tel_pol = schema_compliant_value("TELEOLOGICAL_POLARITY", get_heuristic(TELEOLOGICAL_POLARITY, holon_type, "undetermined"), holon_type)
    if set_compliance_value(meta, "evolutionary_dynamics.teleological_polarity.dominant_orientation", tel_pol):
        changes.append(f"evolutionary_dynamics.teleological_polarity.dominant_orientation: → {tel_pol}")

    tel_ratio = get_heuristic(POLARITY_RATIO, holon_type, 0.0)
    if set_if_undetermined(meta, "evolutionary_dynamics.teleological_polarity.crystallization_ratio", tel_ratio):
        changes.append(f"evolutionary_dynamics.teleological_polarity.crystallization_ratio: → {tel_ratio}")

    # epistemological_veil_status
    veil = schema_compliant_value("VEIL_STATUS", get_heuristic(VEIL_STATUS, holon_type, "undetermined"), holon_type)
    if set_compliance_value(meta, "evolutionary_dynamics.epistemological_veil_status", veil):
        changes.append(f"evolutionary_dynamics.epistemological_veil_status: → {veil}")

    return changes


# ═══════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════

def load_cache():
    """Load the holon tree cache to get all holon paths."""
    cache_path = REPO / "_INSTRUMENTS" / ".holon_tree_cache.json"
    if not cache_path.exists():
        print(f"ERROR: Cache file not found at {cache_path}")
        print("Run `./holos cache --rebuild` first.")
        sys.exit(1)
    with open(cache_path) as f:
        cache = json.load(f)
    if not isinstance(cache, dict):
        print(f"ERROR: Cache is not a dict (got {type(cache).__name__})")
        sys.exit(1)
    return cache


def main():
    dry_run = "--dry-run" in sys.argv
    verbose = "-v" in sys.argv or "--verbose" in sys.argv

    # Load holon cache to get all paths
    cache = load_cache()
    all_meta_paths = []
    for holon_id, info in cache.items():
        if isinstance(info, dict) and "path" in info:
            meta_path = REPO / info["path"] / "_meta.yaml"
            if meta_path.exists():
                all_meta_paths.append((holon_id, meta_path))

    all_meta_paths.sort(key=lambda x: x[0])
    print(f"Found {len(all_meta_paths)} holons from cache")

    if dry_run:
        print("DRY RUN — no files will be modified\n")
    else:
        print()

    counts = {"changed": 0, "unchanged": 0, "error": 0}
    total_changes = 0

    for holon_id, meta_path in all_meta_paths:
        try:
            with open(meta_path) as f:
                meta = yaml.safe_load(f)
        except Exception as e:
            print(f"  ✗ [error] {holon_id:50s} — read error: {e}")
            counts["error"] += 1
            continue

        if not isinstance(meta, dict):
            print(f"  ✗ [error] {holon_id:50s} — not a dict")
            counts["error"] += 1
            continue

        holon_type = meta.get("holon_type", "?")
        changes = apply_holon_heuristics(meta)

        if not changes:
            if verbose:
                print(f"  ○ [unchanged] {holon_id:50s} ({holon_type})")
            counts["unchanged"] += 1
            continue

        if dry_run:
            print(f"  ● [would_change] {holon_id:50s} ({holon_type})")
            for c in changes:
                print(f"       {c}")
            counts["changed"] += 1
            total_changes += len(changes)
        else:
            try:
                with open(meta_path, "w") as f:
                    yaml.dump(meta, f, sort_keys=False, default_flow_style=False, allow_unicode=True)
                print(f"  ✓ [updated] {holon_id:50s} ({holon_type}) — {len(changes)} field(s)")
                if verbose:
                    for c in changes:
                        print(f"       {c}")
                counts["changed"] += 1
                total_changes += len(changes)
            except Exception as e:
                print(f"  ✗ [error] {holon_id:50s} — write error: {e}")
                counts["error"] += 1

    print(f"\n{'DRY RUN ' if dry_run else ''}Results:")
    print(f"  Total holons scanned:   {len(all_meta_paths)}")
    print(f"  Changed/would change:   {counts['changed']}")
    print(f"  Unchanged:              {counts['unchanged']}")
    print(f"  Errors:                 {counts['error']}")
    print(f"  Total field changes:    {total_changes}")

    if not dry_run and counts["error"] == 0:
        print("\nMigration complete. Run `./holos check` to validate.")
    elif dry_run:
        print("\nDry run complete. Run without --dry-run to apply.")


if __name__ == "__main__":
    main()
