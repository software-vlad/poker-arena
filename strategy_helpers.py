
# # # # # # # ==============================================================================
# # # # # # # STRATEGY HELPER ENGINE: CONDITIONAL SUBGAME TENSORS, GENOME SCHEMA & EXECUTOR
# # # # # # # ==============================================================================

# # # # # # import os
# # # # # # import json
# # # # # # import random
# # # # # # from dataclasses import dataclass, field
# # # # # # from typing import Set, Type, Dict, Any, List, Optional

# # # # # # from constants import (
# # # # # #     ACTION_FOLD, ACTION_CHECK, ACTION_CALL, ACTION_RAISE,
# # # # # #     STREET_PREFLOP, STREET_FLOP, STREET_TURN, STREET_RIVER,
# # # # # #     STATE_UNOPENED, STATE_FACING_BET, STATE_FACING_RAISE, STATE_CHECKED_TO,
# # # # # #     ROLE_RFI_AGGR, ROLE_3BET_AGGR,
# # # # # #     LINE_NONE, LINE_CHECK, LINE_SINGLE_BARREL, LINE_DOUBLE_BARREL, LINE_TRIPLE_BARREL,
# # # # # #     LINE_DELAYED_CBET,
# # # # # #     BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE, BUCKET_MARGINAL_MADE,
# # # # # #     BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW,
# # # # # #     BUCKET_AIR_WITH_BLOCKERS, BUCKET_TRASH,
# # # # # #     BITMASK_UTG_169, BITMASK_MP_169, BITMASK_CO_169, BITMASK_BTN_169,
# # # # # #     BITMASK_SB_OPEN_169, BITMASK_BB_DEFEND_169,
# # # # # #     BITMASK_3BET_VALUE_169, BITMASK_3BET_BLUFF_169, BITMASK_4BET_JAM_169,
# # # # # #     Action, GameContext, BaseStrategy
# # # # # # )

# # # # # # SUITED_CONNECTORS_LIST = {
# # # # # #     "32s", "43s", "54s", "65s", "76s", "87s", "98s", "T9s", "JTs", "QJs", "KQs",
# # # # # #     "53s", "64s", "75s", "86s", "97s", "T8s", "J9s", "Q9s", "K9s"
# # # # # # }

# # # # # # @dataclass
# # # # # # class StrategyGenome:
# # # # # #     name: str

# # # # # #     # 1. Preflop Sizing & Frequencies
# # # # # #     open_size_ip: float = 2.40
# # # # # #     open_size_oop: float = 2.50
# # # # # #     three_bet_multiplier: float = 3.15
# # # # # #     three_bet_extra_chips: int = 100
# # # # # #     three_bet_bluff_freq: float = 0.46
# # # # # #     cold_call_ip: bool = True
# # # # # #     bb_defend_pot_odds_max: float = 0.35

# # # # # #     # 2. Flop C-Bet & Defense
# # # # # #     cbet_base_fraction: float = 0.30
# # # # # #     cbet_elasticity_slope: float = 0.55
# # # # # #     dry_cbet_freq: float = 0.85
# # # # # #     flop_check_raise_freq: float = 0.46
# # # # # #     flop_float_freq: float = 0.45
# # # # # #     flop_call_marginal_max_frac: float = 0.65

# # # # # #     # 3. Conditional Turn Probing & Barreling (Blank vs. Scare Cards)
# # # # # #     turn_probe_freq_blank: float = 0.72
# # # # # #     turn_probe_freq_scare: float = 0.38
# # # # # #     turn_probe_size_blank: float = 0.55
# # # # # #     turn_probe_size_scare: float = 0.85
# # # # # #     turn_barrel_freq_blank: float = 0.68
# # # # # #     turn_barrel_freq_scare: float = 0.45
# # # # # #     turn_barrel_size_blank: float = 0.60
# # # # # #     turn_barrel_size_scare: float = 0.85
# # # # # #     turn_semi_bluff_freq: float = 0.55

# # # # # #     # 4. Conditional River Value & Bluffing (Blank vs. Scare Cards)
# # # # # #     river_value_fraction: float = 0.85
# # # # # #     river_thin_value_freq: float = 0.20
# # # # # #     river_thin_value_fraction: float = 0.35
# # # # # #     river_bluff_alpha_blank: float = 0.76
# # # # # #     river_bluff_alpha_scare: float = 0.86
# # # # # #     river_overbet_jam_blank_freq: float = 0.20
# # # # # #     river_overbet_jam_scare_freq: float = 0.40

# # # # # #     # 5. Multi-Street Line Memory & MDF Defense Scaling
# # # # # #     defense_mdf_vs_single_barrel: float = 0.95
# # # # # #     defense_mdf_vs_double_barrel: float = 0.85
# # # # # #     defense_mdf_vs_triple_barrel: float = 0.70
# # # # # #     bluff_raise_vs_delayed_cbet_freq: float = 0.30

# # # # # #     # 6. River Hero-Calling Matrix Thresholds
# # # # # #     river_call_small_threshold: float = 0.30
# # # # # #     river_call_medium_threshold: float = 0.50
# # # # # #     river_call_large_threshold: float = 0.70
# # # # # #     river_call_overbet_unblocker_only: bool = False
# # # # # #     mdf_unblocker_weight: float = 0.86

# # # # # #     # 7. Deceptive Traps & Toggles
# # # # # #     enable_dry_slowplay_trap: bool = False
# # # # # #     trap_dryness_threshold: float = 0.25
# # # # # #     trap_frequency: float = 0.40
# # # # # #     enable_oop_check_raise_trap: bool = True
# # # # # #     enable_blocker_pure_bluffs: bool = True
# # # # # #     enable_float_and_stab: bool = True
# # # # # #     enable_multiway_contraction: bool = True
# # # # # #     enable_spr_allin_commit: bool = True
# # # # # #     enable_unblocker_river_calls: bool = True
# # # # # #     spr_commit_threshold: float = 2.20

# # # # # #     # 8. Online Action & Looseness Overrides
# # # # # #     play_all_pairs: bool = True            # Never fold 22, 33, 44, 55, 66 preflop!
# # # # # #     play_suited_connectors: bool = True   # Plays 32s, 43s, 54s, 65s, 76s, etc.
# # # # # #     play_suited_aces: bool = True         # Plays A2s-A5s from any seat
# # # # # #     defend_wide_preflop: bool = True      # Wide defense vs min-raises / standard opens
# # # # # #     chase_draws: bool = True              # Stays in with flush draws / straights / gutshots
# # # # # #     sticky_marginal_calls: bool = True    # Holds on to pairs against standard flop/turn bets
# # # # # #     max_value_extraction: bool = True     # Punishes callers with 85%-125% pot sizing on monsters


# # # # # # class ContinuousApexStrategy(BaseStrategy):
# # # # # #     def __init__(self, genome: StrategyGenome):
# # # # # #         super().__init__(genome.name)
# # # # # #         self.genome: StrategyGenome = genome

# # # # # #     def act(self, ctx: GameContext) -> Action:
# # # # # #         g = self.genome
# # # # # #         rng = random.random()
# # # # # #         idx = ctx.canonical_idx
# # # # # #         can = ctx.canonical_hand

# # # # # #         is_pair = len(can) == 2 and can[0] == can[1]
# # # # # #         is_connector = can in SUITED_CONNECTORS_LIST
# # # # # #         is_suited_ace = can.startswith("A") and can.endswith("s") and len(can) == 3

# # # # # #         # 1. Preflop Logic
# # # # # #         if ctx.street == STREET_PREFLOP:
# # # # # #             if ctx.facing_action == STATE_UNOPENED:
# # # # # #                 pos = ctx.position_name
# # # # # #                 is_open = False

# # # # # #                 if pos == "SB": is_open = bool((BITMASK_SB_OPEN_169 >> idx) & 1)
# # # # # #                 elif pos in ["BTN", "BTN/SB"]: is_open = bool((BITMASK_BTN_169 >> idx) & 1)
# # # # # #                 elif pos == "CO": is_open = bool((BITMASK_CO_169 >> idx) & 1)
# # # # # #                 elif "MP" in pos or pos == "HJ": is_open = bool((BITMASK_MP_169 >> idx) & 1)
# # # # # #                 else: is_open = bool((BITMASK_UTG_169 >> idx) & 1)

# # # # # #                 # Looseness Overrides (Open 22+, 43s+, A2s+)
# # # # # #                 if g.play_all_pairs and is_pair: is_open = True
# # # # # #                 if g.play_suited_connectors and is_connector: is_open = True
# # # # # #                 if g.play_suited_aces and is_suited_ace: is_open = True

# # # # # #                 if is_open:
# # # # # #                     size_bb = g.open_size_ip if ctx.is_in_position else g.open_size_oop
# # # # # #                     chip_size = max(240, int(size_bb * 100))
# # # # # #                     return Action(ACTION_RAISE, chip_size)
# # # # # #                 return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

# # # # # #             # Facing standard open / 3-bet
# # # # # #             if ctx.to_call <= 450:
# # # # # #                 is_3b_val = bool((BITMASK_3BET_VALUE_169 >> idx) & 1)
# # # # # #                 is_3b_bluff = bool((BITMASK_3BET_BLUFF_169 >> idx) & 1)
                
# # # # # #                 if is_3b_val:
# # # # # #                     amt = int(ctx.to_call * g.three_bet_multiplier + g.three_bet_extra_chips)
# # # # # #                     return Action(ACTION_RAISE, amt)
# # # # # #                 if is_3b_bluff and rng < g.three_bet_bluff_freq:
# # # # # #                     amt = int(ctx.to_call * g.three_bet_multiplier + g.three_bet_extra_chips)
# # # # # #                     return Action(ACTION_RAISE, amt)

# # # # # #                 # Set-mining and implied-odds calling
# # # # # #                 if g.play_all_pairs and is_pair:
# # # # # #                     return Action(ACTION_CALL)
# # # # # #                 if g.play_suited_connectors and is_connector:
# # # # # #                     return Action(ACTION_CALL)
# # # # # #                 if g.play_suited_aces and is_suited_ace:
# # # # # #                     return Action(ACTION_CALL)
# # # # # #                 if g.defend_wide_preflop and (ctx.is_in_position or ctx.position_name in ["BB", "SB"]):
# # # # # #                     if bool((BITMASK_BB_DEFEND_169 >> idx) & 1) or is_connector:
# # # # # #                         return Action(ACTION_CALL)

# # # # # #                 if g.cold_call_ip and ctx.is_in_position and bool((BITMASK_CO_169 >> idx) & 1):
# # # # # #                     return Action(ACTION_CALL)
# # # # # #                 if ctx.position_name == "BB" and ctx.pot_odds <= g.bb_defend_pot_odds_max and bool((BITMASK_BB_DEFEND_169 >> idx) & 1):
# # # # # #                     return Action(ACTION_CALL)

# # # # # #                 return Action(ACTION_FOLD)

# # # # # #             # Facing 4-Bet / Shove
# # # # # #             if bool((BITMASK_4BET_JAM_169 >> idx) & 1):
# # # # # #                 return Action(ACTION_RAISE, ctx.sizes.all_in())
# # # # # #             if ctx.canonical_hand in ["QQ", "JJ", "TT"] and rng < 0.65:
# # # # # #                 return Action(ACTION_CALL)
# # # # # #             if g.play_all_pairs and is_pair and ctx.spr > 6.0 and rng < 0.35:
# # # # # #                 return Action(ACTION_CALL)
# # # # # #             return Action(ACTION_FOLD)

# # # # # #         is_multiway = (g.enable_multiway_contraction and ctx.num_active_players >= 3)
# # # # # #         is_scare = ctx.texture.is_scare_card or ctx.texture.turn_completes_draw
# # # # # #         is_blank = ctx.texture.is_brick_runout and not is_scare

# # # # # #         # 2. Postflop: Checked to Hero
# # # # # #         if ctx.facing_action == STATE_CHECKED_TO:
# # # # # #             if g.enable_spr_allin_commit and ctx.spr <= g.spr_commit_threshold and ctx.street in [STREET_TURN, STREET_RIVER]:
# # # # # #                 if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE]:
# # # # # #                     return Action(ACTION_RAISE, ctx.sizes.all_in())

# # # # # #             if ctx.street == STREET_FLOP:
# # # # # #                 if g.enable_oop_check_raise_trap and not ctx.is_in_position and ctx.hero_role in [ROLE_RFI_AGGR, ROLE_3BET_AGGR]:
# # # # # #                     if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_COMBO_DRAW] and rng < g.flop_check_raise_freq:
# # # # # #                         return Action(ACTION_CHECK)

# # # # # #                 if ctx.hero_role in [ROLE_RFI_AGGR, ROLE_3BET_AGGR]:
# # # # # #                     if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE]:
# # # # # #                         cbet_frac = 0.60 if g.max_value_extraction else 0.40
# # # # # #                         return Action(ACTION_RAISE, ctx.sizes.elastic_bet(cbet_frac))
# # # # # #                     if ctx.texture.favors_aggressor and rng < g.dry_cbet_freq:
# # # # # #                         return Action(ACTION_RAISE, ctx.compute_continuous_size(g.cbet_base_fraction, g.cbet_elasticity_slope))
# # # # # #                     if ctx.texture.wetness_score >= 0.50 and ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_COMBO_DRAW]:
# # # # # #                         return Action(ACTION_RAISE, ctx.compute_continuous_size(0.65, 0.25))

# # # # # #             if ctx.street == STREET_TURN:
# # # # # #                 if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# # # # # #                     turn_sz = 1.00 if g.max_value_extraction else (g.turn_barrel_size_scare if is_scare else g.turn_barrel_size_blank)
# # # # # #                     return Action(ACTION_RAISE, ctx.compute_continuous_size(turn_sz, 0.25))

# # # # # #                 if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
# # # # # #                     turn_sz = 0.85 if g.max_value_extraction else 0.60
# # # # # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(turn_sz))

# # # # # #                 if ctx.bucket.category_name in [BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW] and rng < g.turn_semi_bluff_freq:
# # # # # #                     return Action(ACTION_RAISE, ctx.compute_continuous_size(g.turn_barrel_size_blank, 0.15))

# # # # # #                 if g.enable_float_and_stab and ctx.is_in_position and not is_multiway:
# # # # # #                     probe_freq = g.turn_probe_freq_scare if is_scare else g.turn_probe_freq_blank
# # # # # #                     probe_size = g.turn_probe_size_scare if is_scare else g.turn_probe_size_blank
# # # # # #                     if rng < probe_freq:
# # # # # #                         if ctx.bucket.category_name in [BUCKET_STRONG_VALUE, BUCKET_AIR_WITH_BLOCKERS, BUCKET_MARGINAL_MADE]:
# # # # # #                             return Action(ACTION_RAISE, ctx.sizes.elastic_bet(probe_size))

# # # # # #             if ctx.street == STREET_RIVER:
# # # # # #                 if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# # # # # #                     jam_freq = g.river_overbet_jam_scare_freq if is_scare else g.river_overbet_jam_blank_freq
# # # # # #                     if (rng < jam_freq or g.max_value_extraction) and not is_multiway:
# # # # # #                         return Action(ACTION_RAISE, ctx.sizes.overbet(1.35))
# # # # # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_value_fraction))

# # # # # #                 if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
# # # # # #                     val_sz = 0.85 if g.max_value_extraction else 0.55
# # # # # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(val_sz))

# # # # # #                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE and rng < g.river_thin_value_freq:
# # # # # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_thin_value_fraction))

# # # # # #                 if g.enable_blocker_pure_bluffs and ctx.bucket.category_name == BUCKET_AIR_WITH_BLOCKERS and not is_multiway:
# # # # # #                     alpha_mult = g.river_bluff_alpha_scare if is_scare else g.river_bluff_alpha_blank
# # # # # #                     if rng < (ctx.alpha * alpha_mult):
# # # # # #                         return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_value_fraction))

# # # # # #             return Action(ACTION_CHECK)

# # # # # #         # 3. Postflop: Facing Bet / Raise
# # # # # #         if ctx.facing_action in [STATE_FACING_BET, STATE_FACING_RAISE]:
# # # # # #             if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# # # # # #                 if ctx.street in [STREET_FLOP, STREET_TURN] and rng < g.flop_check_raise_freq:
# # # # # #                     return Action(ACTION_RAISE, ctx.to_call * 3 + ctx.pot)
# # # # # #                 if ctx.street == STREET_RIVER and (rng < 0.65 or g.max_value_extraction):
# # # # # #                     return Action(ACTION_RAISE, ctx.to_call * 3 + ctx.pot)
# # # # # #                 return Action(ACTION_CALL)

# # # # # #             if ctx.bucket.category_name in [BUCKET_STRONG_VALUE, BUCKET_COMBO_DRAW]:
# # # # # #                 return Action(ACTION_CALL)

# # # # # #             # Sticky draw chasing
# # # # # #             if g.chase_draws and ctx.bucket.category_name in [BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW]:
# # # # # #                 if ctx.pot_odds <= 0.38 or (ctx.street == STREET_FLOP and ctx.facing_bet_fraction <= 0.75):
# # # # # #                     return Action(ACTION_CALL)

# # # # # #             if ctx.street == STREET_FLOP:
# # # # # #                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
# # # # # #                     call_max = g.flop_call_marginal_max_frac if not g.sticky_marginal_calls else 0.85
# # # # # #                     if ctx.to_call <= (ctx.pot * call_max):
# # # # # #                         return Action(ACTION_CALL)
# # # # # #                 if rng < g.flop_float_freq and (ctx.bucket.category_name in [BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW] or ctx.blockers.blocks_top_pair):
# # # # # #                     return Action(ACTION_CALL)

# # # # # #             if ctx.street == STREET_TURN:
# # # # # #                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
# # # # # #                     if g.sticky_marginal_calls and ctx.facing_bet_fraction <= 0.65:
# # # # # #                         return Action(ACTION_CALL)
# # # # # #                     mdf_barrel_scale = g.defense_mdf_vs_double_barrel if ctx.previous_street_action == LINE_SINGLE_BARREL else g.defense_mdf_vs_single_barrel
# # # # # #                     if ctx.bucket.rank_score >= (ctx.pot_odds * mdf_barrel_scale):
# # # # # #                         return Action(ACTION_CALL)

# # # # # #             if ctx.street == STREET_RIVER and ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
# # # # # #                 frac = ctx.facing_bet_fraction
# # # # # #                 triple_barrel_penalty = g.defense_mdf_vs_triple_barrel if ctx.previous_street_action == LINE_DOUBLE_BARREL else 1.0

# # # # # #                 if frac > 1.15:
# # # # # #                     if ctx.blockers.unblocks_busted_draws and rng < (ctx.mdf * g.mdf_unblocker_weight * triple_barrel_penalty):
# # # # # #                         return Action(ACTION_CALL)
# # # # # #                     return Action(ACTION_FOLD)
# # # # # #                 elif frac >= 0.75:
# # # # # #                     if ctx.bucket.rank_score >= g.river_call_large_threshold or (g.sticky_marginal_calls and rng < 0.40):
# # # # # #                         return Action(ACTION_CALL)
# # # # # #                 elif frac >= 0.35:
# # # # # #                     if ctx.bucket.rank_score >= g.river_call_medium_threshold or g.sticky_marginal_calls:
# # # # # #                         return Action(ACTION_CALL)
# # # # # #                 else:
# # # # # #                     if ctx.bucket.rank_score >= g.river_call_small_threshold or g.sticky_marginal_calls:
# # # # # #                         return Action(ACTION_CALL)

# # # # # #             return Action(ACTION_FOLD)

# # # # # #         return Action(ACTION_CHECK if ctx.to_call == 0 else Action(ACTION_FOLD))

# # # # # # def create_strategy_from_genome(genome: StrategyGenome) -> Type[BaseStrategy]:
# # # # # #     class DerivedStrategy(ContinuousApexStrategy):
# # # # # #         def __init__(self):
# # # # # #             super().__init__(genome)
# # # # # #     DerivedStrategy.__name__ = genome.name
# # # # # #     DerivedStrategy.__qualname__ = genome.name
# # # # # #     return DerivedStrategy

