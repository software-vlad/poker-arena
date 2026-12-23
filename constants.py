# # # ==============================================================================
# # # CONSTANTS, ENUMS, DATACLASSES, CARD CONVERTERS & PREFLOP BITMASKS
# # # ==============================================================================

# # import math
# # from dataclasses import dataclass, field
# # from typing import List, Tuple, Dict, Optional, Any, Set

# # # --- Engine Configuration Settings ---
# # CONFIG_STARTING_STACK: int = 10000
# # CONFIG_SB_AMOUNT: int = 50
# # CONFIG_BB_AMOUNT: int = 100
# # CONFIG_MAX_RAISES_PER_ROUND: int = 4
# # CONFIG_DEFAULT_SIMULATION_HANDS: int = 10000
# # CONFIG_DEFAULT_SEED: int = 42

# # # --- Action Enums ---
# # ACTION_FOLD: int = 0
# # ACTION_CHECK: int = 1
# # ACTION_CALL: int = 2
# # ACTION_RAISE: int = 3

# # # --- Street Enums ---
# # STREET_PREFLOP: int = 0
# # STREET_FLOP: int = 1
# # STREET_TURN: int = 2
# # STREET_RIVER: int = 3
# # STREET_SHOWDOWN: int = 4

# # STREET_NAMES: List[str] = ["PREFLOP", "FLOP", "TURN", "RIVER", "SHOWDOWN"]

# # # --- Pot & Line Classifications ---
# # POT_TYPE_LIMPED: str = "LIMPED"
# # POT_TYPE_SRP: str = "SRP"
# # POT_TYPE_3BET: str = "3BET"
# # POT_TYPE_4BET: str = "4BET"

# # ROLE_RFI_AGGR: str = "RFI_AGGR"
# # ROLE_3BET_AGGR: str = "3BET_AGGR"
# # ROLE_4BET_AGGR: str = "4BET_AGGR"
# # ROLE_CALLER_IP: str = "CALLER_IP"
# # ROLE_CALLER_OOP: str = "CALLER_OOP"
# # ROLE_DEFENDER: str = "DEFENDER"

# # STATE_UNOPENED: str = "UNOPENED"
# # STATE_FACING_BET: str = "FACING_BET"
# # STATE_FACING_RAISE: str = "FACING_RAISE"
# # STATE_CHECKED_TO: str = "CHECKED_TO"

# # # --- Line Sequence History Enums ---
# # LINE_NONE: str = "NONE"
# # LINE_CHECK: str = "CHECK"
# # LINE_SINGLE_BARREL: str = "SINGLE_BARREL"
# # LINE_DOUBLE_BARREL: str = "DOUBLE_BARREL"
# # LINE_TRIPLE_BARREL: str = "TRIPLE_BARREL"
# # LINE_DELAYED_CBET: str = "DELAYED_CBET"
# # LINE_CHECK_RAISED: str = "CHECK_RAISED"

# # # --- Hand Bucket Categories ---
# # BUCKET_SUPER_NUTS: str = "SUPER_NUTS"
# # BUCKET_STRONG_VALUE: str = "STRONG_VALUE"
# # BUCKET_MARGINAL_MADE: str = "MARGINAL_MADE"
# # BUCKET_COMBO_DRAW: str = "COMBO_DRAW"
# # BUCKET_STRONG_DRAW: str = "STRONG_DRAW"
# # BUCKET_WEAK_DRAW: str = "WEAK_DRAW"
# # BUCKET_AIR_WITH_BLOCKERS: str = "AIR_WITH_BLOCKERS"
# # BUCKET_TRASH: str = "TRASH"

# # # --- Deck Strings & Card Converters ---
# # RANK_CHARS: str = "23456789TJQKA"
# # SUIT_CHARS: str = "shdc"

# # def card_to_str(c: int) -> str:
# #     if c < 0 or c > 51: return "??"
# #     return RANK_CHARS[c >> 2] + SUIT_CHARS[c & 3]

# # def str_to_card(s: str) -> int:
# #     r = RANK_CHARS.index(s[0].upper())
# #     s_idx = SUIT_CHARS.index(s[1].lower())
# #     return (r << 2) | s_idx

# # def hand_to_canonical(c1: int, c2: int) -> str:
# #     r1, s1 = c1 >> 2, c1 & 3
# #     r2, s2 = c2 >> 2, c2 & 3
# #     if r1 < r2: r1, r2, s1, s2 = r2, r1, s2, s1
# #     ch1, ch2 = RANK_CHARS[r1], RANK_CHARS[r2]
# #     if r1 == r2: return ch1 + ch2
# #     elif s1 == s2: return ch1 + ch2 + "s"
# #     else: return ch1 + ch2 + "o"

# # # ==============================================================================
# # # 169-HAND CANONICAL PREFLOP POSITION MATRICES & INTEGER BITMASKS
# # # ==============================================================================

