#!/usr/bin/env python3
# ==============================================================================
# PRO CHAMPION & HIGH-STAKES SUITE: BENCHMARK TITANS
# Featuring the #1 Tournament Champion Doug Polk Maestro (+117 bb/100),
# HeadsUp Balanced Crusher, and Linus Solver Titan.
# ==============================================================================

from typing import List, Type

from constants import BaseStrategy
from strategy_helpers import ContinuousApexStrategy, StrategyGenome


# ==============================================================================
# 1. DOUG POLK HEADS-UP MAESTRO (Rank #1 Benchmark Winner: +117.20 bb/100)
# ==============================================================================
class Doug_Polk_HeadsUpMaestro(ContinuousApexStrategy):
    """
    Tournament Champion (+117.20 bb/100, +398,348 chips):
    - 2.45bb IP / 2.55bb OOP opens; 3.25x 3-bets with 46% bluffs.
    - 45% flop check-raise traps; 72% turn probes on blanks.
    - Disciplined river call thresholds preventing hero-call spew.
    """
    def __init__(self):
        super().__init__(StrategyGenome(
            name="Doug_Polk_HeadsUpMaestro",
            open_size_ip=2.45,
            open_size_oop=2.55,
            three_bet_multiplier=3.25,
            three_bet_extra_chips=100,
            three_bet_bluff_freq=0.46,
            cold_call_ip=True,
            bb_defend_pot_odds_max=0.36,
            dry_cbet_freq=0.85,
            cbet_base_fraction=0.38,
            cbet_elasticity_slope=0.52,
            flop_check_raise_freq=0.45,
            flop_float_freq=0.40,
            flop_call_marginal_max_frac=0.65,
            turn_probe_freq_blank=0.72,
            turn_probe_freq_scare=0.42,
            turn_probe_size_blank=0.48,
            turn_probe_size_scare=0.80,
            turn_barrel_freq_blank=0.64,
            turn_barrel_freq_scare=0.46,
            turn_barrel_size_blank=0.54,
            turn_barrel_size_scare=0.80,
            turn_semi_bluff_freq=0.50,
            river_value_fraction=0.72,
            river_thin_value_freq=0.25,
            river_thin_value_fraction=0.30,
            river_bluff_alpha_blank=0.75,
            river_bluff_alpha_scare=0.86,
            river_overbet_jam_blank_freq=0.15,
            river_overbet_jam_scare_freq=0.30,
            defense_mdf_vs_single_barrel=1.00,
            defense_mdf_vs_double_barrel=0.84,
            defense_mdf_vs_triple_barrel=0.66,
            bluff_raise_vs_delayed_cbet_freq=0.25,
            river_call_small_threshold=0.32,
            river_call_medium_threshold=0.54,
            river_call_large_threshold=0.78,
            river_call_overbet_unblocker_only=True,
            mdf_unblocker_weight=0.88,
            enable_oop_check_raise_trap=True,
            enable_blocker_pure_bluffs=True,
            enable_float_and_stab=True,
            enable_multiway_contraction=True,
            enable_spr_allin_commit=True,
            enable_unblocker_river_calls=True,
            spr_commit_threshold=2.10,
        ))