# # # # # # def load_vaulted_genomes(vault_dir: str = "genomes") -> List[Type[BaseStrategy]]:
# # # # # #     vaulted = []
# # # # # #     if not os.path.exists(vault_dir):
# # # # # #         os.makedirs(vault_dir, exist_ok=True)
# # # # # #         return vaulted

# # # # # #     valid_fields = StrategyGenome.__dataclass_fields__.keys()

# # # # # #     for filename in sorted(os.listdir(vault_dir)):
# # # # # #         if filename.endswith(".json"):
# # # # # #             try:
# # # # # #                 filepath = os.path.join(vault_dir, filename)
# # # # # #                 with open(filepath, "r") as f:
# # # # # #                     raw_data = json.load(f)

# # # # # #                 if "turn_probe_freq" in raw_data and "turn_probe_freq_blank" not in raw_data:
# # # # # #                     raw_data["turn_probe_freq_blank"] = raw_data["turn_probe_freq"]
# # # # # #                     raw_data["turn_probe_freq_scare"] = round(raw_data["turn_probe_freq"] * 0.6, 3)
# # # # # #                 if "turn_probe_fraction" in raw_data and "turn_probe_size_blank" not in raw_data:
# # # # # #                     raw_data["turn_probe_size_blank"] = raw_data["turn_probe_fraction"]
# # # # # #                     raw_data["turn_probe_size_scare"] = round(raw_data["turn_probe_fraction"] * 1.5, 3)
# # # # # #                 if "turn_barrel_fraction" in raw_data and "turn_barrel_size_blank" not in raw_data:
# # # # # #                     raw_data["turn_barrel_size_blank"] = raw_data["turn_barrel_fraction"]
# # # # # #                     raw_data["turn_barrel_size_scare"] = round(raw_data["turn_barrel_fraction"] * 1.3, 3)
# # # # # #                 if "river_bluff_alpha_mult" in raw_data and "river_bluff_alpha_blank" not in raw_data:
# # # # # #                     raw_data["river_bluff_alpha_blank"] = raw_data["river_bluff_alpha_mult"]
# # # # # #                     raw_data["river_bluff_alpha_scare"] = round(raw_data["river_bluff_alpha_mult"] * 1.15, 3)
# # # # # #                 if "river_overbet_jam_freq" in raw_data and "river_overbet_jam_blank_freq" not in raw_data:
# # # # # #                     raw_data["river_overbet_jam_blank_freq"] = raw_data["river_overbet_jam_freq"]
# # # # # #                     raw_data["river_overbet_jam_scare_freq"] = round(raw_data["river_overbet_jam_freq"] * 1.4, 3)

# # # # # #                 filtered = {k: v for k, v in raw_data.items() if k in valid_fields}
# # # # # #                 genome = StrategyGenome(**filtered)
# # # # # #                 cls = create_strategy_from_genome(genome)
# # # # # #                 vaulted.append(cls)
# # # # # #             except Exception:
# # # # # #                 pass
# # # # # #     return vaulted

# # # # # # ==============================================================================
# # # # # # STRATEGY HELPER ENGINE: CONDITIONAL SUBGAME TENSORS, GENOME SCHEMA & EXECUTOR
# # # # # # ==============================================================================

# # # # # import os
# # # # # import json
# # # # # import random
# # # # # from dataclasses import dataclass, field
# # # # # from typing import Set, Type, Dict, Any, List, Optional

# # # # # from constants import (
# # # # #     ACTION_FOLD, ACTION_CHECK, ACTION_CALL, ACTION_RAISE,
# # # # #     STREET_PREFLOP, STREET_FLOP, STREET_TURN, STREET_RIVER,
# # # # #     STATE_UNOPENED, STATE_FACING_BET, STATE_FACING_RAISE, STATE_CHECKED_TO,
# # # # #     ROLE_RFI_AGGR, ROLE_3BET_AGGR,
# # # # #     LINE_NONE, LINE_CHECK, LINE_SINGLE_BARREL, LINE_DOUBLE_BARREL, LINE_TRIPLE_BARREL,
# # # # #     LINE_DELAYED_CBET,
# # # # #     BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE, BUCKET_MARGINAL_MADE,
# # # # #     BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW,
# # # # #     BUCKET_AIR_WITH_BLOCKERS, BUCKET_TRASH,
# # # # #     BITMASK_UTG_169, BITMASK_MP_169, BITMASK_CO_169, BITMASK_BTN_169,
# # # # #     BITMASK_SB_OPEN_169, BITMASK_BB_DEFEND_169,
# # # # #     BITMASK_3BET_VALUE_169, BITMASK_3BET_BLUFF_169, BITMASK_4BET_JAM_169,
# # # # #     Action, GameContext, BaseStrategy
# # # # # )

# # # # # SUITED_CONNECTORS_LIST = {
# # # # #     "32s", "43s", "54s", "65s", "76s", "87s", "98s", "T9s", "JTs", "QJs", "KQs",
# # # # #     "53s", "64s", "75s", "86s", "97s", "T8s", "J9s", "Q9s", "K9s"
# # # # # }

# # # # # @dataclass
# # # # # class StrategyGenome:
# # # # #     name: str

# # # # #     # 1. Preflop Sizing & Frequencies
# # # # #     open_size_ip: float = 2.40
# # # # #     open_size_oop: float = 2.50
# # # # #     three_bet_multiplier: float = 3.15
# # # # #     three_bet_extra_chips: int = 100
# # # # #     three_bet_bluff_freq: float = 0.46
# # # # #     cold_call_ip: bool = True
# # # # #     bb_defend_pot_odds_max: float = 0.35

# # # # #     # 2. Flop C-Bet & Defense
# # # # #     cbet_base_fraction: float = 0.30
# # # # #     cbet_elasticity_slope: float = 0.55
# # # # #     dry_cbet_freq: float = 0.85
# # # # #     flop_check_raise_freq: float = 0.46
# # # # #     flop_float_freq: float = 0.45
# # # # #     flop_call_marginal_max_frac: float = 0.65

# # # # #     # 3. Conditional Turn Probing & Barreling (Blank vs. Scare Cards)
# # # # #     turn_probe_freq_blank: float = 0.72
# # # # #     turn_probe_freq_scare: float = 0.38
# # # # #     turn_probe_size_blank: float = 0.55
# # # # #     turn_probe_size_scare: float = 0.85
# # # # #     turn_barrel_freq_blank: float = 0.68
# # # # #     turn_barrel_freq_scare: float = 0.45
# # # # #     turn_barrel_size_blank: float = 0.60
# # # # #     turn_barrel_size_scare: float = 0.85
# # # # #     turn_semi_bluff_freq: float = 0.55

# # # # #     # 4. Conditional River Value & Bluffing (Blank vs. Scare Cards)
# # # # #     river_value_fraction: float = 0.85
# # # # #     river_thin_value_freq: float = 0.20
# # # # #     river_thin_value_fraction: float = 0.35
# # # # #     river_bluff_alpha_blank: float = 0.76
# # # # #     river_bluff_alpha_scare: float = 0.86
# # # # #     river_overbet_jam_blank_freq: float = 0.20
# # # # #     river_overbet_jam_scare_freq: float = 0.40

# # # # #     # 5. Multi-Street Line Memory & MDF Defense Scaling
# # # # #     defense_mdf_vs_single_barrel: float = 0.95
# # # # #     defense_mdf_vs_double_barrel: float = 0.85
# # # # #     defense_mdf_vs_triple_barrel: float = 0.70
# # # # #     bluff_raise_vs_delayed_cbet_freq: float = 0.30

# # # # #     # 6. River Hero-Calling Matrix Thresholds
# # # # #     river_call_small_threshold: float = 0.30
# # # # #     river_call_medium_threshold: float = 0.50
# # # # #     river_call_large_threshold: float = 0.70
# # # # #     river_call_overbet_unblocker_only: bool = False
# # # # #     mdf_unblocker_weight: float = 0.86

# # # # #     # 7. Deceptive Traps & Toggles
# # # # #     enable_dry_slowplay_trap: bool = False
# # # # #     trap_dryness_threshold: float = 0.25
# # # # #     trap_frequency: float = 0.40
# # # # #     enable_oop_check_raise_trap: bool = True
# # # # #     enable_blocker_pure_bluffs: bool = True
# # # # #     enable_float_and_stab: bool = True
# # # # #     enable_multiway_contraction: bool = True
# # # # #     enable_spr_allin_commit: bool = True
# # # # #     enable_unblocker_river_calls: bool = True
# # # # #     spr_commit_threshold: float = 2.20

# # # # #     # 8. Online Action Overrides (Defaulted to False to avoid benchmark homogenization)
# # # # #     play_all_pairs: bool = False            # Plays 22, 33, 44, 55, 66 preflop
# # # # #     play_suited_connectors: bool = False   # Plays 32s, 43s, 54s, 65s, 76s, etc.
# # # # #     play_suited_aces: bool = False         # Plays A2s-A5s from any seat
# # # # #     defend_wide_preflop: bool = False      # Wide defense vs min-raises / standard opens
# # # # #     chase_draws: bool = False              # Won't fold flush / straight / gutshot draws
# # # # #     sticky_marginal_calls: bool = False    # Holds on to pairs against flop/turn bets
# # # # #     max_value_extraction: bool = False     # Bets 85%-125% pot on made hands to get "A LOT"


# # # # # class ContinuousApexStrategy(BaseStrategy):
# # # # #     def __init__(self, genome: StrategyGenome):
# # # # #         super().__init__(genome.name)
# # # # #         self.genome: StrategyGenome = genome

# # # # #     def act(self, ctx: GameContext) -> Action:
# # # # #         g = self.genome
# # # # #         rng = random.random()
# # # # #         idx = ctx.canonical_idx
# # # # #         can = ctx.canonical_hand

# # # # #         is_pair = len(can) == 2 and can[0] == can[1]
# # # # #         is_connector = can in SUITED_CONNECTORS_LIST
# # # # #         is_suited_ace = can.startswith("A") and can.endswith("s") and len(can) == 3

# # # # #         # 1. Preflop Logic
# # # # #         if ctx.street == STREET_PREFLOP:
# # # # #             if ctx.facing_action == STATE_UNOPENED:
# # # # #                 pos = ctx.position_name
# # # # #                 is_open = False

# # # # #                 if pos == "SB": is_open = bool((BITMASK_SB_OPEN_169 >> idx) & 1)
# # # # #                 elif pos in ["BTN", "BTN/SB"]: is_open = bool((BITMASK_BTN_169 >> idx) & 1)
# # # # #                 elif pos == "CO": is_open = bool((BITMASK_CO_169 >> idx) & 1)
# # # # #                 elif "MP" in pos or pos == "HJ": is_open = bool((BITMASK_MP_169 >> idx) & 1)
# # # # #                 else: is_open = bool((BITMASK_UTG_169 >> idx) & 1)

# # # # #                 # Looseness Overrides
# # # # #                 if getattr(g, "play_all_pairs", False) and is_pair: is_open = True
# # # # #                 if getattr(g, "play_suited_connectors", False) and is_connector: is_open = True
# # # # #                 if getattr(g, "play_suited_aces", False) and is_suited_ace: is_open = True

# # # # #                 if is_open:
# # # # #                     size_bb = g.open_size_ip if ctx.is_in_position else g.open_size_oop
# # # # #                     chip_size = max(240, int(size_bb * 100))
# # # # #                     return Action(ACTION_RAISE, chip_size)
# # # # #                 return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

# # # # #             # Facing standard open / 3-bet
# # # # #             if ctx.to_call <= 450:
# # # # #                 is_3b_val = bool((BITMASK_3BET_VALUE_169 >> idx) & 1)
# # # # #                 is_3b_bluff = bool((BITMASK_3BET_BLUFF_169 >> idx) & 1)

# # # # #                 if is_3b_val:
# # # # #                     amt = int(ctx.to_call * g.three_bet_multiplier + g.three_bet_extra_chips)
# # # # #                     return Action(ACTION_RAISE, amt)
# # # # #                 if is_3b_bluff and rng < g.three_bet_bluff_freq:
# # # # #                     amt = int(ctx.to_call * g.three_bet_multiplier + g.three_bet_extra_chips)
# # # # #                     return Action(ACTION_RAISE, amt)

# # # # #                 # Set-mining and implied-odds calling
# # # # #                 if getattr(g, "play_all_pairs", False) and is_pair:
# # # # #                     return Action(ACTION_CALL)
# # # # #                 if getattr(g, "play_suited_connectors", False) and is_connector:
# # # # #                     return Action(ACTION_CALL)
# # # # #                 if getattr(g, "play_suited_aces", False) and is_suited_ace:
# # # # #                     return Action(ACTION_CALL)
# # # # #                 if getattr(g, "defend_wide_preflop", False) and (ctx.is_in_position or ctx.position_name in ["BB", "SB"]):
# # # # #                     if bool((BITMASK_BB_DEFEND_169 >> idx) & 1) or is_connector:
# # # # #                         return Action(ACTION_CALL)

# # # # #                 if g.cold_call_ip and ctx.is_in_position and bool((BITMASK_CO_169 >> idx) & 1):
# # # # #                     return Action(ACTION_CALL)
# # # # #                 if ctx.position_name == "BB" and ctx.pot_odds <= g.bb_defend_pot_odds_max and bool((BITMASK_BB_DEFEND_169 >> idx) & 1):
# # # # #                     return Action(ACTION_CALL)

# # # # #                 return Action(ACTION_FOLD)

# # # # #             # Facing 4-Bet / Shove
# # # # #             if bool((BITMASK_4BET_JAM_169 >> idx) & 1):
# # # # #                 return Action(ACTION_RAISE, ctx.sizes.all_in())
# # # # #             if ctx.canonical_hand in ["QQ", "JJ", "TT"] and rng < 0.65:
# # # # #                 return Action(ACTION_CALL)
# # # # #             if getattr(g, "play_all_pairs", False) and is_pair and ctx.spr > 6.0 and rng < 0.35:
# # # # #                 return Action(ACTION_CALL)
# # # # #             return Action(ACTION_FOLD)

# # # # #         is_multiway = (g.enable_multiway_contraction and ctx.num_active_players >= 3)
# # # # #         is_scare = ctx.texture.is_scare_card or ctx.texture.turn_completes_draw
# # # # #         is_blank = ctx.texture.is_brick_runout and not is_scare

# # # # #         # 2. Postflop: Checked to Hero
# # # # #         if ctx.facing_action == STATE_CHECKED_TO:
# # # # #             if g.enable_spr_allin_commit and ctx.spr <= g.spr_commit_threshold and ctx.street in [STREET_TURN, STREET_RIVER]:
# # # # #                 if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE]:
# # # # #                     return Action(ACTION_RAISE, ctx.sizes.all_in())

# # # # #             if ctx.street == STREET_FLOP:
# # # # #                 if g.enable_oop_check_raise_trap and not ctx.is_in_position and ctx.hero_role in [ROLE_RFI_AGGR, ROLE_3BET_AGGR]:
# # # # #                     if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_COMBO_DRAW] and rng < g.flop_check_raise_freq:
# # # # #                         return Action(ACTION_CHECK)

# # # # #                 if ctx.hero_role in [ROLE_RFI_AGGR, ROLE_3BET_AGGR]:
# # # # #                     if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE]:
# # # # #                         cbet_frac = 0.60 if getattr(g, "max_value_extraction", False) else 0.40
# # # # #                         return Action(ACTION_RAISE, ctx.sizes.elastic_bet(cbet_frac))
# # # # #                     if ctx.texture.favors_aggressor and rng < g.dry_cbet_freq:
# # # # #                         return Action(ACTION_RAISE, ctx.compute_continuous_size(g.cbet_base_fraction, g.cbet_elasticity_slope))
# # # # #                     if ctx.texture.wetness_score >= 0.50 and ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_COMBO_DRAW]:
# # # # #                         return Action(ACTION_RAISE, ctx.compute_continuous_size(0.65, 0.25))

# # # # #             if ctx.street == STREET_TURN:
# # # # #                 if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# # # # #                     turn_sz = 1.00 if getattr(g, "max_value_extraction", False) else (g.turn_barrel_size_scare if is_scare else g.turn_barrel_size_blank)
# # # # #                     return Action(ACTION_RAISE, ctx.compute_continuous_size(turn_sz, 0.25))

# # # # #                 if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
# # # # #                     turn_sz = 0.85 if getattr(g, "max_value_extraction", False) else 0.60
# # # # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(turn_sz))

# # # # #                 if ctx.bucket.category_name in [BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW] and rng < g.turn_semi_bluff_freq:
# # # # #                     return Action(ACTION_RAISE, ctx.compute_continuous_size(g.turn_barrel_size_blank, 0.15))

# # # # #                 if g.enable_float_and_stab and ctx.is_in_position and not is_multiway:
# # # # #                     probe_freq = g.turn_probe_freq_scare if is_scare else g.turn_probe_freq_blank
# # # # #                     probe_size = g.turn_probe_size_scare if is_scare else g.turn_probe_size_blank
# # # # #                     if rng < probe_freq:
# # # # #                         if ctx.bucket.category_name in [BUCKET_STRONG_VALUE, BUCKET_AIR_WITH_BLOCKERS, BUCKET_MARGINAL_MADE]:
# # # # #                             return Action(ACTION_RAISE, ctx.sizes.elastic_bet(probe_size))

# # # # #             if ctx.street == STREET_RIVER:
# # # # #                 if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# # # # #                     jam_freq = g.river_overbet_jam_scare_freq if is_scare else g.river_overbet_jam_blank_freq
# # # # #                     if (rng < jam_freq or getattr(g, "max_value_extraction", False)) and not is_multiway:
# # # # #                         return Action(ACTION_RAISE, ctx.sizes.overbet(1.35))
# # # # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_value_fraction))

# # # # #                 if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
# # # # #                     val_sz = 0.85 if getattr(g, "max_value_extraction", False) else 0.55
# # # # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(val_sz))

# # # # #                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE and rng < g.river_thin_value_freq:
# # # # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_thin_value_fraction))

# # # # #                 if g.enable_blocker_pure_bluffs and ctx.bucket.category_name == BUCKET_AIR_WITH_BLOCKERS and not is_multiway:
# # # # #                     alpha_mult = g.river_bluff_alpha_scare if is_scare else g.river_bluff_alpha_blank
# # # # #                     if rng < (ctx.alpha * alpha_mult):
# # # # #                         return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_value_fraction))

# # # # #             return Action(ACTION_CHECK)

# # # # #         # 3. Postflop: Facing Bet / Raise
# # # # #         if ctx.facing_action in [STATE_FACING_BET, STATE_FACING_RAISE]:
# # # # #             if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# # # # #                 if ctx.street in [STREET_FLOP, STREET_TURN] and rng < g.flop_check_raise_freq:
# # # # #                     return Action(ACTION_RAISE, ctx.to_call * 3 + ctx.pot)
# # # # #                 if ctx.street == STREET_RIVER and (rng < 0.65 or getattr(g, "max_value_extraction", False)):
# # # # #                     return Action(ACTION_RAISE, ctx.to_call * 3 + ctx.pot)
# # # # #                 return Action(ACTION_CALL)

# # # # #             if ctx.bucket.category_name in [BUCKET_STRONG_VALUE, BUCKET_COMBO_DRAW]:
# # # # #                 return Action(ACTION_CALL)

# # # # #             # Draw Chasing
# # # # #             if getattr(g, "chase_draws", False) and ctx.bucket.category_name in [BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW]:
# # # # #                 if ctx.pot_odds <= 0.38 or (ctx.street == STREET_FLOP and ctx.facing_bet_fraction <= 0.75):
# # # # #                     return Action(ACTION_CALL)

# # # # #             if ctx.street == STREET_FLOP:
# # # # #                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
# # # # #                     call_max = 0.85 if getattr(g, "sticky_marginal_calls", False) else g.flop_call_marginal_max_frac
# # # # #                     if ctx.to_call <= (ctx.pot * call_max):
# # # # #                         return Action(ACTION_CALL)
# # # # #                 if rng < g.flop_float_freq and (ctx.bucket.category_name in [BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW] or ctx.blockers.blocks_top_pair):
# # # # #                     return Action(ACTION_CALL)