# # CANONICAL_HANDS_169: List[str] = []
# # for _r1 in range(12, -1, -1):
# #     CANONICAL_HANDS_169.append(RANK_CHARS[_r1] + RANK_CHARS[_r1])
# # for _r1 in range(12, -1, -1):
# #     for _r2 in range(_r1 - 1, -1, -1):
# #         CANONICAL_HANDS_169.append(RANK_CHARS[_r1] + RANK_CHARS[_r2] + "s")
# # for _r1 in range(12, -1, -1):
# #     for _r2 in range(_r1 - 1, -1, -1):
# #         CANONICAL_HANDS_169.append(RANK_CHARS[_r1] + RANK_CHARS[_r2] + "o")

# # HAND_TO_IDX_169: Dict[str, int] = {h: i for i, h in enumerate(CANONICAL_HANDS_169)}

# # RANGE_UTG_169: Set[str] = {
# #     "AA", "KK", "QQ", "JJ", "TT", "99", "88", "77",
# #     "AKs", "AQs", "AJs", "ATs", "KQs", "KJs", "QJs", "JTs",
# #     "AKo", "AQo"
# # }

# # RANGE_MP_169: Set[str] = RANGE_UTG_169 | {
# #     "66", "55", "A9s", "A8s", "A5s", "A4s", "KTs", "QTs", "T9s", "98s",
# #     "KJo", "AJo"
# # }

# # RANGE_CO_169: Set[str] = RANGE_MP_169 | {
# #     "44", "33", "22", "A7s", "A6s", "A3s", "A2s", "K9s", "Q9s", "J9s",
# #     "87s", "76s", "65s", "ATo", "KQo", "QJo", "JTo"
# # }

# # RANGE_BTN_169: Set[str] = RANGE_CO_169 | {
# #     "K8s", "K7s", "K6s", "K5s", "Q8s", "Q7s", "J8s", "T8s", "97s", "86s",
# #     "75s", "54s", "KTo", "QTo", "J9o", "T9o", "98o", "A9o", "A8o", "A7o",
# #     "A5o", "A4o", "K9o"
# # }

# # RANGE_SB_OPEN_169: Set[str] = RANGE_BTN_169 | {
# #     "K4s", "K3s", "K2s", "Q6s", "Q5s", "J7s", "64s", "53s", "43s",
# #     "87o", "76o", "65o", "A3o", "A2o"
# # }

# # RANGE_BB_DEFEND_169: Set[str] = RANGE_BTN_169 | {
# #     "Q6s", "Q5s", "J7s", "T7s", "96s", "85s", "74s", "64s", "53s",
# #     "A6o", "A4o", "A3o", "A2o", "K8o", "K7o", "Q8o", "J8o", "T8o", "87o"
# # }

# # RANGE_3BET_VALUE_169: Set[str] = {"AA", "KK", "QQ", "JJ", "TT", "AKs", "AQs", "AKo"}
# # RANGE_3BET_BLUFF_169: Set[str] = {"A5s", "A4s", "A3s", "A2s", "KJs", "QJs", "JTs", "T9s", "87s", "76s"}
# # RANGE_4BET_JAM_169: Set[str] = {"AA", "KK", "QQ", "AKs", "AKo"}

# # def _build_bitmask(hands_set: Set[str]) -> int:
# #     mask = 0
# #     for h in hands_set:
# #         if h in HAND_TO_IDX_169:
# #             mask |= (1 << HAND_TO_IDX_169[h])
# #     return mask

# # BITMASK_UTG_169: int = _build_bitmask(RANGE_UTG_169)
# # BITMASK_MP_169: int = _build_bitmask(RANGE_MP_169)
# # BITMASK_CO_169: int = _build_bitmask(RANGE_CO_169)
# # BITMASK_BTN_169: int = _build_bitmask(RANGE_BTN_169)
# # BITMASK_SB_OPEN_169: int = _build_bitmask(RANGE_SB_OPEN_169)
# # BITMASK_BB_DEFEND_169: int = _build_bitmask(RANGE_BB_DEFEND_169)
# # BITMASK_3BET_VALUE_169: int = _build_bitmask(RANGE_3BET_VALUE_169)
# # BITMASK_3BET_BLUFF_169: int = _build_bitmask(RANGE_3BET_BLUFF_169)
# # BITMASK_4BET_JAM_169: int = _build_bitmask(RANGE_4BET_JAM_169)

# # # ==============================================================================
# # # DATA STRUCTURES & OBSERVATION SCHEMAS
# # # ==============================================================================

# # @dataclass
# # class Action:
# #     action_type: int
# #     amount: int = 0

# # @dataclass
# # class TextureProfile:
# #     high_rank: int
# #     is_paired: bool
# #     is_monotone: bool
# #     is_two_tone: bool
# #     is_rainbow: bool
# #     connectivity: float
# #     wetness_score: float
# #     elasticity_factor: float
# #     favors_aggressor: bool
# #     favors_caller: bool
# #     turn_completes_draw: bool = False
# #     river_pairs_board: bool = False
# #     runout_dynamic_shift: float = 0.0
# #     is_scare_card: bool = False
# #     is_brick_runout: bool = True

# # @dataclass
# # class BlockerProfile:
# #     has_nut_flush_blocker: bool
# #     has_second_nut_blocker: bool
# #     unblocks_busted_draws: bool
# #     blocks_top_pair: bool
# #     blocker_score: float

