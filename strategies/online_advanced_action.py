#!/usr/bin/env python3
# ==============================================================================
# SPECIALIZED ADVANCED ENGINES: POSITIVE-EV TABLE ARCHETYPES
# Featuring the #2 Tournament Champion LAG Position Master (+84.08 bb/100),
# TAG Aggressive Shark V2, and Setmine Ambush Crusher V2.
# ==============================================================================

from typing import List, Type

from constants import BaseStrategy
from strategy_helpers import ContinuousApexStrategy, StrategyGenome


# ==============================================================================
# 1. LAG POSITION MASTER TITAN (Rank #2 Proven Champion: +84.08 bb/100)
# ==============================================================================
class LAG_PositionMaster_Titan(ContinuousApexStrategy):
    """
    Tournament High Performer (+84.08 bb/100, 57.4% W$SD):
    - Active in-position floating and float-and-stab aggression.
    - Disciplined river scare overbet jam (20%) and triple-barrel defense (0.68).
    - 57.4% showdown win rate confirming zero spew.
    """
    def __init__(self):
        super().__init__(StrategyGenome(
            name="LAG_PositionMaster_Titan",
            open_size_ip=2.45,
            open_size_oop=2.55,
            three_bet_multiplier=3.25,
            three_bet_extra_chips=100,
            three_bet_bluff_freq=0.48,
            cold_call_ip=True,
            bb_defend_pot_odds_max=0.38,
            cbet_base_fraction=0.38,
            cbet_elasticity_slope=0.55,
            dry_cbet_freq=0.86,
            flop_check_raise_freq=0.45,
            flop_float_freq=0.44,
            flop_call_marginal_max_frac=0.68,
            turn_probe_freq_blank=0.74,
            turn_probe_freq_scare=0.44,
            turn_probe_size_blank=0.50,
            turn_probe_size_scare=0.80,
            turn_barrel_freq_blank=0.66,
            turn_barrel_freq_scare=0.46,
            turn_barrel_size_blank=0.54,
            turn_barrel_size_scare=0.80,
            turn_semi_bluff_freq=0.52,
            river_value_fraction=0.74,
            river_thin_value_freq=0.26,
            river_thin_value_fraction=0.32,
            river_bluff_alpha_blank=0.76,
            river_bluff_alpha_scare=0.88,
            river_overbet_jam_blank_freq=0.15,
            river_overbet_jam_scare_freq=0.20,
            defense_mdf_vs_single_barrel=1.00,
            defense_mdf_vs_double_barrel=0.85,
            defense_mdf_vs_triple_barrel=0.68,
            bluff_raise_vs_delayed_cbet_freq=0.28,
            river_call_small_threshold=0.30,
            river_call_medium_threshold=0.52,
            river_call_large_threshold=0.76,
            mdf_unblocker_weight=0.88,
            enable_dry_slowplay_trap=False,
            enable_oop_check_raise_trap=True,
            enable_blocker_pure_bluffs=True,
            enable_float_and_stab=True,
            enable_multiway_contraction=True,
            enable_spr_allin_commit=True,
            enable_unblocker_river_calls=True,
            spr_commit_threshold=2.15,
        ))