# ==============================================================================
# 2. HEADS-UP BALANCED CRUSHER (Leak-Fixed: Tightened River Triple-Barrel Defense)
# ==============================================================================
class HeadsUp_BalancedCrusher(ContinuousApexStrategy):
    """
    Retuned Crusher:
    - Tightened triple-barrel defense from 0.70 to 0.65.
    - Large river call threshold raised to 0.78 to stop paying off 3-barrels.
    - Retains lethal 40% flop C-bet and 42% check-raise ambushes.
    """
    def __init__(self):
        super().__init__(StrategyGenome(
            name="HeadsUp_BalancedCrusher",
            open_size_ip=2.45,
            open_size_oop=2.55,
            three_bet_multiplier=3.20,
            three_bet_extra_chips=100,
            three_bet_bluff_freq=0.45,
            cold_call_ip=True,
            bb_defend_pot_odds_max=0.36,
            dry_cbet_freq=0.86,
            cbet_base_fraction=0.40,
            cbet_elasticity_slope=0.55,
            flop_check_raise_freq=0.44,
            flop_float_freq=0.42,
            flop_call_marginal_max_frac=0.65,
            turn_probe_freq_blank=0.74,
            turn_probe_freq_scare=0.45,
            turn_probe_size_blank=0.48,
            turn_probe_size_scare=0.80,
            turn_barrel_freq_blank=0.64,
            turn_barrel_freq_scare=0.48,
            turn_barrel_size_blank=0.54,
            turn_barrel_size_scare=0.82,
            turn_semi_bluff_freq=0.50,
            river_value_fraction=0.72,
            river_thin_value_freq=0.25,
            river_thin_value_fraction=0.30,
            river_bluff_alpha_blank=0.74,
            river_bluff_alpha_scare=0.86,
            river_overbet_jam_blank_freq=0.14,
            river_overbet_jam_scare_freq=0.30,
            defense_mdf_vs_single_barrel=1.00,
            defense_mdf_vs_double_barrel=0.84,
            defense_mdf_vs_triple_barrel=0.65,
            bluff_raise_vs_delayed_cbet_freq=0.25,
            river_call_small_threshold=0.32,
            river_call_medium_threshold=0.54,
            river_call_large_threshold=0.78,
            river_call_overbet_unblocker_only=True,
            mdf_unblocker_weight=0.88,
            spr_commit_threshold=2.10,
            enable_dry_slowplay_trap=False,
            enable_oop_check_raise_trap=True,
            enable_blocker_pure_bluffs=True,
            enable_float_and_stab=True,
            enable_multiway_contraction=True,
            enable_spr_allin_commit=True,
            enable_unblocker_river_calls=True,
        ))


# ==============================================================================
# 3. LINUS LOELIGER SOLVER TITAN (High-Stakes GTO Benchmark: +19.02 bb/100)
# ==============================================================================
class Linus_Loeliger_SolverTitan(ContinuousApexStrategy):
    """
    World Elite GTO Benchmark (+19.02 bb/100, 52.2% W$SD):
    - Micro-C-betting (38%) with high frequency (85%).
    - Tightened triple-barrel defense (0.64) to maintain positive EV.
    """
    def __init__(self):
        super().__init__(StrategyGenome(
            name="Linus_Loeliger_SolverTitan",
            open_size_ip=2.40,
            open_size_oop=2.50,
            three_bet_multiplier=3.20,
            three_bet_extra_chips=100,
            three_bet_bluff_freq=0.44,
            cold_call_ip=True,
            bb_defend_pot_odds_max=0.36,
            dry_cbet_freq=0.85,
            cbet_base_fraction=0.38,
            cbet_elasticity_slope=0.50,
            flop_check_raise_freq=0.42,
            flop_float_freq=0.40,
            flop_call_marginal_max_frac=0.65,
            turn_probe_freq_blank=0.72,
            turn_probe_freq_scare=0.40,
            turn_probe_size_blank=0.48,
            turn_probe_size_scare=0.80,
            turn_barrel_freq_blank=0.62,
            turn_barrel_freq_scare=0.44,
            turn_barrel_size_blank=0.52,
            turn_barrel_size_scare=0.80,
            turn_semi_bluff_freq=0.50,
            river_value_fraction=0.72,
            river_thin_value_freq=0.25,
            river_thin_value_fraction=0.30,
            river_bluff_alpha_blank=0.74,
            river_bluff_alpha_scare=0.86,
            river_overbet_jam_blank_freq=0.14,
            river_overbet_jam_scare_freq=0.28,
            defense_mdf_vs_single_barrel=0.98,
            defense_mdf_vs_double_barrel=0.84,
            defense_mdf_vs_triple_barrel=0.64,
            bluff_raise_vs_delayed_cbet_freq=0.25,
            river_call_small_threshold=0.32,
            river_call_medium_threshold=0.54,
            river_call_large_threshold=0.78,
            river_call_overbet_unblocker_only=True,
            mdf_unblocker_weight=0.90,
            enable_unblocker_river_calls=True,
            enable_blocker_pure_bluffs=True,
            enable_float_and_stab=True,
            enable_multiway_contraction=True,
            enable_spr_allin_commit=True,
            spr_commit_threshold=2.10,
        ))


ALL_STRATEGIES: List[Type[BaseStrategy]] = [
    Doug_Polk_HeadsUpMaestro,
    HeadsUp_BalancedCrusher,
    Linus_Loeliger_SolverTitan,
]