# # @dataclass
# # class HandBucket:
# #     category_name: str
# #     rank_score: float
# #     is_nut_flush_draw: bool
# #     is_combo_draw: bool

# # @dataclass
# # class ContinuousSizing:
# #     pot: int
# #     effective_stack: int
# #     current_high_bet: int
# #     player_street_bet: int
# #     min_raise_amount: int
# #     geometric_stack_off: int

# #     def elastic_bet(self, pot_fraction: float) -> int:
# #         target = self.current_high_bet + int(self.pot * max(0.15, pot_fraction))
# #         clamped = max(self.min_raise_amount, target)
# #         max_possible = self.effective_stack + self.player_street_bet
# #         return min(max_possible, clamped)

# #     def overbet(self, multiplier: float = 1.25) -> int:
# #         return self.elastic_bet(multiplier)

# #     def all_in(self) -> int:
# #         return self.effective_stack + self.player_street_bet

# # @dataclass
# # class GameContext:
# #     seat: int
# #     position_name: str
# #     is_in_position: bool
# #     hole_cards: List[int]
# #     board: List[int]
# #     street: int
# #     street_name: str
# #     pot: int
# #     to_call: int
# #     pot_odds: float
# #     alpha: float
# #     mdf: float
# #     spr: float
# #     num_active_players: int
# #     preflop_pot_type: str
# #     hero_role: str
# #     facing_action: str
# #     texture: TextureProfile
# #     blockers: BlockerProfile
# #     bucket: HandBucket
# #     sizes: ContinuousSizing
# #     canonical_hand: str
# #     canonical_idx: int
# #     previous_street_action: str = LINE_NONE
# #     facing_bet_fraction: float = 0.0
# #     street_action_history: Dict[int, List[str]] = field(default_factory=dict)

# #     def compute_continuous_size(self, base_fraction: float, elasticity_slope: float = 0.5) -> int:
# #         continuous_fraction = base_fraction + (self.texture.elasticity_factor * elasticity_slope)
# #         if self.num_active_players >= 3:
# #             continuous_fraction *= 0.65
# #         return self.sizes.elastic_bet(continuous_fraction)

# # class BaseStrategy:
# #     def __init__(self, name: str):
# #         self.name: str = name
# #     def act(self, ctx: GameContext) -> Action:
# #         raise NotImplementedError

# # ==============================================================================
# # CONSTANTS, ENUMS, DATACLASSES, CARD CONVERTERS & PREFLOP BITMASKS
# # Full 14-bit rank projections, 74% HU opening matrix, decoupled continuous sizing
# # ==============================================================================

# import math
# from dataclasses import dataclass, field
# from typing import List, Tuple, Dict, Optional, Any, Set

# CONFIG_STARTING_STACK: int = 10000
# CONFIG_SB_AMOUNT: int = 50
# CONFIG_BB_AMOUNT: int = 100
# CONFIG_MAX_RAISES_PER_ROUND: int = 4
# CONFIG_DEFAULT_SIMULATION_HANDS: int = 10000
# CONFIG_DEFAULT_SEED: int = 42

# ACTION_FOLD: int = 0
# ACTION_CHECK: int = 1
# ACTION_CALL: int = 2
# ACTION_RAISE: int = 3

# STREET_PREFLOP: int = 0
# STREET_FLOP: int = 1
# STREET_TURN: int = 2
# STREET_RIVER: int = 3
# STREET_SHOWDOWN: int = 4

# STREET_NAMES: List[str] = ["PREFLOP", "FLOP", "TURN", "RIVER", "SHOWDOWN"]

# POT_TYPE_LIMPED: str = "LIMPED"
# POT_TYPE_SRP: str = "SRP"
# POT_TYPE_3BET: str = "3BET"
# POT_TYPE_4BET: str = "4BET"

# ROLE_RFI_AGGR: str = "RFI_AGGR"
# ROLE_3BET_AGGR: str = "3BET_AGGR"
# ROLE_4BET_AGGR: str = "4BET_AGGR"
# ROLE_CALLER_IP: str = "CALLER_IP"
# ROLE_CALLER_OOP: str = "CALLER_OOP"
# ROLE_DEFENDER: str = "DEFENDER"

# STATE_UNOPENED: str = "UNOPENED"
# STATE_FACING_BET: str = "FACING_BET"
# STATE_FACING_RAISE: str = "FACING_RAISE"
# STATE_CHECKED_TO: str = "CHECKED_TO"

# LINE_NONE: str = "NONE"
# LINE_CHECK: str = "CHECK"
# LINE_SINGLE_BARREL: str = "SINGLE_BARREL"
# LINE_DOUBLE_BARREL: str = "DOUBLE_BARREL"
# LINE_TRIPLE_BARREL: str = "TRIPLE_BARREL"
# LINE_DELAYED_CBET: str = "DELAYED_CBET"
# LINE_CHECK_RAISED: str = "CHECK_RAISED"