# # # # #             if ctx.street == STREET_TURN:
# # # # #                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
# # # # #                     if getattr(g, "sticky_marginal_calls", False) and ctx.facing_bet_fraction <= 0.65:
# # # # #                         return Action(ACTION_CALL)
# # # # #                     mdf_barrel_scale = g.defense_mdf_vs_double_barrel if ctx.previous_street_action == LINE_SINGLE_BARREL else g.defense_mdf_vs_single_barrel
# # # # #                     if ctx.bucket.rank_score >= (ctx.pot_odds * mdf_barrel_scale):
# # # # #                         return Action(ACTION_CALL)

# # # # #             if ctx.street == STREET_RIVER and ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
# # # # #                 frac = ctx.facing_bet_fraction
# # # # #                 triple_barrel_penalty = g.defense_mdf_vs_triple_barrel if ctx.previous_street_action == LINE_DOUBLE_BARREL else 1.0

# # # # #                 if frac > 1.15:
# # # # #                     if ctx.blockers.unblocks_busted_draws and rng < (ctx.mdf * g.mdf_unblocker_weight * triple_barrel_penalty):
# # # # #                         return Action(ACTION_CALL)
# # # # #                     return Action(ACTION_FOLD)
# # # # #                 elif frac >= 0.75:
# # # # #                     if ctx.bucket.rank_score >= g.river_call_large_threshold or (getattr(g, "sticky_marginal_calls", False) and rng < 0.40):
# # # # #                         return Action(ACTION_CALL)
# # # # #                 elif frac >= 0.35:
# # # # #                     if ctx.bucket.rank_score >= g.river_call_medium_threshold or getattr(g, "sticky_marginal_calls", False):
# # # # #                         return Action(ACTION_CALL)
# # # # #                 else:
# # # # #                     if ctx.bucket.rank_score >= g.river_call_small_threshold or getattr(g, "sticky_marginal_calls", False):
# # # # #                         return Action(ACTION_CALL)

# # # # #             return Action(ACTION_FOLD)

# # # # #         return Action(ACTION_CHECK if ctx.to_call == 0 else Action(ACTION_FOLD))

# # # # # def create_strategy_from_genome(genome: StrategyGenome) -> Type[BaseStrategy]:
# # # # #     class DerivedStrategy(ContinuousApexStrategy):
# # # # #         def __init__(self):
# # # # #             super().__init__(genome)
# # # # #     DerivedStrategy.__name__ = genome.name
# # # # #     DerivedStrategy.__qualname__ = genome.name
# # # # #     return DerivedStrategy

# # # # # def load_vaulted_genomes(vault_dir: str = "genomes") -> List[Type[BaseStrategy]]:
# # # # #     vaulted = []
# # # # #     if not os.path.exists(vault_dir):
# # # # #         os.makedirs(vault_dir, exist_ok=True)
# # # # #         return vaulted

# # # # #     valid_fields = StrategyGenome.__dataclass_fields__.keys()

# # # # #     for filename in sorted(os.listdir(vault_dir)):
# # # # #         if filename.endswith(".json"):
# # # # #             try:
# # # # #                 filepath = os.path.join(vault_dir, filename)
# # # # #                 with open(filepath, "r") as f:
# # # # #                     raw_data = json.load(f)

# # # # #                 if "turn_probe_freq" in raw_data and "turn_probe_freq_blank" not in raw_data:
# # # # #                     raw_data["turn_probe_freq_blank"] = raw_data["turn_probe_freq"]
# # # # #                     raw_data["turn_probe_freq_scare"] = round(raw_data["turn_probe_freq"] * 0.6, 3)
# # # # #                 if "turn_probe_fraction" in raw_data and "turn_probe_size_blank" not in raw_data:
# # # # #                     raw_data["turn_probe_size_blank"] = raw_data["turn_probe_fraction"]
# # # # #                     raw_data["turn_probe_size_scare"] = round(raw_data["turn_probe_fraction"] * 1.5, 3)
# # # # #                 if "turn_barrel_fraction" in raw_data and "turn_barrel_size_blank" not in raw_data:
# # # # #                     raw_data["turn_barrel_size_blank"] = raw_data["turn_barrel_fraction"]
# # # # #                     raw_data["turn_barrel_size_scare"] = round(raw_data["turn_barrel_fraction"] * 1.3, 3)
# # # # #                 if "river_bluff_alpha_mult" in raw_data and "river_bluff_alpha_blank" not in raw_data:
# # # # #                     raw_data["river_bluff_alpha_blank"] = raw_data["river_bluff_alpha_mult"]
# # # # #                     raw_data["river_bluff_alpha_scare"] = round(raw_data["river_bluff_alpha_mult"] * 1.15, 3)
# # # # #                 if "river_overbet_jam_freq" in raw_data and "river_overbet_jam_blank_freq" not in raw_data:
# # # # #                     raw_data["river_overbet_jam_blank_freq"] = raw_data["river_overbet_jam_freq"]
# # # # #                     raw_data["river_overbet_jam_scare_freq"] = round(raw_data["river_overbet_jam_freq"] * 1.4, 3)

# # # # #                 filtered = {k: v for k, v in raw_data.items() if k in valid_fields}
# # # # #                 genome = StrategyGenome(**filtered)
# # # # #                 cls = create_strategy_from_genome(genome)
# # # # #                 vaulted.append(cls)
# # # # #             except Exception:
# # # # #                 pass
# # # # #     return vaulted


# # # # # ==============================================================================
# # # # # STRATEGY HELPER ENGINE: CONDITIONAL SUBGAME TENSORS, GENOME SCHEMA & EXECUTOR
# # # # # Dynamic Heads-Up 74% opens, unlocked caller-in-position betting, 3.0x check-raises
# # # # # ==============================================================================

# # # # import os
# # # # import json
# # # # import random
# # # # from dataclasses import dataclass, field
# # # # from typing import Set, Type, Dict, Any, List, Optional

# # # # from constants import (
# # # #     ACTION_FOLD, ACTION_CHECK, ACTION_CALL, ACTION_RAISE,
# # # #     STREET_PREFLOP, STREET_FLOP, STREET_TURN, STREET_RIVER,
# # # #     STATE_UNOPENED, STATE_FACING_BET, STATE_FACING_RAISE, STATE_CHECKED_TO,
# # # #     ROLE_RFI_AGGR, ROLE_3BET_AGGR, ROLE_CALLER_IP, ROLE_CALLER_OOP, ROLE_DEFENDER,
# # # #     LINE_NONE, LINE_CHECK, LINE_SINGLE_BARREL, LINE_DOUBLE_BARREL, LINE_TRIPLE_BARREL,
# # # #     LINE_DELAYED_CBET,
# # # #     BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE, BUCKET_MARGINAL_MADE,
# # # #     BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW,
# # # #     BUCKET_AIR_WITH_BLOCKERS, BUCKET_TRASH,
# # # #     BITMASK_UTG_169, BITMASK_MP_169, BITMASK_CO_169, BITMASK_BTN_169,
# # # #     BITMASK_SB_OPEN_169, BITMASK_BB_DEFEND_169, BITMASK_SB_DEFEND_169,
# # # #     BITMASK_HU_BTN_169, BITMASK_HU_BB_DEFEND_169,
# # # #     BITMASK_3BET_VALUE_169, BITMASK_3BET_BLUFF_169, BITMASK_4BET_JAM_169, BITMASK_4BET_BLUFF_169,
# # # #     Action, GameContext, BaseStrategy
# # # # )

# # # # @dataclass
# # # # class StrategyGenome:
# # # #     name: str

# # # #     # 1. Preflop Sizing & Frequencies
# # # #     open_size_ip: float = 2.40
# # # #     open_size_oop: float = 2.50
# # # #     three_bet_multiplier: float = 3.15
# # # #     three_bet_extra_chips: int = 100
# # # #     three_bet_bluff_freq: float = 0.46
# # # #     cold_call_ip: bool = True
# # # #     bb_defend_pot_odds_max: float = 0.35

# # # #     # 2. Flop C-Bet & Defense
# # # #     cbet_base_fraction: float = 0.33
# # # #     cbet_elasticity_slope: float = 0.50
# # # #     dry_cbet_freq: float = 0.85
# # # #     flop_check_raise_freq: float = 0.45
# # # #     flop_float_freq: float = 0.40
# # # #     flop_call_marginal_max_frac: float = 0.65

# # # #     # 3. Conditional Turn Probing & Barreling (Blank vs. Scare Cards)
# # # #     turn_probe_freq_blank: float = 0.70
# # # #     turn_probe_freq_scare: float = 0.40
# # # #     turn_probe_size_blank: float = 0.50
# # # #     turn_probe_size_scare: float = 0.85
# # # #     turn_barrel_freq_blank: float = 0.65
# # # #     turn_barrel_freq_scare: float = 0.45
# # # #     turn_barrel_size_blank: float = 0.55
# # # #     turn_barrel_size_scare: float = 0.80
# # # #     turn_semi_bluff_freq: float = 0.50

# # # #     # 4. Conditional River Value & Bluffing (Blank vs. Scare Cards)
# # # #     river_value_fraction: float = 0.75
# # # #     river_thin_value_freq: float = 0.18
# # # #     river_thin_value_fraction: float = 0.30
# # # #     river_bluff_alpha_blank: float = 0.75
# # # #     river_bluff_alpha_scare: float = 0.85
# # # #     river_overbet_jam_blank_freq: float = 0.15
# # # #     river_overbet_jam_scare_freq: float = 0.35

# # # #     # 5. Multi-Street Line Memory & MDF Defense Scaling
# # # #     defense_mdf_vs_single_barrel: float = 0.95
# # # #     defense_mdf_vs_double_barrel: float = 0.85
# # # #     defense_mdf_vs_triple_barrel: float = 0.75
# # # #     bluff_raise_vs_delayed_cbet_freq: float = 0.25

# # # #     # 6. River Hero-Calling Matrix Thresholds
# # # #     river_call_small_threshold: float = 0.30
# # # #     river_call_medium_threshold: float = 0.50
# # # #     river_call_large_threshold: float = 0.70
# # # #     river_call_overbet_unblocker_only: bool = True
# # # #     mdf_unblocker_weight: float = 0.86

# # # #     # 7. Deceptive Traps & Toggles
# # # #     enable_dry_slowplay_trap: bool = False
# # # #     trap_dryness_threshold: float = 0.25
# # # #     trap_frequency: float = 0.40
# # # #     enable_oop_check_raise_trap: bool = True
# # # #     enable_blocker_pure_bluffs: bool = True
# # # #     enable_float_and_stab: bool = True
# # # #     enable_multiway_contraction: bool = True
# # # #     enable_spr_allin_commit: bool = True
# # # #     enable_unblocker_river_calls: bool = True
# # # #     spr_commit_threshold: float = 2.20

# # # # class ContinuousApexStrategy(BaseStrategy):
# # # #     def __init__(self, genome: StrategyGenome):
# # # #         super().__init__(genome.name)
# # # #         self.genome: StrategyGenome = genome

# # # #     def act(self, ctx: GameContext) -> Action:
# # # #         g = self.genome
# # # #         rng = random.random()
# # # #         idx = ctx.canonical_idx
# # # #         can = ctx.canonical_hand

# # # #         # ----------------------------------------------------------------------
# # # #         # 1. PREFLOP
# # # #         # ----------------------------------------------------------------------
# # # #         if ctx.street == STREET_PREFLOP:
# # # #             if ctx.facing_action == STATE_UNOPENED:
# # # #                 pos = ctx.position_name
# # # #                 is_open = False

# # # #                 if ctx.num_active_players == 2:
# # # #                     if pos in ["BTN", "BTN/SB"]:
# # # #                         is_open = bool((BITMASK_HU_BTN_169 >> idx) & 1)
# # # #                 elif pos == "SB":
# # # #                     is_open = bool((BITMASK_SB_OPEN_169 >> idx) & 1)
# # # #                 elif pos in ["BTN", "BTN/SB"]:
# # # #                     is_open = bool((BITMASK_BTN_169 >> idx) & 1)
# # # #                 elif pos == "CO":
# # # #                     is_open = bool((BITMASK_CO_169 >> idx) & 1)
# # # #                 elif "MP" in pos or pos == "HJ":
# # # #                     is_open = bool((BITMASK_MP_169 >> idx) & 1)
# # # #                 else:
# # # #                     is_open = bool((BITMASK_UTG_169 >> idx) & 1)

# # # #                 if is_open:
# # # #                     size_bb = g.open_size_ip if ctx.is_in_position else g.open_size_oop
# # # #                     chip_size = max(240, int(size_bb * 100))
# # # #                     return Action(ACTION_RAISE, chip_size)
# # # #                 return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

# # # #             if ctx.to_call <= 450:
# # # #                 is_3b_val = bool((BITMASK_3BET_VALUE_169 >> idx) & 1)
# # # #                 is_3b_bluff = bool((BITMASK_3BET_BLUFF_169 >> idx) & 1)

# # # #                 base_bet_ref = max(ctx.to_call, ctx.sizes.current_high_bet)
# # # #                 mult = g.three_bet_multiplier if ctx.is_in_position else max(4.0, g.three_bet_multiplier * 1.25)
# # # #                 three_bet_amt = int(base_bet_ref * mult + g.three_bet_extra_chips)

# # # #                 if is_3b_val:
# # # #                     return Action(ACTION_RAISE, three_bet_amt)
# # # #                 if is_3b_bluff and rng < g.three_bet_bluff_freq:
# # # #                     return Action(ACTION_RAISE, three_bet_amt)

# # # #                 if ctx.num_active_players == 2:
# # # #                     if bool((BITMASK_HU_BB_DEFEND_169 >> idx) & 1) or ctx.pot_odds <= 0.35:
# # # #                         return Action(ACTION_CALL)
# # # #                 elif ctx.position_name == "SB" and bool((BITMASK_SB_DEFEND_169 >> idx) & 1):
# # # #                     return Action(ACTION_CALL)
# # # #                 elif ctx.position_name == "BB" and ctx.pot_odds <= g.bb_defend_pot_odds_max and bool((BITMASK_BB_DEFEND_169 >> idx) & 1):
# # # #                     return Action(ACTION_CALL)
# # # #                 elif g.cold_call_ip and ctx.is_in_position and bool((BITMASK_CO_169 >> idx) & 1):
# # # #                     return Action(ACTION_CALL)

# # # #                 return Action(ACTION_FOLD)

# # # #             if bool((BITMASK_4BET_JAM_169 >> idx) & 1):
# # # #                 return Action(ACTION_RAISE, ctx.sizes.all_in())
# # # #             if bool((BITMASK_4BET_BLUFF_169 >> idx) & 1) and rng < 0.35:
# # # #                 return Action(ACTION_RAISE, ctx.sizes.all_in())
# # # #             if ctx.canonical_hand in ["QQ", "JJ", "TT"] and rng < 0.65:
# # # #                 return Action(ACTION_CALL)
# # # #             return Action(ACTION_FOLD)

# # # #         is_multiway = (g.enable_multiway_contraction and ctx.num_active_players >= 3)
# # # #         is_scare = ctx.texture.is_scare_card or ctx.texture.turn_completes_draw
# # # #         is_blank = ctx.texture.is_brick_runout and not is_scare

# # # #         # ----------------------------------------------------------------------
# # # #         # 2. POSTFLOP: CHECKED TO HERO
# # # #         # ----------------------------------------------------------------------
# # # #         if ctx.facing_action == STATE_CHECKED_TO:
# # # #             if g.enable_spr_allin_commit and ctx.spr <= g.spr_commit_threshold and ctx.street in [STREET_TURN, STREET_RIVER]:
# # # #                 if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE]:
# # # #                     return Action(ACTION_RAISE, ctx.sizes.all_in())

# # # #             if ctx.street == STREET_FLOP:
# # # #                 if g.enable_oop_check_raise_trap and not ctx.is_in_position:
# # # #                     if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_COMBO_DRAW] and rng < g.flop_check_raise_freq:
# # # #                         return Action(ACTION_CHECK)

# # # #                 if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE]:
# # # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(0.55))
# # # #                 if ctx.hero_role in [ROLE_RFI_AGGR, ROLE_3BET_AGGR]:
# # # #                     if ctx.texture.favors_aggressor and rng < g.dry_cbet_freq:
# # # #                         return Action(ACTION_RAISE, ctx.compute_continuous_size(g.cbet_base_fraction, g.cbet_elasticity_slope))
# # # #                     if ctx.texture.wetness_score >= 0.50 and ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_COMBO_DRAW]:
# # # #                         return Action(ACTION_RAISE, ctx.compute_continuous_size(0.60, 0.25))

# # # #             if ctx.street == STREET_TURN:
# # # #                 if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# # # #                     turn_sz = g.turn_barrel_size_scare if is_scare else g.turn_barrel_size_blank
# # # #                     return Action(ACTION_RAISE, ctx.compute_continuous_size(turn_sz, 0.25))

# # # #                 if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
# # # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(0.65))

# # # #                 if ctx.bucket.category_name in [BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW] and rng < g.turn_semi_bluff_freq:
# # # #                     return Action(ACTION_RAISE, ctx.compute_continuous_size(g.turn_barrel_size_blank, 0.15))

# # # #                 if g.enable_float_and_stab and ctx.is_in_position and not is_multiway:
# # # #                     probe_freq = g.turn_probe_freq_scare if is_scare else g.turn_probe_freq_blank
# # # #                     probe_size = g.turn_probe_size_scare if is_scare else g.turn_probe_size_blank
# # # #                     if rng < probe_freq:
# # # #                         if ctx.bucket.category_name in [BUCKET_STRONG_VALUE, BUCKET_AIR_WITH_BLOCKERS]:
# # # #                             return Action(ACTION_RAISE, ctx.sizes.elastic_bet(probe_size))

# # # #             if ctx.street == STREET_RIVER:
# # # #                 if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# # # #                     jam_freq = g.river_overbet_jam_scare_freq if is_scare else g.river_overbet_jam_blank_freq
# # # #                     if rng < jam_freq and not is_multiway:
# # # #                         return Action(ACTION_RAISE, ctx.sizes.overbet(1.35))
# # # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_value_fraction))

# # # #                 if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
# # # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(0.65))

# # # #                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE and rng < g.river_thin_value_freq:
# # # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_thin_value_fraction))

# # # #                 if g.enable_blocker_pure_bluffs and ctx.bucket.category_name == BUCKET_AIR_WITH_BLOCKERS and not is_multiway:
# # # #                     alpha_mult = g.river_bluff_alpha_scare if is_scare else g.river_bluff_alpha_blank
# # # #                     if rng < (ctx.alpha * alpha_mult):
# # # #                         return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_value_fraction))

# # # #             return Action(ACTION_CHECK)

# # # #         # ----------------------------------------------------------------------
# # # #         # 3. POSTFLOP: FACING BET OR RAISE
# # # #         # ----------------------------------------------------------------------
# # # #         if ctx.facing_action in [STATE_FACING_BET, STATE_FACING_RAISE]:
# # # #             if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# # # #                 if ctx.street in [STREET_FLOP, STREET_TURN] and rng < g.flop_check_raise_freq:
# # # #                     raise_target = ctx.sizes.current_high_bet + max(
# # # #                         ctx.sizes.min_raise_amount - ctx.sizes.current_high_bet,
# # # #                         int(ctx.pot * 0.65)
# # # #                     )
# # # #                     return Action(ACTION_RAISE, raise_target)
# # # #                 if ctx.street == STREET_RIVER:
# # # #                     return Action(ACTION_RAISE, ctx.sizes.all_in() if ctx.spr <= 2.5 else int(ctx.sizes.current_high_bet * 3.0))
# # # #                 return Action(ACTION_CALL)

# # # #             if ctx.bucket.category_name in [BUCKET_STRONG_VALUE, BUCKET_COMBO_DRAW]:
# # # #                 return Action(ACTION_CALL)

# # # #             if ctx.street < STREET_RIVER and ctx.bucket.category_name in [BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW]:
# # # #                 if ctx.pot_odds <= 0.35 or (ctx.street == STREET_FLOP and ctx.facing_bet_fraction <= 0.65):
# # # #                     return Action(ACTION_CALL)