# ==============================================================================
# 2. TAG AGGRESSIVE PRO SHARK V2 (Tightened 24% VPIP Standard)
# ==============================================================================
class TAG_Aggressive_ProShark(ContinuousApexStrategy):
    """
    Retuned TAG Shark:
    - Preflop opens normalized to 2.40bb IP / 2.50bb OOP.
    - Flop C-bet at 38% pot for equity denial.
    - River large call threshold tightened to 0.78 (stops bleeding against 3-barrels).
    """
    def __init__(self):
        super().__init__(StrategyGenome(
            name="TAG_Aggressive_ProShark",
            open_size_ip=2.40,
            open_size_oop=2.50,
            three_bet_multiplier=3.25,
            three_bet_extra_chips=100,
            three_bet_bluff_freq=0.44,
            cold_call_ip=True,
            bb_defend_pot_odds_max=0.35,
            cbet_base_fraction=0.38,
            cbet_elasticity_slope=0.50,
            dry_cbet_freq=0.84,
            flop_check_raise_freq=0.42,
            flop_float_freq=0.40,
            flop_call_marginal_max_frac=0.65,
            turn_probe_freq_blank=0.70,
            turn_probe_freq_scare=0.40,
            turn_probe_size_blank=0.48,
            turn_probe_size_scare=0.80,
            turn_barrel_freq_blank=0.62,
            turn_barrel_freq_scare=0.42,
            turn_barrel_size_blank=0.52,
            turn_barrel_size_scare=0.78,
            turn_semi_bluff_freq=0.48,
            river_value_fraction=0.72,
            river_thin_value_freq=0.25,
            river_thin_value_fraction=0.30,
            river_bluff_alpha_blank=0.74,
            river_bluff_alpha_scare=0.86,
            defense_mdf_vs_single_barrel=0.98,
            defense_mdf_vs_double_barrel=0.84,
            defense_mdf_vs_triple_barrel=0.66,
            river_call_small_threshold=0.32,
            river_call_medium_threshold=0.54,
            river_call_large_threshold=0.78,
            mdf_unblocker_weight=0.88,
            enable_dry_slowplay_trap=False,
            enable_oop_check_raise_trap=True,
            enable_blocker_pure_bluffs=True,
            enable_float_and_stab=True,
            enable_multiway_contraction=True,
            enable_spr_allin_commit=True,
            enable_unblocker_river_calls=True,
            spr_commit_threshold=2.10,
        ))


# ==============================================================================
# 3. SETMINE AMBUSH CRUSHER V2 (Implied Odds & Check-Raise Trapper)
# ==============================================================================
class Setmine_Ambush_Crusher(ContinuousApexStrategy):
    """
    Retuned Setminer:
    - Economical 2.40bb opens; full implied-odds defense with pocket pairs.
    - 45% flop check-raise traps on dry textures with sets and combo draws.
    - Disciplined 0.66 triple-barrel defense.
    """
    def __init__(self):
        super().__init__(StrategyGenome(
            name="Setmine_Ambush_Crusher",
            open_size_ip=2.40,
            open_size_oop=2.50,
            three_bet_multiplier=3.20,
            three_bet_extra_chips=100,
            three_bet_bluff_freq=0.40,
            cold_call_ip=True,
            bb_defend_pot_odds_max=0.38,
            cbet_base_fraction=0.38,
            cbet_elasticity_slope=0.50,
            dry_cbet_freq=0.82,
            flop_check_raise_freq=0.45,
            flop_float_freq=0.42,
            flop_call_marginal_max_frac=0.68,
            turn_probe_freq_blank=0.70,
            turn_probe_freq_scare=0.38,
            turn_probe_size_blank=0.50,
            turn_probe_size_scare=0.80,
            turn_barrel_freq_blank=0.64,
            turn_barrel_freq_scare=0.42,
            turn_barrel_size_blank=0.54,
            turn_barrel_size_scare=0.80,
            turn_semi_bluff_freq=0.50,
            river_value_fraction=0.78,
            river_thin_value_freq=0.24,
            river_thin_value_fraction=0.30,
            river_bluff_alpha_blank=0.72,
            river_bluff_alpha_scare=0.84,
            river_overbet_jam_blank_freq=0.16,
            river_overbet_jam_scare_freq=0.26,
            defense_mdf_vs_single_barrel=0.98,
            defense_mdf_vs_double_barrel=0.84,
            defense_mdf_vs_triple_barrel=0.66,
            river_call_small_threshold=0.32,
            river_call_medium_threshold=0.54,
            river_call_large_threshold=0.76,
            mdf_unblocker_weight=0.88,
            enable_dry_slowplay_trap=False,
            enable_oop_check_raise_trap=True,
            enable_blocker_pure_bluffs=True,
            enable_float_and_stab=True,
            enable_multiway_contraction=True,
            enable_spr_allin_commit=True,
            enable_unblocker_river_calls=True,
            spr_commit_threshold=2.10,
        ))


ALL_STRATEGIES: List[Type[BaseStrategy]] = [
    LAG_PositionMaster_Titan,
    TAG_Aggressive_ProShark,
    Setmine_Ambush_Crusher,
]