# BUCKET_SUPER_NUTS: str = "SUPER_NUTS"
# BUCKET_STRONG_VALUE: str = "STRONG_VALUE"
# BUCKET_MARGINAL_MADE: str = "MARGINAL_MADE"
# BUCKET_COMBO_DRAW: str = "COMBO_DRAW"
# BUCKET_STRONG_DRAW: str = "STRONG_DRAW"
# BUCKET_WEAK_DRAW: str = "WEAK_DRAW"
# BUCKET_AIR_WITH_BLOCKERS: str = "AIR_WITH_BLOCKERS"
# BUCKET_TRASH: str = "TRASH"

# RANK_CHARS: str = "23456789TJQKA"
# SUIT_CHARS: str = "shdc"

# def card_to_str(c: int) -> str:
#     if c < 0 or c > 51:
#         return "??"
#     return RANK_CHARS[c >> 2] + SUIT_CHARS[c & 3]

# def str_to_card(s: str) -> int:
#     r = RANK_CHARS.index(s[0].upper())
#     s_idx = SUIT_CHARS.index(s[1].lower())
#     return (r << 2) | s_idx

# def hand_to_canonical(c1: int, c2: int) -> str:
#     r1, s1 = c1 >> 2, c1 & 3
#     r2, s2 = c2 >> 2, c2 & 3
#     if r1 < r2:
#         r1, r2, s1, s2 = r2, r1, s2, s1
#     ch1, ch2 = RANK_CHARS[r1], RANK_CHARS[r2]
#     if r1 == r2:
#         return ch1 + ch2
#     elif s1 == s2:
#         return ch1 + ch2 + "s"
#     else:
#         return ch1 + ch2 + "o"

# CANONICAL_HANDS_169: List[str] = []
# for _r1 in range(12, -1, -1):
#     CANONICAL_HANDS_169.append(RANK_CHARS[_r1] + RANK_CHARS[_r1])
# for _r1 in range(12, -1, -1):
#     for _r2 in range(_r1 - 1, -1, -1):
#         CANONICAL_HANDS_169.append(RANK_CHARS[_r1] + RANK_CHARS[_r2] + "s")
# for _r1 in range(12, -1, -1):
#     for _r2 in range(_r1 - 1, -1, -1):
#         CANONICAL_HANDS_169.append(RANK_CHARS[_r1] + RANK_CHARS[_r2] + "o")

# HAND_TO_IDX_169: Dict[str, int] = {h: i for i, h in enumerate(CANONICAL_HANDS_169)}

# RANGE_UTG_169: Set[str] = {
#     "AA", "KK", "QQ", "JJ", "TT", "99", "88", "77",
#     "AKs", "AQs", "AJs", "ATs", "A5s", "A4s", "KQs", "KJs", "KTs", "QJs", "QTs", "JTs", "T9s", "98s",
#     "AKo", "AQo", "AJo"
# }

# RANGE_MP_169: Set[str] = RANGE_UTG_169 | {
#     "66", "55", "A9s", "A8s", "A3s", "A2s", "K9s", "Q9s", "J9s", "87s", "76s", "65s", "KQo", "ATo"
# }

# RANGE_CO_169: Set[str] = RANGE_MP_169 | {
#     "44", "33", "22", "A7s", "A6s", "K8s", "K7s", "Q8s", "J8s", "T8s", "97s", "86s", "54s",
#     "KJo", "KTo", "QJo", "QTo", "JTo"
# }

# RANGE_BTN_169: Set[str] = RANGE_CO_169 | {
#     "K6s", "K5s", "K4s", "K3s", "K2s", "Q7s", "Q6s", "Q5s", "J7s", "T7s", "96s", "85s", "75s", "74s", "64s", "53s", "43s",
#     "A9o", "A8o", "A7o", "A6o", "A5o", "A4o", "A3o", "A2o",
#     "K9o", "K8o", "Q9o", "Q8o", "J9o", "J8o", "T9o", "T8o", "98o", "87o"
# }

# RANGE_SB_OPEN_169: Set[str] = RANGE_CO_169 | {
#     "K6s", "K5s", "K4s", "Q7s", "Q6s", "J7s", "T7s", "96s", "85s", "75s", "64s", "53s",
#     "A9o", "A8o", "A7o", "A5o", "A4o", "K9o", "K8o", "Q9o", "J9o", "T9o", "98o", "87o"
# }

# RANGE_BB_DEFEND_169: Set[str] = RANGE_BTN_169 | {
#     "Q6s", "Q5s", "J7s", "T7s", "96s", "85s", "74s", "64s", "53s",
#     "A6o", "A4o", "A3o", "A2o", "K8o", "K7o", "Q8o", "J8o", "T8o", "87o"
# }

# RANGE_SB_DEFEND_169: Set[str] = {
#     "99", "88", "77", "66", "55", "44", "33", "22",
#     "AJs", "ATs", "A9s", "A8s", "A7s", "A5s", "A4s", "A3s", "A2s",
#     "KQs", "KJs", "KTs", "QJs", "QTs", "JTs", "T9s", "98s", "87s", "76s", "65s",
#     "AQo", "AJo", "KQo"
# }