# # # #             if ctx.street == STREET_FLOP:
# # # #                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE and ctx.to_call <= (ctx.pot * g.flop_call_marginal_max_frac):
# # # #                     return Action(ACTION_CALL)
# # # #                 if rng < g.flop_float_freq and ctx.blockers.blocks_top_pair:
# # # #                     return Action(ACTION_CALL)

# # # #             if ctx.street == STREET_TURN and ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
# # # #                 mdf_barrel_scale = g.defense_mdf_vs_double_barrel if ctx.previous_street_action == LINE_SINGLE_BARREL else g.defense_mdf_vs_single_barrel
# # # #                 if ctx.bucket.rank_score >= (ctx.pot_odds * mdf_barrel_scale):
# # # #                     return Action(ACTION_CALL)

# # # #             if ctx.street == STREET_RIVER and ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
# # # #                 frac = ctx.facing_bet_fraction
# # # #                 triple_barrel_penalty = g.defense_mdf_vs_triple_barrel if ctx.previous_street_action == LINE_DOUBLE_BARREL else 1.0

# # # #                 if frac > 1.15:
# # # #                     if ctx.blockers.unblocks_busted_draws and rng < (ctx.mdf * g.mdf_unblocker_weight * triple_barrel_penalty):
# # # #                         return Action(ACTION_CALL)
# # # #                     return Action(ACTION_FOLD)
# # # #                 elif frac >= 0.75:
# # # #                     if ctx.bucket.rank_score >= g.river_call_large_threshold:
# # # #                         return Action(ACTION_CALL)
# # # #                 elif frac >= 0.35:
# # # #                     if ctx.bucket.rank_score >= g.river_call_medium_threshold:
# # # #                         return Action(ACTION_CALL)
# # # #                 else:
# # # #                     if ctx.bucket.rank_score >= g.river_call_small_threshold:
# # # #                         return Action(ACTION_CALL)

# # # #             return Action(ACTION_FOLD)

# # # #         return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

# # # # def create_strategy_from_genome(genome: StrategyGenome) -> Type[BaseStrategy]:
# # # #     class DerivedStrategy(ContinuousApexStrategy):
# # # #         def __init__(self):
# # # #             super().__init__(genome)
# # # #     DerivedStrategy.__name__ = genome.name
# # # #     DerivedStrategy.__qualname__ = genome.name
# # # #     return DerivedStrategy

# # # # def load_vaulted_genomes(vault_dir: str = "genomes") -> List[Type[BaseStrategy]]:
# # # #     """Loads validated historical genomes from vault directory."""
# # # #     vaulted = []
# # # #     if not os.path.exists(vault_dir):
# # # #         os.makedirs(vault_dir, exist_ok=True)
# # # #         return vaulted

# # # #     valid_fields = StrategyGenome.__dataclass_fields__.keys()

# # # #     for filename in sorted(os.listdir(vault_dir)):
# # # #         if filename.endswith(".json"):
# # # #             try:
# # # #                 filepath = os.path.join(vault_dir, filename)
# # # #                 with open(filepath, "r") as f:
# # # #                     raw_data = json.load(f)

# # # #                 if "turn_probe_freq" in raw_data and "turn_probe_freq_blank" not in raw_data:
# # # #                     raw_data["turn_probe_freq_blank"] = raw_data["turn_probe_freq"]
# # # #                     raw_data["turn_probe_freq_scare"] = round(raw_data["turn_probe_freq"] * 0.6, 3)
# # # #                 if "turn_probe_fraction" in raw_data and "turn_probe_size_blank" not in raw_data:
# # # #                     raw_data["turn_probe_size_blank"] = raw_data["turn_probe_fraction"]
# # # #                     raw_data["turn_probe_size_scare"] = round(raw_data["turn_probe_fraction"] * 1.5, 3)
# # # #                 if "turn_barrel_fraction" in raw_data and "turn_barrel_size_blank" not in raw_data:
# # # #                     raw_data["turn_barrel_size_blank"] = raw_data["turn_barrel_fraction"]
# # # #                     raw_data["turn_barrel_size_scare"] = round(raw_data["turn_barrel_fraction"] * 1.3, 3)
# # # #                 if "river_bluff_alpha_mult" in raw_data and "river_bluff_alpha_blank" not in raw_data:
# # # #                     raw_data["river_bluff_alpha_blank"] = raw_data["river_bluff_alpha_mult"]
# # # #                     raw_data["river_bluff_alpha_scare"] = round(raw_data["river_bluff_alpha_mult"] * 1.15, 3)
# # # #                 if "river_overbet_jam_freq" in raw_data and "river_overbet_jam_blank_freq" not in raw_data:
# # # #                     raw_data["river_overbet_jam_blank_freq"] = raw_data["river_overbet_jam_freq"]
# # # #                     raw_data["river_overbet_jam_scare_freq"] = round(raw_data["river_overbet_jam_freq"] * 1.4, 3)

# # # #                 filtered = {k: v for k, v in raw_data.items() if k in valid_fields}
# # # #                 genome = StrategyGenome(**filtered)
# # # #                 cls = create_strategy_from_genome(genome)
# # # #                 vaulted.append(cls)
# # # #             except Exception:
# # # #                 pass
# # # #     return vaulted

# # # # ==============================================================================
# # # # STRATEGY HELPER ENGINE: CONDITIONAL SUBGAME TENSORS, GENOME SCHEMA & EXECUTOR
# # # # Bluff Belief & Detection Engine: Authentic river bluffs with blocker selection,
# # # # MDF-calibrated bluff-catching, and table-size aware preflop mechanics.
# # # # ==============================================================================

# # # import os
# # # import json
# # # import random
# # # from dataclasses import dataclass, field
# # # from typing import Set, Type, Dict, Any, List, Optional

# # # from constants import (
# # #     ACTION_FOLD, ACTION_CHECK, ACTION_CALL, ACTION_RAISE,
# # #     STREET_PREFLOP, STREET_FLOP, STREET_TURN, STREET_RIVER,
# # #     STATE_UNOPENED, STATE_FACING_BET, STATE_FACING_RAISE, STATE_CHECKED_TO,
# # #     ROLE_RFI_AGGR, ROLE_3BET_AGGR, ROLE_CALLER_IP, ROLE_CALLER_OOP, ROLE_DEFENDER,
# # #     LINE_NONE, LINE_CHECK, LINE_SINGLE_BARREL, LINE_DOUBLE_BARREL, LINE_TRIPLE_BARREL,
# # #     LINE_DELAYED_CBET,
# # #     BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE, BUCKET_MARGINAL_MADE,
# # #     BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW,
# # #     BUCKET_AIR_WITH_BLOCKERS, BUCKET_TRASH,
# # #     BITMASK_UTG_169, BITMASK_MP_169, BITMASK_CO_169, BITMASK_BTN_169,
# # #     BITMASK_SB_OPEN_169, BITMASK_BB_DEFEND_169, BITMASK_SB_DEFEND_169,
# # #     BITMASK_HU_BTN_169, BITMASK_HU_BB_DEFEND_169,
# # #     BITMASK_3BET_VALUE_169, BITMASK_3BET_BLUFF_169, BITMASK_4BET_JAM_169, BITMASK_4BET_BLUFF_169,
# # #     Action, GameContext, BaseStrategy
# # # )

# # # SUITED_CONNECTORS_LIST = {
# # #     "32s", "43s", "54s", "65s", "76s", "87s", "98s", "T9s", "JTs", "QJs", "KQs",
# # #     "53s", "64s", "75s", "86s", "97s", "T8s", "J9s", "Q9s", "K9s"
# # # }

# # # @dataclass
# # # class StrategyGenome:
# # #     name: str

# # #     # 1. Preflop Sizing & Frequencies
# # #     open_size_ip: float = 2.40
# # #     open_size_oop: float = 2.50
# # #     three_bet_multiplier: float = 3.25
# # #     three_bet_extra_chips: int = 100
# # #     three_bet_bluff_freq: float = 0.50
# # #     cold_call_ip: bool = True
# # #     bb_defend_pot_odds_max: float = 0.35

# # #     # 2. Flop C-Bet & Defense
# # #     cbet_base_fraction: float = 0.33
# # #     cbet_elasticity_slope: float = 0.50
# # #     dry_cbet_freq: float = 0.85
# # #     flop_check_raise_freq: float = 0.45
# # #     flop_float_freq: float = 0.40
# # #     flop_call_marginal_max_frac: float = 0.65

# # #     # 3. Conditional Turn Probing & Barreling (Blank vs. Scare Cards)
# # #     turn_probe_freq_blank: float = 0.70
# # #     turn_probe_freq_scare: float = 0.40
# # #     turn_probe_size_blank: float = 0.50
# # #     turn_probe_size_scare: float = 0.85
# # #     turn_barrel_freq_blank: float = 0.65
# # #     turn_barrel_freq_scare: float = 0.45
# # #     turn_barrel_size_blank: float = 0.55
# # #     turn_barrel_size_scare: float = 0.80
# # #     turn_semi_bluff_freq: float = 0.50

# # #     # 4. Conditional River Value & Bluffing (Blank vs. Scare Cards)
# # #     river_value_fraction: float = 0.75
# # #     river_thin_value_freq: float = 0.18
# # #     river_thin_value_fraction: float = 0.30
# # #     river_bluff_alpha_blank: float = 0.75
# # #     river_bluff_alpha_scare: float = 0.85
# # #     river_overbet_jam_blank_freq: float = 0.15
# # #     river_overbet_jam_scare_freq: float = 0.35

# # #     # 5. Multi-Street Line Memory & MDF Defense Scaling
# # #     defense_mdf_vs_single_barrel: float = 0.95
# # #     defense_mdf_vs_double_barrel: float = 0.85
# # #     defense_mdf_vs_triple_barrel: float = 0.75
# # #     bluff_raise_vs_delayed_cbet_freq: float = 0.25

# # #     # 6. River Hero-Calling Matrix Thresholds
# # #     river_call_small_threshold: float = 0.30
# # #     river_call_medium_threshold: float = 0.50
# # #     river_call_large_threshold: float = 0.70
# # #     river_call_overbet_unblocker_only: bool = True
# # #     mdf_unblocker_weight: float = 0.86

# # #     # 7. Deceptive Traps & Toggles
# # #     enable_dry_slowplay_trap: bool = False
# # #     trap_dryness_threshold: float = 0.25
# # #     trap_frequency: float = 0.40
# # #     enable_oop_check_raise_trap: bool = True
# # #     enable_blocker_pure_bluffs: bool = True
# # #     enable_float_and_stab: bool = True
# # #     enable_multiway_contraction: bool = True
# # #     enable_spr_allin_commit: bool = True
# # #     enable_unblocker_river_calls: bool = True
# # #     spr_commit_threshold: float = 2.20

# # # class ContinuousApexStrategy(BaseStrategy):
# # #     def __init__(self, genome: StrategyGenome):
# # #         super().__init__(genome.name)
# # #         self.genome: StrategyGenome = genome

# # #     def act(self, ctx: GameContext) -> Action:
# # #         g = self.genome
# # #         rng = random.random()
# # #         idx = ctx.canonical_idx
# # #         can = ctx.canonical_hand
# # #         is_pair = len(can) == 2 and can[0] == can[1]
# # #         is_connector = can in SUITED_CONNECTORS_LIST
# # #         is_suited_ace = can.startswith("A") and can.endswith("s") and len(can) == 3

# # #         # ----------------------------------------------------------------------
# # #         # 1. PREFLOP: Proactive Opening & Symmetrical 3-Betting
# # #         # ----------------------------------------------------------------------
# # #         if ctx.street == STREET_PREFLOP:
# # #             if ctx.facing_action == STATE_UNOPENED:
# # #                 pos = ctx.position_name
# # #                 is_open = False

# # #                 # Dynamic Heads-Up Table Awareness (2-Max format vs 6/9-Max format)
# # #                 if ctx.table_size == 2 or pos == "BTN/SB":
# # #                     if pos in ["BTN", "BTN/SB"]:
# # #                         is_open = bool((BITMASK_HU_BTN_169 >> idx) & 1)
# # #                 elif pos == "SB":
# # #                     is_open = bool((BITMASK_SB_OPEN_169 >> idx) & 1)
# # #                 elif pos in ["BTN", "BTN/SB"]:
# # #                     is_open = bool((BITMASK_BTN_169 >> idx) & 1)
# # #                 elif pos == "CO":
# # #                     is_open = bool((BITMASK_CO_169 >> idx) & 1)
# # #                 elif "MP" in pos or pos == "HJ":
# # #                     is_open = bool((BITMASK_MP_169 >> idx) & 1)
# # #                 else:
# # #                     is_open = bool((BITMASK_UTG_169 >> idx) & 1)

# # #                 if is_open:
# # #                     size_bb = g.open_size_ip if ctx.is_in_position else g.open_size_oop
# # #                     chip_size = max(240, int(size_bb * 100))
# # #                     return Action(ACTION_RAISE, chip_size)
# # #                 return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

# # #             # Facing an open or standard 3-bet (<= 4.5bb)
# # #             if ctx.to_call <= 450:
# # #                 is_3b_val = bool((BITMASK_3BET_VALUE_169 >> idx) & 1)
# # #                 is_3b_bluff = bool((BITMASK_3BET_BLUFF_169 >> idx) & 1)

# # #                 base_bet_ref = max(ctx.to_call, ctx.sizes.current_high_bet)
# # #                 mult = g.three_bet_multiplier if ctx.is_in_position else max(3.8, g.three_bet_multiplier * 1.20)
# # #                 three_bet_amt = int(base_bet_ref * mult + g.three_bet_extra_chips)

# # #                 if is_3b_val:
# # #                     return Action(ACTION_RAISE, three_bet_amt)
# # #                 if (is_3b_bluff or (can in ["KQs", "KJs", "QJs", "ATs"] and ctx.is_in_position)) and rng < g.three_bet_bluff_freq:
# # #                     return Action(ACTION_RAISE, three_bet_amt)

# # #                 # True Heads-Up table defend:
# # #                 if ctx.table_size == 2:
# # #                     if bool((BITMASK_HU_BB_DEFEND_169 >> idx) & 1) or is_pair or is_connector or is_suited_ace or ctx.pot_odds <= 0.35:
# # #                         return Action(ACTION_CALL)
# # #                 elif ctx.position_name == "SB":
# # #                     # SB 3-bet or fold policy: rarely flat call out of position
# # #                     if (is_pair or is_suited_ace) and ctx.pot_odds <= 0.28:
# # #                         return Action(ACTION_CALL)
# # #                     return Action(ACTION_FOLD)
# # #                 elif ctx.position_name == "BB":
# # #                     if bool((BITMASK_BB_DEFEND_169 >> idx) & 1) or is_pair or (is_connector and ctx.pot_odds <= 0.33):
# # #                         return Action(ACTION_CALL)
# # #                 elif g.cold_call_ip and ctx.is_in_position:
# # #                     if is_pair or can in ["KQs", "KJs", "QJs", "JTs", "T9s"]:
# # #                         return Action(ACTION_CALL)

# # #                 return Action(ACTION_FOLD)

# # #             if bool((BITMASK_4BET_JAM_169 >> idx) & 1):
# # #                 return Action(ACTION_RAISE, ctx.sizes.all_in())
# # #             if bool((BITMASK_4BET_BLUFF_169 >> idx) & 1) and rng < 0.35:
# # #                 return Action(ACTION_RAISE, ctx.sizes.all_in())
# # #             if ctx.canonical_hand in ["QQ", "JJ", "TT"] and rng < 0.65:
# # #                 return Action(ACTION_CALL)
# # #             return Action(ACTION_FOLD)

# # #         is_multiway = (g.enable_multiway_contraction and ctx.num_active_players >= 3)
# # #         is_scare = ctx.texture.is_scare_card or ctx.texture.turn_completes_draw
# # #         is_blank = ctx.texture.is_brick_runout and not is_scare

# # #         # ----------------------------------------------------------------------
# # #         # 2. POSTFLOP: CHECKED TO HERO
# # #         # ----------------------------------------------------------------------
# # #         if ctx.facing_action == STATE_CHECKED_TO:
# # #             if g.enable_spr_allin_commit and ctx.spr <= g.spr_commit_threshold and ctx.street in [STREET_TURN, STREET_RIVER]:
# # #                 if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE]:
# # #                     return Action(ACTION_RAISE, ctx.sizes.all_in())

# # #             if ctx.street == STREET_FLOP:
# # #                 if g.enable_oop_check_raise_trap and not ctx.is_in_position:
# # #                     if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_COMBO_DRAW] and rng < g.flop_check_raise_freq:
# # #                         return Action(ACTION_CHECK)

# # #                 if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE]:
# # #                     bet_pct = 0.70 if is_multiway else 0.55
# # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(bet_pct))
# # #                 if ctx.hero_role in [ROLE_RFI_AGGR, ROLE_3BET_AGGR]:
# # #                     if ctx.texture.favors_aggressor and rng < g.dry_cbet_freq:
# # #                         return Action(ACTION_RAISE, ctx.compute_continuous_size(g.cbet_base_fraction, g.cbet_elasticity_slope))
# # #                     if ctx.texture.wetness_score >= 0.50 and ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_COMBO_DRAW]:
# # #                         return Action(ACTION_RAISE, ctx.compute_continuous_size(0.60, 0.25))

# # #             if ctx.street == STREET_TURN:
# # #                 if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# # #                     turn_sz = g.turn_barrel_size_scare if is_scare else g.turn_barrel_size_blank
# # #                     return Action(ACTION_RAISE, ctx.compute_continuous_size(turn_sz, 0.25))

# # #                 if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
# # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(0.65))

# # #                 if ctx.bucket.category_name in [BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW] and rng < g.turn_semi_bluff_freq:
# # #                     return Action(ACTION_RAISE, ctx.compute_continuous_size(g.turn_barrel_size_blank, 0.15))

# # #                 if g.enable_float_and_stab and ctx.is_in_position and not is_multiway:
# # #                     probe_freq = g.turn_probe_freq_scare if is_scare else g.turn_probe_freq_blank
# # #                     probe_size = g.turn_probe_size_scare if is_scare else g.turn_probe_size_blank
# # #                     if rng < probe_freq:
# # #                         if ctx.bucket.category_name in [BUCKET_STRONG_VALUE, BUCKET_AIR_WITH_BLOCKERS]:
# # #                             return Action(ACTION_RAISE, ctx.sizes.elastic_bet(probe_size))

# # #             if ctx.street == STREET_RIVER:
# # #                 # 1. Super nuts: Value bet large or overbet jam
# # #                 if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# # #                     jam_freq = g.river_overbet_jam_scare_freq if is_scare else g.river_overbet_jam_blank_freq
# # #                     if rng < jam_freq and not is_multiway:
# # #                         return Action(ACTION_RAISE, ctx.sizes.overbet(1.35))
# # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_value_fraction))

# # #                 # 2. Strong value: 65%-75% pot value bet
# # #                 if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
# # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_value_fraction))

# # #                 # 3. Thin value: Bet small with good made hand
# # #                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE and rng < g.river_thin_value_freq:
# # #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_thin_value_fraction))

# # #                 # 4. CREDIBLE BLUFFING ENGINE:
# # #                 # Fired with busted draws / air with blockers at authentic alpha frequencies
# # #                 if g.enable_blocker_pure_bluffs and not is_multiway:
# # #                     bet_frac = g.river_value_fraction
# # #                     bet_alpha = bet_frac / (1.0 + bet_frac)
# # #                     has_blocker = ctx.blockers.has_nut_flush_blocker or ctx.blockers.has_second_nut_blocker or ctx.blockers.blocks_top_pair
# # #                     is_busted_board = (ctx.texture.wetness_score >= 0.35 and not ctx.texture.turn_completes_draw)

# # #                     if ctx.bucket.category_name == BUCKET_AIR_WITH_BLOCKERS and has_blocker:
# # #                         bluff_prob = bet_alpha * (g.river_bluff_alpha_scare if is_scare else g.river_bluff_alpha_blank)
# # #                         if rng < bluff_prob:
# # #                             return Action(ACTION_RAISE, ctx.sizes.elastic_bet(bet_frac))
# # #                     elif is_scare and ctx.bucket.category_name in [BUCKET_AIR_WITH_BLOCKERS, BUCKET_TRASH]:
# # #                         if rng < (bet_alpha * 0.40):
# # #                             return Action(ACTION_RAISE, ctx.sizes.elastic_bet(bet_frac))