# # Heads-Up 74.4% Button Open Matrix
# RANGE_HU_BTN_169: Set[str] = RANGE_BTN_169 | {
#     "Q4s", "Q3s", "Q2s", "J6s", "J5s", "J4s", "J3s", "J2s", "T6s", "T5s", "T4s", "T3s", "T2s",
#     "95s", "94s", "93s", "84s", "83s", "73s", "63s", "52s", "42s", "32s",
#     "K7o", "K6o", "K5o", "K4o", "K3o", "K2o", "Q7o", "Q6o", "Q5o", "Q4o", "Q3o", "Q2o",
#     "J7o", "J6o", "J5o", "T7o", "T6o", "97o", "96o", "86o", "76o", "65o", "54o"
# }

# # Heads-Up 72% Big Blind Defend Matrix
# RANGE_HU_BB_DEFEND_169: Set[str] = RANGE_HU_BTN_169

# RANGE_3BET_VALUE_169: Set[str] = {"AA", "KK", "QQ", "JJ", "TT", "AKs", "AQs", "AKo"}
# RANGE_3BET_BLUFF_169: Set[str] = {"A5s", "A4s", "A3s", "A2s", "KJs", "QJs", "JTs", "T9s", "87s", "76s"}
# RANGE_4BET_JAM_169: Set[str] = {"AA", "KK", "QQ", "AKs", "AKo"}
# RANGE_4BET_BLUFF_169: Set[str] = {"A5s", "A4s", "KQs"}

# def _build_bitmask(hands_set: Set[str]) -> int:
#     mask = 0
#     for h in hands_set:
#         if h in HAND_TO_IDX_169:
#             mask |= (1 << HAND_TO_IDX_169[h])
#     return mask

# BITMASK_UTG_169: int = _build_bitmask(RANGE_UTG_169)
# BITMASK_MP_169: int = _build_bitmask(RANGE_MP_169)
# BITMASK_CO_169: int = _build_bitmask(RANGE_CO_169)
# BITMASK_BTN_169: int = _build_bitmask(RANGE_BTN_169)
# BITMASK_SB_OPEN_169: int = _build_bitmask(RANGE_SB_OPEN_169)
# BITMASK_BB_DEFEND_169: int = _build_bitmask(RANGE_BB_DEFEND_169)
# BITMASK_SB_DEFEND_169: int = _build_bitmask(RANGE_SB_DEFEND_169)
# BITMASK_HU_BTN_169: int = _build_bitmask(RANGE_HU_BTN_169)
# BITMASK_HU_BB_DEFEND_169: int = _build_bitmask(RANGE_HU_BB_DEFEND_169)
# BITMASK_3BET_VALUE_169: int = _build_bitmask(RANGE_3BET_VALUE_169)
# BITMASK_3BET_BLUFF_169: int = _build_bitmask(RANGE_3BET_BLUFF_169)
# BITMASK_4BET_JAM_169: int = _build_bitmask(RANGE_4BET_JAM_169)
# BITMASK_4BET_BLUFF_169: int = _build_bitmask(RANGE_4BET_BLUFF_169)

# @dataclass
# class Action:
#     action_type: int
#     amount: int = 0

# @dataclass
# class TextureProfile:
#     high_rank: int = 0
#     is_paired: bool = False
#     is_monotone: bool = False
#     is_two_tone: bool = False
#     is_rainbow: bool = True
#     connectivity: float = 0.0
#     wetness_score: float = 0.0
#     elasticity_factor: float = 0.1
#     favors_aggressor: bool = False
#     favors_caller: bool = False
#     turn_completes_draw: bool = False
#     river_pairs_board: bool = False
#     runout_dynamic_shift: float = 0.0
#     is_scare_card: bool = False
#     is_brick_runout: bool = True

# @dataclass
# class BlockerProfile:
#     has_nut_flush_blocker: bool = False
#     has_second_nut_blocker: bool = False
#     unblocks_busted_draws: bool = False
#     blocks_top_pair: bool = False
#     blocker_score: float = 0.0

# @dataclass
# class HandBucket:
#     category_name: str
#     rank_score: float
#     is_nut_flush_draw: bool
#     is_combo_draw: bool

# @dataclass
# class ContinuousSizing:
#     pot: int
#     effective_stack: int
#     current_high_bet: int
#     player_street_bet: int
#     min_raise_amount: int
#     geometric_stack_off: int

#     def elastic_bet(self, pot_fraction: float) -> int:
#         if self.current_high_bet == 0:
#             target = max(self.min_raise_amount, int(self.pot * max(0.20, pot_fraction)))
#         else:
#             target = self.current_high_bet + max(
#                 self.min_raise_amount - self.current_high_bet,
#                 int(self.pot * max(0.35, pot_fraction))
#             )
#         max_possible = self.effective_stack + self.player_street_bet
#         return min(max_possible, max(self.min_raise_amount, target))

#     def overbet(self, multiplier: float = 1.25) -> int:
#         return self.elastic_bet(multiplier)

#     def all_in(self) -> int:
#         return self.effective_stack + self.player_street_bet