# # #             return Action(ACTION_CHECK)

# # #         # ----------------------------------------------------------------------
# # #         # 3. POSTFLOP: FACING BET OR RAISE (THE BLUFF-CATCHING ENGINE)
# # #         # ----------------------------------------------------------------------
# # #         if ctx.facing_action in [STATE_FACING_BET, STATE_FACING_RAISE]:
# # #             if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# # #                 if ctx.street in [STREET_FLOP, STREET_TURN] and rng < g.flop_check_raise_freq:
# # #                     raise_target = ctx.sizes.current_high_bet + max(
# # #                         ctx.sizes.min_raise_amount - ctx.sizes.current_high_bet,
# # #                         int(ctx.pot * 0.65)
# # #                     )
# # #                     return Action(ACTION_RAISE, raise_target)
# # #                 if ctx.street == STREET_RIVER:
# # #                     return Action(ACTION_RAISE, ctx.sizes.all_in() if ctx.spr <= 2.5 else int(ctx.sizes.current_high_bet * 2.8))
# # #                 return Action(ACTION_CALL)

# # #             if ctx.bucket.category_name in [BUCKET_STRONG_VALUE, BUCKET_COMBO_DRAW]:
# # #                 # Flop & Turn: Allow combo draws to semi-bluff raise instead of 100% passive calling
# # #                 if ctx.street in [STREET_FLOP, STREET_TURN] and ctx.bucket.category_name == BUCKET_COMBO_DRAW and rng < 0.35:
# # #                     raise_target = ctx.sizes.current_high_bet + max(
# # #                         ctx.sizes.min_raise_amount - ctx.sizes.current_high_bet,
# # #                         int(ctx.pot * 0.60)
# # #                     )
# # #                     return Action(ACTION_RAISE, raise_target)
# # #                 return Action(ACTION_CALL)

# # #             # Semi-bluff draws on flop and turn
# # #             if ctx.street < STREET_RIVER and ctx.bucket.category_name in [BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW]:
# # #                 if ctx.pot_odds <= 0.35 or (ctx.street == STREET_FLOP and ctx.facing_bet_fraction <= 0.65):
# # #                     return Action(ACTION_CALL)

# # #             # Flop marginal made hands
# # #             if ctx.street == STREET_FLOP:
# # #                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE and ctx.to_call <= (ctx.pot * g.flop_call_marginal_max_frac):
# # #                     return Action(ACTION_CALL)
# # #                 if rng < g.flop_float_freq and ctx.blockers.blocks_top_pair:
# # #                     return Action(ACTION_CALL)

# # #             # Turn marginal made hands
# # #             if ctx.street == STREET_TURN and ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
# # #                 mdf_barrel_scale = g.defense_mdf_vs_double_barrel if ctx.previous_street_action == LINE_SINGLE_BARREL else g.defense_mdf_vs_single_barrel
# # #                 if ctx.bucket.rank_score >= (ctx.pot_odds * mdf_barrel_scale):
# # #                     return Action(ACTION_CALL)

# # #             # ------------------------------------------------------------------
# # #             # RIVER: DYNAMIC BLUFF-CATCHING & STORY BELIEF MODEL
# # #             # ------------------------------------------------------------------
# # #             if ctx.street == STREET_RIVER:
# # #                 frac = ctx.facing_bet_fraction

# # #                 # Strong Value (Overpair, TPTK, Two Pair):
# # #                 # In real poker: Never fold Overpair or TPTK to a single standard river bet heads-up!
# # #                 if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
# # #                     if frac <= 0.90:
# # #                         return Action(ACTION_CALL)
# # #                     if ctx.bucket.rank_score >= 0.82 or ctx.blockers.unblocks_busted_draws:
# # #                         return Action(ACTION_CALL)
# # #                     if rng < ctx.mdf:
# # #                         return Action(ACTION_CALL)
# # #                     return Action(ACTION_FOLD)

# # #                 # Marginal Made Hands (TPWK, Second Pair, Third Pair):
# # #                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
# # #                     # Rule 1: NEVER fold to tiny min-bets or weak probes (<= 25% pot)
# # #                     if frac <= 0.25:
# # #                         return Action(ACTION_CALL)

# # #                     # Rule 2: Small bet (25% - 45% pot): Top pair, second pair, and 3rd pair with good kickers call
# # #                     if frac <= 0.45:
# # #                         if ctx.bucket.rank_score >= 0.42:
# # #                             return Action(ACTION_CALL)
# # #                         return Action(ACTION_FOLD)

# # #                     # Rule 3: Standard bet (45% - 85% pot) - THE CORE BLUFF-CATCHING ARENA
# # #                     is_draw_heavy = (ctx.texture.wetness_score >= 0.35 and not ctx.texture.turn_completes_draw)
# # #                     unblocks_draws = ctx.blockers.unblocks_busted_draws

# # #                     bluff_factor = 1.0
# # #                     if is_draw_heavy: bluff_factor += 0.35
# # #                     if unblocks_draws: bluff_factor += 0.30
# # #                     if ctx.previous_street_action == LINE_DOUBLE_BARREL: bluff_factor += 0.15

# # #                     # Top Pair Weak Kicker (~0.62-0.66): Calls standard bets
# # #                     if ctx.bucket.rank_score >= 0.60:
# # #                         return Action(ACTION_CALL)

# # #                     # Second Pair (~0.52): Bluff-catches at MDF scaled by bluff belief!
# # #                     if ctx.bucket.rank_score >= 0.48:
# # #                         call_prob = min(0.95, ctx.mdf * bluff_factor * g.mdf_unblocker_weight)
# # #                         if rng < call_prob:
# # #                             return Action(ACTION_CALL)
# # #                         return Action(ACTION_FOLD)

# # #                     # Third Pair / Underpair: Catches only when runout had busted draws and unblocks them
# # #                     if is_draw_heavy and unblocks_draws and rng < (ctx.mdf * 0.45):
# # #                         return Action(ACTION_CALL)

# # #                     return Action(ACTION_FOLD)

# # #                 # Ace-High Bluff-Catching: Call small stabs on bricked boards with unblockers
# # #                 if ctx.bucket.category_name == BUCKET_AIR_WITH_BLOCKERS and not is_multiway:
# # #                     if frac <= 0.18:
# # #                         return Action(ACTION_CALL)
# # #                     if frac <= 0.60 and ctx.blockers.unblocks_busted_draws and ctx.blockers.has_nut_flush_blocker:
# # #                         if rng < (ctx.mdf * 0.22):
# # #                             return Action(ACTION_CALL)

# # #             return Action(ACTION_FOLD)

# # #         return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

# # # def create_strategy_from_genome(genome: StrategyGenome) -> Type[BaseStrategy]:
# # #     class DerivedStrategy(ContinuousApexStrategy):
# # #         def __init__(self):
# # #             super().__init__(genome)
# # #     DerivedStrategy.__name__ = genome.name
# # #     DerivedStrategy.__qualname__ = genome.name
# # #     return DerivedStrategy

# # # def load_vaulted_genomes(vault_dir: str = "genomes") -> List[Type[BaseStrategy]]:
# # #     """Loads validated historical genomes from vault directory."""
# # #     vaulted = []
# # #     if not os.path.exists(vault_dir):
# # #         os.makedirs(vault_dir, exist_ok=True)
# # #         return vaulted

# # #     valid_fields = StrategyGenome.__dataclass_fields__.keys()

# # #     for filename in sorted(os.listdir(vault_dir)):
# # #         if filename.endswith(".json"):
# # #             try:
# # #                 filepath = os.path.join(vault_dir, filename)
# # #                 with open(filepath, "r") as f:
# # #                     raw_data = json.load(f)

# # #                 if "turn_probe_freq" in raw_data and "turn_probe_freq_blank" not in raw_data:
# # #                     raw_data["turn_probe_freq_blank"] = raw_data["turn_probe_freq"]
# # #                     raw_data["turn_probe_freq_scare"] = round(raw_data["turn_probe_freq"] * 0.6, 3)
# # #                 if "turn_probe_fraction" in raw_data and "turn_probe_size_blank" not in raw_data:
# # #                     raw_data["turn_probe_size_blank"] = raw_data["turn_probe_fraction"]
# # #                     raw_data["turn_probe_size_scare"] = round(raw_data["turn_probe_fraction"] * 1.5, 3)
# # #                 if "turn_barrel_fraction" in raw_data and "turn_barrel_size_blank" not in raw_data:
# # #                     raw_data["turn_barrel_size_blank"] = raw_data["turn_barrel_fraction"]
# # #                     raw_data["turn_barrel_size_scare"] = round(raw_data["turn_barrel_fraction"] * 1.3, 3)
# # #                 if "river_bluff_alpha_mult" in raw_data and "river_bluff_alpha_blank" not in raw_data:
# # #                     raw_data["river_bluff_alpha_blank"] = raw_data["river_bluff_alpha_mult"]
# # #                     raw_data["river_bluff_alpha_scare"] = round(raw_data["river_bluff_alpha_mult"] * 1.15, 3)
# # #                 if "river_overbet_jam_freq" in raw_data and "river_overbet_jam_blank_freq" not in raw_data:
# # #                     raw_data["river_overbet_jam_blank_freq"] = raw_data["river_overbet_jam_freq"]
# # #                     raw_data["river_overbet_jam_scare_freq"] = round(raw_data["river_overbet_jam_freq"] * 1.4, 3)

# # #                 filtered = {k: v for k, v in raw_data.items() if k in valid_fields}
# # #                 genome = StrategyGenome(**filtered)
# # #                 cls = create_strategy_from_genome(genome)
# # #                 vaulted.append(cls)
# # #             except Exception:
# # #                 pass
# # #     return vaulted


# # #!/usr/bin/env python3
# # # ==============================================================================
# # # STRATEGY HELPER ENGINE: CONDITIONAL SUBGAME TENSORS, GENOME SCHEMA & EXECUTOR
# # # Fixed: River Strong Value Raising, Preflop Free Check Fallback, Draw Equity Protection
# # # ==============================================================================

# # import os
# # import json
# # import random
# # from dataclasses import dataclass, field
# # from typing import Set, Type, Dict, Any, List, Optional

# # from constants import (
# #     ACTION_FOLD, ACTION_CHECK, ACTION_CALL, ACTION_RAISE,
# #     STREET_PREFLOP, STREET_FLOP, STREET_TURN, STREET_RIVER,
# #     STATE_UNOPENED, STATE_FACING_BET, STATE_FACING_RAISE, STATE_CHECKED_TO,
# #     ROLE_RFI_AGGR, ROLE_3BET_AGGR, ROLE_CALLER_IP, ROLE_CALLER_OOP, ROLE_DEFENDER,
# #     LINE_NONE, LINE_CHECK, LINE_SINGLE_BARREL, LINE_DOUBLE_BARREL, LINE_TRIPLE_BARREL,
# #     LINE_DELAYED_CBET,
# #     BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE, BUCKET_MARGINAL_MADE,
# #     BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW,
# #     BUCKET_AIR_WITH_BLOCKERS, BUCKET_TRASH,
# #     BITMASK_UTG_169, BITMASK_MP_169, BITMASK_CO_169, BITMASK_BTN_169,
# #     BITMASK_SB_OPEN_169, BITMASK_BB_DEFEND_169, BITMASK_SB_DEFEND_169,
# #     BITMASK_HU_BTN_169, BITMASK_HU_BB_DEFEND_169,
# #     BITMASK_3BET_VALUE_169, BITMASK_3BET_BLUFF_169, BITMASK_4BET_JAM_169, BITMASK_4BET_BLUFF_169,
# #     Action, GameContext, BaseStrategy
# # )

# # SUITED_CONNECTORS_LIST = {
# #     "32s", "43s", "54s", "65s", "76s", "87s", "98s", "T9s", "JTs", "QJs", "KQs",
# #     "53s", "64s", "75s", "86s", "97s", "T8s", "J9s", "Q9s", "K9s"
# # }

# # @dataclass
# # class StrategyGenome:
# #     name: str

# #     # 1. Preflop Sizing & Frequencies
# #     open_size_ip: float = 2.40
# #     open_size_oop: float = 2.50
# #     three_bet_multiplier: float = 3.25
# #     three_bet_extra_chips: int = 100
# #     three_bet_bluff_freq: float = 0.50
# #     cold_call_ip: bool = True
# #     bb_defend_pot_odds_max: float = 0.35

# #     # 2. Flop C-Bet & Defense
# #     cbet_base_fraction: float = 0.33
# #     cbet_elasticity_slope: float = 0.50
# #     dry_cbet_freq: float = 0.85
# #     flop_check_raise_freq: float = 0.45
# #     flop_float_freq: float = 0.40
# #     flop_call_marginal_max_frac: float = 0.65

# #     # 3. Conditional Turn Probing & Barreling (Blank vs. Scare Cards)
# #     turn_probe_freq_blank: float = 0.70
# #     turn_probe_freq_scare: float = 0.40
# #     turn_probe_size_blank: float = 0.50
# #     turn_probe_size_scare: float = 0.85
# #     turn_barrel_freq_blank: float = 0.65
# #     turn_barrel_freq_scare: float = 0.45
# #     turn_barrel_size_blank: float = 0.55
# #     turn_barrel_size_scare: float = 0.80
# #     turn_semi_bluff_freq: float = 0.50

# #     # 4. Conditional River Value & Bluffing (Blank vs. Scare Cards)
# #     river_value_fraction: float = 0.75
# #     river_thin_value_freq: float = 0.18
# #     river_thin_value_fraction: float = 0.30
# #     river_bluff_alpha_blank: float = 0.75
# #     river_bluff_alpha_scare: float = 0.85
# #     river_overbet_jam_blank_freq: float = 0.15
# #     river_overbet_jam_scare_freq: float = 0.35

# #     # 5. Multi-Street Line Memory & MDF Defense Scaling
# #     defense_mdf_vs_single_barrel: float = 0.95
# #     defense_mdf_vs_double_barrel: float = 0.85
# #     defense_mdf_vs_triple_barrel: float = 0.75
# #     bluff_raise_vs_delayed_cbet_freq: float = 0.25

# #     # 6. River Hero-Calling Matrix Thresholds
# #     river_call_small_threshold: float = 0.30
# #     river_call_medium_threshold: float = 0.50
# #     river_call_large_threshold: float = 0.70
# #     river_call_overbet_unblocker_only: bool = True
# #     mdf_unblocker_weight: float = 0.86

# #     # 7. Deceptive Traps & Toggles
# #     enable_dry_slowplay_trap: bool = False
# #     trap_dryness_threshold: float = 0.25
# #     trap_frequency: float = 0.40
# #     enable_oop_check_raise_trap: bool = True
# #     enable_blocker_pure_bluffs: bool = True
# #     enable_float_and_stab: bool = True
# #     enable_multiway_contraction: bool = True
# #     enable_spr_allin_commit: bool = True
# #     enable_unblocker_river_calls: bool = True
# #     spr_commit_threshold: float = 2.20

# # class ContinuousApexStrategy(BaseStrategy):
# #     def __init__(self, genome: StrategyGenome):
# #         super().__init__(genome.name)
# #         self.genome: StrategyGenome = genome

# #     def act(self, ctx: GameContext) -> Action:
# #         g = self.genome
# #         rng = random.random()
# #         idx = ctx.canonical_idx
# #         can = ctx.canonical_hand
# #         is_pair = len(can) == 2 and can[0] == can[1]
# #         is_connector = can in SUITED_CONNECTORS_LIST
# #         is_suited_ace = can.startswith("A") and can.endswith("s") and len(can) == 3

# #         # ----------------------------------------------------------------------
# #         # 1. PREFLOP
# #         # ----------------------------------------------------------------------
# #         if ctx.street == STREET_PREFLOP:
# #             is_unopened_scenario = (ctx.facing_action in [STATE_UNOPENED, STATE_CHECKED_TO]) or (ctx.to_call == 0)

# #             if is_unopened_scenario:
# #                 pos = ctx.position_name
# #                 is_open = False

# #                 if ctx.table_size == 2 or pos in ["BTN", "BTN/SB"]:
# #                     is_open = bool((BITMASK_HU_BTN_169 >> idx) & 1)
# #                 elif pos == "SB":
# #                     is_open = bool((BITMASK_SB_OPEN_169 >> idx) & 1)
# #                 elif pos == "CO":
# #                     is_open = bool((BITMASK_CO_169 >> idx) & 1)
# #                 elif "MP" in pos or pos == "HJ":
# #                     is_open = bool((BITMASK_MP_169 >> idx) & 1)
# #                 else:
# #                     is_open = bool((BITMASK_UTG_169 >> idx) & 1)

# #                 if is_open:
# #                     size_bb = g.open_size_ip if ctx.is_in_position else g.open_size_oop
# #                     chip_size = max(240, int(size_bb * 100))
# #                     return Action(ACTION_RAISE, chip_size)

# #                 # Never fold preflop when checking is free
# #                 return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

# #             # Facing an open or standard 3-bet (<= 4.5bb)
# #             if ctx.to_call <= 450:
# #                 is_3b_val = bool((BITMASK_3BET_VALUE_169 >> idx) & 1)
# #                 is_3b_bluff = bool((BITMASK_3BET_BLUFF_169 >> idx) & 1)

# #                 base_bet_ref = max(ctx.to_call, ctx.sizes.current_high_bet)
# #                 mult = g.three_bet_multiplier if ctx.is_in_position else max(3.8, g.three_bet_multiplier * 1.20)
# #                 three_bet_amt = int(base_bet_ref * mult + g.three_bet_extra_chips)

# #                 if is_3b_val:
# #                     return Action(ACTION_RAISE, three_bet_amt)
# #                 if (is_3b_bluff or (can in ["KQs", "KJs", "QJs", "ATs"] and ctx.is_in_position)) and rng < g.three_bet_bluff_freq:
# #                     return Action(ACTION_RAISE, three_bet_amt)

# #                 if ctx.to_call == 0:
# #                     return Action(ACTION_CHECK)

# #                 if ctx.table_size == 2:
# #                     if bool((BITMASK_HU_BB_DEFEND_169 >> idx) & 1) or is_pair or is_connector or is_suited_ace or ctx.pot_odds <= 0.35:
# #                         return Action(ACTION_CALL)
# #                 elif ctx.position_name == "SB":
# #                     if (is_pair or is_suited_ace) and ctx.pot_odds <= 0.28:
# #                         return Action(ACTION_CALL)
# #                     return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)
# #                 elif ctx.position_name == "BB":
# #                     if bool((BITMASK_BB_DEFEND_169 >> idx) & 1) or is_pair or (is_connector and ctx.pot_odds <= 0.33):
# #                         return Action(ACTION_CALL)
# #                 elif g.cold_call_ip and ctx.is_in_position:
# #                     if is_pair or can in ["KQs", "KJs", "QJs", "JTs", "T9s"]:
# #                         return Action(ACTION_CALL)

# #                 return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

# #             if bool((BITMASK_4BET_JAM_169 >> idx) & 1):
# #                 return Action(ACTION_RAISE, ctx.sizes.all_in())
# #             if bool((BITMASK_4BET_BLUFF_169 >> idx) & 1) and rng < 0.35:
# #                 return Action(ACTION_RAISE, ctx.sizes.all_in())
# #             if ctx.canonical_hand in ["QQ", "JJ", "TT"] and rng < 0.65:
# #                 return Action(ACTION_CALL)
# #             return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

# #         is_multiway = (g.enable_multiway_contraction and ctx.num_active_players >= 3)
# #         is_scare = ctx.texture.is_scare_card or ctx.texture.turn_completes_draw
# #         is_blank = ctx.texture.is_brick_runout and not is_scare

# #         # ----------------------------------------------------------------------
# #         # 2. POSTFLOP: CHECKED TO HERO
# #         # ----------------------------------------------------------------------
# #         if ctx.facing_action == STATE_CHECKED_TO:
# #             if g.enable_spr_allin_commit and ctx.spr <= g.spr_commit_threshold and ctx.street in [STREET_TURN, STREET_RIVER]:
# #                 if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE]:
# #                     return Action(ACTION_RAISE, ctx.sizes.all_in())

# #             if ctx.street == STREET_FLOP:
# #                 if g.enable_oop_check_raise_trap and not ctx.is_in_position:
# #                     if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_COMBO_DRAW] and rng < g.flop_check_raise_freq:
# #                         return Action(ACTION_CHECK)

# #                 if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE]:
# #                     bet_pct = 0.70 if is_multiway else 0.55
# #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(bet_pct))
# #                 if ctx.hero_role in [ROLE_RFI_AGGR, ROLE_3BET_AGGR]:
# #                     if ctx.texture.favors_aggressor and rng < g.dry_cbet_freq:
# #                         return Action(ACTION_RAISE, ctx.compute_continuous_size(g.cbet_base_fraction, g.cbet_elasticity_slope))
# #                     if ctx.texture.wetness_score >= 0.50 and ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_COMBO_DRAW]:
# #                         return Action(ACTION_RAISE, ctx.compute_continuous_size(0.60, 0.25))

# #             if ctx.street == STREET_TURN:
# #                 if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# #                     turn_sz = g.turn_barrel_size_scare if is_scare else g.turn_barrel_size_blank
# #                     return Action(ACTION_RAISE, ctx.compute_continuous_size(turn_sz, 0.25))

# #                 if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
# #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(0.65))

# #                 if ctx.bucket.category_name in [BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW] and rng < g.turn_semi_bluff_freq:
# #                     return Action(ACTION_RAISE, ctx.compute_continuous_size(g.turn_barrel_size_blank, 0.15))

# #                 if g.enable_float_and_stab and ctx.is_in_position and not is_multiway:
# #                     probe_freq = g.turn_probe_freq_scare if is_scare else g.turn_probe_freq_blank
# #                     probe_size = g.turn_probe_size_scare if is_scare else g.turn_probe_size_blank
# #                     if rng < probe_freq:
# #                         if ctx.bucket.category_name in [BUCKET_STRONG_VALUE, BUCKET_AIR_WITH_BLOCKERS]:
# #                             return Action(ACTION_RAISE, ctx.sizes.elastic_bet(probe_size))

# #             if ctx.street == STREET_RIVER:
# #                 if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# #                     jam_freq = g.river_overbet_jam_scare_freq if is_scare else g.river_overbet_jam_blank_freq
# #                     if rng < jam_freq and not is_multiway:
# #                         return Action(ACTION_RAISE, ctx.sizes.overbet(1.35))
# #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_value_fraction))

# #                 if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
# #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_value_fraction))

# #                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE and rng < g.river_thin_value_freq:
# #                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_thin_value_fraction))

# #                 if g.enable_blocker_pure_bluffs and not is_multiway:
# #                     bet_frac = g.river_value_fraction
# #                     bet_alpha = bet_frac / (1.0 + bet_frac)
# #                     has_blocker = ctx.blockers.has_nut_flush_blocker or ctx.blockers.has_second_nut_blocker or ctx.blockers.blocks_top_pair

# #                     if ctx.bucket.category_name == BUCKET_AIR_WITH_BLOCKERS and has_blocker:
# #                         bluff_prob = bet_alpha * (g.river_bluff_alpha_scare if is_scare else g.river_bluff_alpha_blank)
# #                         if rng < bluff_prob:
# #                             return Action(ACTION_RAISE, ctx.sizes.elastic_bet(bet_frac))
# #                     elif is_scare and ctx.bucket.category_name in [BUCKET_AIR_WITH_BLOCKERS, BUCKET_TRASH]:
# #                         if rng < (bet_alpha * 0.40):
# #                             return Action(ACTION_RAISE, ctx.sizes.elastic_bet(bet_frac))

# #             return Action(ACTION_CHECK)

# #         # ----------------------------------------------------------------------
# #         # 3. POSTFLOP: FACING BET OR RAISE
# #         # ----------------------------------------------------------------------
# #         if ctx.facing_action in [STATE_FACING_BET, STATE_FACING_RAISE]:
# #             if ctx.to_call == 0:
# #                 return Action(ACTION_CHECK)

# #             # 3A. The Absolute Nuts
# #             if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
# #                 if ctx.street in [STREET_FLOP, STREET_TURN]:
# #                     raise_target = ctx.sizes.current_high_bet + max(
# #                         ctx.sizes.min_raise_amount - ctx.sizes.current_high_bet,
# #                         int(ctx.pot * 0.70)
# #                     )
# #                     return Action(ACTION_RAISE, raise_target)
# #                 if ctx.street == STREET_RIVER:
# #                     return Action(ACTION_RAISE, ctx.sizes.all_in() if ctx.spr <= 2.5 else int(ctx.sizes.current_high_bet * 2.8))
# #                 return Action(ACTION_CALL)

# #             # 3B. Strong Value (Overpair, TPTK, Two Pair, Flush, Straight)
# #             if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
# #                 if ctx.street in [STREET_FLOP, STREET_TURN]:
# #                     if ctx.facing_bet_fraction <= 0.35 and rng < 0.40:
# #                         raise_target = ctx.sizes.current_high_bet + max(
# #                             ctx.sizes.min_raise_amount - ctx.sizes.current_high_bet,
# #                             int(ctx.pot * 0.60)
# #                         )
# #                         return Action(ACTION_RAISE, raise_target)
# #                     return Action(ACTION_CALL)
# #                 if ctx.street == STREET_RIVER:
# #                     frac = ctx.facing_bet_fraction
# #                     if frac <= 0.40 and rng < 0.30:
# #                         raise_target = ctx.sizes.current_high_bet + max(
# #                             ctx.sizes.min_raise_amount - ctx.sizes.current_high_bet,
# #                             int(ctx.pot * 0.65)
# #                         )
# #                         return Action(ACTION_RAISE, raise_target)
# #                     if frac <= 1.05 or ctx.bucket.rank_score >= 0.80 or ctx.blockers.unblocks_busted_draws:
# #                         return Action(ACTION_CALL)
# #                     if rng < ctx.mdf:
# #                         return Action(ACTION_CALL)
# #                     return Action(ACTION_FOLD)

# #             # 3C. Combo Draws on Flop & Turn
# #             if ctx.bucket.category_name == BUCKET_COMBO_DRAW:
# #                 if ctx.street in [STREET_FLOP, STREET_TURN]:
# #                     if rng < 0.40:
# #                         raise_target = ctx.sizes.current_high_bet + max(
# #                             ctx.sizes.min_raise_amount - ctx.sizes.current_high_bet,
# #                             int(ctx.pot * 0.60)
# #                         )
# #                         return Action(ACTION_RAISE, raise_target)
# #                     return Action(ACTION_CALL)
# #                 return Action(ACTION_CALL if ctx.to_call == 0 else ACTION_FOLD)

# #             # 3D. Strong Draws & Weak Draws on Flop & Turn
# #             if ctx.street < STREET_RIVER and ctx.bucket.category_name in [BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW]:
# #                 if ctx.pot_odds <= 0.38 or (ctx.street == STREET_FLOP and ctx.facing_bet_fraction <= 0.80):
# #                     return Action(ACTION_CALL)
# #                 if ctx.street == STREET_TURN and ctx.bucket.category_name == BUCKET_STRONG_DRAW and ctx.pot_odds <= 0.32:
# #                     return Action(ACTION_CALL)

# #             # 3E. Marginal Made Hands
# #             if ctx.street == STREET_FLOP:
# #                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
# #                     if ctx.facing_bet_fraction <= 0.70 or ctx.pot_odds <= 0.33:
# #                         return Action(ACTION_CALL)
# #                     if rng < g.flop_float_freq and ctx.blockers.blocks_top_pair:
# #                         return Action(ACTION_CALL)

# #             if ctx.street == STREET_TURN and ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
# #                 if ctx.facing_bet_fraction <= 0.45 or ctx.pot_odds <= 0.28:
# #                     return Action(ACTION_CALL)
# #                 mdf_barrel_scale = g.defense_mdf_vs_double_barrel if ctx.previous_street_action == LINE_SINGLE_BARREL else g.defense_mdf_vs_single_barrel
# #                 if ctx.bucket.rank_score >= (ctx.pot_odds * mdf_barrel_scale):
# #                     return Action(ACTION_CALL)

# #             # 3F. River Bluff-Catching
# #             if ctx.street == STREET_RIVER and ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
# #                 frac = ctx.facing_bet_fraction
# #                 if frac <= 0.25:
# #                     return Action(ACTION_CALL)
# #                 if frac <= 0.45 and ctx.bucket.rank_score >= 0.40:
# #                     return Action(ACTION_CALL)

# #                 is_draw_heavy = (ctx.texture.wetness_score >= 0.35 and not ctx.texture.turn_completes_draw)
# #                 unblocks_draws = ctx.blockers.unblocks_busted_draws

# #                 bluff_factor = 1.0
# #                 if is_draw_heavy: bluff_factor += 0.35
# #                 if unblocks_draws: bluff_factor += 0.30

# #                 if ctx.bucket.rank_score >= 0.58:
# #                     return Action(ACTION_CALL)
# #                 if ctx.bucket.rank_score >= 0.46:
# #                     call_prob = min(0.95, ctx.mdf * bluff_factor * g.mdf_unblocker_weight)
# #                     if rng < call_prob:
# #                         return Action(ACTION_CALL)

# #             return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

# #         return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

# # def create_strategy_from_genome(genome: StrategyGenome) -> Type[BaseStrategy]:
# #     class DerivedStrategy(ContinuousApexStrategy):
# #         def __init__(self):
# #             super().__init__(genome)
# #     DerivedStrategy.__name__ = genome.name
# #     DerivedStrategy.__qualname__ = genome.name
# #     return DerivedStrategy

# # def load_vaulted_genomes(vault_dir: str = "genomes") -> List[Type[BaseStrategy]]:
# #     vaulted = []
# #     if not os.path.exists(vault_dir):
# #         os.makedirs(vault_dir, exist_ok=True)
# #         return vaulted

# #     valid_fields = StrategyGenome.__dataclass_fields__.keys()

# #     for filename in sorted(os.listdir(vault_dir)):
# #         if filename.endswith(".json"):
# #             try:
# #                 filepath = os.path.join(vault_dir, filename)
# #                 with open(filepath, "r") as f:
# #                     raw_data = json.load(f)

# #                 if "turn_probe_freq" in raw_data and "turn_probe_freq_blank" not in raw_data:
# #                     raw_data["turn_probe_freq_blank"] = raw_data["turn_probe_freq"]
# #                     raw_data["turn_probe_freq_scare"] = round(raw_data["turn_probe_freq"] * 0.6, 3)
# #                 if "turn_probe_fraction" in raw_data and "turn_probe_size_blank" not in raw_data:
# #                     raw_data["turn_probe_size_blank"] = raw_data["turn_probe_fraction"]
# #                     raw_data["turn_probe_size_scare"] = round(raw_data["turn_probe_fraction"] * 1.5, 3)
# #                 if "turn_barrel_fraction" in raw_data and "turn_barrel_size_blank" not in raw_data:
# #                     raw_data["turn_barrel_size_blank"] = raw_data["turn_barrel_fraction"]
# #                     raw_data["turn_barrel_size_scare"] = round(raw_data["turn_barrel_fraction"] * 1.3, 3)
# #                 if "river_bluff_alpha_mult" in raw_data and "river_bluff_alpha_blank" not in raw_data:
# #                     raw_data["river_bluff_alpha_blank"] = raw_data["river_bluff_alpha_mult"]
# #                     raw_data["river_bluff_alpha_scare"] = round(raw_data["river_bluff_alpha_mult"] * 1.15, 3)
# #                 if "river_overbet_jam_freq" in raw_data and "river_overbet_jam_blank_freq" not in raw_data:
# #                     raw_data["river_overbet_jam_blank_freq"] = raw_data["river_overbet_jam_freq"]
# #                     raw_data["river_overbet_jam_scare_freq"] = round(raw_data["river_overbet_jam_freq"] * 1.4, 3)

# #                 filtered = {k: v for k, v in raw_data.items() if k in valid_fields}
# #                 genome = StrategyGenome(**filtered)
# #                 cls = create_strategy_from_genome(genome)
# #                 vaulted.append(cls)
# #             except Exception:
# #                 pass
# #     return vaulted


# #!/usr/bin/env python3
# # ==============================================================================
# # STRATEGY HELPER ENGINE: CONDITIONAL SUBGAME TENSORS, GENOME SCHEMA & EXECUTOR
# # Active pair protection, anchored river bluffs, limper isolation, calibrated GTO.
# # ==============================================================================

# import json
# import os
# import random
# from dataclasses import dataclass, field
# from typing import Any, Dict, List, Optional, Set, Type

# from constants import (
#     ACTION_CALL,
#     ACTION_CHECK,
#     ACTION_FOLD,
#     ACTION_RAISE,
#     BITMASK_3BET_BLUFF_169,
#     BITMASK_3BET_VALUE_169,
#     BITMASK_4BET_BLUFF_169,
#     BITMASK_4BET_JAM_169,
#     BITMASK_BB_DEFEND_169,
#     BITMASK_BTN_169,
#     BITMASK_CO_169,
#     BITMASK_HU_BB_DEFEND_169,
#     BITMASK_HU_BTN_169,
#     BITMASK_MP_169,
#     BITMASK_SB_DEFEND_169,
#     BITMASK_SB_OPEN_169,
#     BITMASK_UTG_169,
#     BUCKET_AIR_WITH_BLOCKERS,
#     BUCKET_COMBO_DRAW,
#     BUCKET_MARGINAL_MADE,
#     BUCKET_STRONG_DRAW,
#     BUCKET_STRONG_VALUE,
#     BUCKET_SUPER_NUTS,
#     BUCKET_TRASH,
#     BUCKET_WEAK_DRAW,
#     CONFIG_BB_AMOUNT,
#     LINE_DOUBLE_BARREL,
#     LINE_NONE,
#     LINE_SINGLE_BARREL,
#     ROLE_3BET_AGGR,
#     ROLE_CALLER_IP,
#     ROLE_CALLER_OOP,
#     ROLE_DEFENDER,
#     ROLE_RFI_AGGR,
#     STATE_CHECKED_TO,
#     STATE_FACING_BET,
#     STATE_FACING_RAISE,
#     STATE_UNOPENED,
#     STREET_FLOP,
#     STREET_PREFLOP,
#     STREET_RIVER,
#     STREET_TURN,
#     Action,
#     BaseStrategy,
#     GameContext,
# )

# SUITED_CONNECTORS_LIST: Set[str] = {
#     "32s", "43s", "54s", "65s", "76s", "87s", "98s", "T9s", "JTs", "QJs", "KQs",
#     "53s", "64s", "75s", "86s", "97s", "T8s", "J9s", "Q9s", "K9s"
# }


# @dataclass
# class StrategyGenome:
#     name: str

#     # 1. Preflop Sizing & Frequencies
#     open_size_ip: float = 2.40
#     open_size_oop: float = 2.50
#     three_bet_multiplier: float = 3.25
#     three_bet_extra_chips: int = 100
#     three_bet_bluff_freq: float = 0.50
#     cold_call_ip: bool = True
#     bb_defend_pot_odds_max: float = 0.35

#     # 2. Flop C-Bet & Defense
#     cbet_base_fraction: float = 0.33
#     cbet_elasticity_slope: float = 0.50
#     dry_cbet_freq: float = 0.85
#     flop_check_raise_freq: float = 0.45
#     flop_float_freq: float = 0.40
#     flop_call_marginal_max_frac: float = 0.65

#     # 3. Conditional Turn Probing & Barreling (Blank vs. Scare Cards)
#     turn_probe_freq_blank: float = 0.70
#     turn_probe_freq_scare: float = 0.40
#     turn_probe_size_blank: float = 0.50
#     turn_probe_size_scare: float = 0.85
#     turn_barrel_freq_blank: float = 0.65
#     turn_barrel_freq_scare: float = 0.45
#     turn_barrel_size_blank: float = 0.55
#     turn_barrel_size_scare: float = 0.80
#     turn_semi_bluff_freq: float = 0.50

#     # 4. Conditional River Value & Bluffing (Blank vs. Scare Cards)
#     river_value_fraction: float = 0.75
#     river_thin_value_freq: float = 0.25
#     river_thin_value_fraction: float = 0.35
#     river_bluff_alpha_blank: float = 0.75
#     river_bluff_alpha_scare: float = 0.85
#     river_overbet_jam_blank_freq: float = 0.15
#     river_overbet_jam_scare_freq: float = 0.35

#     # 5. Multi-Street Line Memory & MDF Defense Scaling
#     defense_mdf_vs_single_barrel: float = 0.95
#     defense_mdf_vs_double_barrel: float = 0.85
#     defense_mdf_vs_triple_barrel: float = 0.75
#     bluff_raise_vs_delayed_cbet_freq: float = 0.25

#     # 6. River Hero-Calling Matrix Thresholds
#     river_call_small_threshold: float = 0.30
#     river_call_medium_threshold: float = 0.50
#     river_call_large_threshold: float = 0.70
#     river_call_overbet_unblocker_only: bool = True
#     mdf_unblocker_weight: float = 0.86

#     # 7. Deceptive Traps & Toggles
#     enable_dry_slowplay_trap: bool = False
#     trap_dryness_threshold: float = 0.25
#     trap_frequency: float = 0.40
#     enable_oop_check_raise_trap: bool = True
#     enable_blocker_pure_bluffs: bool = True
#     enable_float_and_stab: bool = True
#     enable_multiway_contraction: bool = True
#     enable_spr_allin_commit: bool = True
#     enable_unblocker_river_calls: bool = True
#     spr_commit_threshold: float = 2.20


# class ContinuousApexStrategy(BaseStrategy):
#     def __init__(self, genome: StrategyGenome):
#         super().__init__(genome.name)
#         self.genome: StrategyGenome = genome

#     def act(self, ctx: GameContext) -> Action:
#         g = self.genome
#         rng = random.random()
#         idx = ctx.canonical_idx
#         can = ctx.canonical_hand
#         is_pair = len(can) == 2 and can[0] == can[1]
#         is_connector = can in SUITED_CONNECTORS_LIST
#         is_suited_ace = can.startswith("A") and can.endswith("s") and len(can) == 3

#         # ----------------------------------------------------------------------
#         # 1. PREFLOP
#         # ----------------------------------------------------------------------
#         if ctx.street == STREET_PREFLOP:
#             is_unopened_scenario = (ctx.facing_action in [STATE_UNOPENED, STATE_CHECKED_TO]) or (ctx.to_call == 0)

#             if is_unopened_scenario:
#                 pos = ctx.position_name
#                 is_open = False

#                 if ctx.table_size == 2 or pos in ["BTN", "BTN/SB"]:
#                     is_open = bool((BITMASK_HU_BTN_169 >> idx) & 1)
#                 elif pos == "SB":
#                     is_open = bool((BITMASK_SB_OPEN_169 >> idx) & 1)
#                 elif pos == "CO":
#                     is_open = bool((BITMASK_CO_169 >> idx) & 1)
#                 elif "MP" in pos or pos == "HJ":
#                     is_open = bool((BITMASK_MP_169 >> idx) & 1)
#                 elif pos == "BB":
#                     # Limper Punisher in Big Blind: Squeeze pairs and broadways
#                     if is_pair or is_suited_ace or can in ["AKo", "AQo", "AJo", "KQo", "KQs", "KJs", "QJs", "JTs"]:
#                         is_open = True
#                     else:
#                         return Action(ACTION_CHECK)
#                 else:
#                     is_open = bool((BITMASK_UTG_169 >> idx) & 1)

#                 if is_open:
#                     size_bb = g.open_size_ip if ctx.is_in_position else g.open_size_oop
#                     chip_size = max(240, int(size_bb * 100))
#                     return Action(ACTION_RAISE, chip_size)

#                 return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

#             # Facing standard open or 3-bet (<= 4.5bb)
#             if ctx.to_call <= 450:
#                 is_3b_val = bool((BITMASK_3BET_VALUE_169 >> idx) & 1)
#                 is_3b_bluff = bool((BITMASK_3BET_BLUFF_169 >> idx) & 1)

#                 base_bet_ref = max(ctx.to_call, ctx.sizes.current_high_bet)
#                 mult = g.three_bet_multiplier if ctx.is_in_position else max(3.8, g.three_bet_multiplier * 1.20)
#                 three_bet_amt = int(base_bet_ref * mult + g.three_bet_extra_chips)