# @dataclass
# class GameContext:
#     seat: int
#     position_name: str
#     is_in_position: bool
#     hole_cards: List[int]
#     board: List[int]
#     street: int
#     street_name: str
#     pot: int
#     to_call: int
#     pot_odds: float
#     alpha: float
#     mdf: float
#     spr: float
#     num_active_players: int
#     preflop_pot_type: str
#     hero_role: str
#     facing_action: str
#     texture: TextureProfile
#     blockers: BlockerProfile
#     bucket: HandBucket
#     sizes: ContinuousSizing
#     canonical_hand: str
#     canonical_idx: int
#     previous_street_action: str = LINE_NONE
#     facing_bet_fraction: float = 0.0
#     table_size: int = 6
#     street_action_history: Dict[int, List[Tuple[int, str, int]]] = field(default_factory=dict)

#     def compute_continuous_size(self, base_fraction: float, elasticity_slope: float = 0.5) -> int:
#         continuous_fraction = base_fraction + (self.texture.elasticity_factor * elasticity_slope)
#         if self.num_active_players >= 3:
#             continuous_fraction *= 0.70
#         return self.sizes.elastic_bet(continuous_fraction)

# class BaseStrategy:
#     def __init__(self, name: str):
#         self.name: str = name
#     def act(self, ctx: GameContext) -> Action:
#         raise NotImplementedError


#!/usr/bin/env python3
# ==============================================================================
# POKER ENGINE CONSTANTS, ENUMS, DATACLASSES, SIZING & BITMASKS
# Pure decoupled backend: 169 canonical hands, dynamic sizing, exact invariants.
# ==============================================================================

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

# Engine Settings
CONFIG_STARTING_STACK: int = 10000
CONFIG_SB_AMOUNT: int = 50
CONFIG_BB_AMOUNT: int = 100
CONFIG_MAX_RAISES_PER_ROUND: int = 4
CONFIG_DEFAULT_SIMULATION_HANDS: int = 10000
CONFIG_DEFAULT_SEED: int = 42

# Action Enums
ACTION_FOLD: int = 0
ACTION_CHECK: int = 1
ACTION_CALL: int = 2
ACTION_RAISE: int = 3

# Street Enums
STREET_PREFLOP: int = 0
STREET_FLOP: int = 1
STREET_TURN: int = 2
STREET_RIVER: int = 3
STREET_SHOWDOWN: int = 4

STREET_NAMES: List[str] = ["PREFLOP", "FLOP", "TURN", "RIVER", "SHOWDOWN"]

# Pot & Line Classifications
POT_TYPE_LIMPED: str = "LIMPED"
POT_TYPE_SRP: str = "SRP"
POT_TYPE_3BET: str = "3BET"
POT_TYPE_4BET: str = "4BET"

ROLE_RFI_AGGR: str = "RFI_AGGR"
ROLE_3BET_AGGR: str = "3BET_AGGR"
ROLE_4BET_AGGR: str = "4BET_AGGR"
ROLE_CALLER_IP: str = "CALLER_IP"
ROLE_CALLER_OOP: str = "CALLER_OOP"
ROLE_DEFENDER: str = "DEFENDER"

STATE_UNOPENED: str = "UNOPENED"
STATE_FACING_BET: str = "FACING_BET"
STATE_FACING_RAISE: str = "FACING_RAISE"
STATE_CHECKED_TO: str = "CHECKED_TO"

LINE_NONE: str = "NONE"
LINE_CHECK: str = "CHECK"
LINE_SINGLE_BARREL: str = "SINGLE_BARREL"
LINE_DOUBLE_BARREL: str = "DOUBLE_BARREL"
LINE_TRIPLE_BARREL: str = "TRIPLE_BARREL"
LINE_DELAYED_CBET: str = "DELAYED_CBET"
LINE_CHECK_RAISED: str = "CHECK_RAISED"

# Discrete Hand Buckets
BUCKET_SUPER_NUTS: str = "SUPER_NUTS"
BUCKET_STRONG_VALUE: str = "STRONG_VALUE"
BUCKET_MARGINAL_MADE: str = "MARGINAL_MADE"
BUCKET_COMBO_DRAW: str = "COMBO_DRAW"
BUCKET_STRONG_DRAW: str = "STRONG_DRAW"
BUCKET_WEAK_DRAW: str = "WEAK_DRAW"
BUCKET_AIR_WITH_BLOCKERS: str = "AIR_WITH_BLOCKERS"
BUCKET_TRASH: str = "TRASH"

# Deck Ranks & Suits
RANK_CHARS: str = "23456789TJQKA"
SUIT_CHARS: str = "shdc"


def card_to_str(c: int) -> str:
    if c < 0 or c > 51:
        return "??"
    return RANK_CHARS[c >> 2] + SUIT_CHARS[c & 3]


def str_to_card(s: str) -> int:
    r = RANK_CHARS.index(s[0].upper())
    s_idx = SUIT_CHARS.index(s[1].lower())
    return (r << 2) | s_idx


def hand_to_canonical(c1: int, c2: int) -> str:
    r1, s1 = c1 >> 2, c1 & 3
    r2, s2 = c2 >> 2, c2 & 3
    if r1 < r2:
        r1, r2, s1, s2 = r2, r1, s2, s1
    ch1, ch2 = RANK_CHARS[r1], RANK_CHARS[r2]
    if r1 == r2:
        return ch1 + ch2
    elif s1 == s2:
        return ch1 + ch2 + "s"
    else:
        return ch1 + ch2 + "o"


# Canonical 169 Hands
CANONICAL_HANDS_169: List[str] = []
for _r1 in range(12, -1, -1):
    CANONICAL_HANDS_169.append(RANK_CHARS[_r1] + RANK_CHARS[_r1])
for _r1 in range(12, -1, -1):
    for _r2 in range(_r1 - 1, -1, -1):
        CANONICAL_HANDS_169.append(RANK_CHARS[_r1] + RANK_CHARS[_r2] + "s")
for _r1 in range(12, -1, -1):
    for _r2 in range(_r1 - 1, -1, -1):
        CANONICAL_HANDS_169.append(RANK_CHARS[_r1] + RANK_CHARS[_r2] + "o")

HAND_TO_IDX_169: Dict[str, int] = {h: i for i, h in enumerate(CANONICAL_HANDS_169)}

# Position Range Bitmasks
RANGE_UTG_169: Set[str] = {
    "AA", "KK", "QQ", "JJ", "TT", "99", "88", "77",
    "AKs", "AQs", "AJs", "ATs", "A5s", "A4s", "KQs", "KJs", "KTs", "QJs", "QTs", "JTs", "T9s", "98s",
    "AKo", "AQo", "AJo"
}
RANGE_MP_169: Set[str] = RANGE_UTG_169 | {
    "66", "55", "A9s", "A8s", "A3s", "A2s", "K9s", "Q9s", "J9s", "87s", "76s", "65s", "KQo", "ATo"
}
RANGE_CO_169: Set[str] = RANGE_MP_169 | {
    "44", "33", "22", "A7s", "A6s", "K8s", "K7s", "Q8s", "J8s", "T8s", "97s", "86s", "54s",
    "KJo", "KTo", "QJo", "QTo", "JTo"
}
RANGE_BTN_169: Set[str] = RANGE_CO_169 | {
    "K6s", "K5s", "K4s", "K3s", "K2s", "Q7s", "Q6s", "Q5s", "J7s", "T7s", "96s", "85s", "75s", "74s", "64s", "53s", "43s",
    "A9o", "A8o", "A7o", "A6o", "A5o", "A4o", "A3o", "A2o",
    "K9o", "K8o", "Q9o", "Q8o", "J9o", "J8o", "T9o", "T8o", "98o", "87o"
}
RANGE_SB_OPEN_169: Set[str] = RANGE_CO_169 | {
    "K6s", "K5s", "K4s", "Q7s", "Q6s", "J7s", "T7s", "96s", "85s", "75s", "64s", "53s",
    "A9o", "A8o", "A7o", "A5o", "A4o", "K9o", "K8o", "Q9o", "J9o", "T9o", "98o", "87o"
}
RANGE_BB_DEFEND_169: Set[str] = RANGE_BTN_169 | {
    "Q6s", "Q5s", "J7s", "T7s", "96s", "85s", "74s", "64s", "53s",
    "A6o", "A4o", "A3o", "A2o", "K8o", "K7o", "Q8o", "J8o", "T8o", "87o"
}
RANGE_SB_DEFEND_169: Set[str] = {
    "99", "88", "77", "66", "55", "44", "33", "22",
    "AJs", "ATs", "A9s", "A8s", "A7s", "A5s", "A4s", "A3s", "A2s",
    "KQs", "KJs", "KTs", "QJs", "QTs", "JTs", "T9s", "98s", "87s", "76s", "65s",
    "AQo", "AJo", "KQo"
}
RANGE_HU_BTN_169: Set[str] = RANGE_BTN_169 | {
    "Q4s", "Q3s", "Q2s", "J6s", "J5s", "J4s", "J3s", "J2s", "T6s", "T5s", "T4s", "T3s", "T2s",
    "95s", "94s", "93s", "84s", "83s", "73s", "63s", "52s", "42s", "32s",
    "K7o", "K6o", "K5o", "K4o", "K3o", "K2o", "Q7o", "Q6o", "Q5o", "Q4o", "Q3o", "Q2o",
    "J7o", "J6o", "J5o", "T7o", "T6o", "97o", "96o", "86o", "76o", "65o", "54o"
}
RANGE_HU_BB_DEFEND_169: Set[str] = RANGE_HU_BTN_169

RANGE_3BET_VALUE_169: Set[str] = {"AA", "KK", "QQ", "JJ", "TT", "AKs", "AQs", "AKo"}
RANGE_3BET_BLUFF_169: Set[str] = {"A5s", "A4s", "A3s", "A2s", "KJs", "QJs", "JTs", "T9s", "87s", "76s"}
RANGE_4BET_JAM_169: Set[str] = {"AA", "KK", "QQ", "AKs", "AKo"}
RANGE_4BET_BLUFF_169: Set[str] = {"A5s", "A4s", "KQs"}


def _build_bitmask(hands_set: Set[str]) -> int:
    mask = 0
    for h in hands_set:
        if h in HAND_TO_IDX_169:
            mask |= 1 << HAND_TO_IDX_169[h]
    return mask