#                 if is_3b_val:
#                     return Action(ACTION_RAISE, three_bet_amt)
#                 if (is_3b_bluff or (can in ["KQs", "KJs", "QJs", "ATs"] and ctx.is_in_position)) and rng < g.three_bet_bluff_freq:
#                     return Action(ACTION_RAISE, three_bet_amt)

#                 if ctx.to_call == 0:
#                     return Action(ACTION_CHECK)

#                 if ctx.table_size == 2:
#                     if bool((BITMASK_HU_BB_DEFEND_169 >> idx) & 1) or is_pair or is_connector or is_suited_ace or ctx.pot_odds <= 0.35:
#                         return Action(ACTION_CALL)
#                 elif ctx.position_name == "SB":
#                     if (is_pair or is_suited_ace) and ctx.pot_odds <= 0.28:
#                         return Action(ACTION_CALL)
#                     return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)
#                 elif ctx.position_name == "BB":
#                     if bool((BITMASK_BB_DEFEND_169 >> idx) & 1) or is_pair or (is_connector and ctx.pot_odds <= 0.33):
#                         return Action(ACTION_CALL)
#                 elif g.cold_call_ip and ctx.is_in_position:
#                     if is_pair or can in ["KQs", "KJs", "QJs", "JTs", "T9s"]:
#                         return Action(ACTION_CALL)

#                 return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

#             if bool((BITMASK_4BET_JAM_169 >> idx) & 1):
#                 return Action(ACTION_RAISE, ctx.sizes.all_in())
#             if bool((BITMASK_4BET_BLUFF_169 >> idx) & 1) and rng < 0.35:
#                 return Action(ACTION_RAISE, ctx.sizes.all_in())
#             if ctx.canonical_hand in ["QQ", "JJ", "TT"] and rng < 0.65:
#                 return Action(ACTION_CALL)
#             return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

#         is_multiway = (g.enable_multiway_contraction and ctx.num_active_players >= 3)
#         is_scare = ctx.texture.is_scare_card or ctx.texture.turn_completes_draw
#         is_blank = ctx.texture.is_brick_runout and not is_scare
#         has_board_threat = ctx.texture.is_four_flush or ctx.texture.is_four_straight

#         # ----------------------------------------------------------------------
#         # 2. POSTFLOP: CHECKED TO HERO
#         # ----------------------------------------------------------------------
#         if ctx.facing_action == STATE_CHECKED_TO:
#             # Low SPR stack commitment on safe runouts
#             if g.enable_spr_allin_commit and ctx.spr <= g.spr_commit_threshold and ctx.street in [STREET_TURN, STREET_RIVER]:
#                 if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE] and not has_board_threat:
#                     return Action(ACTION_RAISE, ctx.sizes.all_in())

#             # FLOP
#             if ctx.street == STREET_FLOP:
#                 if g.enable_oop_check_raise_trap and not ctx.is_in_position:
#                     if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_COMBO_DRAW] and rng < g.flop_check_raise_freq:
#                         return Action(ACTION_CHECK)

#                 if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE]:
#                     bet_pct = 0.70 if is_multiway else 0.55
#                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(bet_pct))

#                 # ACTIVE PAIR PLAY: Bet second pair / top pair weak kicker for equity denial
#                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE and not is_multiway:
#                     if (ctx.is_in_position or ctx.hero_role in [ROLE_RFI_AGGR, ROLE_3BET_AGGR]) and rng < 0.55:
#                         return Action(ACTION_RAISE, ctx.sizes.elastic_bet(0.35))

#                 if ctx.hero_role in [ROLE_RFI_AGGR, ROLE_3BET_AGGR]:
#                     if ctx.texture.favors_aggressor and rng < g.dry_cbet_freq:
#                         return Action(ACTION_RAISE, ctx.compute_continuous_size(g.cbet_base_fraction, g.cbet_elasticity_slope))
#                     if ctx.texture.wetness_score >= 0.50 and ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_COMBO_DRAW]:
#                         return Action(ACTION_RAISE, ctx.compute_continuous_size(0.60, 0.25))

#             # TURN
#             if ctx.street == STREET_TURN:
#                 if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
#                     turn_sz = g.turn_barrel_size_scare if is_scare else g.turn_barrel_size_blank
#                     return Action(ACTION_RAISE, ctx.compute_continuous_size(turn_sz, 0.25))

#                 if ctx.bucket.category_name == BUCKET_STRONG_VALUE and not has_board_threat:
#                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(0.65))

#                 # Stabbing with marginal pairs in position
#                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE and ctx.is_in_position and not is_multiway and is_blank:
#                     if rng < 0.45:
#                         return Action(ACTION_RAISE, ctx.sizes.elastic_bet(0.40))

#                 if ctx.bucket.category_name in [BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW] and rng < g.turn_semi_bluff_freq:
#                     return Action(ACTION_RAISE, ctx.compute_continuous_size(g.turn_barrel_size_blank, 0.15))

#                 if g.enable_float_and_stab and ctx.is_in_position and not is_multiway:
#                     probe_freq = g.turn_probe_freq_scare if is_scare else g.turn_probe_freq_blank
#                     probe_size = g.turn_probe_size_scare if is_scare else g.turn_probe_size_blank
#                     if rng < probe_freq:
#                         if ctx.bucket.category_name in [BUCKET_STRONG_VALUE, BUCKET_AIR_WITH_BLOCKERS]:
#                             return Action(ACTION_RAISE, ctx.sizes.elastic_bet(probe_size))

#             # RIVER
#             if ctx.street == STREET_RIVER:
#                 if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
#                     jam_freq = g.river_overbet_jam_scare_freq if is_scare else g.river_overbet_jam_blank_freq
#                     if rng < jam_freq and not is_multiway and not has_board_threat:
#                         return Action(ACTION_RAISE, ctx.sizes.overbet(1.35))
#                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_value_fraction))

#                 if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
#                     # On 4-flush or 4-straight runouts where Hero does not hold the nuts, pot-control
#                     if has_board_threat and ctx.bucket.hole_cards_used == 0:
#                         return Action(ACTION_CHECK)
#                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_value_fraction))

#                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE and rng < g.river_thin_value_freq and not has_board_threat:
#                     return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_thin_value_fraction))

#                 # ANCHORED RIVER BLUFFING: Fires with genuine blockers on appropriate runouts
#                 if g.enable_blocker_pure_bluffs and not is_multiway:
#                     bet_frac = g.river_value_fraction
#                     bet_alpha = bet_frac / (1.0 + bet_frac)
#                     has_blocker = ctx.blockers.has_nut_flush_blocker or ctx.blockers.has_second_nut_blocker or ctx.blockers.blocks_top_pair

#                     if ctx.bucket.category_name == BUCKET_AIR_WITH_BLOCKERS and has_blocker:
#                         bluff_prob = bet_alpha * (g.river_bluff_alpha_scare if is_scare else g.river_bluff_alpha_blank)
#                         if rng < min(0.35, bluff_prob):
#                             return Action(ACTION_RAISE, ctx.sizes.elastic_bet(bet_frac))

#             return Action(ACTION_CHECK)

#         # ----------------------------------------------------------------------
#         # 3. POSTFLOP: FACING BET OR RAISE
#         # ----------------------------------------------------------------------
#         if ctx.facing_action in [STATE_FACING_BET, STATE_FACING_RAISE]:
#             if ctx.to_call == 0:
#                 return Action(ACTION_CHECK)

#             # 3A. The Absolute Nuts
#             if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
#                 if ctx.street in [STREET_FLOP, STREET_TURN]:
#                     raise_target = ctx.sizes.current_high_bet + max(
#                         ctx.sizes.min_raise_amount - ctx.sizes.current_high_bet,
#                         int(ctx.pot * 0.70)
#                     )
#                     return Action(ACTION_RAISE, raise_target)
#                 if ctx.street == STREET_RIVER:
#                     return Action(ACTION_RAISE, ctx.sizes.all_in() if ctx.spr <= 2.5 else int(ctx.sizes.current_high_bet * 2.8))
#                 return Action(ACTION_CALL)

#             # 3B. Strong Value
#             if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
#                 # 4-Flush / 4-Straight Threat Defense: Downscale aggression into calling/folding
#                 if has_board_threat and ctx.bucket.hole_cards_used == 0:
#                     if ctx.facing_bet_fraction > 0.40:
#                         return Action(ACTION_FOLD)
#                     return Action(ACTION_CALL)

#                 if ctx.street in [STREET_FLOP, STREET_TURN]:
#                     if ctx.facing_bet_fraction <= 0.35 and rng < 0.35:
#                         raise_target = ctx.sizes.current_high_bet + max(
#                             ctx.sizes.min_raise_amount - ctx.sizes.current_high_bet,
#                             int(ctx.pot * 0.60)
#                         )
#                         return Action(ACTION_RAISE, raise_target)
#                     return Action(ACTION_CALL)

#                 if ctx.street == STREET_RIVER:
#                     frac = ctx.facing_bet_fraction
#                     if frac <= 0.85 or ctx.bucket.rank_score >= 0.80:
#                         return Action(ACTION_CALL)
#                     if rng < ctx.mdf:
#                         return Action(ACTION_CALL)
#                     return Action(ACTION_FOLD)

#             # 3C. Combo Draws on Flop & Turn
#             if ctx.bucket.category_name == BUCKET_COMBO_DRAW:
#                 if ctx.street in [STREET_FLOP, STREET_TURN]:
#                     if rng < 0.40:
#                         raise_target = ctx.sizes.current_high_bet + max(
#                             ctx.sizes.min_raise_amount - ctx.sizes.current_high_bet,
#                             int(ctx.pot * 0.60)
#                         )
#                         return Action(ACTION_RAISE, raise_target)
#                     return Action(ACTION_CALL)
#                 return Action(ACTION_CALL if ctx.to_call == 0 else ACTION_FOLD)

#             # 3D. Strong Draws & Weak Draws on Flop & Turn
#             if ctx.street < STREET_RIVER and ctx.bucket.category_name in [BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW]:
#                 if ctx.pot_odds <= 0.38 or (ctx.street == STREET_FLOP and ctx.facing_bet_fraction <= 0.80):
#                     return Action(ACTION_CALL)
#                 if ctx.street == STREET_TURN and ctx.bucket.category_name == BUCKET_STRONG_DRAW and ctx.pot_odds <= 0.32:
#                     return Action(ACTION_CALL)

#             # 3E. Marginal Made Hands
#             if ctx.street == STREET_FLOP:
#                 if ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
#                     if ctx.facing_bet_fraction <= 0.70 or ctx.pot_odds <= 0.33:
#                         return Action(ACTION_CALL)
#                     if rng < g.flop_float_freq and ctx.blockers.blocks_top_pair:
#                         return Action(ACTION_CALL)

#             if ctx.street == STREET_TURN and ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
#                 if ctx.facing_bet_fraction <= 0.45 or ctx.pot_odds <= 0.28:
#                     return Action(ACTION_CALL)
#                 mdf_barrel_scale = g.defense_mdf_vs_double_barrel if ctx.previous_street_action == LINE_SINGLE_BARREL else g.defense_mdf_vs_single_barrel
#                 if ctx.bucket.rank_score >= (ctx.pot_odds * mdf_barrel_scale):
#                     return Action(ACTION_CALL)

#             # 3F. River Bluff-Catching
#             if ctx.street == STREET_RIVER and ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
#                 frac = ctx.facing_bet_fraction

#                 # Immediate Fold on 4-Flush / 4-Straight when playing zero cards
#                 if has_board_threat and ctx.bucket.hole_cards_used == 0:
#                     return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

#                 if frac <= 0.25:
#                     return Action(ACTION_CALL)
#                 if frac <= 0.45 and ctx.bucket.rank_score >= 0.40:
#                     return Action(ACTION_CALL)

#                 # Real busted draw unblocking logic
#                 is_draw_heavy = (ctx.texture.wetness_score >= 0.35 and not ctx.texture.turn_completes_draw)
#                 unblocks_draws = ctx.blockers.unblocks_busted_draws

#                 bluff_factor = 1.0
#                 if is_draw_heavy:
#                     bluff_factor += 0.30
#                 if unblocks_draws:
#                     bluff_factor += 0.30

#                 if ctx.bucket.rank_score >= 0.58:
#                     return Action(ACTION_CALL)
#                 if ctx.bucket.rank_score >= 0.46:
#                     call_prob = min(0.95, ctx.mdf * bluff_factor * g.mdf_unblocker_weight)
#                     if rng < call_prob:
#                         return Action(ACTION_CALL)

#             return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

#         return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)


# def create_strategy_from_genome(genome: StrategyGenome) -> Type[BaseStrategy]:
#     class DerivedStrategy(ContinuousApexStrategy):
#         def __init__(self):
#             super().__init__(genome)

#     clean_name = genome.name.replace("-", "_").replace(".", "p")
#     DerivedStrategy.__name__ = clean_name
#     DerivedStrategy.__qualname__ = clean_name
#     return DerivedStrategy


# def load_vaulted_genomes(vault_dir: str = "genomes") -> List[Type[BaseStrategy]]:
#     vaulted = []
#     if not os.path.exists(vault_dir):
#         os.makedirs(vault_dir, exist_ok=True)
#         return vaulted

#     valid_fields = StrategyGenome.__dataclass_fields__.keys()

#     for filename in sorted(os.listdir(vault_dir)):
#         if filename.endswith(".json"):
#             try:
#                 filepath = os.path.join(vault_dir, filename)
#                 with open(filepath, "r") as f:
#                     raw_data = json.load(f)

#                 if "turn_probe_freq" in raw_data and "turn_probe_freq_blank" not in raw_data:
#                     raw_data["turn_probe_freq_blank"] = raw_data["turn_probe_freq"]
#                     raw_data["turn_probe_freq_scare"] = round(raw_data["turn_probe_freq"] * 0.6, 3)
#                 if "turn_probe_fraction" in raw_data and "turn_probe_size_blank" not in raw_data:
#                     raw_data["turn_probe_size_blank"] = raw_data["turn_probe_fraction"]
#                     raw_data["turn_probe_size_scare"] = round(raw_data["turn_probe_fraction"] * 1.5, 3)
#                 if "turn_barrel_fraction" in raw_data and "turn_barrel_size_blank" not in raw_data:
#                     raw_data["turn_barrel_size_blank"] = raw_data["turn_barrel_fraction"]
#                     raw_data["turn_barrel_size_scare"] = round(raw_data["turn_barrel_fraction"] * 1.3, 3)
#                 if "river_bluff_alpha_mult" in raw_data and "river_bluff_alpha_blank" not in raw_data:
#                     raw_data["river_bluff_alpha_blank"] = raw_data["river_bluff_alpha_mult"]
#                     raw_data["river_bluff_alpha_scare"] = round(raw_data["river_bluff_alpha_mult"] * 1.15, 3)
#                 if "river_overbet_jam_freq" in raw_data and "river_overbet_jam_blank_freq" not in raw_data:
#                     raw_data["river_overbet_jam_blank_freq"] = raw_data["river_overbet_jam_freq"]
#                     raw_data["river_overbet_jam_scare_freq"] = round(raw_data["river_overbet_jam_freq"] * 1.4, 3)

#                 filtered = {k: v for k, v in raw_data.items() if k in valid_fields}
#                 genome = StrategyGenome(**filtered)
#                 cls = create_strategy_from_genome(genome)
#                 vaulted.append(cls)
#             except Exception:
#                 pass
#     return vaulted

#!/usr/bin/env python3
# ==============================================================================
# STRATEGY HELPER ENGINE: CONDITIONAL SUBGAME TENSORS, GENOME SCHEMA & EXECUTOR
# Strict river shove defense (0% one-pair hero-calls), capped 1-pair SPR sizing,
# 4-bet click-back formulation (no 100bb jams), and clamped draw aggression.
# ==============================================================================

import json
import os
import random
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Type

from constants import (
    ACTION_CALL,
    ACTION_CHECK,
    ACTION_FOLD,
    ACTION_RAISE,
    BITMASK_3BET_BLUFF_169,
    BITMASK_3BET_VALUE_169,
    BITMASK_4BET_BLUFF_169,
    BITMASK_4BET_JAM_169,
    BITMASK_BB_DEFEND_169,
    BITMASK_BTN_169,
    BITMASK_CO_169,
    BITMASK_HU_BB_DEFEND_169,
    BITMASK_HU_BTN_169,
    BITMASK_MP_169,
    BITMASK_SB_DEFEND_169,
    BITMASK_SB_OPEN_169,
    BITMASK_UTG_169,
    BUCKET_AIR_WITH_BLOCKERS,
    BUCKET_COMBO_DRAW,
    BUCKET_MARGINAL_MADE,
    BUCKET_STRONG_DRAW,
    BUCKET_STRONG_VALUE,
    BUCKET_SUPER_NUTS,
    BUCKET_TRASH,
    BUCKET_WEAK_DRAW,
    CONFIG_BB_AMOUNT,
    LINE_DOUBLE_BARREL,
    LINE_NONE,
    LINE_SINGLE_BARREL,
    ROLE_3BET_AGGR,
    ROLE_CALLER_IP,
    ROLE_CALLER_OOP,
    ROLE_DEFENDER,
    ROLE_RFI_AGGR,
    STATE_CHECKED_TO,
    STATE_FACING_BET,
    STATE_FACING_RAISE,
    STATE_UNOPENED,
    STREET_FLOP,
    STREET_PREFLOP,
    STREET_RIVER,
    STREET_TURN,
    Action,
    BaseStrategy,
    GameContext,
)

SUITED_CONNECTORS_LIST: Set[str] = {
    "32s", "43s", "54s", "65s", "76s", "87s", "98s", "T9s", "JTs", "QJs", "KQs",
    "53s", "64s", "75s", "86s", "97s", "T8s", "J9s", "Q9s", "K9s"
}


@dataclass
class StrategyGenome:
    name: str

    # 1. Preflop Sizing & Frequencies
    open_size_ip: float = 2.45
    open_size_oop: float = 2.55
    three_bet_multiplier: float = 3.25
    three_bet_extra_chips: int = 100
    three_bet_bluff_freq: float = 0.45
    cold_call_ip: bool = True
    bb_defend_pot_odds_max: float = 0.36

    # 2. Flop C-Bet & Defense
    cbet_base_fraction: float = 0.38
    cbet_elasticity_slope: float = 0.52
    dry_cbet_freq: float = 0.85
    flop_check_raise_freq: float = 0.44
    flop_float_freq: float = 0.40
    flop_call_marginal_max_frac: float = 0.65

    # 3. Conditional Turn Probing & Barreling (Blank vs. Scare Cards)
    turn_probe_freq_blank: float = 0.72
    turn_probe_freq_scare: float = 0.42
    turn_probe_size_blank: float = 0.48
    turn_probe_size_scare: float = 0.80
    turn_barrel_freq_blank: float = 0.64
    turn_barrel_freq_scare: float = 0.46
    turn_barrel_size_blank: float = 0.54
    turn_barrel_size_scare: float = 0.80
    turn_semi_bluff_freq: float = 0.50

    # 4. Conditional River Value & Bluffing (Blank vs. Scare Cards)
    river_value_fraction: float = 0.72
    river_thin_value_freq: float = 0.25
    river_thin_value_fraction: float = 0.30
    river_bluff_alpha_blank: float = 0.74
    river_bluff_alpha_scare: float = 0.86
    river_overbet_jam_blank_freq: float = 0.14
    river_overbet_jam_scare_freq: float = 0.28

    # 5. Multi-Street Line Memory & MDF Defense Scaling
    defense_mdf_vs_single_barrel: float = 1.00
    defense_mdf_vs_double_barrel: float = 0.84
    defense_mdf_vs_triple_barrel: float = 0.65
    bluff_raise_vs_delayed_cbet_freq: float = 0.25

    # 6. River Hero-Calling Matrix Thresholds
    river_call_small_threshold: float = 0.32
    river_call_medium_threshold: float = 0.54
    river_call_large_threshold: float = 0.78
    river_call_overbet_unblocker_only: bool = True
    mdf_unblocker_weight: float = 0.88

    # 7. Deceptive Traps & Toggles
    enable_dry_slowplay_trap: bool = False
    trap_dryness_threshold: float = 0.25
    trap_frequency: float = 0.40
    enable_oop_check_raise_trap: bool = True
    enable_blocker_pure_bluffs: bool = True
    enable_float_and_stab: bool = True
    enable_multiway_contraction: bool = True
    enable_spr_allin_commit: bool = True
    enable_unblocker_river_calls: bool = True
    spr_commit_threshold: float = 2.10


class ContinuousApexStrategy(BaseStrategy):
    def __init__(self, genome: StrategyGenome):
        super().__init__(genome.name)
        self.genome: StrategyGenome = genome

    def act(self, ctx: GameContext) -> Action:
        g = self.genome
        rng = random.random()
        idx = ctx.canonical_idx
        can = ctx.canonical_hand
        is_pair = len(can) == 2 and can[0] == can[1]
        is_connector = can in SUITED_CONNECTORS_LIST
        is_suited_ace = can.startswith("A") and can.endswith("s") and len(can) == 3

        # ----------------------------------------------------------------------
        # 1. PREFLOP ENGINE
        # ----------------------------------------------------------------------
        if ctx.street == STREET_PREFLOP:
            is_unopened_scenario = (ctx.facing_action in [STATE_UNOPENED, STATE_CHECKED_TO]) or (ctx.to_call == 0)

            if is_unopened_scenario:
                pos = ctx.position_name
                is_open = False

                if ctx.table_size == 2 or pos in ["BTN", "BTN/SB"]:
                    is_open = bool((BITMASK_HU_BTN_169 >> idx) & 1)
                elif pos == "SB":
                    is_open = bool((BITMASK_SB_OPEN_169 >> idx) & 1)
                elif pos == "CO":
                    is_open = bool((BITMASK_CO_169 >> idx) & 1)
                elif "MP" in pos or pos == "HJ":
                    is_open = bool((BITMASK_MP_169 >> idx) & 1)
                elif pos == "BB":
                    # Punish limpers with pairs and broadways
                    if is_pair or is_suited_ace or can in ["AKo", "AQo", "AJo", "KQo", "KQs", "KJs", "QJs", "JTs"]:
                        is_open = True
                    else:
                        return Action(ACTION_CHECK)
                else:
                    is_open = bool((BITMASK_UTG_169 >> idx) & 1)

                if is_open:
                    size_bb = g.open_size_ip if ctx.is_in_position else g.open_size_oop
                    chip_size = max(240, int(size_bb * 100))
                    return Action(ACTION_RAISE, chip_size)

                return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

            # Facing Standard Open or 3-Bet (<= 4.5bb)
            if ctx.to_call <= 450:
                is_3b_val = bool((BITMASK_3BET_VALUE_169 >> idx) & 1)
                is_3b_bluff = bool((BITMASK_3BET_BLUFF_169 >> idx) & 1)

                base_bet_ref = max(ctx.to_call, ctx.sizes.current_high_bet)
                mult = g.three_bet_multiplier if ctx.is_in_position else max(3.8, g.three_bet_multiplier * 1.20)
                three_bet_amt = int(base_bet_ref * mult + g.three_bet_extra_chips)

                if is_3b_val:
                    return Action(ACTION_RAISE, three_bet_amt)
                if (is_3b_bluff or (can in ["KQs", "KJs", "QJs", "ATs"] and ctx.is_in_position)) and rng < g.three_bet_bluff_freq:
                    return Action(ACTION_RAISE, three_bet_amt)

                if ctx.to_call == 0:
                    return Action(ACTION_CHECK)

                if ctx.table_size == 2:
                    if bool((BITMASK_HU_BB_DEFEND_169 >> idx) & 1) or is_pair or is_connector or is_suited_ace or ctx.pot_odds <= 0.35:
                        return Action(ACTION_CALL)
                elif ctx.position_name == "SB":
                    if (is_pair or is_suited_ace) and ctx.pot_odds <= 0.28:
                        return Action(ACTION_CALL)
                    return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)
                elif ctx.position_name == "BB":
                    if bool((BITMASK_BB_DEFEND_169 >> idx) & 1) or is_pair or (is_connector and ctx.pot_odds <= 0.33):
                        return Action(ACTION_CALL)
                elif g.cold_call_ip and ctx.is_in_position:
                    if is_pair or can in ["KQs", "KJs", "QJs", "JTs", "T9s"]:
                        return Action(ACTION_CALL)

                return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

            # Facing Massive Aggression / 4-Bet / Shove (> 4.5bb)
            is_deep_shove = ctx.to_call >= CONFIG_BB_AMOUNT * 30
            if is_deep_shove:
                # Absolute Ban: Never call a 30bb+ preflop shove with marginals
                if can in ["AA", "KK"] or (ctx.table_size == 2 and can == "QQ"):
                    return Action(ACTION_CALL)
                return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

            # Facing standard 3-bet (between 4.5bb and 30bb): Click-back 2.3x
            if bool((BITMASK_4BET_JAM_169 >> idx) & 1):
                target_4b = max(ctx.sizes.min_raise_amount, int(ctx.sizes.current_high_bet * 2.30))
                return Action(ACTION_RAISE, target_4b)

            # Preflop 4-bet bluff: small click-back (never 100bb jam)
            if bool((BITMASK_4BET_BLUFF_169 >> idx) & 1) and rng < 0.30:
                target_4b = max(ctx.sizes.min_raise_amount, int(ctx.sizes.current_high_bet * 2.25))
                return Action(ACTION_RAISE, target_4b)

            if ctx.canonical_hand in ["QQ", "JJ"] and rng < 0.50 and not is_deep_shove:
                return Action(ACTION_CALL)

            return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

        is_multiway = (g.enable_multiway_contraction and ctx.num_active_players >= 3)
        is_scare = ctx.texture.is_scare_card or ctx.texture.turn_completes_draw
        is_blank = ctx.texture.is_brick_runout and not is_scare
        has_board_threat = ctx.texture.is_four_flush or ctx.texture.is_four_straight or ctx.texture.is_monotone

        # ----------------------------------------------------------------------
        # 2. POSTFLOP: CHECKED TO HERO
        # ----------------------------------------------------------------------
        if ctx.facing_action == STATE_CHECKED_TO:
            # Low SPR Stack Commitment: STRICTLY BANNED FOR 1-PAIR HANDS!
            # Only SUPER_NUTS (Sets, Flushes, Full Houses) are permitted to open-jam all-in!
            if g.enable_spr_allin_commit and ctx.spr <= g.spr_commit_threshold and ctx.street in [STREET_TURN, STREET_RIVER]:
                if ctx.bucket.category_name == BUCKET_SUPER_NUTS and not has_board_threat:
                    return Action(ACTION_RAISE, ctx.sizes.all_in())

            # FLOP
            if ctx.street == STREET_FLOP:
                if g.enable_oop_check_raise_trap and not ctx.is_in_position:
                    if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_COMBO_DRAW] and rng < g.flop_check_raise_freq:
                        return Action(ACTION_CHECK)

                if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE]:
                    bet_pct = 0.70 if is_multiway else 0.55
                    return Action(ACTION_RAISE, ctx.sizes.elastic_bet(bet_pct))

                # Active Pair Play: Bet second pair / top pair weak kicker for equity denial
                if ctx.bucket.category_name == BUCKET_MARGINAL_MADE and not is_multiway:
                    if (ctx.is_in_position or ctx.hero_role in [ROLE_RFI_AGGR, ROLE_3BET_AGGR]) and rng < 0.55:
                        return Action(ACTION_RAISE, ctx.sizes.elastic_bet(0.35))

                if ctx.hero_role in [ROLE_RFI_AGGR, ROLE_3BET_AGGR]:
                    if ctx.texture.favors_aggressor and rng < g.dry_cbet_freq:
                        return Action(ACTION_RAISE, ctx.compute_continuous_size(g.cbet_base_fraction, g.cbet_elasticity_slope))
                    if ctx.texture.wetness_score >= 0.50 and ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_COMBO_DRAW]:
                        return Action(ACTION_RAISE, ctx.compute_continuous_size(0.60, 0.25))

            # TURN
            if ctx.street == STREET_TURN:
                if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
                    turn_sz = g.turn_barrel_size_scare if is_scare else g.turn_barrel_size_blank
                    return Action(ACTION_RAISE, ctx.compute_continuous_size(turn_sz, 0.25))

                # Strong Value: Sizing capped at 65% pot (NO ALL-IN JAMS WITH 1-PAIR!)
                if ctx.bucket.category_name == BUCKET_STRONG_VALUE and not has_board_threat:
                    return Action(ACTION_RAISE, ctx.sizes.elastic_bet(0.65))

                # Stabbing with marginal pairs in position
                if ctx.bucket.category_name == BUCKET_MARGINAL_MADE and ctx.is_in_position and not is_multiway and is_blank:
                    if rng < 0.45:
                        return Action(ACTION_RAISE, ctx.sizes.elastic_bet(0.40))

                # Semi-bluff draws: Sizing clamped to max 55% pot
                if ctx.bucket.category_name in [BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW] and rng < g.turn_semi_bluff_freq:
                    return Action(ACTION_RAISE, ctx.sizes.elastic_bet(0.50))

                if g.enable_float_and_stab and ctx.is_in_position and not is_multiway:
                    probe_freq = g.turn_probe_freq_scare if is_scare else g.turn_probe_freq_blank
                    probe_size = g.turn_probe_size_scare if is_scare else g.turn_probe_size_blank
                    if rng < probe_freq:
                        if ctx.bucket.category_name in [BUCKET_STRONG_VALUE, BUCKET_AIR_WITH_BLOCKERS]:
                            return Action(ACTION_RAISE, ctx.sizes.elastic_bet(probe_size))

            # RIVER
            if ctx.street == STREET_RIVER:
                if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
                    jam_freq = g.river_overbet_jam_scare_freq if is_scare else g.river_overbet_jam_blank_freq
                    if rng < jam_freq and not is_multiway and not has_board_threat:
                        return Action(ACTION_RAISE, ctx.sizes.overbet(1.35))
                    return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_value_fraction))

                if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
                    if has_board_threat and ctx.bucket.hole_cards_used == 0:
                        return Action(ACTION_CHECK)
                    return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_value_fraction))

                if ctx.bucket.category_name == BUCKET_MARGINAL_MADE and rng < g.river_thin_value_freq and not has_board_threat:
                    return Action(ACTION_RAISE, ctx.sizes.elastic_bet(g.river_thin_value_fraction))

                # Anchored River Bluffs
                if g.enable_blocker_pure_bluffs and not is_multiway:
                    bet_frac = g.river_value_fraction
                    bet_alpha = bet_frac / (1.0 + bet_frac)
                    has_blocker = ctx.blockers.has_nut_flush_blocker or ctx.blockers.has_second_nut_blocker or ctx.blockers.blocks_top_pair

                    if ctx.bucket.category_name == BUCKET_AIR_WITH_BLOCKERS and has_blocker:
                        bluff_prob = bet_alpha * (g.river_bluff_alpha_scare if is_scare else g.river_bluff_alpha_blank)
                        if rng < min(0.35, bluff_prob):
                            return Action(ACTION_RAISE, ctx.sizes.elastic_bet(bet_frac))

            return Action(ACTION_CHECK)

        # ----------------------------------------------------------------------
        # 3. POSTFLOP: FACING BET OR RAISE
        # ----------------------------------------------------------------------
        if ctx.facing_action in [STATE_FACING_BET, STATE_FACING_RAISE]:
            if ctx.to_call == 0:
                return Action(ACTION_CHECK)

            frac = ctx.facing_bet_fraction
            is_all_in_shove = (frac >= 1.0) or (ctx.to_call >= ctx.sizes.effective_stack * 0.70)

            # 3A. The Absolute Nuts
            if ctx.bucket.category_name == BUCKET_SUPER_NUTS:
                if ctx.street in [STREET_FLOP, STREET_TURN]:
                    raise_target = ctx.sizes.current_high_bet + max(
                        ctx.sizes.min_raise_amount - ctx.sizes.current_high_bet,
                        int(ctx.pot * 0.70)
                    )
                    return Action(ACTION_RAISE, raise_target)
                if ctx.street == STREET_RIVER:
                    return Action(ACTION_RAISE, ctx.sizes.all_in() if ctx.spr <= 2.5 else int(ctx.sizes.current_high_bet * 2.8))
                return Action(ACTION_CALL)

            # 3B. Strong Value
            if ctx.bucket.category_name == BUCKET_STRONG_VALUE:
                # River Shove Defense: 1-Pair and weak 2-pair MUST FOLD against all-in shoves!
                if ctx.street == STREET_RIVER:
                    if is_all_in_shove:
                        if ctx.bucket.rank_score < 0.86 or has_board_threat:
                            return Action(ACTION_FOLD)
                        return Action(ACTION_CALL)

                    if frac <= 0.85 or ctx.bucket.rank_score >= 0.80:
                        return Action(ACTION_CALL)
                    if rng < ctx.mdf:
                        return Action(ACTION_CALL)
                    return Action(ACTION_FOLD)

                if has_board_threat and ctx.bucket.hole_cards_used == 0:
                    if frac > 0.40:
                        return Action(ACTION_FOLD)
                    return Action(ACTION_CALL)

                if ctx.street in [STREET_FLOP, STREET_TURN]:
                    if frac <= 0.35 and rng < 0.35:
                        raise_target = ctx.sizes.current_high_bet + max(
                            ctx.sizes.min_raise_amount - ctx.sizes.current_high_bet,
                            int(ctx.pot * 0.60)
                        )
                        return Action(ACTION_RAISE, raise_target)
                    return Action(ACTION_CALL)

            # 3C. Combo Draws on Flop & Turn (Semi-Bluff Clamped)
            if ctx.bucket.category_name == BUCKET_COMBO_DRAW:
                if ctx.street in [STREET_FLOP, STREET_TURN]:
                    if is_all_in_shove:
                        # Call if getting direct pot odds (>= 33%)
                        return Action(ACTION_CALL if ctx.pot_odds <= 0.35 else ACTION_FOLD)

                    if rng < 0.35:
                        raise_target = ctx.sizes.current_high_bet + max(
                            ctx.sizes.min_raise_amount - ctx.sizes.current_high_bet,
                            int(ctx.pot * 0.55)
                        )
                        return Action(ACTION_RAISE, raise_target)
                    return Action(ACTION_CALL)
                return Action(ACTION_CALL if ctx.to_call == 0 else ACTION_FOLD)

            # 3D. Strong Draws & Weak Draws on Flop & Turn
            if ctx.street < STREET_RIVER and ctx.bucket.category_name in [BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW]:
                if is_all_in_shove:
                    return Action(ACTION_CALL if ctx.pot_odds <= 0.30 else ACTION_FOLD)
                if ctx.pot_odds <= 0.38 or (ctx.street == STREET_FLOP and frac <= 0.80):
                    return Action(ACTION_CALL)
                if ctx.street == STREET_TURN and ctx.bucket.category_name == BUCKET_STRONG_DRAW and ctx.pot_odds <= 0.32:
                    return Action(ACTION_CALL)

            # 3E. Marginal Made Hands (Flop/Turn)
            if ctx.street == STREET_FLOP:
                if ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
                    if is_all_in_shove:
                        return Action(ACTION_FOLD)
                    if frac <= 0.70 or ctx.pot_odds <= 0.33:
                        return Action(ACTION_CALL)
                    if rng < g.flop_float_freq and ctx.blockers.blocks_top_pair:
                        return Action(ACTION_CALL)

            if ctx.street == STREET_TURN and ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
                if is_all_in_shove:
                    return Action(ACTION_FOLD)
                if frac <= 0.45 or ctx.pot_odds <= 0.28:
                    return Action(ACTION_CALL)
                mdf_barrel_scale = g.defense_mdf_vs_double_barrel if ctx.previous_street_action == LINE_SINGLE_BARREL else g.defense_mdf_vs_single_barrel
                if ctx.bucket.rank_score >= (ctx.pot_odds * mdf_barrel_scale):
                    return Action(ACTION_CALL)

            # 3F. River Bluff-Catching
            if ctx.street == STREET_RIVER and ctx.bucket.category_name == BUCKET_MARGINAL_MADE:
                # Absolute Ban: Never call river all-in shove with marginals
                if is_all_in_shove:
                    return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

                if has_board_threat and ctx.bucket.hole_cards_used == 0:
                    return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

                if frac <= 0.25:
                    return Action(ACTION_CALL)
                if frac <= 0.45 and ctx.bucket.rank_score >= 0.40:
                    return Action(ACTION_CALL)

                # Unblocker MDF Bluff-Catch only on standard bets
                if frac <= 0.75:
                    is_draw_heavy = (ctx.texture.wetness_score >= 0.35 and not ctx.texture.turn_completes_draw)
                    unblocks_draws = ctx.blockers.unblocks_busted_draws

                    bluff_factor = 1.0
                    if is_draw_heavy:
                        bluff_factor += 0.30
                    if unblocks_draws:
                        bluff_factor += 0.30

                    if ctx.bucket.rank_score >= 0.58:
                        return Action(ACTION_CALL)
                    if ctx.bucket.rank_score >= 0.46:
                        call_prob = min(0.95, ctx.mdf * bluff_factor * g.mdf_unblocker_weight)
                        if rng < call_prob:
                            return Action(ACTION_CALL)

            return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)

        return Action(ACTION_CHECK if ctx.to_call == 0 else ACTION_FOLD)


def create_strategy_from_genome(genome: StrategyGenome) -> Type[BaseStrategy]:
    class DerivedStrategy(ContinuousApexStrategy):
        def __init__(self):
            super().__init__(genome)

    clean_name = genome.name.replace("-", "_").replace(".", "p")
    DerivedStrategy.__name__ = clean_name
    DerivedStrategy.__qualname__ = clean_name
    return DerivedStrategy


def load_vaulted_genomes(vault_dir: str = "genomes") -> List[Type[BaseStrategy]]:
    vaulted = []
    if not os.path.exists(vault_dir):
        os.makedirs(vault_dir, exist_ok=True)
        return vaulted

    valid_fields = StrategyGenome.__dataclass_fields__.keys()

    for filename in sorted(os.listdir(vault_dir)):
        if filename.endswith(".json"):
            try:
                filepath = os.path.join(vault_dir, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    raw_data = json.load(f)

                if "turn_probe_freq" in raw_data and "turn_probe_freq_blank" not in raw_data:
                    raw_data["turn_probe_freq_blank"] = raw_data["turn_probe_freq"]
                    raw_data["turn_probe_freq_scare"] = round(raw_data["turn_probe_freq"] * 0.6, 3)
                if "turn_probe_fraction" in raw_data and "turn_probe_size_blank" not in raw_data:
                    raw_data["turn_probe_size_blank"] = raw_data["turn_probe_fraction"]
                    raw_data["turn_probe_size_scare"] = round(raw_data["turn_probe_fraction"] * 1.5, 3)
                if "turn_barrel_fraction" in raw_data and "turn_barrel_size_blank" not in raw_data:
                    raw_data["turn_barrel_size_blank"] = raw_data["turn_barrel_fraction"]
                    raw_data["turn_barrel_size_scare"] = round(raw_data["turn_barrel_fraction"] * 1.3, 3)
                if "river_bluff_alpha_mult" in raw_data and "river_bluff_alpha_blank" not in raw_data:
                    raw_data["river_bluff_alpha_blank"] = raw_data["river_bluff_alpha_mult"]
                    raw_data["river_bluff_alpha_scare"] = round(raw_data["river_bluff_alpha_mult"] * 1.15, 3)
                if "river_overbet_jam_freq" in raw_data and "river_overbet_jam_blank_freq" not in raw_data:
                    raw_data["river_overbet_jam_blank_freq"] = raw_data["river_overbet_jam_freq"]
                    raw_data["river_overbet_jam_scare_freq"] = round(raw_data["river_overbet_jam_freq"] * 1.4, 3)

                filtered = {k: v for k, v in raw_data.items() if k in valid_fields}
                genome = StrategyGenome(**filtered)
                cls = create_strategy_from_genome(genome)
                vaulted.append(cls)
            except Exception:
                pass
    return vaulted