BITMASK_UTG_169: int = _build_bitmask(RANGE_UTG_169)
BITMASK_MP_169: int = _build_bitmask(RANGE_MP_169)
BITMASK_CO_169: int = _build_bitmask(RANGE_CO_169)
BITMASK_BTN_169: int = _build_bitmask(RANGE_BTN_169)
BITMASK_SB_OPEN_169: int = _build_bitmask(RANGE_SB_OPEN_169)
BITMASK_BB_DEFEND_169: int = _build_bitmask(RANGE_BB_DEFEND_169)
BITMASK_SB_DEFEND_169: int = _build_bitmask(RANGE_SB_DEFEND_169)
BITMASK_HU_BTN_169: int = _build_bitmask(RANGE_HU_BTN_169)
BITMASK_HU_BB_DEFEND_169: int = _build_bitmask(RANGE_HU_BB_DEFEND_169)
BITMASK_3BET_VALUE_169: int = _build_bitmask(RANGE_3BET_VALUE_169)
BITMASK_3BET_BLUFF_169: int = _build_bitmask(RANGE_3BET_BLUFF_169)
BITMASK_4BET_JAM_169: int = _build_bitmask(RANGE_4BET_JAM_169)
BITMASK_4BET_BLUFF_169: int = _build_bitmask(RANGE_4BET_BLUFF_169)


@dataclass
class Action:
    action_type: int
    amount: int = 0


@dataclass
class TextureProfile:
    high_rank: int = 0
    is_paired: bool = False
    is_two_pair: bool = False
    is_trips: bool = False
    is_monotone: bool = False
    is_two_tone: bool = False
    is_rainbow: bool = True
    is_four_flush: bool = False
    is_five_flush: bool = False
    is_four_straight: bool = False
    flush_suit: int = -1
    straight_high: int = -1
    connectivity: float = 0.0
    wetness_score: float = 0.0
    elasticity_factor: float = 0.1
    favors_aggressor: bool = False
    favors_caller: bool = False
    turn_completes_draw: bool = False
    river_pairs_board: bool = False
    runout_dynamic_shift: float = 0.0
    is_scare_card: bool = False
    is_brick_runout: bool = True


@dataclass
class BlockerProfile:
    has_nut_flush_blocker: bool = False
    has_second_nut_blocker: bool = False
    unblocks_busted_draws: bool = False
    blocks_top_pair: bool = False
    blocker_score: float = 0.0


@dataclass
class HandBucket:
    category_name: str
    rank_score: float
    is_nut_flush_draw: bool
    is_combo_draw: bool
    hole_cards_used: int = 2
    board_threat_level: float = 0.0


@dataclass
class ContinuousSizing:
    pot: int
    effective_stack: int
    current_high_bet: int
    player_street_bet: int
    min_raise_amount: int
    geometric_stack_off: int

    def elastic_bet(self, pot_fraction: float) -> int:
        """
        Calculates exact NLHE target raise amount.
        When facing bet B with total pot P (which already contains B):
        Call cost is B. The pot after call is (P + B).
        A raise by pot_fraction f adds f * (P + B) on top of the call.
        Total raise target = B + int(f * (P + B)).
        """
        if self.current_high_bet == 0:
            target = max(self.min_raise_amount, int(self.pot * max(0.20, pot_fraction)))
        else:
            call_cost = self.current_high_bet - self.player_street_bet
            pot_after_call = max(self.pot, self.pot + call_cost)
            target = self.current_high_bet + int(pot_after_call * max(0.25, pot_fraction))

        target = max(self.min_raise_amount, target)
        max_possible = self.effective_stack + self.player_street_bet
        return min(max_possible, target)

    def overbet(self, multiplier: float = 1.25) -> int:
        return self.elastic_bet(multiplier)

    def all_in(self) -> int:
        return self.effective_stack + self.player_street_bet


@dataclass
class GameContext:
    seat: int
    position_name: str
    is_in_position: bool
    hole_cards: List[int]
    board: List[int]
    street: int
    street_name: str
    pot: int
    to_call: int
    pot_odds: float
    alpha: float
    mdf: float
    spr: float
    num_active_players: int
    preflop_pot_type: str
    hero_role: str
    facing_action: str
    texture: TextureProfile
    blockers: BlockerProfile
    bucket: HandBucket
    sizes: ContinuousSizing
    canonical_hand: str
    canonical_idx: int
    previous_street_action: str = LINE_NONE
    facing_bet_fraction: float = 0.0
    table_size: int = 6
    street_action_history: Dict[int, List[Tuple[int, str, int]]] = field(default_factory=dict)

    def compute_continuous_size(self, base_fraction: float, elasticity_slope: float = 0.5) -> int:
        continuous_fraction = base_fraction + (self.texture.elasticity_factor * elasticity_slope)
        if self.num_active_players >= 3:
            continuous_fraction *= 0.70
        return self.sizes.elastic_bet(continuous_fraction)


class BaseStrategy:
    def __init__(self, name: str):
        self.name: str = name

    def act(self, ctx: GameContext) -> Action:
        raise NotImplementedError