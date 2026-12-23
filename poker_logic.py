
# # # # # # ==============================================================================
# # # # # # POKER GAME LOGIC, EVALUATION, TEXTURES, SIDE POTS & SUBGAME STATE MACHINE
# # # # # # ==============================================================================

# # # # # import random
# # # # # import math
# # # # # from typing import List, Tuple, Dict, Optional, Set

# # # # # from constants import (
# # # # #     CONFIG_STARTING_STACK, CONFIG_SB_AMOUNT, CONFIG_BB_AMOUNT, CONFIG_MAX_RAISES_PER_ROUND,
# # # # #     ACTION_FOLD, ACTION_CHECK, ACTION_CALL, ACTION_RAISE,
# # # # #     STREET_PREFLOP, STREET_FLOP, STREET_TURN, STREET_RIVER, STREET_NAMES,
# # # # #     POT_TYPE_SRP, POT_TYPE_3BET, POT_TYPE_4BET,
# # # # #     ROLE_RFI_AGGR, ROLE_3BET_AGGR, ROLE_CALLER_IP, ROLE_CALLER_OOP, ROLE_DEFENDER,
# # # # #     STATE_UNOPENED, STATE_FACING_BET, STATE_FACING_RAISE, STATE_CHECKED_TO,
# # # # #     LINE_NONE, LINE_CHECK, LINE_SINGLE_BARREL, LINE_DOUBLE_BARREL, LINE_TRIPLE_BARREL,
# # # # #     LINE_DELAYED_CBET, LINE_CHECK_RAISED,
# # # # #     BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE, BUCKET_MARGINAL_MADE,
# # # # #     BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW,
# # # # #     BUCKET_AIR_WITH_BLOCKERS, BUCKET_TRASH,
# # # # #     RANK_CHARS, SUIT_CHARS, HAND_TO_IDX_169,
# # # # #     Action, TextureProfile, BlockerProfile, HandBucket, ContinuousSizing, GameContext, BaseStrategy,
# # # # #     hand_to_canonical
# # # # # )

# # # # # COMBS_6_5: List[Tuple[int, ...]] = [
# # # # #     (0, 1, 2, 3, 4), (0, 1, 2, 3, 5), (0, 1, 2, 4, 5),
# # # # #     (0, 1, 3, 4, 5), (0, 2, 3, 4, 5), (1, 2, 3, 4, 5)
# # # # # ]

# # # # # def card_to_str(c: int) -> str:
# # # # #     if c < 0 or c > 51: return "??"
# # # # #     return RANK_CHARS[c >> 2] + SUIT_CHARS[c & 3]

# # # # # def str_to_card(s: str) -> int:
# # # # #     r = RANK_CHARS.index(s[0].upper())
# # # # #     s_idx = SUIT_CHARS.index(s[1].lower())
# # # # #     return (r << 2) | s_idx

# # # # # def evaluate_5card(cards: List[int]) -> int:
# # # # #     r0, r1, r2, r3, r4 = cards[0] >> 2, cards[1] >> 2, cards[2] >> 2, cards[3] >> 2, cards[4] >> 2
# # # # #     s0, s1, s2, s3, s4 = cards[0] & 3, cards[1] & 3, cards[2] & 3, cards[3] & 3, cards[4] & 3
# # # # #     is_flush = (s0 == s1 == s2 == s3 == s4)
# # # # #     ranks = sorted([r0, r1, r2, r3, r4], reverse=True)

# # # # #     is_straight = False
# # # # #     straight_high = -1
# # # # #     if ranks[0] - ranks[4] == 4 and len(set(ranks)) == 5:
# # # # #         is_straight = True
# # # # #         straight_high = ranks[0]
# # # # #     elif ranks == [12, 3, 2, 1, 0]:
# # # # #         is_straight = True
# # # # #         straight_high = 3

# # # # #     if is_flush and is_straight:
# # # # #         return 8 * 10**10 + straight_high

# # # # #     counts: Dict[int, int] = {}
# # # # #     for r in ranks: counts[r] = counts.get(r, 0) + 1
# # # # #     grouped = sorted(counts.items(), key=lambda x: (x[1], x[0]), reverse=True)

# # # # #     if grouped[0][1] == 4:
# # # # #         return 7 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6
# # # # #     elif grouped[0][1] == 3 and grouped[1][1] == 2:
# # # # #         return 6 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6
# # # # #     elif is_flush:
# # # # #         return 5 * 10**10 + ranks[0]*10**8 + ranks[1]*10**6 + ranks[2]*10**4 + ranks[3]*10**2 + ranks[4]
# # # # #     elif is_straight:
# # # # #         return 4 * 10**10 + straight_high
# # # # #     elif grouped[0][1] == 3:
# # # # #         return 3 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4
# # # # #     elif grouped[0][1] == 2 and grouped[1][1] == 2:
# # # # #         return 2 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4
# # # # #     elif grouped[0][1] == 2:
# # # # #         return 1 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4 + grouped[3][0] * 10**2
# # # # #     else:
# # # # #         return 0 * 10**10 + ranks[0]*10**8 + ranks[1]*10**6 + ranks[2]*10**4 + ranks[3]*10**2 + ranks[4]

# # # # # def evaluate_7card_direct(cards: List[int]) -> int:
# # # # #     ranks = [c >> 2 for c in cards]
# # # # #     suits = [c & 3 for c in cards]
# # # # #     suit_counts = [0, 0, 0, 0]
# # # # #     for s in suits: suit_counts[s] += 1
# # # # #     flush_suit = -1
# # # # #     for s in range(4):
# # # # #         if suit_counts[s] >= 5:
# # # # #             flush_suit = s
# # # # #             break

# # # # #     if flush_suit != -1:
# # # # #         flush_ranks = sorted([ranks[i] for i in range(7) if suits[i] == flush_suit], reverse=True)
# # # # #         distinct_flush_ranks = sorted(set(flush_ranks), reverse=True)
# # # # #         sf_high = -1
# # # # #         if 12 in distinct_flush_ranks and 0 in distinct_flush_ranks and 1 in distinct_flush_ranks and 2 in distinct_flush_ranks and 3 in distinct_flush_ranks:
# # # # #             sf_high = 3
# # # # #         for i in range(len(distinct_flush_ranks) - 4):
# # # # #             if distinct_flush_ranks[i] - distinct_flush_ranks[i+4] == 4:
# # # # #                 if distinct_flush_ranks[i] > sf_high: sf_high = distinct_flush_ranks[i]
# # # # #                 break
# # # # #         if sf_high != -1: return 8 * 10**10 + sf_high
# # # # #         return 5 * 10**10 + flush_ranks[0]*10**8 + flush_ranks[1]*10**6 + flush_ranks[2]*10**4 + flush_ranks[3]*10**2 + flush_ranks[4]

# # # # #     rank_counts = [0] * 13
# # # # #     for r in ranks: rank_counts[r] += 1

# # # # #     quads = -1
# # # # #     trips: List[int] = []
# # # # #     pairs: List[int] = []
# # # # #     for r in range(12, -1, -1):
# # # # #         cnt = rank_counts[r]
# # # # #         if cnt == 4: quads = r
# # # # #         elif cnt == 3: trips.append(r)
# # # # #         elif cnt == 2: pairs.append(r)

# # # # #     if quads != -1:
# # # # #         kicker = max(r for r in ranks if r != quads)
# # # # #         return 7 * 10**10 + quads * 10**8 + kicker * 10**6
# # # # #     if len(trips) >= 2:
# # # # #         return 6 * 10**10 + trips[0] * 10**8 + trips[1] * 10**6
# # # # #     elif len(trips) == 1 and len(pairs) >= 1:
# # # # #         return 6 * 10**10 + trips[0] * 10**8 + pairs[0] * 10**6

# # # # #     distinct_ranks = [r for r in range(12, -1, -1) if rank_counts[r] > 0]
# # # # #     straight_high = -1
# # # # #     for i in range(len(distinct_ranks) - 4):
# # # # #         if distinct_ranks[i] - distinct_ranks[i+4] == 4:
# # # # #             straight_high = distinct_ranks[i]
# # # # #             break
# # # # #     if straight_high == -1 and (12 in distinct_ranks and 0 in distinct_ranks and 1 in distinct_ranks and 2 in distinct_ranks and 3 in distinct_ranks):
# # # # #         straight_high = 3
# # # # #     if straight_high != -1: return 4 * 10**10 + straight_high

# # # # #     if len(trips) == 1:
# # # # #         kickers = sorted([r for r in ranks if r != trips[0]], reverse=True)[:2]
# # # # #         return 3 * 10**10 + trips[0] * 10**8 + kickers[0] * 10**6 + kickers[1] * 10**4
# # # # #     if len(pairs) >= 2:
# # # # #         p1, p2 = pairs[0], pairs[1]
# # # # #         kicker = max(r for r in ranks if r != p1 and r != p2)
# # # # #         return 2 * 10**10 + p1 * 10**8 + p2 * 10**6 + kicker * 10**4
# # # # #     if len(pairs) == 1:
# # # # #         p = pairs[0]
# # # # #         kickers = sorted([r for r in ranks if r != p], reverse=True)[:3]
# # # # #         return 1 * 10**10 + p * 10**8 + kickers[0] * 10**6 + kickers[1] * 10**4 + kickers[2] * 10**2

# # # # #     top5 = sorted(ranks, reverse=True)[:5]
# # # # #     return 0 * 10**10 + top5[0] * 10**8 + top5[1] * 10**6 + top5[2] * 10**4 + top5[3] * 10**2 + top5[4]

# # # # # def evaluate_hand(cards: List[int]) -> int:
# # # # #     n = len(cards)
# # # # #     if n == 7: return evaluate_7card_direct(cards)
# # # # #     elif n == 5: return evaluate_5card(cards)
# # # # #     elif n == 6:
# # # # #         best = -1
# # # # #         for c in COMBS_6_5:
# # # # #             s = evaluate_5card([cards[c[0]], cards[c[1]], cards[c[2]], cards[c[3]], cards[c[4]]])
# # # # #             if s > best: best = s
# # # # #         return best
# # # # #     raise ValueError(f"Invalid card count: {n}")

# # # # # def analyze_board_texture(board: List[int]) -> TextureProfile:
# # # # #     if not board:
# # # # #         return TextureProfile(
# # # # #             high_rank=-1, is_paired=False, is_monotone=False, is_two_tone=False,
# # # # #             is_rainbow=False, connectivity=0.0, wetness_score=0.0, elasticity_factor=0.0,
# # # # #             favors_aggressor=False, favors_caller=False, turn_completes_draw=False,
# # # # #             river_pairs_board=False, runout_dynamic_shift=0.0, is_scare_card=False,
# # # # #             is_brick_runout=True
# # # # #         )

# # # # #     ranks = [c >> 2 for c in board]
# # # # #     suits = [c & 3 for c in board]
# # # # #     high_rank = max(ranks)
# # # # #     is_paired = (len(set(ranks)) < len(ranks))
# # # # #     suit_counts = [suits.count(s) for s in range(4)]
# # # # #     max_suit = max(suit_counts)
# # # # #     is_monotone = (max_suit >= 3)
# # # # #     is_two_tone = (max_suit == 2 and len(board) == 3)
# # # # #     is_rainbow = (max_suit <= 1 and len(board) == 3)

# # # # #     unique_ranks = sorted(set(ranks))
# # # # #     connectivity = 0.0
# # # # #     if len(unique_ranks) >= 2:
# # # # #         gaps = [unique_ranks[i+1] - unique_ranks[i] for i in range(len(unique_ranks)-1)]
# # # # #         close_gaps = sum(1 for g in gaps if g <= 2)
# # # # #         connectivity = min(1.0, close_gaps / float(len(unique_ranks)-1))

# # # # #     wetness = 0.0
# # # # #     if is_monotone: wetness += 0.50
# # # # #     elif is_two_tone: wetness += 0.25
# # # # #     wetness += connectivity * 0.40
# # # # #     if not is_paired: wetness += 0.10
# # # # #     wetness_score = min(1.0, wetness)

# # # # #     elasticity = (connectivity * 0.45) + (0.40 if is_monotone else (0.20 if is_two_tone else 0.05))
# # # # #     if is_paired: elasticity *= 0.60
# # # # #     elasticity_factor = min(1.0, max(0.05, elasticity))

# # # # #     favors_aggressor = (high_rank >= 10 and wetness_score <= 0.45)
# # # # #     favors_caller = (high_rank <= 9 and connectivity >= 0.50)

# # # # #     # Subgame-Aware Dynamic Runout Shifts
# # # # #     turn_completes_draw = False
# # # # #     river_pairs_board = False
# # # # #     runout_dynamic_shift = 0.0
# # # # #     is_scare_card = False
# # # # #     is_brick_runout = True

# # # # #     if len(board) >= 4:
# # # # #         # Check if 4th card completed a 3-flush or 4-straight
# # # # #         flop_suits = [c & 3 for c in board[:3]]
# # # # #         turn_suit = board[3] & 3
# # # # #         if flop_suits.count(turn_suit) >= 2:
# # # # #             turn_completes_draw = True
        
# # # # #         # High-card scare card (Ace/King landing on turn)
# # # # #         turn_rank = board[3] >> 2
# # # # #         flop_high = max(c >> 2 for c in board[:3])
# # # # #         if turn_rank >= 11 and turn_rank > flop_high:
# # # # #             is_scare_card = True
# # # # #             is_brick_runout = False

# # # # #         runout_dynamic_shift = abs(wetness_score - 0.40)

# # # # #     if len(board) == 5:
# # # # #         river_rank = board[4] >> 2
# # # # #         river_suit = board[4] & 3
# # # # #         board_ranks_prev = [c >> 2 for c in board[:4]]
# # # # #         if river_rank in board_ranks_prev:
# # # # #             river_pairs_board = True

# # # # #         turn_suits = [c & 3 for c in board[:4]]
# # # # #         if turn_suits.count(river_suit) >= 2:
# # # # #             is_scare_card = True
# # # # #             is_brick_runout = False
# # # # #         elif river_rank >= 11 and river_rank > max(board_ranks_prev):
# # # # #             is_scare_card = True
# # # # #             is_brick_runout = False

# # # # #     return TextureProfile(
# # # # #         high_rank=high_rank, is_paired=is_paired, is_monotone=is_monotone,
# # # # #         is_two_tone=is_two_tone, is_rainbow=is_rainbow, connectivity=connectivity,
# # # # #         wetness_score=wetness_score, elasticity_factor=elasticity_factor,
# # # # #         favors_aggressor=favors_aggressor, favors_caller=favors_caller,
# # # # #         turn_completes_draw=turn_completes_draw, river_pairs_board=river_pairs_board,
# # # # #         runout_dynamic_shift=runout_dynamic_shift, is_scare_card=is_scare_card,
# # # # #         is_brick_runout=is_brick_runout
# # # # #     )

# # # # # def analyze_blockers(hole_cards: List[int], board: List[int]) -> BlockerProfile:
# # # # #     if not board:
# # # # #         return BlockerProfile(False, False, False, False, 0.0)
# # # # #     h_ranks = [c >> 2 for c in hole_cards]
# # # # #     h_suits = [c & 3 for c in hole_cards]
# # # # #     b_ranks = [c >> 2 for c in board]
# # # # #     b_suits = [c & 3 for c in board]

# # # # #     board_suit_counts = [b_suits.count(s) for s in range(4)]
# # # # #     dominant_suit = -1
# # # # #     for s in range(4):
# # # # #         if board_suit_counts[s] >= 2: dominant_suit = s

# # # # #     has_nut_flush_blocker = False
# # # # #     has_second_nut_blocker = False
# # # # #     if dominant_suit != -1:
# # # # #         for i in range(2):
# # # # #             if h_suits[i] == dominant_suit and h_ranks[i] == 12: has_nut_flush_blocker = True
# # # # #             if h_suits[i] == dominant_suit and h_ranks[i] == 11: has_second_nut_blocker = True

# # # # #     unblocks_busted_draws = (dominant_suit != -1 and dominant_suit not in h_suits and len(board) == 5)
# # # # #     max_b = max(b_ranks)
# # # # #     blocks_top_pair = (max_b in h_ranks)

# # # # #     blocker_score = 0.0
# # # # #     if has_nut_flush_blocker: blocker_score += 0.50
# # # # #     if unblocks_busted_draws: blocker_score += 0.35
# # # # #     if blocks_top_pair: blocker_score += 0.25

# # # # #     return BlockerProfile(
# # # # #         has_nut_flush_blocker=has_nut_flush_blocker,
# # # # #         has_second_nut_blocker=has_second_nut_blocker,
# # # # #         unblocks_busted_draws=unblocks_busted_draws,
# # # # #         blocks_top_pair=blocks_top_pair,
# # # # #         blocker_score=min(1.0, blocker_score)
# # # # #     )

# # # # # def categorize_hand_bucket(hole_cards: List[int], board: List[int]) -> HandBucket:
# # # # #     r0, r1 = hole_cards[0] >> 2, hole_cards[1] >> 2
# # # # #     s0, s1 = hole_cards[0] & 3, hole_cards[1] & 3
# # # # #     if not board:
# # # # #         pair = (r0 == r1)
# # # # #         high = max(r0, r1)
# # # # #         score = (high / 12.0) * 0.5 + (0.5 if pair else 0.0)
# # # # #         return HandBucket(BUCKET_STRONG_VALUE if (pair and high >= 9) else BUCKET_MARGINAL_MADE, score, False, False)

# # # # #     eval_score = evaluate_hand(hole_cards + board)
# # # # #     cat = eval_score // (10**10)
# # # # #     b_ranks = [c >> 2 for c in board]
# # # # #     max_b = max(b_ranks)

# # # # #     all_cards = hole_cards + board
# # # # #     all_suits = [c & 3 for c in all_cards]
# # # # #     flush_draw = False
# # # # #     nut_flush_draw = False
# # # # #     for s in range(4):
# # # # #         if all_suits.count(s) == 4:
# # # # #             flush_draw = True
# # # # #             if (s0 == s and r0 == 12) or (s1 == s and r1 == 12): nut_flush_draw = True

# # # # #     unique_r = sorted(set(c >> 2 for c in all_cards))
# # # # #     oesd, gutshot = False, False
# # # # #     if len(unique_r) >= 4:
# # # # #         for i in range(len(unique_r) - 3):
# # # # #             d = unique_r[i+3] - unique_r[i]
# # # # #             if d == 3: oesd = True
# # # # #             elif d == 4: gutshot = True

# # # # #     combo_draw = (flush_draw and (oesd or gutshot))

# # # # #     if cat >= 4 or (cat == 3 and r0 == r1):
# # # # #         return HandBucket(BUCKET_SUPER_NUTS, 0.95, nut_flush_draw, combo_draw)
# # # # #     if cat == 3 or (cat == 2 and (r0 == max_b or r1 == max_b)) or (r0 == r1 and r0 > max_b):
# # # # #         return HandBucket(BUCKET_STRONG_VALUE, 0.82, nut_flush_draw, combo_draw)
# # # # #     if cat == 1 and (r0 == max_b or r1 == max_b):
# # # # #         kicker = min(r0, r1) if max(r0, r1) == max_b else max(r0, r1)
# # # # #         if kicker >= 10: return HandBucket(BUCKET_STRONG_VALUE, 0.72, nut_flush_draw, combo_draw)
# # # # #         return HandBucket(BUCKET_MARGINAL_MADE, 0.60, nut_flush_draw, combo_draw)
# # # # #     if cat >= 1:
# # # # #         return HandBucket(BUCKET_MARGINAL_MADE, 0.48, nut_flush_draw, combo_draw)
# # # # #     if combo_draw:
# # # # #         return HandBucket(BUCKET_COMBO_DRAW, 0.55, nut_flush_draw, combo_draw)
# # # # #     if flush_draw or oesd:
# # # # #         return HandBucket(BUCKET_STRONG_DRAW, 0.42, nut_flush_draw, combo_draw)
# # # # #     if gutshot:
# # # # #         return HandBucket(BUCKET_WEAK_DRAW, 0.28, nut_flush_draw, combo_draw)
# # # # #     if nut_flush_draw or (12 in [r0, r1] and max_b <= 10):
# # # # #         return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.20, nut_flush_draw, combo_draw)
# # # # #     return HandBucket(BUCKET_TRASH, 0.08, False, False)

# # # # # def compute_geometric_size(pot: int, eff_stack: int, streets_remaining: int) -> int:
# # # # #     if streets_remaining <= 0 or pot <= 0 or eff_stack <= 0: return eff_stack
# # # # #     ratio = 1.0 + (2.0 * eff_stack) / float(pot)
# # # # #     f = (math.pow(ratio, 1.0 / float(streets_remaining)) - 1.0) / 2.0
# # # # #     f = max(0.20, min(3.0, f))
# # # # #     target_bet = int(pot * f)
# # # # #     return max(100, min(eff_stack, target_bet))

# # # # # def get_position_name(seat: int, button: int, num_players: int = 6) -> str:
# # # # #     if num_players == 2: return "BTN/SB" if seat == button else "BB"
# # # # #     offset = (seat - button) % num_players
# # # # #     if offset == 0: return "BTN"
# # # # #     if offset == 1: return "SB"
# # # # #     if offset == 2: return "BB"
# # # # #     if num_players == 3: return "BTN"
# # # # #     if num_players == 6:
# # # # #         mapping = {3: "UTG", 4: "MP", 5: "CO"}
# # # # #         return mapping.get(offset, "MP")
# # # # #     if num_players == 9:
# # # # #         mapping = {3: "UTG", 4: "UTG+1", 5: "MP1", 6: "MP2", 7: "HJ", 8: "CO"}
# # # # #         return mapping.get(offset, "MP")
# # # # #     return f"MP{offset-3}"

# # # # # def refund_uncalled_bets(investments: List[int], folded: List[bool]) -> Tuple[List[int], List[int]]:
# # # # #     num_players = len(investments)
# # # # #     refunds = [0] * num_players
# # # # #     live = [i for i in range(num_players) if not folded[i]]
# # # # #     adj = investments[:]

# # # # #     if len(live) == 0: return refunds, adj
# # # # #     elif len(live) == 1:
# # # # #         winner = live[0]
# # # # #         other_bets = [investments[j] for j in range(num_players) if j != winner]
# # # # #         max_other = max(other_bets) if other_bets else 0
# # # # #         if adj[winner] > max_other:
# # # # #             excess = adj[winner] - max_other
# # # # #             refunds[winner] = excess
# # # # #             adj[winner] -= excess
# # # # #         return refunds, adj
# # # # #     else:
# # # # #         live_invs = sorted([(adj[i], i) for i in live], reverse=True)
# # # # #         max_live_inv, max_live_idx = live_invs[0]
# # # # #         second_max_live_inv, _ = live_invs[1]

# # # # #         if max_live_inv > second_max_live_inv:
# # # # #             excess = max_live_inv - second_max_live_inv
# # # # #             refunds[max_live_idx] += excess
# # # # #             adj[max_live_idx] -= excess
# # # # #             max_live_inv = second_max_live_inv

# # # # #         for i in range(num_players):
# # # # #             if adj[i] > max_live_inv:
# # # # #                 excess = adj[i] - max_live_inv
# # # # #                 refunds[i] += excess
# # # # #                 adj[i] -= excess
# # # # #         return refunds, adj

# # # # # def calculate_side_pots(investments: List[int], folded: List[bool]) -> List[Tuple[int, List[int]]]:
# # # # #     num_players = len(investments)
# # # # #     unique_levels = sorted(list(set(inv for inv in investments if inv > 0)))
# # # # #     pots = []
# # # # #     prev_level = 0
# # # # #     for level in unique_levels:
# # # # #         tier_slice = level - prev_level
# # # # #         tier_amount = 0
# # # # #         eligible = []
# # # # #         for i in range(num_players):
# # # # #             if investments[i] >= level:
# # # # #                 tier_amount += tier_slice
# # # # #                 if not folded[i]: eligible.append(i)
# # # # #             elif investments[i] > prev_level:
# # # # #                 tier_amount += (investments[i] - prev_level)
# # # # #         if tier_amount > 0 and len(eligible) > 0:
# # # # #             pots.append((tier_amount, eligible))
# # # # #         prev_level = level
# # # # #     return pots

# # # # # def resolve_pots_and_payouts(pots: List[Tuple[int, List[int]]], scores: List[int], button: int, num_players: int) -> List[int]:
# # # # #     payouts = [0] * num_players
# # # # #     for amount, eligible in pots:
# # # # #         best_score = max(scores[i] for i in eligible)
# # # # #         winners = [i for i in eligible if scores[i] == best_score]
# # # # #         share = amount // len(winners)
# # # # #         rem = amount % len(winners)
# # # # #         for w in winners: payouts[w] += share
# # # # #         if rem > 0:
# # # # #             sorted_winners = sorted(winners, key=lambda p: (p - (button + 1)) % num_players)
# # # # #             for i in range(rem): payouts[sorted_winners[i]] += 1
# # # # #     return payouts

# # # # # def play_betting_round(street_idx: int,
# # # # #                         button: int,
# # # # #                         stacks: List[int],
# # # # #                         street_bets: List[int],
# # # # #                         total_bets: List[int],
# # # # #                         folded: List[bool],
# # # # #                         all_in: List[bool],
# # # # #                         hole_cards: List[List[int]],
# # # # #                         board: List[int],
# # # # #                         strategies: List[BaseStrategy],
# # # # #                         telemetry: Dict,
# # # # #                         current_high_bet: int,
# # # # #                         min_raise_diff: int,
# # # # #                         last_aggressor: int,
# # # # #                         preflop_pot_type: str,
# # # # #                         street_action_history: Dict[int, List[str]]) -> Tuple[int, int, int]:
# # # # #     num_players = len(stacks)
# # # # #     if sum(not f for f in folded) <= 1:
# # # # #         return current_high_bet, min_raise_diff, last_aggressor

# # # # #     start_seat = button if (street_idx == STREET_PREFLOP and num_players == 2) else (
# # # # #         (button + 3) % num_players if (street_idx == STREET_PREFLOP and num_players > 2) else (button + 1) % num_players
# # # # #     )

# # # # #     acted_this_round = [False] * num_players
# # # # #     current_seat = start_seat
# # # # #     raise_count = 0
# # # # #     max_steps = 60
# # # # #     step = 0
# # # # #     texture = analyze_board_texture(board)

# # # # #     while step < max_steps:
# # # # #         step += 1
# # # # #         live_count = sum(not folded[i] for i in range(num_players))
# # # # #         if live_count <= 1: break

# # # # #         eligible = [i for i in range(num_players) if not folded[i] and not all_in[i]]
# # # # #         if len(eligible) == 0: break
# # # # #         if len(eligible) == 1:
# # # # #             lone_seat = eligible[0]
# # # # #             if acted_this_round[lone_seat] and street_bets[lone_seat] == current_high_bet: break

# # # # #         round_settled = True
# # # # #         for i in range(num_players):
# # # # #             if not folded[i] and not all_in[i]:
# # # # #                 if not acted_this_round[i] or street_bets[i] < current_high_bet:
# # # # #                     round_settled = False
# # # # #                     break
# # # # #         if round_settled: break

# # # # #         if folded[current_seat] or all_in[current_seat]:
# # # # #             current_seat = (current_seat + 1) % num_players
# # # # #             continue

# # # # #         seat = current_seat
# # # # #         to_call = max(0, current_high_bet - street_bets[seat])
# # # # #         cur_pot = sum(total_bets)
# # # # #         pot_odds = to_call / (cur_pot + to_call) if (cur_pot + to_call) > 0 else 0.0
# # # # #         alpha = to_call / (cur_pot + 2 * to_call) if (cur_pot + 2 * to_call) > 0 else 0.33
# # # # #         mdf = cur_pot / (cur_pot + to_call) if (cur_pot + to_call) > 0 else 1.0
# # # # #         spr = stacks[seat] / float(cur_pot) if cur_pot > 0 else 99.0
# # # # #         min_raise_amount = current_high_bet + max(min_raise_diff, CONFIG_BB_AMOUNT)

# # # # #         live_indices = [i for i in range(num_players) if not folded[i]]
# # # # #         is_ip = (seat == max(live_indices, key=lambda x: (x - (button + 1)) % num_players))

# # # # #         if last_aggressor == seat: hero_role = ROLE_RFI_AGGR
# # # # #         elif street_idx == STREET_PREFLOP and to_call > 0: hero_role = ROLE_DEFENDER
# # # # #         elif is_ip: hero_role = ROLE_CALLER_IP
# # # # #         else: hero_role = ROLE_CALLER_OOP

# # # # #         if to_call == 0: facing_action = STATE_CHECKED_TO if acted_this_round[seat] or current_high_bet == 0 else STATE_UNOPENED
# # # # #         elif current_high_bet > CONFIG_BB_AMOUNT and raise_count > 0: facing_action = STATE_FACING_RAISE
# # # # #         else: facing_action = STATE_FACING_BET

# # # # #         blockers = analyze_blockers(hole_cards[seat], board)
# # # # #         bucket = categorize_hand_bucket(hole_cards[seat], board)

# # # # #         eff_stack = stacks[seat]
# # # # #         streets_left = max(1, 4 - street_idx)
# # # # #         geom_size = compute_geometric_size(cur_pot, eff_stack, streets_left) + street_bets[seat]

# # # # #         sizes = ContinuousSizing(
# # # # #             pot=cur_pot,
# # # # #             effective_stack=eff_stack,
# # # # #             current_high_bet=current_high_bet,
# # # # #             player_street_bet=street_bets[seat],
# # # # #             min_raise_amount=min_raise_amount,
# # # # #             geometric_stack_off=geom_size
# # # # #         )

# # # # #         can = hand_to_canonical(hole_cards[seat][0], hole_cards[seat][1])
# # # # #         can_idx = HAND_TO_IDX_169.get(can, 0)

# # # # #         # Reconstruct Subgame Line History
# # # # #         prev_line = LINE_NONE
# # # # #         if street_idx == STREET_TURN:
# # # # #             flop_actions = street_action_history.get(STREET_FLOP, [])
# # # # #             if any("RAISE" in a for a in flop_actions):
# # # # #                 prev_line = LINE_SINGLE_BARREL
# # # # #             elif any("CHECK" in a for a in flop_actions):
# # # # #                 prev_line = LINE_DELAYED_CBET
# # # # #         elif street_idx == STREET_RIVER:
# # # # #             turn_actions = street_action_history.get(STREET_TURN, [])
# # # # #             flop_actions = street_action_history.get(STREET_FLOP, [])
# # # # #             if any("RAISE" in a for a in turn_actions) and any("RAISE" in a for a in flop_actions):
# # # # #                 prev_line = LINE_DOUBLE_BARREL
# # # # #             elif any("RAISE" in a for a in turn_actions):
# # # # #                 prev_line = LINE_SINGLE_BARREL
# # # # #             else:
# # # # #                 prev_line = LINE_CHECK

# # # # #         facing_bet_fraction = float(to_call) / max(1.0, float(cur_pot))

# # # # #         ctx = GameContext(
# # # # #             seat=seat,
# # # # #             position_name=get_position_name(seat, button, num_players),
# # # # #             is_in_position=is_ip,
# # # # #             hole_cards=hole_cards[seat],
# # # # #             board=board,
# # # # #             street=street_idx,
# # # # #             street_name=STREET_NAMES[street_idx],
# # # # #             pot=cur_pot,
# # # # #             to_call=to_call,
# # # # #             pot_odds=pot_odds,
# # # # #             alpha=alpha,
# # # # #             mdf=mdf,
# # # # #             spr=spr,
# # # # #             num_active_players=len(live_indices),
# # # # #             preflop_pot_type=preflop_pot_type,
# # # # #             hero_role=hero_role,
# # # # #             facing_action=facing_action,
# # # # #             texture=texture,
# # # # #             blockers=blockers,
# # # # #             bucket=bucket,
# # # # #             sizes=sizes,
# # # # #             canonical_hand=can,
# # # # #             canonical_idx=can_idx,
# # # # #             previous_street_action=prev_line,
# # # # #             facing_bet_fraction=facing_bet_fraction,
# # # # #             street_action_history=street_action_history
# # # # #         )

# # # # #         action = strategies[seat].act(ctx)
# # # # #         acted_this_round[seat] = True

# # # # #         if action.action_type == ACTION_RAISE and raise_count >= CONFIG_MAX_RAISES_PER_ROUND:
# # # # #             action = Action(ACTION_CALL)

# # # # #         if street_idx not in street_action_history:
# # # # #             street_action_history[street_idx] = []

# # # # #         if action.action_type == ACTION_FOLD:
# # # # #             if to_call > 0:
# # # # #                 folded[seat] = True
# # # # #                 street_action_history[street_idx].append(f"P{seat}_FOLD")
# # # # #             else:
# # # # #                 street_action_history[street_idx].append(f"P{seat}_CHECK")
# # # # #         elif action.action_type == ACTION_CHECK:
# # # # #             if to_call > 0:
# # # # #                 folded[seat] = True
# # # # #                 street_action_history[street_idx].append(f"P{seat}_FOLD")
# # # # #             else:
# # # # #                 street_action_history[street_idx].append(f"P{seat}_CHECK")
# # # # #         elif action.action_type == ACTION_CALL:
# # # # #             call_cost = min(to_call, stacks[seat])
# # # # #             stacks[seat] -= call_cost
# # # # #             street_bets[seat] += call_cost
# # # # #             total_bets[seat] += call_cost
# # # # #             if stacks[seat] == 0: all_in[seat] = True
# # # # #             if street_idx == STREET_PREFLOP and call_cost > 0: telemetry[seat]['vpip'] = True
# # # # #             street_action_history[street_idx].append(f"P{seat}_CALL_{call_cost}")
# # # # #         elif action.action_type == ACTION_RAISE:
# # # # #             raise_count += 1
# # # # #             target = max(action.amount, min_raise_amount)
# # # # #             additional = target - street_bets[seat]
# # # # #             if additional >= stacks[seat]:
# # # # #                 raise_amount = stacks[seat]
# # # # #                 stacks[seat] = 0
# # # # #                 all_in[seat] = True
# # # # #                 new_street_bet = street_bets[seat] + raise_amount
# # # # #                 raise_diff = new_street_bet - current_high_bet
# # # # #                 if raise_diff > min_raise_diff: min_raise_diff = raise_diff
# # # # #                 current_high_bet = new_street_bet
# # # # #                 street_bets[seat] = new_street_bet
# # # # #                 total_bets[seat] += raise_amount
# # # # #                 last_aggressor = seat
# # # # #                 street_action_history[street_idx].append(f"P{seat}_RAISE_ALLIN_{new_street_bet}")
# # # # #             else:
# # # # #                 stacks[seat] -= additional
# # # # #                 new_street_bet = street_bets[seat] + additional
# # # # #                 raise_diff = new_street_bet - current_high_bet
# # # # #                 if raise_diff > min_raise_diff: min_raise_diff = raise_diff
# # # # #                 current_high_bet = new_street_bet
# # # # #                 street_bets[seat] = new_street_bet
# # # # #                 total_bets[seat] += additional
# # # # #                 last_aggressor = seat
# # # # #                 street_action_history[street_idx].append(f"P{seat}_RAISE_{new_street_bet}")

# # # # #             if street_idx == STREET_PREFLOP:
# # # # #                 telemetry[seat]['vpip'] = True
# # # # #                 telemetry[seat]['pfr'] = True

# # # # #         current_seat = (current_seat + 1) % num_players

# # # # #     return current_high_bet, min_raise_diff, last_aggressor

# # # # # def play_single_hand(strategies: List[BaseStrategy], stacks: List[int], button: int, num_players: Optional[int] = None, deck_seed: Optional[int] = None) -> Tuple[List[int], List[Dict]]:
# # # # #     if deck_seed is not None: random.seed(deck_seed)
# # # # #     if num_players is None: num_players = len(strategies)

# # # # #     deck = list(range(52))
# # # # #     random.shuffle(deck)
# # # # #     initial_stacks = stacks[:]

# # # # #     if num_players == 2:
# # # # #         SB_SEAT = button
# # # # #         BB_SEAT = (button + 1) % 2
# # # # #     else:
# # # # #         SB_SEAT = (button + 1) % num_players
# # # # #         BB_SEAT = (button + 2) % num_players

# # # # #     street_bets = [0] * num_players
# # # # #     total_bets = [0] * num_players
# # # # #     folded = [False] * num_players
# # # # #     all_in = [False] * num_players

# # # # #     sb_post = min(CONFIG_SB_AMOUNT, stacks[SB_SEAT])
# # # # #     stacks[SB_SEAT] -= sb_post
# # # # #     street_bets[SB_SEAT] = sb_post
# # # # #     total_bets[SB_SEAT] = sb_post
# # # # #     if stacks[SB_SEAT] == 0: all_in[SB_SEAT] = True

# # # # #     bb_post = min(CONFIG_BB_AMOUNT, stacks[BB_SEAT])
# # # # #     stacks[BB_SEAT] -= bb_post
# # # # #     street_bets[BB_SEAT] = bb_post
# # # # #     total_bets[BB_SEAT] = bb_post
# # # # #     if stacks[BB_SEAT] == 0: all_in[BB_SEAT] = True

# # # # #     hole_cards = [[deck[i*2], deck[i*2 + 1]] for i in range(num_players)]
# # # # #     deck_idx = num_players * 2
# # # # #     telemetry = [{'vpip': False, 'pfr': False, 'wtsd': False, 'wsd': False} for _ in range(num_players)]

# # # # #     board: List[int] = []
# # # # #     current_high_bet = max(sb_post, bb_post)
# # # # #     min_raise_diff = CONFIG_BB_AMOUNT
# # # # #     last_aggressor = BB_SEAT
# # # # #     pot_type = POT_TYPE_SRP
# # # # #     street_action_history: Dict[int, List[str]] = {}

# # # # #     current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# # # # #         STREET_PREFLOP, button, stacks, street_bets, total_bets, folded, all_in,
# # # # #         hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# # # # #         last_aggressor, pot_type, street_action_history
# # # # #     )

# # # # #     if current_high_bet > CONFIG_BB_AMOUNT * 7: pot_type = POT_TYPE_4BET
# # # # #     elif current_high_bet > CONFIG_BB_AMOUNT * 2: pot_type = POT_TYPE_3BET

# # # # #     if sum(not f for f in folded) > 1:
# # # # #         board += [deck[deck_idx], deck[deck_idx+1], deck[deck_idx+2]]
# # # # #         deck_idx += 3
# # # # #         street_bets = [0] * num_players
# # # # #         current_high_bet = 0
# # # # #         min_raise_diff = CONFIG_BB_AMOUNT
# # # # #         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# # # # #             STREET_FLOP, button, stacks, street_bets, total_bets, folded, all_in,
# # # # #             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# # # # #             last_aggressor, pot_type, street_action_history
# # # # #         )

# # # # #     if sum(not f for f in folded) > 1:
# # # # #         board += [deck[deck_idx]]
# # # # #         deck_idx += 1
# # # # #         street_bets = [0] * num_players
# # # # #         current_high_bet = 0
# # # # #         min_raise_diff = CONFIG_BB_AMOUNT
# # # # #         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# # # # #             STREET_TURN, button, stacks, street_bets, total_bets, folded, all_in,
# # # # #             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# # # # #             last_aggressor, pot_type, street_action_history
# # # # #         )

# # # # #     if sum(not f for f in folded) > 1:
# # # # #         board += [deck[deck_idx]]
# # # # #         deck_idx += 1
# # # # #         street_bets = [0] * num_players
# # # # #         current_high_bet = 0
# # # # #         min_raise_diff = CONFIG_BB_AMOUNT
# # # # #         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# # # # #             STREET_RIVER, button, stacks, street_bets, total_bets, folded, all_in,
# # # # #             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# # # # #             last_aggressor, pot_type, street_action_history
# # # # #         )

# # # # #     refunds, adj_total_bets = refund_uncalled_bets(total_bets, folded)
# # # # #     for i in range(num_players): stacks[i] += refunds[i]

# # # # #     live_players = [i for i in range(num_players) if not folded[i]]
# # # # #     if len(live_players) == 1:
# # # # #         winner = live_players[0]
# # # # #         stacks[winner] += sum(adj_total_bets)
# # # # #     else:
# # # # #         while len(board) < 5:
# # # # #             board.append(deck[deck_idx])
# # # # #             deck_idx += 1
# # # # #         for i in live_players: telemetry[i]['wtsd'] = True
# # # # #         scores = [evaluate_7card_direct(hole_cards[i] + board) if not folded[i] else -1 for i in range(num_players)]
# # # # #         pots = calculate_side_pots(adj_total_bets, folded)
# # # # #         payouts = resolve_pots_and_payouts(pots, scores, button, num_players)
# # # # #         for i in range(num_players):
# # # # #             stacks[i] += payouts[i]
# # # # #             if payouts[i] > 0 and not folded[i]: telemetry[i]['wsd'] = True

# # # # #     assert sum(stacks) == sum(initial_stacks), f"Invariant violation: before={sum(initial_stacks)}, after={sum(stacks)}"
# # # # #     return stacks, telemetry

# # # # # ==============================================================================
# # # # # POKER GAME LOGIC, EVALUATION, TEXTURES, SIDE POTS & SUBGAME STATE MACHINE
# # # # # True Alpha/MDF, 14-bit Ace-Low Wheel evaluation, dead-money pot roll-down
# # # # # ==============================================================================

# # # # import random
# # # # import math
# # # # from typing import List, Tuple, Dict, Optional, Set

# # # # from constants import (
# # # #     CONFIG_STARTING_STACK, CONFIG_SB_AMOUNT, CONFIG_BB_AMOUNT, CONFIG_MAX_RAISES_PER_ROUND,
# # # #     ACTION_FOLD, ACTION_CHECK, ACTION_CALL, ACTION_RAISE,
# # # #     STREET_PREFLOP, STREET_FLOP, STREET_TURN, STREET_RIVER, STREET_NAMES,
# # # #     POT_TYPE_SRP, POT_TYPE_3BET, POT_TYPE_4BET,
# # # #     ROLE_RFI_AGGR, ROLE_3BET_AGGR, ROLE_4BET_AGGR, ROLE_CALLER_IP, ROLE_CALLER_OOP, ROLE_DEFENDER,
# # # #     STATE_UNOPENED, STATE_FACING_BET, STATE_FACING_RAISE, STATE_CHECKED_TO,
# # # #     LINE_NONE, LINE_CHECK, LINE_SINGLE_BARREL, LINE_DOUBLE_BARREL, LINE_TRIPLE_BARREL,
# # # #     LINE_DELAYED_CBET, LINE_CHECK_RAISED,
# # # #     BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE, BUCKET_MARGINAL_MADE,
# # # #     BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW,
# # # #     BUCKET_AIR_WITH_BLOCKERS, BUCKET_TRASH,
# # # #     RANK_CHARS, SUIT_CHARS, HAND_TO_IDX_169,
# # # #     Action, TextureProfile, BlockerProfile, HandBucket, ContinuousSizing, GameContext, BaseStrategy,
# # # #     hand_to_canonical
# # # # )

# # # # COMBS_6_5: List[Tuple[int, ...]] = [
# # # #     (0, 1, 2, 3, 4), (0, 1, 2, 3, 5), (0, 1, 2, 4, 5),
# # # #     (0, 1, 3, 4, 5), (0, 2, 3, 4, 5), (1, 2, 3, 4, 5)
# # # # ]

# # # # def card_to_str(c: int) -> str:
# # # #     if c < 0 or c > 51:
# # # #         return "??"
# # # #     return RANK_CHARS[c >> 2] + SUIT_CHARS[c & 3]

# # # # def str_to_card(s: str) -> int:
# # # #     r = RANK_CHARS.index(s[0].upper())
# # # #     s_idx = SUIT_CHARS.index(s[1].lower())
# # # #     return (r << 2) | s_idx

# # # # def evaluate_5card(cards: List[int]) -> int:
# # # #     r0, r1, r2, r3, r4 = cards[0] >> 2, cards[1] >> 2, cards[2] >> 2, cards[3] >> 2, cards[4] >> 2
# # # #     s0, s1, s2, s3, s4 = cards[0] & 3, cards[1] & 3, cards[2] & 3, cards[3] & 3, cards[4] & 3
# # # #     is_flush = (s0 == s1 == s2 == s3 == s4)
# # # #     ranks = sorted([r0, r1, r2, r3, r4], reverse=True)

# # # #     is_straight = False
# # # #     straight_high = -1
# # # #     if ranks[0] - ranks[4] == 4 and len(set(ranks)) == 5:
# # # #         is_straight = True
# # # #         straight_high = ranks[0]
# # # #     elif ranks == [12, 3, 2, 1, 0]:
# # # #         is_straight = True
# # # #         straight_high = 3  # Ace-low wheel straight (5-high)

# # # #     if is_flush and is_straight:
# # # #         return 8 * 10**10 + straight_high

# # # #     counts: Dict[int, int] = {}
# # # #     for r in ranks:
# # # #         counts[r] = counts.get(r, 0) + 1
# # # #     grouped = sorted(counts.items(), key=lambda x: (x[1], x[0]), reverse=True)

# # # #     if grouped[0][1] == 4:
# # # #         return 7 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6
# # # #     elif grouped[0][1] == 3 and grouped[1][1] == 2:
# # # #         return 6 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6
# # # #     elif is_flush:
# # # #         return 5 * 10**10 + ranks[0]*10**8 + ranks[1]*10**6 + ranks[2]*10**4 + ranks[3]*10**2 + ranks[4]
# # # #     elif is_straight:
# # # #         return 4 * 10**10 + straight_high
# # # #     elif grouped[0][1] == 3:
# # # #         return 3 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4
# # # #     elif grouped[0][1] == 2 and grouped[1][1] == 2:
# # # #         return 2 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4
# # # #     elif grouped[0][1] == 2:
# # # #         return 1 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4 + grouped[3][0] * 10**2
# # # #     else:
# # # #         return 0 * 10**10 + ranks[0]*10**8 + ranks[1]*10**6 + ranks[2]*10**4 + ranks[3]*10**2 + ranks[4]

# # # # def evaluate_7card_direct(cards: List[int]) -> int:
# # # #     ranks = [c >> 2 for c in cards]
# # # #     suits = [c & 3 for c in cards]
# # # #     suit_counts = [0, 0, 0, 0]
# # # #     for s in suits:
# # # #         suit_counts[s] += 1
# # # #     flush_suit = -1
# # # #     for s in range(4):
# # # #         if suit_counts[s] >= 5:
# # # #             flush_suit = s
# # # #             break

# # # #     if flush_suit != -1:
# # # #         flush_ranks = sorted([ranks[i] for i in range(7) if suits[i] == flush_suit], reverse=True)
# # # #         distinct_flush_ranks = sorted(set(flush_ranks), reverse=True)
# # # #         sf_high = -1
# # # #         if 12 in distinct_flush_ranks and 0 in distinct_flush_ranks and 1 in distinct_flush_ranks and 2 in distinct_flush_ranks and 3 in distinct_flush_ranks:
# # # #             sf_high = 3
# # # #         for i in range(len(distinct_flush_ranks) - 4):
# # # #             if distinct_flush_ranks[i] - distinct_flush_ranks[i+4] == 4:
# # # #                 if distinct_flush_ranks[i] > sf_high:
# # # #                     sf_high = distinct_flush_ranks[i]
# # # #                 break
# # # #         if sf_high != -1:
# # # #             return 8 * 10**10 + sf_high
# # # #         return 5 * 10**10 + flush_ranks[0]*10**8 + flush_ranks[1]*10**6 + flush_ranks[2]*10**4 + flush_ranks[3]*10**2 + flush_ranks[4]

# # # #     rank_counts = [0] * 13
# # # #     for r in ranks:
# # # #         rank_counts[r] += 1

# # # #     quads = -1
# # # #     trips: List[int] = []
# # # #     pairs: List[int] = []
# # # #     for r in range(12, -1, -1):
# # # #         cnt = rank_counts[r]
# # # #         if cnt == 4:
# # # #             quads = r
# # # #         elif cnt == 3:
# # # #             trips.append(r)
# # # #         elif cnt == 2:
# # # #             pairs.append(r)

# # # #     if quads != -1:
# # # #         kicker = max(r for r in ranks if r != quads)
# # # #         return 7 * 10**10 + quads * 10**8 + kicker * 10**6
# # # #     if len(trips) >= 2:
# # # #         return 6 * 10**10 + trips[0] * 10**8 + trips[1] * 10**6
# # # #     elif len(trips) == 1 and len(pairs) >= 1:
# # # #         return 6 * 10**10 + trips[0] * 10**8 + pairs[0] * 10**6

# # # #     distinct_ranks = [r for r in range(12, -1, -1) if rank_counts[r] > 0]
# # # #     straight_high = -1
# # # #     for i in range(len(distinct_ranks) - 4):
# # # #         if distinct_ranks[i] - distinct_ranks[i+4] == 4:
# # # #             straight_high = distinct_ranks[i]
# # # #             break
# # # #     if straight_high == -1 and (12 in distinct_ranks and 0 in distinct_ranks and 1 in distinct_ranks and 2 in distinct_ranks and 3 in distinct_ranks):
# # # #         straight_high = 3
# # # #     if straight_high != -1:
# # # #         return 4 * 10**10 + straight_high

# # # #     if len(trips) == 1:
# # # #         kickers = sorted([r for r in ranks if r != trips[0]], reverse=True)[:2]
# # # #         return 3 * 10**10 + trips[0] * 10**8 + kickers[0] * 10**6 + kickers[1] * 10**4
# # # #     if len(pairs) >= 2:
# # # #         p1, p2 = pairs[0], pairs[1]
# # # #         kicker = max(r for r in ranks if r != p1 and r != p2)
# # # #         return 2 * 10**10 + p1 * 10**8 + p2 * 10**6 + kicker * 10**4
# # # #     if len(pairs) == 1:
# # # #         p = pairs[0]
# # # #         kickers = sorted([r for r in ranks if r != p], reverse=True)[:3]
# # # #         return 1 * 10**10 + p * 10**8 + kickers[0] * 10**6 + kickers[1] * 10**4 + kickers[2] * 10**2

# # # #     top5 = sorted(ranks, reverse=True)[:5]
# # # #     return 0 * 10**10 + top5[0] * 10**8 + top5[1] * 10**6 + top5[2] * 10**4 + top5[3] * 10**2 + top5[4]

# # # # def evaluate_hand(cards: List[int]) -> int:
# # # #     n = len(cards)
# # # #     if n == 7:
# # # #         return evaluate_7card_direct(cards)
# # # #     elif n == 5:
# # # #         return evaluate_5card(cards)
# # # #     elif n == 6:
# # # #         best = -1
# # # #         for c in COMBS_6_5:
# # # #             s = evaluate_5card([cards[c[0]], cards[c[1]], cards[c[2]], cards[c[3]], cards[c[4]]])
# # # #             if s > best:
# # # #                 best = s
# # # #         return best
# # # #     raise ValueError(f"Invalid card count for evaluation: {n}")

# # # # def analyze_board_texture(board: List[int]) -> TextureProfile:
# # # #     if not board:
# # # #         return TextureProfile(
# # # #             high_rank=-1, is_paired=False, is_monotone=False, is_two_tone=False,
# # # #             is_rainbow=False, connectivity=0.0, wetness_score=0.0, elasticity_factor=0.0,
# # # #             favors_aggressor=False, favors_caller=False, turn_completes_draw=False,
# # # #             river_pairs_board=False, runout_dynamic_shift=0.0, is_scare_card=False,
# # # #             is_brick_runout=True
# # # #         )

# # # #     ranks = [c >> 2 for c in board]
# # # #     suits = [c & 3 for c in board]
# # # #     high_rank = max(ranks)
# # # #     is_paired = (len(set(ranks)) < len(ranks))
# # # #     suit_counts = [suits.count(s) for s in range(4)]
# # # #     max_suit = max(suit_counts)
# # # #     is_monotone = (max_suit >= 3)
# # # #     is_two_tone = (max_suit == 2 and len(board) == 3)
# # # #     is_rainbow = (max_suit <= 1 and len(board) == 3)

# # # #     unique_ranks = sorted(set(ranks))
# # # #     connectivity = 0.0
# # # #     if len(unique_ranks) >= 2:
# # # #         gaps = [unique_ranks[i+1] - unique_ranks[i] for i in range(len(unique_ranks)-1)]
# # # #         close_gaps = sum(1 for g in gaps if g <= 2)
# # # #         connectivity = min(1.0, close_gaps / float(len(unique_ranks)-1))

# # # #     wetness = 0.0
# # # #     if is_monotone:
# # # #         wetness += 0.50
# # # #     elif is_two_tone:
# # # #         wetness += 0.25
# # # #     wetness += connectivity * 0.40
# # # #     if not is_paired:
# # # #         wetness += 0.10
# # # #     wetness_score = min(1.0, wetness)

# # # #     elasticity = (connectivity * 0.45) + (0.40 if is_monotone else (0.20 if is_two_tone else 0.05))
# # # #     if is_paired:
# # # #         elasticity *= 0.60
# # # #     elasticity_factor = min(1.0, max(0.05, elasticity))

# # # #     favors_aggressor = (high_rank >= 10 and wetness_score <= 0.45)
# # # #     favors_caller = (high_rank <= 9 and connectivity >= 0.50)

# # # #     turn_completes_draw = False
# # # #     river_pairs_board = False
# # # #     runout_dynamic_shift = 0.0
# # # #     is_scare_card = False
# # # #     is_brick_runout = True

# # # #     if len(board) >= 4:
# # # #         flop_suits = [c & 3 for c in board[:3]]
# # # #         turn_suit = board[3] & 3
# # # #         if flop_suits.count(turn_suit) >= 2:
# # # #             turn_completes_draw = True
# # # #             is_scare_card = True
# # # #             is_brick_runout = False

# # # #         turn_rank = board[3] >> 2
# # # #         flop_high = max(c >> 2 for c in board[:3])
# # # #         if turn_rank >= 11 and turn_rank > flop_high:
# # # #             is_scare_card = True
# # # #             is_brick_runout = False

# # # #         runout_dynamic_shift = abs(wetness_score - 0.40)

# # # #     if len(board) == 5:
# # # #         river_rank = board[4] >> 2
# # # #         river_suit = board[4] & 3
# # # #         board_ranks_prev = [c >> 2 for c in board[:4]]
# # # #         if river_rank in board_ranks_prev:
# # # #             river_pairs_board = True

# # # #         turn_suits = [c & 3 for c in board[:4]]
# # # #         if turn_suits.count(river_suit) >= 2:
# # # #             is_scare_card = True
# # # #             is_brick_runout = False
# # # #         elif river_rank >= 11 and river_rank > max(board_ranks_prev):
# # # #             is_scare_card = True
# # # #             is_brick_runout = False

# # # #         b_uniq = sorted(set(ranks))
# # # #         for i in range(len(b_uniq) - 3):
# # # #             if b_uniq[i+3] - b_uniq[i] <= 4:
# # # #                 is_scare_card = True
# # # #                 is_brick_runout = False
# # # #                 break

# # # #     return TextureProfile(
# # # #         high_rank=high_rank, is_paired=is_paired, is_monotone=is_monotone,
# # # #         is_two_tone=is_two_tone, is_rainbow=is_rainbow, connectivity=connectivity,
# # # #         wetness_score=wetness_score, elasticity_factor=elasticity_factor,
# # # #         favors_aggressor=favors_aggressor, favors_caller=favors_caller,
# # # #         turn_completes_draw=turn_completes_draw, river_pairs_board=river_pairs_board,
# # # #         runout_dynamic_shift=runout_dynamic_shift, is_scare_card=is_scare_card,
# # # #         is_brick_runout=is_brick_runout
# # # #     )

# # # # def analyze_blockers(hole_cards: List[int], board: List[int]) -> BlockerProfile:
# # # #     if not board:
# # # #         return BlockerProfile(False, False, False, False, 0.0)
# # # #     h_ranks = [c >> 2 for c in hole_cards]
# # # #     h_suits = [c & 3 for c in hole_cards]
# # # #     b_ranks = [c >> 2 for c in board]
# # # #     b_suits = [c & 3 for c in board]

# # # #     board_suit_counts = [b_suits.count(s) for s in range(4)]
# # # #     dominant_suit = -1
# # # #     for s in range(4):
# # # #         if board_suit_counts[s] >= 3:
# # # #             dominant_suit = s
# # # #             break
# # # #         elif board_suit_counts[s] == 2 and len(board) <= 4:
# # # #             dominant_suit = s

# # # #     has_nut_flush_blocker = False
# # # #     has_second_nut_blocker = False
# # # #     if dominant_suit != -1:
# # # #         ace_on_board = any(b_ranks[j] == 12 and b_suits[j] == dominant_suit for j in range(len(board)))
# # # #         king_on_board = any(b_ranks[j] == 11 and b_suits[j] == dominant_suit for j in range(len(board)))

# # # #         for i in range(2):
# # # #             if h_suits[i] == dominant_suit and h_ranks[i] == 12 and not ace_on_board:
# # # #                 has_nut_flush_blocker = True
# # # #             if h_suits[i] == dominant_suit and h_ranks[i] == 11 and not king_on_board:
# # # #                 has_second_nut_blocker = True

# # # #     unblocks_busted_draws = (dominant_suit != -1 and dominant_suit not in h_suits and len(board) == 5 and board_suit_counts[dominant_suit] >= 3)
# # # #     max_b = max(b_ranks)
# # # #     blocks_top_pair = (max_b in h_ranks)

# # # #     blocker_score = 0.0
# # # #     if has_nut_flush_blocker:
# # # #         blocker_score += 0.50
# # # #     if unblocks_busted_draws:
# # # #         blocker_score += 0.35
# # # #     if blocks_top_pair:
# # # #         blocker_score += 0.25

# # # #     return BlockerProfile(
# # # #         has_nut_flush_blocker=has_nut_flush_blocker,
# # # #         has_second_nut_blocker=has_second_nut_blocker,
# # # #         unblocks_busted_draws=unblocks_busted_draws,
# # # #         blocks_top_pair=blocks_top_pair,
# # # #         blocker_score=min(1.0, blocker_score)
# # # #     )

# # # # def categorize_hand_bucket(hole_cards: List[int], board: List[int]) -> HandBucket:
# # # #     r0, r1 = hole_cards[0] >> 2, hole_cards[1] >> 2
# # # #     s0, s1 = hole_cards[0] & 3, hole_cards[1] & 3

# # # #     if not board:
# # # #         pair = (r0 == r1)
# # # #         high = max(r0, r1)
# # # #         score = (high / 12.0) * 0.5 + (0.5 if pair else 0.0)
# # # #         return HandBucket(BUCKET_STRONG_VALUE if (pair and high >= 9) else BUCKET_MARGINAL_MADE, score, False, False)

# # # #     eval_score = evaluate_hand(hole_cards + board)
# # # #     cat = eval_score // (10**10)
# # # #     b_ranks = [c >> 2 for c in board]
# # # #     max_b = max(b_ranks)
# # # #     all_ranks_sorted = sorted(set(b_ranks), reverse=True)

# # # #     # --------------------------------------------------------------------------
# # # #     # DRAWS: Strictly restricted to Flop and Turn (len(board) < 5)
# # # #     # 14-bit rank projection with Hero-card participation check
# # # #     # --------------------------------------------------------------------------
# # # #     flush_draw = False
# # # #     nut_flush_draw = False
# # # #     combo_draw = False
# # # #     oesd = False
# # # #     gutshot = False

# # # #     if len(board) < 5:
# # # #         all_suits = [c & 3 for c in (hole_cards + board)]
# # # #         for s in range(4):
# # # #             if all_suits.count(s) >= 4:
# # # #                 hero_has_suit = (s0 == s or s1 == s)
# # # #                 if hero_has_suit:
# # # #                     flush_draw = True
# # # #                     if (s0 == s and r0 == 12) or (s1 == s and r1 == 12):
# # # #                         nut_flush_draw = True

# # # #         # Project ranks into 14-bit integer:
# # # #         # Bit 0 = Low-Ace, Bit 1 = 2 ... Bit 12 = King, Bit 13 = High-Ace
# # # #         cards = hole_cards + board
# # # #         rank_mask = 0
# # # #         hero_mask = 0
# # # #         for c in cards:
# # # #             r = c >> 2
# # # #             rank_mask |= (1 << (r + 1))
# # # #             if r == 12:
# # # #                 rank_mask |= 1
# # # #         for c in hole_cards:
# # # #             r = c >> 2
# # # #             hero_mask |= (1 << (r + 1))
# # # #             if r == 12:
# # # #                 hero_mask |= 1

# # # #         # Check for how many distinct ranks make a 5-card straight involving Hero
# # # #         outs = set()
# # # #         for needed_rank in range(13):
# # # #             test_mask = rank_mask | (1 << (needed_rank + 1))
# # # #             if needed_rank == 12:
# # # #                 test_mask |= 1
# # # #             for sh in range(10):
# # # #                 if ((test_mask >> sh) & 0x1F) == 0x1F:
# # # #                     straight_window = 0x1F << sh
# # # #                     if (straight_window & hero_mask) != 0:
# # # #                         outs.add(needed_rank)
# # # #                         break

# # # #         card_ranks = set(c >> 2 for c in cards)
# # # #         real_outs = outs - card_ranks
# # # #         num_ranks = len(real_outs)

# # # #         oesd = (num_ranks >= 2)
# # # #         gutshot = (num_ranks == 1)
# # # #         combo_draw = (flush_draw and (oesd or gutshot))

# # # #     # --------------------------------------------------------------------------
# # # #     # DISCRETE MADE-HAND HIERARCHICAL RANKING
# # # #     # --------------------------------------------------------------------------
# # # #     if cat >= 4 or (cat == 3 and r0 == r1):
# # # #         return HandBucket(BUCKET_SUPER_NUTS, 0.95, nut_flush_draw, combo_draw)

# # # #     if cat == 3:
# # # #         return HandBucket(BUCKET_STRONG_VALUE, 0.88, nut_flush_draw, combo_draw)

# # # #     if cat == 2:
# # # #         if (r0 in b_ranks and r1 in b_ranks):
# # # #             return HandBucket(BUCKET_STRONG_VALUE, 0.84, nut_flush_draw, combo_draw)
# # # #         elif (r0 == max_b or r1 == max_b):
# # # #             return HandBucket(BUCKET_STRONG_VALUE, 0.80, nut_flush_draw, combo_draw)
# # # #         return HandBucket(BUCKET_MARGINAL_MADE, 0.65, nut_flush_draw, combo_draw)

# # # #     if cat == 1:
# # # #         pair_rank = r0 if (r0 in b_ranks or r0 == r1) else r1
# # # #         kicker_rank = r1 if pair_rank == r0 else r0

# # # #         if r0 == r1 and r0 > max_b:
# # # #             score = 0.82 + (r0 - max_b) * 0.02
# # # #             return HandBucket(BUCKET_STRONG_VALUE, min(0.87, score), nut_flush_draw, combo_draw)
# # # #         elif pair_rank == max_b:
# # # #             if kicker_rank >= 10:
# # # #                 score = 0.74 + (kicker_rank / 12.0) * 0.05
# # # #                 return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
# # # #             else:
# # # #                 score = 0.62 + (kicker_rank / 12.0) * 0.04
# # # #                 return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
# # # #         elif len(all_ranks_sorted) >= 2 and pair_rank == all_ranks_sorted[1]:
# # # #             score = 0.52 + (kicker_rank / 12.0) * 0.04
# # # #             return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
# # # #         elif len(all_ranks_sorted) >= 3 and pair_rank == all_ranks_sorted[2]:
# # # #             score = 0.42 + (kicker_rank / 12.0) * 0.03
# # # #             return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
# # # #         else:
# # # #             score = 0.32 + (kicker_rank / 12.0) * 0.03
# # # #             return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)

# # # #     # --------------------------------------------------------------------------
# # # #     # UNMADE HANDS & DRAWS (Flop and Turn Only)
# # # #     # --------------------------------------------------------------------------
# # # #     if combo_draw:
# # # #         return HandBucket(BUCKET_COMBO_DRAW, 0.55, nut_flush_draw, combo_draw)
# # # #     if flush_draw or oesd:
# # # #         return HandBucket(BUCKET_STRONG_DRAW, 0.42, nut_flush_draw, combo_draw)
# # # #     if gutshot:
# # # #         return HandBucket(BUCKET_WEAK_DRAW, 0.28, nut_flush_draw, combo_draw)

# # # #     has_high_blocker = (r0 >= 11 or r1 >= 11)
# # # #     if has_high_blocker or nut_flush_draw:
# # # #         return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.18, nut_flush_draw, combo_draw)
# # # #     return HandBucket(BUCKET_TRASH, 0.06, False, False)

# # # # def compute_geometric_size(pot: int, eff_stack: int, streets_remaining: int) -> int:
# # # #     if streets_remaining <= 0 or pot <= 0 or eff_stack <= 0:
# # # #         return eff_stack
# # # #     ratio = 1.0 + (2.0 * eff_stack) / float(pot)
# # # #     f = (math.pow(ratio, 1.0 / float(streets_remaining)) - 1.0) / 2.0
# # # #     f = max(0.20, min(3.0, f))
# # # #     target_bet = int(pot * f)
# # # #     return max(100, min(eff_stack, target_bet))

# # # # def get_position_name(seat: int, button: int, num_players: int = 6) -> str:
# # # #     if num_players == 2:
# # # #         return "BTN/SB" if seat == button else "BB"
# # # #     offset = (seat - button) % num_players
# # # #     if offset == 0:
# # # #         return "BTN"
# # # #     if offset == 1:
# # # #         return "SB"
# # # #     if offset == 2:
# # # #         return "BB"
# # # #     if num_players == 6:
# # # #         mapping = {3: "UTG", 4: "MP", 5: "CO"}
# # # #         return mapping.get(offset, "MP")
# # # #     if num_players == 9:
# # # #         mapping = {3: "UTG", 4: "UTG+1", 5: "MP1", 6: "MP2", 7: "HJ", 8: "CO"}
# # # #         return mapping.get(offset, "MP")
# # # #     return f"MP{max(0, offset - 3)}"

# # # # def refund_uncalled_bets(investments: List[int], folded: List[bool]) -> Tuple[List[int], List[int]]:
# # # #     """
# # # #     Refunds uncalled bet portions EXCLUSIVELY to active live players.
# # # #     Dead money from folded players remains permanently in the pot.
# # # #     """
# # # #     num_players = len(investments)
# # # #     refunds = [0] * num_players
# # # #     adj = investments[:]
# # # #     live = [i for i in range(num_players) if not folded[i]]

# # # #     if len(live) <= 1:
# # # #         if len(live) == 1:
# # # #             winner = live[0]
# # # #             other_bets = [adj[j] for j in range(num_players) if j != winner]
# # # #             max_other = max(other_bets) if other_bets else 0
# # # #             if adj[winner] > max_other:
# # # #                 excess = adj[winner] - max_other
# # # #                 refunds[winner] = excess
# # # #                 adj[winner] -= excess
# # # #         return refunds, adj

# # # #     for i in live:
# # # #         other_bets = [adj[j] for j in range(num_players) if j != i]
# # # #         max_other = max(other_bets) if other_bets else 0
# # # #         if adj[i] > max_other:
# # # #             excess = adj[i] - max_other
# # # #             refunds[i] += excess
# # # #             adj[i] -= excess

# # # #     return refunds, adj

# # # # def calculate_side_pots(investments: List[int], folded: List[bool]) -> List[Tuple[int, List[int]]]:
# # # #     """
# # # #     Constructs multi-all-in layer-cake side pots.
# # # #     Dead money from folded players rolls down into eligible live pots without disappearing.
# # # #     """
# # # #     num_players = len(investments)
# # # #     unique_levels = sorted(list(set(inv for inv in investments if inv > 0)))
# # # #     pots: List[Tuple[int, List[int]]] = []
# # # #     prev_level = 0
# # # #     orphan_dead_money = 0

# # # #     for level in unique_levels:
# # # #         tier_slice = level - prev_level
# # # #         tier_amount = 0
# # # #         eligible = []
# # # #         for i in range(num_players):
# # # #             if investments[i] >= level:
# # # #                 tier_amount += tier_slice
# # # #                 if not folded[i]:
# # # #                     eligible.append(i)
# # # #             elif investments[i] > prev_level:
# # # #                 tier_amount += (investments[i] - prev_level)

# # # #         if len(eligible) > 0:
# # # #             pots.append((tier_amount + orphan_dead_money, eligible))
# # # #             orphan_dead_money = 0
# # # #         else:
# # # #             orphan_dead_money += tier_amount
# # # #         prev_level = level

# # # #     if orphan_dead_money > 0 and len(pots) > 0:
# # # #         pots[-1] = (pots[-1][0] + orphan_dead_money, pots[-1][1])

# # # #     return pots

# # # # def resolve_pots_and_payouts(pots: List[Tuple[int, List[int]]], scores: List[int], button: int, num_players: int) -> List[int]:
# # # #     payouts = [0] * num_players
# # # #     for amount, eligible in pots:
# # # #         best_score = max(scores[i] for i in eligible)
# # # #         winners = [i for i in eligible if scores[i] == best_score]
# # # #         share = amount // len(winners)
# # # #         rem = amount % len(winners)
# # # #         for w in winners:
# # # #             payouts[w] += share
# # # #         if rem > 0:
# # # #             sorted_winners = sorted(winners, key=lambda p: (p - (button + 1)) % num_players)
# # # #             for i in range(rem):
# # # #                 payouts[sorted_winners[i]] += 1
# # # #     return payouts

# # # # def play_betting_round(street_idx: int,
# # # #                         button: int,
# # # #                         stacks: List[int],
# # # #                         street_bets: List[int],
# # # #                         total_bets: List[int],
# # # #                         folded: List[bool],
# # # #                         all_in: List[bool],
# # # #                         hole_cards: List[List[int]],
# # # #                         board: List[int],
# # # #                         strategies: List[BaseStrategy],
# # # #                         telemetry: Dict,
# # # #                         current_high_bet: int,
# # # #                         min_raise_diff: int,
# # # #                         last_aggressor: int,
# # # #                         preflop_pot_type: str,
# # # #                         street_action_history: Dict[int, List[Tuple[int, str, int]]]) -> Tuple[int, int, int]:
# # # #     num_players = len(stacks)
# # # #     if sum(not f for f in folded) <= 1:
# # # #         return current_high_bet, min_raise_diff, last_aggressor

# # # #     start_seat = button if (street_idx == STREET_PREFLOP and num_players == 2) else (
# # # #         (button + 3) % num_players if (street_idx == STREET_PREFLOP and num_players > 2) else (button + 1) % num_players
# # # #     )

# # # #     acted_this_round = [False] * num_players
# # # #     current_seat = start_seat
# # # #     raise_count = 0
# # # #     max_steps = 60
# # # #     step = 0
# # # #     texture = analyze_board_texture(board)

# # # #     while step < max_steps:
# # # #         step += 1
# # # #         live_count = sum(not folded[i] for i in range(num_players))
# # # #         if live_count <= 1:
# # # #             break

# # # #         eligible = [i for i in range(num_players) if not folded[i] and not all_in[i]]
# # # #         if len(eligible) == 0:
# # # #             break
# # # #         if len(eligible) == 1:
# # # #             lone_seat = eligible[0]
# # # #             if acted_this_round[lone_seat] and street_bets[lone_seat] == current_high_bet:
# # # #                 break

# # # #         round_settled = True
# # # #         for i in range(num_players):
# # # #             if not folded[i] and not all_in[i]:
# # # #                 if not acted_this_round[i] or street_bets[i] < current_high_bet:
# # # #                     round_settled = False
# # # #                     break
# # # #         if round_settled:
# # # #             break

# # # #         if folded[current_seat] or all_in[current_seat]:
# # # #             current_seat = (current_seat + 1) % num_players
# # # #             continue

# # # #         seat = current_seat
# # # #         to_call = max(0, current_high_bet - street_bets[seat])
# # # #         cur_pot = sum(total_bets)

# # # #         # Mathematical Alpha & MDF invariants
# # # #         pot_before = cur_pot - to_call
# # # #         pot_odds = to_call / float(cur_pot + to_call) if (cur_pot + to_call) > 0 else 0.0
# # # #         alpha = to_call / float(cur_pot) if cur_pot > 0 else 0.33
# # # #         mdf = pot_before / float(cur_pot) if cur_pot > 0 else 1.0

# # # #         live_indices = [i for i in range(num_players) if not folded[i]]
# # # #         other_active_stacks = [stacks[j] for j in live_indices if j != seat]
# # # #         eff_stack = min(stacks[seat], max(other_active_stacks) if other_active_stacks else stacks[seat])
# # # #         spr = eff_stack / float(cur_pot) if cur_pot > 0 else 99.0
# # # #         min_raise_amount = current_high_bet + max(min_raise_diff, CONFIG_BB_AMOUNT)

# # # #         is_ip = (seat == max(live_indices, key=lambda x: (x - (button + 1)) % num_players))

# # # #         if last_aggressor == seat:
# # # #             hero_role = ROLE_RFI_AGGR
# # # #         elif street_idx == STREET_PREFLOP and to_call > 0:
# # # #             hero_role = ROLE_DEFENDER
# # # #         elif is_ip:
# # # #             hero_role = ROLE_CALLER_IP
# # # #         else:
# # # #             hero_role = ROLE_CALLER_OOP

# # # #         if to_call == 0:
# # # #             facing_action = STATE_CHECKED_TO if acted_this_round[seat] or current_high_bet == 0 else STATE_UNOPENED
# # # #         elif current_high_bet > CONFIG_BB_AMOUNT and raise_count > 0:
# # # #             facing_action = STATE_FACING_RAISE
# # # #         else:
# # # #             facing_action = STATE_FACING_BET

# # # #         blockers = analyze_blockers(hole_cards[seat], board)
# # # #         bucket = categorize_hand_bucket(hole_cards[seat], board)
# # # #         streets_left = max(1, 4 - street_idx)
# # # #         geom_size = compute_geometric_size(cur_pot, eff_stack, streets_left) + street_bets[seat]

# # # #         sizes = ContinuousSizing(
# # # #             pot=cur_pot,
# # # #             effective_stack=eff_stack,
# # # #             current_high_bet=current_high_bet,
# # # #             player_street_bet=street_bets[seat],
# # # #             min_raise_amount=min_raise_amount,
# # # #             geometric_stack_off=geom_size
# # # #         )

# # # #         can = hand_to_canonical(hole_cards[seat][0], hole_cards[seat][1])
# # # #         can_idx = HAND_TO_IDX_169.get(can, 0)

# # # #         prev_line = LINE_NONE
# # # #         if street_idx == STREET_TURN:
# # # #             flop_actions = street_action_history.get(STREET_FLOP, [])
# # # #             hero_flop = [act for s_id, act, _ in flop_actions if s_id == seat]
# # # #             if any("RAISE" in a for a in hero_flop):
# # # #                 prev_line = LINE_SINGLE_BARREL
# # # #             elif any("CHECK" in a for a in hero_flop):
# # # #                 prev_line = LINE_CHECK
# # # #         elif street_idx == STREET_RIVER:
# # # #             turn_actions = street_action_history.get(STREET_TURN, [])
# # # #             flop_actions = street_action_history.get(STREET_FLOP, [])
# # # #             hero_turn = [act for s_id, act, _ in turn_actions if s_id == seat]
# # # #             hero_flop = [act for s_id, act, _ in flop_actions if s_id == seat]
# # # #             if any("RAISE" in a for a in hero_turn) and any("RAISE" in a for a in hero_flop):
# # # #                 prev_line = LINE_DOUBLE_BARREL
# # # #             elif any("RAISE" in a for a in hero_turn):
# # # #                 prev_line = LINE_SINGLE_BARREL
# # # #             else:
# # # #                 prev_line = LINE_CHECK

# # # #         facing_bet_fraction = float(to_call) / max(1.0, float(cur_pot))

# # # #         ctx = GameContext(
# # # #             seat=seat,
# # # #             position_name=get_position_name(seat, button, num_players),
# # # #             is_in_position=is_ip,
# # # #             hole_cards=hole_cards[seat],
# # # #             board=board,
# # # #             street=street_idx,
# # # #             street_name=STREET_NAMES[street_idx],
# # # #             pot=cur_pot,
# # # #             to_call=to_call,
# # # #             pot_odds=pot_odds,
# # # #             alpha=alpha,
# # # #             mdf=mdf,
# # # #             spr=spr,
# # # #             num_active_players=len(live_indices),
# # # #             preflop_pot_type=preflop_pot_type,
# # # #             hero_role=hero_role,
# # # #             facing_action=facing_action,
# # # #             texture=texture,
# # # #             blockers=blockers,
# # # #             bucket=bucket,
# # # #             sizes=sizes,
# # # #             canonical_hand=can,
# # # #             canonical_idx=can_idx,
# # # #             previous_street_action=prev_line,
# # # #             facing_bet_fraction=facing_bet_fraction,
# # # #             street_action_history=street_action_history
# # # #         )

# # # #         action = strategies[seat].act(ctx)
# # # #         acted_this_round[seat] = True

# # # #         if action.action_type == ACTION_RAISE and raise_count >= CONFIG_MAX_RAISES_PER_ROUND:
# # # #             action = Action(ACTION_CALL)

# # # #         if street_idx not in street_action_history:
# # # #             street_action_history[street_idx] = []

# # # #         if action.action_type == ACTION_FOLD:
# # # #             if to_call > 0:
# # # #                 folded[seat] = True
# # # #                 street_action_history[street_idx].append((seat, "FOLD", 0))
# # # #             else:
# # # #                 street_action_history[street_idx].append((seat, "CHECK", 0))
# # # #         elif action.action_type == ACTION_CHECK:
# # # #             if to_call > 0:
# # # #                 folded[seat] = True
# # # #                 street_action_history[street_idx].append((seat, "FOLD", 0))
# # # #             else:
# # # #                 street_action_history[street_idx].append((seat, "CHECK", 0))
# # # #         elif action.action_type == ACTION_CALL:
# # # #             call_cost = min(to_call, stacks[seat])
# # # #             stacks[seat] -= call_cost
# # # #             street_bets[seat] += call_cost
# # # #             total_bets[seat] += call_cost
# # # #             if stacks[seat] == 0:
# # # #                 all_in[seat] = True
# # # #             if street_idx == STREET_PREFLOP and call_cost > 0:
# # # #                 telemetry[seat]['vpip'] = True
# # # #             street_action_history[street_idx].append((seat, "CALL", call_cost))
# # # #         elif action.action_type == ACTION_RAISE:
# # # #             target = max(action.amount, min_raise_amount)
# # # #             additional = target - street_bets[seat]
# # # #             if additional >= stacks[seat]:
# # # #                 raise_amount = stacks[seat]
# # # #                 stacks[seat] = 0
# # # #                 all_in[seat] = True
# # # #                 new_street_bet = street_bets[seat] + raise_amount
# # # #                 # Invariant: Short all-in never lowers high bet
# # # #                 if new_street_bet > current_high_bet:
# # # #                     raise_diff = new_street_bet - current_high_bet
# # # #                     if raise_diff >= min_raise_diff:
# # # #                         min_raise_diff = raise_diff
# # # #                         raise_count += 1
# # # #                     current_high_bet = new_street_bet
# # # #                     last_aggressor = seat
# # # #                 street_bets[seat] = new_street_bet
# # # #                 total_bets[seat] += raise_amount
# # # #                 street_action_history[street_idx].append((seat, "RAISE_ALLIN", new_street_bet))
# # # #             else:
# # # #                 raise_count += 1
# # # #                 stacks[seat] -= additional
# # # #                 new_street_bet = street_bets[seat] + additional
# # # #                 raise_diff = new_street_bet - current_high_bet
# # # #                 if raise_diff > min_raise_diff:
# # # #                     min_raise_diff = raise_diff
# # # #                 current_high_bet = new_street_bet
# # # #                 street_bets[seat] = new_street_bet
# # # #                 total_bets[seat] += additional
# # # #                 last_aggressor = seat
# # # #                 street_action_history[street_idx].append((seat, "RAISE", new_street_bet))

# # # #             if street_idx == STREET_PREFLOP:
# # # #                 telemetry[seat]['vpip'] = True
# # # #                 telemetry[seat]['pfr'] = True

# # # #         current_seat = (current_seat + 1) % num_players

# # # #     return current_high_bet, min_raise_diff, last_aggressor

# # # # def play_single_hand(strategies: List[BaseStrategy], stacks: List[int], button: int, num_players: Optional[int] = None, deck_seed: Optional[int] = None) -> Tuple[List[int], List[Dict]]:
# # # #     if deck_seed is not None:
# # # #         random.seed(deck_seed)
# # # #     if num_players is None:
# # # #         num_players = len(strategies)

# # # #     deck = list(range(52))
# # # #     random.shuffle(deck)
# # # #     initial_stacks = stacks[:]

# # # #     if num_players == 2:
# # # #         SB_SEAT = button
# # # #         BB_SEAT = (button + 1) % 2
# # # #     else:
# # # #         SB_SEAT = (button + 1) % num_players
# # # #         BB_SEAT = (button + 2) % num_players

# # # #     street_bets = [0] * num_players
# # # #     total_bets = [0] * num_players
# # # #     folded = [False] * num_players
# # # #     all_in = [False] * num_players

# # # #     sb_post = min(CONFIG_SB_AMOUNT, stacks[SB_SEAT])
# # # #     stacks[SB_SEAT] -= sb_post
# # # #     street_bets[SB_SEAT] = sb_post
# # # #     total_bets[SB_SEAT] = sb_post
# # # #     if stacks[SB_SEAT] == 0:
# # # #         all_in[SB_SEAT] = True

# # # #     bb_post = min(CONFIG_BB_AMOUNT, stacks[BB_SEAT])
# # # #     stacks[BB_SEAT] -= bb_post
# # # #     street_bets[BB_SEAT] = bb_post
# # # #     total_bets[BB_SEAT] = bb_post
# # # #     if stacks[BB_SEAT] == 0:
# # # #         all_in[BB_SEAT] = True

# # # #     hole_cards = [[deck[i*2], deck[i*2 + 1]] for i in range(num_players)]
# # # #     deck_idx = num_players * 2
# # # #     telemetry = [{'vpip': False, 'pfr': False, 'wtsd': False, 'wsd': False} for _ in range(num_players)]

# # # #     board: List[int] = []
# # # #     current_high_bet = max(sb_post, bb_post)
# # # #     min_raise_diff = CONFIG_BB_AMOUNT
# # # #     last_aggressor = BB_SEAT
# # # #     pot_type = POT_TYPE_SRP
# # # #     street_action_history: Dict[int, List[Tuple[int, str, int]]] = {}

# # # #     current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# # # #         STREET_PREFLOP, button, stacks, street_bets, total_bets, folded, all_in,
# # # #         hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# # # #         last_aggressor, pot_type, street_action_history
# # # #     )

# # # #     preflop_actions = street_action_history.get(STREET_PREFLOP, [])
# # # #     raise_count = sum(1 for _, act, _ in preflop_actions if "RAISE" in act)
# # # #     if raise_count >= 3 or current_high_bet > CONFIG_BB_AMOUNT * 10:
# # # #         pot_type = POT_TYPE_4BET
# # # #     elif raise_count >= 2 or current_high_bet >= CONFIG_BB_AMOUNT * 6:
# # # #         pot_type = POT_TYPE_3BET
# # # #     else:
# # # #         pot_type = POT_TYPE_SRP

# # # #     if sum(not f for f in folded) > 1:
# # # #         board += [deck[deck_idx], deck[deck_idx+1], deck[deck_idx+2]]
# # # #         deck_idx += 3
# # # #         street_bets = [0] * num_players
# # # #         current_high_bet = 0
# # # #         min_raise_diff = CONFIG_BB_AMOUNT
# # # #         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# # # #             STREET_FLOP, button, stacks, street_bets, total_bets, folded, all_in,
# # # #             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# # # #             last_aggressor, pot_type, street_action_history
# # # #         )

# # # #     if sum(not f for f in folded) > 1:
# # # #         board += [deck[deck_idx]]
# # # #         deck_idx += 1
# # # #         street_bets = [0] * num_players
# # # #         current_high_bet = 0
# # # #         min_raise_diff = CONFIG_BB_AMOUNT
# # # #         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# # # #             STREET_TURN, button, stacks, street_bets, total_bets, folded, all_in,
# # # #             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# # # #             last_aggressor, pot_type, street_action_history
# # # #         )

# # # #     if sum(not f for f in folded) > 1:
# # # #         board += [deck[deck_idx]]
# # # #         deck_idx += 1
# # # #         street_bets = [0] * num_players
# # # #         current_high_bet = 0
# # # #         min_raise_diff = CONFIG_BB_AMOUNT
# # # #         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# # # #             STREET_RIVER, button, stacks, street_bets, total_bets, folded, all_in,
# # # #             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# # # #             last_aggressor, pot_type, street_action_history
# # # #         )

# # # #     refunds, adj_total_bets = refund_uncalled_bets(total_bets, folded)
# # # #     for i in range(num_players):
# # # #         stacks[i] += refunds[i]

# # # #     live_players = [i for i in range(num_players) if not folded[i]]
# # # #     if len(live_players) == 1:
# # # #         winner = live_players[0]
# # # #         stacks[winner] += sum(adj_total_bets)
# # # #     else:
# # # #         while len(board) < 5:
# # # #             board.append(deck[deck_idx])
# # # #             deck_idx += 1
# # # #         for i in live_players:
# # # #             telemetry[i]['wtsd'] = True
# # # #         scores = [evaluate_7card_direct(hole_cards[i] + board) if not folded[i] else -1 for i in range(num_players)]
# # # #         pots = calculate_side_pots(adj_total_bets, folded)
# # # #         payouts = resolve_pots_and_payouts(pots, scores, button, num_players)
# # # #         for i in range(num_players):
# # # #             stacks[i] += payouts[i]
# # # #             if payouts[i] > 0 and not folded[i]:
# # # #                 telemetry[i]['wsd'] = True

# # # #     assert sum(stacks) == sum(initial_stacks), f"Invariant violation: before={sum(initial_stacks)}, after={sum(stacks)}"
# # # #     return stacks, telemetry
# # # # ==============================================================================
# # # # POKER GAME LOGIC, EVALUATION, TEXTURES, SIDE POTS & SUBGAME STATE MACHINE
# # # # Differentiates Shared Hands vs Personal Holdings across all 7 Board Edge Cases
# # # # Accurately handles preflop UNOPENED states and tracks aggressor barrel lines.
# # # # ==============================================================================

# # # import random
# # # import math
# # # from collections import Counter
# # # from typing import List, Tuple, Dict, Optional, Set

# # # from constants import (
# # #     CONFIG_STARTING_STACK, CONFIG_SB_AMOUNT, CONFIG_BB_AMOUNT, CONFIG_MAX_RAISES_PER_ROUND,
# # #     ACTION_FOLD, ACTION_CHECK, ACTION_CALL, ACTION_RAISE,
# # #     STREET_PREFLOP, STREET_FLOP, STREET_TURN, STREET_RIVER, STREET_NAMES,
# # #     POT_TYPE_SRP, POT_TYPE_3BET, POT_TYPE_4BET,
# # #     ROLE_RFI_AGGR, ROLE_3BET_AGGR, ROLE_4BET_AGGR, ROLE_CALLER_IP, ROLE_CALLER_OOP, ROLE_DEFENDER,
# # #     STATE_UNOPENED, STATE_FACING_BET, STATE_FACING_RAISE, STATE_CHECKED_TO,
# # #     LINE_NONE, LINE_CHECK, LINE_SINGLE_BARREL, LINE_DOUBLE_BARREL, LINE_TRIPLE_BARREL,
# # #     LINE_DELAYED_CBET, LINE_CHECK_RAISED,
# # #     BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE, BUCKET_MARGINAL_MADE,
# # #     BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW,
# # #     BUCKET_AIR_WITH_BLOCKERS, BUCKET_TRASH,
# # #     RANK_CHARS, SUIT_CHARS, HAND_TO_IDX_169,
# # #     Action, TextureProfile, BlockerProfile, HandBucket, ContinuousSizing, GameContext, BaseStrategy,
# # #     hand_to_canonical
# # # )

# # # COMBS_6_5: List[Tuple[int, ...]] = [
# # #     (0, 1, 2, 3, 4), (0, 1, 2, 3, 5), (0, 1, 2, 4, 5),
# # #     (0, 1, 3, 4, 5), (0, 2, 3, 4, 5), (1, 2, 3, 4, 5)
# # # ]

# # # def card_to_str(c: int) -> str:
# # #     if c < 0 or c > 51:
# # #         return "??"
# # #     return RANK_CHARS[c >> 2] + SUIT_CHARS[c & 3]

# # # def str_to_card(s: str) -> int:
# # #     r = RANK_CHARS.index(s[0].upper())
# # #     s_idx = SUIT_CHARS.index(s[1].lower())
# # #     return (r << 2) | s_idx

# # # def evaluate_5card(cards: List[int]) -> int:
# # #     r0, r1, r2, r3, r4 = cards[0] >> 2, cards[1] >> 2, cards[2] >> 2, cards[3] >> 2, cards[4] >> 2
# # #     s0, s1, s2, s3, s4 = cards[0] & 3, cards[1] & 3, cards[2] & 3, cards[3] & 3, cards[4] & 3
# # #     is_flush = (s0 == s1 == s2 == s3 == s4)
# # #     ranks = sorted([r0, r1, r2, r3, r4], reverse=True)

# # #     is_straight = False
# # #     straight_high = -1
# # #     if ranks[0] - ranks[4] == 4 and len(set(ranks)) == 5:
# # #         is_straight = True
# # #         straight_high = ranks[0]
# # #     elif ranks == [12, 3, 2, 1, 0]:
# # #         is_straight = True
# # #         straight_high = 3

# # #     if is_flush and is_straight:
# # #         return 8 * 10**10 + straight_high

# # #     counts: Dict[int, int] = {}
# # #     for r in ranks:
# # #         counts[r] = counts.get(r, 0) + 1
# # #     grouped = sorted(counts.items(), key=lambda x: (x[1], x[0]), reverse=True)

# # #     if grouped[0][1] == 4:
# # #         return 7 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6
# # #     elif grouped[0][1] == 3 and grouped[1][1] == 2:
# # #         return 6 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6
# # #     elif is_flush:
# # #         return 5 * 10**10 + ranks[0]*10**8 + ranks[1]*10**6 + ranks[2]*10**4 + ranks[3]*10**2 + ranks[4]
# # #     elif is_straight:
# # #         return 4 * 10**10 + straight_high
# # #     elif grouped[0][1] == 3:
# # #         return 3 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4
# # #     elif grouped[0][1] == 2 and grouped[1][1] == 2:
# # #         return 2 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4
# # #     elif grouped[0][1] == 2:
# # #         return 1 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4 + grouped[3][0] * 10**2
# # #     else:
# # #         return 0 * 10**10 + ranks[0]*10**8 + ranks[1]*10**6 + ranks[2]*10**4 + ranks[3]*10**2 + ranks[4]

# # # def evaluate_7card_direct(cards: List[int]) -> int:
# # #     ranks = [c >> 2 for c in cards]
# # #     suits = [c & 3 for c in cards]
# # #     suit_counts = [0, 0, 0, 0]
# # #     for s in suits:
# # #         suit_counts[s] += 1
# # #     flush_suit = -1
# # #     for s in range(4):
# # #         if suit_counts[s] >= 5:
# # #             flush_suit = s
# # #             break

# # #     if flush_suit != -1:
# # #         flush_ranks = sorted([ranks[i] for i in range(7) if suits[i] == flush_suit], reverse=True)
# # #         distinct_flush_ranks = sorted(set(flush_ranks), reverse=True)
# # #         sf_high = -1
# # #         if 12 in distinct_flush_ranks and 0 in distinct_flush_ranks and 1 in distinct_flush_ranks and 2 in distinct_flush_ranks and 3 in distinct_flush_ranks:
# # #             sf_high = 3
# # #         for i in range(len(distinct_flush_ranks) - 4):
# # #             if distinct_flush_ranks[i] - distinct_flush_ranks[i+4] == 4:
# # #                 if distinct_flush_ranks[i] > sf_high:
# # #                     sf_high = distinct_flush_ranks[i]
# # #                 break
# # #         if sf_high != -1:
# # #             return 8 * 10**10 + sf_high
# # #         return 5 * 10**10 + flush_ranks[0]*10**8 + flush_ranks[1]*10**6 + flush_ranks[2]*10**4 + flush_ranks[3]*10**2 + flush_ranks[4]

# # #     rank_counts = [0] * 13
# # #     for r in ranks:
# # #         rank_counts[r] += 1

# # #     quads = -1
# # #     trips: List[int] = []
# # #     pairs: List[int] = []
# # #     for r in range(12, -1, -1):
# # #         cnt = rank_counts[r]
# # #         if cnt == 4:
# # #             quads = r
# # #         elif cnt == 3:
# # #             trips.append(r)
# # #         elif cnt == 2:
# # #             pairs.append(r)

# # #     if quads != -1:
# # #         kicker = max(r for r in ranks if r != quads)
# # #         return 7 * 10**10 + quads * 10**8 + kicker * 10**6
# # #     if len(trips) >= 2:
# # #         return 6 * 10**10 + trips[0] * 10**8 + trips[1] * 10**6
# # #     elif len(trips) == 1 and len(pairs) >= 1:
# # #         return 6 * 10**10 + trips[0] * 10**8 + pairs[0] * 10**6

# # #     distinct_ranks = [r for r in range(12, -1, -1) if rank_counts[r] > 0]
# # #     straight_high = -1
# # #     for i in range(len(distinct_ranks) - 4):
# # #         if distinct_ranks[i] - distinct_ranks[i+4] == 4:
# # #             straight_high = distinct_ranks[i]
# # #             break
# # #     if straight_high == -1 and (12 in distinct_ranks and 0 in distinct_ranks and 1 in distinct_ranks and 2 in distinct_ranks and 3 in distinct_ranks):
# # #         straight_high = 3
# # #     if straight_high != -1:
# # #         return 4 * 10**10 + straight_high

# # #     if len(trips) == 1:
# # #         kickers = sorted([r for r in ranks if r != trips[0]], reverse=True)[:2]
# # #         return 3 * 10**10 + trips[0] * 10**8 + kickers[0] * 10**6 + kickers[1] * 10**4
# # #     if len(pairs) >= 2:
# # #         p1, p2 = pairs[0], pairs[1]
# # #         kicker = max(r for r in ranks if r != p1 and r != p2)
# # #         return 2 * 10**10 + p1 * 10**8 + p2 * 10**6 + kicker * 10**4
# # #     if len(pairs) == 1:
# # #         p = pairs[0]
# # #         kickers = sorted([r for r in ranks if r != p], reverse=True)[:3]
# # #         return 1 * 10**10 + p * 10**8 + kickers[0] * 10**6 + kickers[1] * 10**4 + kickers[2] * 10**2

# # #     top5 = sorted(ranks, reverse=True)[:5]
# # #     return 0 * 10**10 + top5[0] * 10**8 + top5[1] * 10**6 + top5[2] * 10**4 + top5[3] * 10**2 + top5[4]

# # # def evaluate_hand(cards: List[int]) -> int:
# # #     n = len(cards)
# # #     if n == 7:
# # #         return evaluate_7card_direct(cards)
# # #     elif n == 5:
# # #         return evaluate_5card(cards)
# # #     elif n == 6:
# # #         best = -1
# # #         for c in COMBS_6_5:
# # #             s = evaluate_5card([cards[c[0]], cards[c[1]], cards[c[2]], cards[c[3]], cards[c[4]]])
# # #             if s > best:
# # #                 best = s
# # #         return best
# # #     raise ValueError(f"Invalid card count for evaluation: {n}")

# # # def analyze_board_texture(board: List[int]) -> TextureProfile:
# # #     if not board:
# # #         return TextureProfile(
# # #             high_rank=-1, is_paired=False, is_monotone=False, is_two_tone=False,
# # #             is_rainbow=False, connectivity=0.0, wetness_score=0.0, elasticity_factor=0.0,
# # #             favors_aggressor=False, favors_caller=False, turn_completes_draw=False,
# # #             river_pairs_board=False, runout_dynamic_shift=0.0, is_scare_card=False,
# # #             is_brick_runout=True
# # #         )

# # #     ranks = [c >> 2 for c in board]
# # #     suits = [c & 3 for c in board]
# # #     high_rank = max(ranks)
# # #     is_paired = (len(set(ranks)) < len(ranks))
# # #     suit_counts = [suits.count(s) for s in range(4)]
# # #     max_suit = max(suit_counts)
# # #     is_monotone = (max_suit >= 3)
# # #     is_two_tone = (max_suit == 2 and len(board) == 3)
# # #     is_rainbow = (max_suit <= 1 and len(board) == 3)

# # #     unique_ranks = sorted(set(ranks))
# # #     connectivity = 0.0
# # #     if len(unique_ranks) >= 2:
# # #         gaps = [unique_ranks[i+1] - unique_ranks[i] for i in range(len(unique_ranks)-1)]
# # #         close_gaps = sum(1 for g in gaps if g <= 2)
# # #         connectivity = min(1.0, close_gaps / float(len(unique_ranks)-1))

# # #     wetness = 0.0
# # #     if is_monotone:
# # #         wetness += 0.50
# # #     elif is_two_tone:
# # #         wetness += 0.25
# # #     wetness += connectivity * 0.40
# # #     if not is_paired:
# # #         wetness += 0.10
# # #     wetness_score = min(1.0, wetness)

# # #     elasticity = (connectivity * 0.45) + (0.40 if is_monotone else (0.20 if is_two_tone else 0.05))
# # #     if is_paired:
# # #         elasticity *= 0.60
# # #     elasticity_factor = min(1.0, max(0.05, elasticity))

# # #     favors_aggressor = (high_rank >= 10 and wetness_score <= 0.45)
# # #     favors_caller = (high_rank <= 9 and connectivity >= 0.50)

# # #     turn_completes_draw = False
# # #     river_pairs_board = False
# # #     runout_dynamic_shift = 0.0
# # #     is_scare_card = False
# # #     is_brick_runout = True

# # #     if len(board) >= 4:
# # #         flop_suits = [c & 3 for c in board[:3]]
# # #         turn_suit = board[3] & 3
# # #         if flop_suits.count(turn_suit) >= 2:
# # #             turn_completes_draw = True
# # #             is_scare_card = True
# # #             is_brick_runout = False

# # #         turn_rank = board[3] >> 2
# # #         flop_high = max(c >> 2 for c in board[:3])
# # #         if turn_rank >= 11 and turn_rank > flop_high:
# # #             is_scare_card = True
# # #             is_brick_runout = False

# # #         runout_dynamic_shift = abs(wetness_score - 0.40)

# # #     if len(board) == 5:
# # #         river_rank = board[4] >> 2
# # #         river_suit = board[4] & 3
# # #         board_ranks_prev = [c >> 2 for c in board[:4]]
# # #         if river_rank in board_ranks_prev:
# # #             river_pairs_board = True

# # #         turn_suits = [c & 3 for c in board[:4]]
# # #         if turn_suits.count(river_suit) >= 2:
# # #             is_scare_card = True
# # #             is_brick_runout = False
# # #         elif river_rank >= 11 and river_rank > max(board_ranks_prev):
# # #             is_scare_card = True
# # #             is_brick_runout = False

# # #         b_uniq = sorted(set(ranks))
# # #         for i in range(len(b_uniq) - 3):
# # #             if b_uniq[i+3] - b_uniq[i] <= 4:
# # #                 is_scare_card = True
# # #                 is_brick_runout = False
# # #                 break

# # #     return TextureProfile(
# # #         high_rank=high_rank, is_paired=is_paired, is_monotone=is_monotone,
# # #         is_two_tone=is_two_tone, is_rainbow=is_rainbow, connectivity=connectivity,
# # #         wetness_score=wetness_score, elasticity_factor=elasticity_factor,
# # #         favors_aggressor=favors_aggressor, favors_caller=favors_caller,
# # #         turn_completes_draw=turn_completes_draw, river_pairs_board=river_pairs_board,
# # #         runout_dynamic_shift=runout_dynamic_shift, is_scare_card=is_scare_card,
# # #         is_brick_runout=is_brick_runout
# # #     )

# # # def analyze_blockers(hole_cards: List[int], board: List[int]) -> BlockerProfile:
# # #     if not board:
# # #         return BlockerProfile(False, False, False, False, 0.0)
# # #     h_ranks = [c >> 2 for c in hole_cards]
# # #     h_suits = [c & 3 for c in hole_cards]
# # #     b_ranks = [c >> 2 for c in board]
# # #     b_suits = [c & 3 for c in board]

# # #     board_suit_counts = [b_suits.count(s) for s in range(4)]
# # #     dominant_suit = -1
# # #     for s in range(4):
# # #         if board_suit_counts[s] >= 3:
# # #             dominant_suit = s
# # #             break
# # #         elif board_suit_counts[s] == 2 and len(board) <= 4:
# # #             dominant_suit = s

# # #     has_nut_flush_blocker = False
# # #     has_second_nut_blocker = False
# # #     if dominant_suit != -1:
# # #         ace_on_board = any(b_ranks[j] == 12 and b_suits[j] == dominant_suit for j in range(len(board)))
# # #         king_on_board = any(b_ranks[j] == 11 and b_suits[j] == dominant_suit for j in range(len(board)))

# # #         for i in range(2):
# # #             if h_suits[i] == dominant_suit and h_ranks[i] == 12 and not ace_on_board:
# # #                 has_nut_flush_blocker = True
# # #             if h_suits[i] == dominant_suit and h_ranks[i] == 11 and not king_on_board:
# # #                 has_second_nut_blocker = True

# # #     unblocks_busted_draws = (dominant_suit != -1 and dominant_suit not in h_suits and len(board) == 5 and board_suit_counts[dominant_suit] >= 3)
# # #     max_b = max(b_ranks)
# # #     blocks_top_pair = (max_b in h_ranks)

# # #     blocker_score = 0.0
# # #     if has_nut_flush_blocker:
# # #         blocker_score += 0.50
# # #     if unblocks_busted_draws:
# # #         blocker_score += 0.35
# # #     if blocks_top_pair:
# # #         blocker_score += 0.25

# # #     return BlockerProfile(
# # #         has_nut_flush_blocker=has_nut_flush_blocker,
# # #         has_second_nut_blocker=has_second_nut_blocker,
# # #         unblocks_busted_draws=unblocks_busted_draws,
# # #         blocks_top_pair=blocks_top_pair,
# # #         blocker_score=min(1.0, blocker_score)
# # #     )

# # # def categorize_hand_bucket(hole_cards: List[int], board: List[int]) -> HandBucket:
# # #     """
# # #     Categorizes hand bucket with strict Shared-Board vs Personal Holdings discrimination.
# # #     Eliminates hallucinations on shared full houses, flushes, straights, and paired boards.
# # #     """
# # #     r0, r1 = hole_cards[0] >> 2, hole_cards[1] >> 2
# # #     s0, s1 = hole_cards[0] & 3, hole_cards[1] & 3
# # #     is_pocket_pair = (r0 == r1)

# # #     if not board:
# # #         high = max(r0, r1)
# # #         score = (high / 12.0) * 0.5 + (0.5 if is_pocket_pair else 0.0)
# # #         return HandBucket(BUCKET_STRONG_VALUE if (is_pocket_pair and high >= 9) else BUCKET_MARGINAL_MADE, score, False, False)

# # #     eval_score = evaluate_hand(hole_cards + board)
# # #     cat = eval_score // (10**10)
# # #     b_ranks = [c >> 2 for c in board]
# # #     max_b = max(b_ranks)
# # #     all_ranks_sorted = sorted(set(b_ranks), reverse=True)

# # #     # 1. DRAWS: Strictly restricted to Flop and Turn (len(board) < 5)
# # #     flush_draw = False
# # #     nut_flush_draw = False
# # #     combo_draw = False
# # #     oesd = False
# # #     gutshot = False

# # #     if len(board) < 5:
# # #         all_suits = [c & 3 for c in (hole_cards + board)]
# # #         for s in range(4):
# # #             if all_suits.count(s) >= 4:
# # #                 hero_has_suit = (s0 == s or s1 == s)
# # #                 if hero_has_suit:
# # #                     flush_draw = True
# # #                     if (s0 == s and r0 == 12) or (s1 == s and r1 == 12):
# # #                         nut_flush_draw = True

# # #         cards = hole_cards + board
# # #         rank_mask = 0
# # #         hero_mask = 0
# # #         for c in cards:
# # #             r = c >> 2
# # #             rank_mask |= (1 << (r + 1))
# # #             if r == 12:
# # #                 rank_mask |= 1
# # #         for c in hole_cards:
# # #             r = c >> 2
# # #             hero_mask |= (1 << (r + 1))
# # #             if r == 12:
# # #                 hero_mask |= 1

# # #         outs = set()
# # #         for needed_rank in range(13):
# # #             test_mask = rank_mask | (1 << (needed_rank + 1))
# # #             if needed_rank == 12:
# # #                 test_mask |= 1
# # #             for sh in range(10):
# # #                 if ((test_mask >> sh) & 0x1F) == 0x1F:
# # #                     straight_window = 0x1F << sh
# # #                     if (straight_window & hero_mask) != 0:
# # #                         outs.add(needed_rank)
# # #                         break

# # #         card_ranks = set(c >> 2 for c in cards)
# # #         real_outs = outs - card_ranks
# # #         num_ranks = len(real_outs)

# # #         oesd = (num_ranks >= 2)
# # #         gutshot = (num_ranks == 1)
# # #         combo_draw = (flush_draw and (oesd or gutshot))

# # #     # 2. BOARD ALONE PROPERTIES & METRICS
# # #     b_counts = Counter(b_ranks)
# # #     b_max_count = max(b_counts.values()) if b_counts else 1
# # #     board_pairs = [r for r, count in b_counts.items() if count == 2]

# # #     cat_b = 0
# # #     score_b = 0
# # #     if len(board) == 5:
# # #         score_b = evaluate_5card(board)
# # #         cat_b = score_b // (10**10)

# # #     # 3. SPECIAL DETECTION: SHARED / BOARD-DOMINATED 5-CARD RUNOUTS
# # #     if len(board) == 5:
# # #         if cat_b == 6:
# # #             if eval_score > score_b:
# # #                 return HandBucket(BUCKET_SUPER_NUTS, 0.98, nut_flush_draw, combo_draw)
# # #             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.25, nut_flush_draw, combo_draw)

# # #         if cat_b == 5:
# # #             b_suits = [c & 3 for c in board]
# # #             flush_suit = Counter(b_suits).most_common(1)[0][0]
# # #             hero_flush_cards = [c >> 2 for c in hole_cards if (c & 3) == flush_suit]
# # #             if eval_score > score_b and hero_flush_cards:
# # #                 high_fl = max(hero_flush_cards)
# # #                 if high_fl == 12:
# # #                     return HandBucket(BUCKET_SUPER_NUTS, 0.95, nut_flush_draw, combo_draw)
# # #                 elif high_fl == 11:
# # #                     return HandBucket(BUCKET_STRONG_VALUE, 0.85, nut_flush_draw, combo_draw)
# # #                 elif high_fl >= 9:
# # #                     return HandBucket(BUCKET_STRONG_VALUE, 0.75, nut_flush_draw, combo_draw)
# # #                 return HandBucket(BUCKET_MARGINAL_MADE, 0.55, nut_flush_draw, combo_draw)
# # #             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.25, nut_flush_draw, combo_draw)

# # #         if cat_b == 4:
# # #             if eval_score > score_b:
# # #                 return HandBucket(BUCKET_SUPER_NUTS if cat >= 5 else BUCKET_STRONG_VALUE, 0.85, nut_flush_draw, combo_draw)
# # #             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.30, nut_flush_draw, combo_draw)

# # #         if cat_b == 7:
# # #             kicker = max(r0, r1)
# # #             if kicker == 12:
# # #                 return HandBucket(BUCKET_SUPER_NUTS, 0.95, nut_flush_draw, combo_draw)
# # #             elif kicker == 11:
# # #                 return HandBucket(BUCKET_STRONG_VALUE, 0.85, nut_flush_draw, combo_draw)
# # #             elif kicker >= 9:
# # #                 return HandBucket(BUCKET_STRONG_VALUE, 0.70, nut_flush_draw, combo_draw)
# # #             elif kicker > min(b_ranks):
# # #                 return HandBucket(BUCKET_MARGINAL_MADE, 0.45, nut_flush_draw, combo_draw)
# # #             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.20, nut_flush_draw, combo_draw)

# # #     # 4. SHARED TRIPS ON BOARD
# # #     if b_max_count >= 3:
# # #         trip_rank = [r for r, count in b_counts.items() if count >= 3][0]
# # #         if r0 == trip_rank or r1 == trip_rank:
# # #             return HandBucket(BUCKET_SUPER_NUTS, 0.98, nut_flush_draw, combo_draw)
# # #         elif is_pocket_pair:
# # #             return HandBucket(BUCKET_SUPER_NUTS, 0.92, nut_flush_draw, combo_draw)
# # #         elif r0 in b_ranks or r1 in b_ranks:
# # #             return HandBucket(BUCKET_SUPER_NUTS, 0.90, nut_flush_draw, combo_draw)
# # #         else:
# # #             high_k = max(r0, r1)
# # #             if high_k == 12:
# # #                 return HandBucket(BUCKET_MARGINAL_MADE, 0.55, nut_flush_draw, combo_draw)
# # #             elif high_k == 11:
# # #                 return HandBucket(BUCKET_MARGINAL_MADE, 0.45, nut_flush_draw, combo_draw)
# # #             return HandBucket(BUCKET_TRASH, 0.20, nut_flush_draw, combo_draw)

# # #     # 5. SHARED TWO PAIR ON BOARD
# # #     if len(board_pairs) >= 2:
# # #         if r0 in board_pairs or r1 in board_pairs:
# # #             return HandBucket(BUCKET_SUPER_NUTS, 0.92, nut_flush_draw, combo_draw)
# # #         elif is_pocket_pair:
# # #             if r0 > min(board_pairs):
# # #                 return HandBucket(BUCKET_STRONG_VALUE, 0.75, nut_flush_draw, combo_draw)
# # #             return HandBucket(BUCKET_MARGINAL_MADE, 0.45, nut_flush_draw, combo_draw)
# # #         else:
# # #             high_k = max(r0, r1)
# # #             if high_k == 12:
# # #                 return HandBucket(BUCKET_MARGINAL_MADE, 0.50, nut_flush_draw, combo_draw)
# # #             return HandBucket(BUCKET_TRASH, 0.20, nut_flush_draw, combo_draw)

# # #     # 6. SHARED PAIR ON BOARD
# # #     if b_max_count == 2:
# # #         board_pair_rank = board_pairs[0]
# # #         if r0 == board_pair_rank or r1 == board_pair_rank:
# # #             kicker = r1 if r0 == board_pair_rank else r0
# # #             score = 0.82 + (kicker / 12.0) * 0.08
# # #             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
# # #         elif is_pocket_pair:
# # #             if r0 > board_pair_rank:
# # #                 return HandBucket(BUCKET_STRONG_VALUE, 0.85, nut_flush_draw, combo_draw)
# # #             score = 0.72 + (r0 / 12.0) * 0.06
# # #             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
# # #         elif r0 in b_ranks or r1 in b_ranks:
# # #             paired_rank = r0 if r0 in b_ranks else r1
# # #             kicker = r1 if paired_rank == r0 else r0
# # #             if paired_rank == max_b or board_pair_rank == max_b:
# # #                 return HandBucket(BUCKET_STRONG_VALUE, 0.78, nut_flush_draw, combo_draw)
# # #             return HandBucket(BUCKET_MARGINAL_MADE, 0.65, nut_flush_draw, combo_draw)
# # #         else:
# # #             high_k = max(r0, r1)
# # #             score = 0.18 + (high_k / 12.0) * 0.12
# # #             cat_label = BUCKET_TRASH if score < 0.25 else BUCKET_AIR_WITH_BLOCKERS
# # #             return HandBucket(cat_label, score, nut_flush_draw, combo_draw)

# # #     # 7. UNPAIRED BOARD (Standard Made Hands & Pocket Pair Hierarchy)
# # #     if cat >= 4 or (cat == 3 and is_pocket_pair):
# # #         return HandBucket(BUCKET_SUPER_NUTS, 0.95, nut_flush_draw, combo_draw)
# # #     if cat == 3:
# # #         return HandBucket(BUCKET_STRONG_VALUE, 0.88, nut_flush_draw, combo_draw)
# # #     if cat == 2:
# # #         if r0 in b_ranks and r1 in b_ranks:
# # #             return HandBucket(BUCKET_STRONG_VALUE, 0.84, nut_flush_draw, combo_draw)
# # #         return HandBucket(BUCKET_STRONG_VALUE, 0.78, nut_flush_draw, combo_draw)
# # #     if cat == 1:
# # #         if is_pocket_pair:
# # #             higher_board = sum(1 for br in all_ranks_sorted if br > r0)
# # #             if higher_board == 0:
# # #                 score = 0.82 + (r0 - max_b) * 0.02
# # #                 return HandBucket(BUCKET_STRONG_VALUE, min(0.88, score), nut_flush_draw, combo_draw)
# # #             elif higher_board == 1:
# # #                 return HandBucket(BUCKET_STRONG_VALUE, 0.72, nut_flush_draw, combo_draw)
# # #             elif higher_board == 2:
# # #                 return HandBucket(BUCKET_MARGINAL_MADE, 0.55, nut_flush_draw, combo_draw)
# # #             else:
# # #                 return HandBucket(BUCKET_MARGINAL_MADE, 0.35, nut_flush_draw, combo_draw)
# # #         else:
# # #             pair_rank = r0 if r0 in b_ranks else r1
# # #             kicker_rank = r1 if pair_rank == r0 else r0
# # #             if pair_rank == max_b:
# # #                 if kicker_rank >= 10:
# # #                     score = 0.74 + (kicker_rank / 12.0) * 0.05
# # #                     return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
# # #                 else:
# # #                     score = 0.62 + (kicker_rank / 12.0) * 0.04
# # #                     return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
# # #             elif len(all_ranks_sorted) >= 2 and pair_rank == all_ranks_sorted[1]:
# # #                 score = 0.52 + (kicker_rank / 12.0) * 0.04
# # #                 return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
# # #             elif len(all_ranks_sorted) >= 3 and pair_rank == all_ranks_sorted[2]:
# # #                 score = 0.42 + (kicker_rank / 12.0) * 0.03
# # #                 return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
# # #             else:
# # #                 score = 0.32 + (kicker_rank / 12.0) * 0.03
# # #                 return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)

# # #     # 8. DRAWS & UNMADE AIR (Flop/Turn only)
# # #     if combo_draw:
# # #         return HandBucket(BUCKET_COMBO_DRAW, 0.55, nut_flush_draw, combo_draw)
# # #     if flush_draw or oesd:
# # #         return HandBucket(BUCKET_STRONG_DRAW, 0.42, nut_flush_draw, combo_draw)
# # #     if gutshot:
# # #         return HandBucket(BUCKET_WEAK_DRAW, 0.28, nut_flush_draw, combo_draw)

# # #     has_high_blocker = (r0 >= 11 or r1 >= 11)
# # #     if has_high_blocker or nut_flush_draw:
# # #         return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.18, nut_flush_draw, combo_draw)
# # #     return HandBucket(BUCKET_TRASH, 0.06, False, False)

# # # def compute_geometric_size(pot: int, eff_stack: int, streets_remaining: int) -> int:
# # #     if streets_remaining <= 0 or pot <= 0 or eff_stack <= 0:
# # #         return eff_stack
# # #     ratio = 1.0 + (2.0 * eff_stack) / float(pot)
# # #     f = (math.pow(ratio, 1.0 / float(streets_remaining)) - 1.0) / 2.0
# # #     f = max(0.20, min(3.0, f))
# # #     target_bet = int(pot * f)
# # #     return max(100, min(eff_stack, target_bet))

# # # def get_position_name(seat: int, button: int, num_players: int = 6) -> str:
# # #     if num_players == 2:
# # #         return "BTN/SB" if seat == button else "BB"
# # #     offset = (seat - button) % num_players
# # #     if offset == 0:
# # #         return "BTN"
# # #     if offset == 1:
# # #         return "SB"
# # #     if offset == 2:
# # #         return "BB"
# # #     if num_players == 6:
# # #         mapping = {3: "UTG", 4: "MP", 5: "CO"}
# # #         return mapping.get(offset, "MP")
# # #     if num_players == 9:
# # #         mapping = {3: "UTG", 4: "UTG+1", 5: "MP1", 6: "MP2", 7: "HJ", 8: "CO"}
# # #         return mapping.get(offset, "MP")
# # #     return f"MP{max(0, offset - 3)}"

# # # def refund_uncalled_bets(investments: List[int], folded: List[bool]) -> Tuple[List[int], List[int]]:
# # #     """
# # #     Refunds uncalled bet portions EXCLUSIVELY to active live players.
# # #     Dead money from folded players remains permanently in the pot.
# # #     """
# # #     num_players = len(investments)
# # #     refunds = [0] * num_players
# # #     adj = investments[:]
# # #     live = [i for i in range(num_players) if not folded[i]]

# # #     if len(live) <= 1:
# # #         if len(live) == 1:
# # #             winner = live[0]
# # #             other_bets = [adj[j] for j in range(num_players) if j != winner]
# # #             max_other = max(other_bets) if other_bets else 0
# # #             if adj[winner] > max_other:
# # #                 excess = adj[winner] - max_other
# # #                 refunds[winner] = excess
# # #                 adj[winner] -= excess
# # #         return refunds, adj

# # #     for i in live:
# # #         other_bets = [adj[j] for j in range(num_players) if j != i]
# # #         max_other = max(other_bets) if other_bets else 0
# # #         if adj[i] > max_other:
# # #             excess = adj[i] - max_other
# # #             refunds[i] += excess
# # #             adj[i] -= excess

# # #     return refunds, adj

# # # def calculate_side_pots(investments: List[int], folded: List[bool]) -> List[Tuple[int, List[int]]]:
# # #     """
# # #     Constructs multi-all-in layer-cake side pots.
# # #     Dead money from folded players rolls down into eligible live pots without disappearing.
# # #     """
# # #     num_players = len(investments)
# # #     unique_levels = sorted(list(set(inv for inv in investments if inv > 0)))
# # #     pots: List[Tuple[int, List[int]]] = []
# # #     prev_level = 0
# # #     orphan_dead_money = 0

# # #     for level in unique_levels:
# # #         tier_slice = level - prev_level
# # #         tier_amount = 0
# # #         eligible = []
# # #         for i in range(num_players):
# # #             if investments[i] >= level:
# # #                 tier_amount += tier_slice
# # #                 if not folded[i]:
# # #                     eligible.append(i)
# # #             elif investments[i] > prev_level:
# # #                 tier_amount += (investments[i] - prev_level)

# # #         if len(eligible) > 0:
# # #             pots.append((tier_amount + orphan_dead_money, eligible))
# # #             orphan_dead_money = 0
# # #         else:
# # #             orphan_dead_money += tier_amount
# # #         prev_level = level

# # #     if orphan_dead_money > 0 and len(pots) > 0:
# # #         pots[-1] = (pots[-1][0] + orphan_dead_money, pots[-1][1])

# # #     return pots

# # # def resolve_pots_and_payouts(pots: List[Tuple[int, List[int]]], scores: List[int], button: int, num_players: int) -> List[int]:
# # #     payouts = [0] * num_players
# # #     for amount, eligible in pots:
# # #         best_score = max(scores[i] for i in eligible)
# # #         winners = [i for i in eligible if scores[i] == best_score]
# # #         share = amount // len(winners)
# # #         rem = amount % len(winners)
# # #         for w in winners:
# # #             payouts[w] += share
# # #         if rem > 0:
# # #             sorted_winners = sorted(winners, key=lambda p: (p - (button + 1)) % num_players)
# # #             for i in range(rem):
# # #                 payouts[sorted_winners[i]] += 1
# # #     return payouts

# # # def play_betting_round(street_idx: int,
# # #                         button: int,
# # #                         stacks: List[int],
# # #                         street_bets: List[int],
# # #                         total_bets: List[int],
# # #                         folded: List[bool],
# # #                         all_in: List[bool],
# # #                         hole_cards: List[List[int]],
# # #                         board: List[int],
# # #                         strategies: List[BaseStrategy],
# # #                         telemetry: Dict,
# # #                         current_high_bet: int,
# # #                         min_raise_diff: int,
# # #                         last_aggressor: int,
# # #                         preflop_pot_type: str,
# # #                         street_action_history: Dict[int, List[Tuple[int, str, int]]]) -> Tuple[int, int, int]:
# # #     num_players = len(stacks)
# # #     if sum(not f for f in folded) <= 1:
# # #         return current_high_bet, min_raise_diff, last_aggressor

# # #     start_seat = button if (street_idx == STREET_PREFLOP and num_players == 2) else (
# # #         (button + 3) % num_players if (street_idx == STREET_PREFLOP and num_players > 2) else (button + 1) % num_players
# # #     )

# # #     acted_this_round = [False] * num_players
# # #     current_seat = start_seat
# # #     raise_count = 0
# # #     max_steps = 60
# # #     step = 0
# # #     texture = analyze_board_texture(board)

# # #     while step < max_steps:
# # #         step += 1
# # #         live_count = sum(not folded[i] for i in range(num_players))
# # #         if live_count <= 1:
# # #             break

# # #         eligible = [i for i in range(num_players) if not folded[i] and not all_in[i]]
# # #         if len(eligible) == 0:
# # #             break
# # #         if len(eligible) == 1:
# # #             lone_seat = eligible[0]
# # #             if acted_this_round[lone_seat] and street_bets[lone_seat] == current_high_bet:
# # #                 break

# # #         round_settled = True
# # #         for i in range(num_players):
# # #             if not folded[i] and not all_in[i]:
# # #                 if not acted_this_round[i] or street_bets[i] < current_high_bet:
# # #                     round_settled = False
# # #                     break
# # #         if round_settled:
# # #             break

# # #         if folded[current_seat] or all_in[current_seat]:
# # #             current_seat = (current_seat + 1) % num_players
# # #             continue

# # #         seat = current_seat
# # #         to_call = max(0, current_high_bet - street_bets[seat])
# # #         cur_pot = sum(total_bets)

# # #         pot_before = cur_pot - to_call
# # #         pot_odds = to_call / float(cur_pot + to_call) if (cur_pot + to_call) > 0 else 0.0
# # #         alpha = to_call / float(cur_pot) if cur_pot > 0 else 0.33
# # #         mdf = pot_before / float(cur_pot) if cur_pot > 0 else 1.0

# # #         live_indices = [i for i in range(num_players) if not folded[i]]
# # #         other_active_stacks = [stacks[j] for j in live_indices if j != seat]
# # #         eff_stack = min(stacks[seat], max(other_active_stacks) if other_active_stacks else stacks[seat])
# # #         spr = eff_stack / float(cur_pot) if cur_pot > 0 else 99.0
# # #         min_raise_amount = current_high_bet + max(min_raise_diff, CONFIG_BB_AMOUNT)

# # #         is_ip = (seat == max(live_indices, key=lambda x: (x - (button + 1)) % num_players))

# # #         if last_aggressor == seat:
# # #             hero_role = ROLE_RFI_AGGR
# # #         elif street_idx == STREET_PREFLOP and to_call > 0:
# # #             hero_role = ROLE_DEFENDER
# # #         elif is_ip:
# # #             hero_role = ROLE_CALLER_IP
# # #         else:
# # #             hero_role = ROLE_CALLER_OOP

# # #         # Correctly categorize unopened pots preflop vs facing bet/raise
# # #         if street_idx == STREET_PREFLOP:
# # #             if raise_count == 0 and current_high_bet <= CONFIG_BB_AMOUNT:
# # #                 facing_action = STATE_CHECKED_TO if to_call == 0 else STATE_UNOPENED
# # #             elif raise_count == 1:
# # #                 facing_action = STATE_FACING_BET
# # #             else:
# # #                 facing_action = STATE_FACING_RAISE
# # #         else:
# # #             if to_call == 0:
# # #                 facing_action = STATE_CHECKED_TO
# # #             elif raise_count > 1 or current_high_bet > min_raise_diff:
# # #                 facing_action = STATE_FACING_RAISE
# # #             else:
# # #                 facing_action = STATE_FACING_BET

# # #         blockers = analyze_blockers(hole_cards[seat], board)
# # #         bucket = categorize_hand_bucket(hole_cards[seat], board)
# # #         streets_left = max(1, 4 - street_idx)
# # #         geom_size = compute_geometric_size(cur_pot, eff_stack, streets_left) + street_bets[seat]

# # #         sizes = ContinuousSizing(
# # #             pot=cur_pot,
# # #             effective_stack=eff_stack,
# # #             current_high_bet=current_high_bet,
# # #             player_street_bet=street_bets[seat],
# # #             min_raise_amount=min_raise_amount,
# # #             geometric_stack_off=geom_size
# # #         )

# # #         can = hand_to_canonical(hole_cards[seat][0], hole_cards[seat][1])
# # #         can_idx = HAND_TO_IDX_169.get(can, 0)

# # #         # Track Villain's line if facing a bet, else Hero's own line
# # #         prev_line = LINE_NONE
# # #         aggressor_seat = last_aggressor if (to_call > 0 and last_aggressor != seat) else seat

# # #         if street_idx == STREET_TURN:
# # #             flop_actions = street_action_history.get(STREET_FLOP, [])
# # #             aggr_flop = [act for s_id, act, _ in flop_actions if s_id == aggressor_seat]
# # #             if any("RAISE" in a for a in aggr_flop):
# # #                 prev_line = LINE_SINGLE_BARREL
# # #             elif any("CHECK" in a for a in aggr_flop):
# # #                 prev_line = LINE_CHECK
# # #         elif street_idx == STREET_RIVER:
# # #             turn_actions = street_action_history.get(STREET_TURN, [])
# # #             flop_actions = street_action_history.get(STREET_FLOP, [])
# # #             aggr_turn = [act for s_id, act, _ in turn_actions if s_id == aggressor_seat]
# # #             aggr_flop = [act for s_id, act, _ in flop_actions if s_id == aggressor_seat]
# # #             if any("RAISE" in a for a in aggr_turn) and any("RAISE" in a for a in aggr_flop):
# # #                 prev_line = LINE_DOUBLE_BARREL
# # #             elif any("RAISE" in a for a in aggr_turn):
# # #                 prev_line = LINE_SINGLE_BARREL
# # #             else:
# # #                 prev_line = LINE_CHECK

# # #         facing_bet_fraction = float(to_call) / max(1.0, float(cur_pot))

# # #         ctx = GameContext(
# # #             seat=seat,
# # #             position_name=get_position_name(seat, button, num_players),
# # #             is_in_position=is_ip,
# # #             hole_cards=hole_cards[seat],
# # #             board=board,
# # #             street=street_idx,
# # #             street_name=STREET_NAMES[street_idx],
# # #             pot=cur_pot,
# # #             to_call=to_call,
# # #             pot_odds=pot_odds,
# # #             alpha=alpha,
# # #             mdf=mdf,
# # #             spr=spr,
# # #             num_active_players=len(live_indices),
# # #             preflop_pot_type=preflop_pot_type,
# # #             hero_role=hero_role,
# # #             facing_action=facing_action,
# # #             texture=texture,
# # #             blockers=blockers,
# # #             bucket=bucket,
# # #             sizes=sizes,
# # #             canonical_hand=can,
# # #             canonical_idx=can_idx,
# # #             previous_street_action=prev_line,
# # #             facing_bet_fraction=facing_bet_fraction,
# # #             table_size=num_players,
# # #             street_action_history=street_action_history
# # #         )

# # #         action = strategies[seat].act(ctx)
# # #         acted_this_round[seat] = True

# # #         if action.action_type == ACTION_RAISE and raise_count >= CONFIG_MAX_RAISES_PER_ROUND:
# # #             action = Action(ACTION_CALL)

# # #         if street_idx not in street_action_history:
# # #             street_action_history[street_idx] = []

# # #         if action.action_type == ACTION_FOLD:
# # #             if to_call > 0:
# # #                 folded[seat] = True
# # #                 street_action_history[street_idx].append((seat, "FOLD", 0))
# # #             else:
# # #                 street_action_history[street_idx].append((seat, "CHECK", 0))
# # #         elif action.action_type == ACTION_CHECK:
# # #             if to_call > 0:
# # #                 folded[seat] = True
# # #                 street_action_history[street_idx].append((seat, "FOLD", 0))
# # #             else:
# # #                 street_action_history[street_idx].append((seat, "CHECK", 0))
# # #         elif action.action_type == ACTION_CALL:
# # #             call_cost = min(to_call, stacks[seat])
# # #             stacks[seat] -= call_cost
# # #             street_bets[seat] += call_cost
# # #             total_bets[seat] += call_cost
# # #             if stacks[seat] == 0:
# # #                 all_in[seat] = True
# # #             if street_idx == STREET_PREFLOP and call_cost > 0:
# # #                 telemetry[seat]['vpip'] = True
# # #             street_action_history[street_idx].append((seat, "CALL", call_cost))
# # #         elif action.action_type == ACTION_RAISE:
# # #             target = max(action.amount, min_raise_amount)
# # #             additional = target - street_bets[seat]
# # #             if additional >= stacks[seat]:
# # #                 raise_amount = stacks[seat]
# # #                 stacks[seat] = 0
# # #                 all_in[seat] = True
# # #                 new_street_bet = street_bets[seat] + raise_amount
# # #                 if new_street_bet > current_high_bet:
# # #                     raise_diff = new_street_bet - current_high_bet
# # #                     if raise_diff >= min_raise_diff:
# # #                         min_raise_diff = raise_diff
# # #                         raise_count += 1
# # #                     current_high_bet = new_street_bet
# # #                     last_aggressor = seat
# # #                 street_bets[seat] = new_street_bet
# # #                 total_bets[seat] += raise_amount
# # #                 street_action_history[street_idx].append((seat, "RAISE_ALLIN", new_street_bet))
# # #             else:
# # #                 raise_count += 1
# # #                 stacks[seat] -= additional
# # #                 new_street_bet = street_bets[seat] + additional
# # #                 raise_diff = new_street_bet - current_high_bet
# # #                 if raise_diff > min_raise_diff:
# # #                     min_raise_diff = raise_diff
# # #                 current_high_bet = new_street_bet
# # #                 street_bets[seat] = new_street_bet
# # #                 total_bets[seat] += additional
# # #                 last_aggressor = seat
# # #                 street_action_history[street_idx].append((seat, "RAISE", new_street_bet))

# # #             if street_idx == STREET_PREFLOP:
# # #                 telemetry[seat]['vpip'] = True
# # #                 telemetry[seat]['pfr'] = True

# # #         current_seat = (current_seat + 1) % num_players

# # #     return current_high_bet, min_raise_diff, last_aggressor

# # # def play_single_hand(strategies: List[BaseStrategy], stacks: List[int], button: int, num_players: Optional[int] = None, deck_seed: Optional[int] = None) -> Tuple[List[int], List[Dict]]:
# # #     if deck_seed is not None:
# # #         random.seed(deck_seed)
# # #     if num_players is None:
# # #         num_players = len(strategies)

# # #     deck = list(range(52))
# # #     random.shuffle(deck)
# # #     initial_stacks = stacks[:]

# # #     if num_players == 2:
# # #         SB_SEAT = button
# # #         BB_SEAT = (button + 1) % 2
# # #     else:
# # #         SB_SEAT = (button + 1) % num_players
# # #         BB_SEAT = (button + 2) % num_players

# # #     street_bets = [0] * num_players
# # #     total_bets = [0] * num_players
# # #     folded = [False] * num_players
# # #     all_in = [False] * num_players

# # #     sb_post = min(CONFIG_SB_AMOUNT, stacks[SB_SEAT])
# # #     stacks[SB_SEAT] -= sb_post
# # #     street_bets[SB_SEAT] = sb_post
# # #     total_bets[SB_SEAT] = sb_post
# # #     if stacks[SB_SEAT] == 0:
# # #         all_in[SB_SEAT] = True

# # #     bb_post = min(CONFIG_BB_AMOUNT, stacks[BB_SEAT])
# # #     stacks[BB_SEAT] -= bb_post
# # #     street_bets[BB_SEAT] = bb_post
# # #     total_bets[BB_SEAT] = bb_post
# # #     if stacks[BB_SEAT] == 0:
# # #         all_in[BB_SEAT] = True

# # #     hole_cards = [[deck[i*2], deck[i*2 + 1]] for i in range(num_players)]
# # #     deck_idx = num_players * 2
# # #     telemetry = [{'vpip': False, 'pfr': False, 'wtsd': False, 'wsd': False} for _ in range(num_players)]

# # #     board: List[int] = []
# # #     current_high_bet = max(sb_post, bb_post)
# # #     min_raise_diff = CONFIG_BB_AMOUNT
# # #     last_aggressor = BB_SEAT
# # #     pot_type = POT_TYPE_SRP
# # #     street_action_history: Dict[int, List[Tuple[int, str, int]]] = {}

# # #     current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# # #         STREET_PREFLOP, button, stacks, street_bets, total_bets, folded, all_in,
# # #         hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# # #         last_aggressor, pot_type, street_action_history
# # #     )

# # #     preflop_actions = street_action_history.get(STREET_PREFLOP, [])
# # #     raise_count = sum(1 for _, act, _ in preflop_actions if "RAISE" in act)
# # #     if raise_count >= 3 or current_high_bet > CONFIG_BB_AMOUNT * 10:
# # #         pot_type = POT_TYPE_4BET
# # #     elif raise_count >= 2 or current_high_bet >= CONFIG_BB_AMOUNT * 6:
# # #         pot_type = POT_TYPE_3BET
# # #     else:
# # #         pot_type = POT_TYPE_SRP

# # #     if sum(not f for f in folded) > 1:
# # #         board += [deck[deck_idx], deck[deck_idx+1], deck[deck_idx+2]]
# # #         deck_idx += 3
# # #         street_bets = [0] * num_players
# # #         current_high_bet = 0
# # #         min_raise_diff = CONFIG_BB_AMOUNT
# # #         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# # #             STREET_FLOP, button, stacks, street_bets, total_bets, folded, all_in,
# # #             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# # #             last_aggressor, pot_type, street_action_history
# # #         )

# # #     if sum(not f for f in folded) > 1:
# # #         board += [deck[deck_idx]]
# # #         deck_idx += 1
# # #         street_bets = [0] * num_players
# # #         current_high_bet = 0
# # #         min_raise_diff = CONFIG_BB_AMOUNT
# # #         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# # #             STREET_TURN, button, stacks, street_bets, total_bets, folded, all_in,
# # #             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# # #             last_aggressor, pot_type, street_action_history
# # #         )

# # #     if sum(not f for f in folded) > 1:
# # #         board += [deck[deck_idx]]
# # #         deck_idx += 1
# # #         street_bets = [0] * num_players
# # #         current_high_bet = 0
# # #         min_raise_diff = CONFIG_BB_AMOUNT
# # #         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# # #             STREET_RIVER, button, stacks, street_bets, total_bets, folded, all_in,
# # #             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# # #             last_aggressor, pot_type, street_action_history
# # #         )

# # #     refunds, adj_total_bets = refund_uncalled_bets(total_bets, folded)
# # #     for i in range(num_players):
# # #         stacks[i] += refunds[i]

# # #     live_players = [i for i in range(num_players) if not folded[i]]
# # #     if len(live_players) == 1:
# # #         winner = live_players[0]
# # #         stacks[winner] += sum(adj_total_bets)
# # #     else:
# # #         while len(board) < 5:
# # #             board.append(deck[deck_idx])
# # #             deck_idx += 1
# # #         for i in live_players:
# # #             telemetry[i]['wtsd'] = True
# # #         scores = [evaluate_7card_direct(hole_cards[i] + board) if not folded[i] else -1 for i in range(num_players)]
# # #         pots = calculate_side_pots(adj_total_bets, folded)
# # #         payouts = resolve_pots_and_payouts(pots, scores, button, num_players)
# # #         for i in range(num_players):
# # #             stacks[i] += payouts[i]
# # #             if payouts[i] > 0 and not folded[i]:
# # #                 telemetry[i]['wsd'] = True

# # #     assert sum(stacks) == sum(initial_stacks), f"Invariant violation: before={sum(initial_stacks)}, after={sum(stacks)}"
# # #     return stacks, telemetry


# # #!/usr/bin/env python3
# # # ==============================================================================
# # # POKER GAME LOGIC, EVALUATION, TEXTURES, SIDE POTS & SUBGAME STATE MACHINE
# # # Fixed: Complete Hand Hierarchy, Paired-Board Flush/Straight Evaluation,
# # # Accurate Combo-Draw Promotion, and Shared-Board Differentiation Invariance.
# # # ==============================================================================

# # import random
# # import math
# # from collections import Counter
# # from typing import List, Tuple, Dict, Optional, Set

# # from constants import (
# #     CONFIG_STARTING_STACK, CONFIG_SB_AMOUNT, CONFIG_BB_AMOUNT, CONFIG_MAX_RAISES_PER_ROUND,
# #     ACTION_FOLD, ACTION_CHECK, ACTION_CALL, ACTION_RAISE,
# #     STREET_PREFLOP, STREET_FLOP, STREET_TURN, STREET_RIVER, STREET_NAMES,
# #     POT_TYPE_SRP, POT_TYPE_3BET, POT_TYPE_4BET,
# #     ROLE_RFI_AGGR, ROLE_3BET_AGGR, ROLE_4BET_AGGR, ROLE_CALLER_IP, ROLE_CALLER_OOP, ROLE_DEFENDER,
# #     STATE_UNOPENED, STATE_FACING_BET, STATE_FACING_RAISE, STATE_CHECKED_TO,
# #     LINE_NONE, LINE_CHECK, LINE_SINGLE_BARREL, LINE_DOUBLE_BARREL, LINE_TRIPLE_BARREL,
# #     LINE_DELAYED_CBET, LINE_CHECK_RAISED,
# #     BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE, BUCKET_MARGINAL_MADE,
# #     BUCKET_COMBO_DRAW, BUCKET_STRONG_DRAW, BUCKET_WEAK_DRAW,
# #     BUCKET_AIR_WITH_BLOCKERS, BUCKET_TRASH,
# #     RANK_CHARS, SUIT_CHARS, HAND_TO_IDX_169,
# #     Action, TextureProfile, BlockerProfile, HandBucket, ContinuousSizing, GameContext, BaseStrategy,
# #     hand_to_canonical
# # )

# # COMBS_6_5: List[Tuple[int, ...]] = [
# #     (0, 1, 2, 3, 4), (0, 1, 2, 3, 5), (0, 1, 2, 4, 5),
# #     (0, 1, 3, 4, 5), (0, 2, 3, 4, 5), (1, 2, 3, 4, 5)
# # ]

# # def card_to_str(c: int) -> str:
# #     if c < 0 or c > 51:
# #         return "??"
# #     return RANK_CHARS[c >> 2] + SUIT_CHARS[c & 3]

# # def str_to_card(s: str) -> int:
# #     r = RANK_CHARS.index(s[0].upper())
# #     s_idx = SUIT_CHARS.index(s[1].lower())
# #     return (r << 2) | s_idx

# # def evaluate_5card(cards: List[int]) -> int:
# #     r0, r1, r2, r3, r4 = cards[0] >> 2, cards[1] >> 2, cards[2] >> 2, cards[3] >> 2, cards[4] >> 2
# #     s0, s1, s2, s3, s4 = cards[0] & 3, cards[1] & 3, cards[2] & 3, cards[3] & 3, cards[4] & 3
# #     is_flush = (s0 == s1 == s2 == s3 == s4)
# #     ranks = sorted([r0, r1, r2, r3, r4], reverse=True)

# #     is_straight = False
# #     straight_high = -1
# #     if ranks[0] - ranks[4] == 4 and len(set(ranks)) == 5:
# #         is_straight = True
# #         straight_high = ranks[0]
# #     elif ranks == [12, 3, 2, 1, 0]:
# #         is_straight = True
# #         straight_high = 3

# #     if is_flush and is_straight:
# #         return 8 * 10**10 + straight_high

# #     counts: Dict[int, int] = {}
# #     for r in ranks:
# #         counts[r] = counts.get(r, 0) + 1
# #     grouped = sorted(counts.items(), key=lambda x: (x[1], x[0]), reverse=True)

# #     if grouped[0][1] == 4:
# #         return 7 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6
# #     elif grouped[0][1] == 3 and grouped[1][1] == 2:
# #         return 6 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6
# #     elif is_flush:
# #         return 5 * 10**10 + ranks[0]*10**8 + ranks[1]*10**6 + ranks[2]*10**4 + ranks[3]*10**2 + ranks[4]
# #     elif is_straight:
# #         return 4 * 10**10 + straight_high
# #     elif grouped[0][1] == 3:
# #         return 3 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4
# #     elif grouped[0][1] == 2 and grouped[1][1] == 2:
# #         return 2 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4
# #     elif grouped[0][1] == 2:
# #         return 1 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4 + grouped[3][0] * 10**2
# #     else:
# #         return 0 * 10**10 + ranks[0]*10**8 + ranks[1]*10**6 + ranks[2]*10**4 + ranks[3]*10**2 + ranks[4]

# # def evaluate_7card_direct(cards: List[int]) -> int:
# #     ranks = [c >> 2 for c in cards]
# #     suits = [c & 3 for c in cards]
# #     suit_counts = [0, 0, 0, 0]
# #     for s in suits:
# #         suit_counts[s] += 1
# #     flush_suit = -1
# #     for s in range(4):
# #         if suit_counts[s] >= 5:
# #             flush_suit = s
# #             break

# #     if flush_suit != -1:
# #         flush_ranks = sorted([ranks[i] for i in range(7) if suits[i] == flush_suit], reverse=True)
# #         distinct_flush_ranks = sorted(set(flush_ranks), reverse=True)
# #         sf_high = -1
# #         if 12 in distinct_flush_ranks and 0 in distinct_flush_ranks and 1 in distinct_flush_ranks and 2 in distinct_flush_ranks and 3 in distinct_flush_ranks:
# #             sf_high = 3
# #         for i in range(len(distinct_flush_ranks) - 4):
# #             if distinct_flush_ranks[i] - distinct_flush_ranks[i+4] == 4:
# #                 if distinct_flush_ranks[i] > sf_high:
# #                     sf_high = distinct_flush_ranks[i]
# #                 break
# #         if sf_high != -1:
# #             return 8 * 10**10 + sf_high
# #         return 5 * 10**10 + flush_ranks[0]*10**8 + flush_ranks[1]*10**6 + flush_ranks[2]*10**4 + flush_ranks[3]*10**2 + flush_ranks[4]

# #     rank_counts = [0] * 13
# #     for r in ranks:
# #         rank_counts[r] += 1

# #     quads = -1
# #     trips: List[int] = []
# #     pairs: List[int] = []
# #     for r in range(12, -1, -1):
# #         cnt = rank_counts[r]
# #         if cnt == 4:
# #             quads = r
# #         elif cnt == 3:
# #             trips.append(r)
# #         elif cnt == 2:
# #             pairs.append(r)

# #     if quads != -1:
# #         kicker = max(r for r in ranks if r != quads)
# #         return 7 * 10**10 + quads * 10**8 + kicker * 10**6
# #     if len(trips) >= 2:
# #         return 6 * 10**10 + trips[0] * 10**8 + trips[1] * 10**6
# #     elif len(trips) == 1 and len(pairs) >= 1:
# #         return 6 * 10**10 + trips[0] * 10**8 + pairs[0] * 10**6

# #     distinct_ranks = [r for r in range(12, -1, -1) if rank_counts[r] > 0]
# #     straight_high = -1
# #     for i in range(len(distinct_ranks) - 4):
# #         if distinct_ranks[i] - distinct_ranks[i+4] == 4:
# #             straight_high = distinct_ranks[i]
# #             break
# #     if straight_high == -1 and (12 in distinct_ranks and 0 in distinct_ranks and 1 in distinct_ranks and 2 in distinct_ranks and 3 in distinct_ranks):
# #         straight_high = 3
# #     if straight_high != -1:
# #         return 4 * 10**10 + straight_high

# #     if len(trips) == 1:
# #         kickers = sorted([r for r in ranks if r != trips[0]], reverse=True)[:2]
# #         return 3 * 10**10 + trips[0] * 10**8 + kickers[0] * 10**6 + kickers[1] * 10**4
# #     if len(pairs) >= 2:
# #         p1, p2 = pairs[0], pairs[1]
# #         kicker = max(r for r in ranks if r != p1 and r != p2)
# #         return 2 * 10**10 + p1 * 10**8 + p2 * 10**6 + kicker * 10**4
# #     if len(pairs) == 1:
# #         p = pairs[0]
# #         kickers = sorted([r for r in ranks if r != p], reverse=True)[:3]
# #         return 1 * 10**10 + p * 10**8 + kickers[0] * 10**6 + kickers[1] * 10**4 + kickers[2] * 10**2

# #     top5 = sorted(ranks, reverse=True)[:5]
# #     return 0 * 10**10 + top5[0] * 10**8 + top5[1] * 10**6 + top5[2] * 10**4 + top5[3] * 10**2 + top5[4]

# # def evaluate_hand(cards: List[int]) -> int:
# #     n = len(cards)
# #     if n == 7:
# #         return evaluate_7card_direct(cards)
# #     elif n == 5:
# #         return evaluate_5card(cards)
# #     elif n == 6:
# #         best = -1
# #         for c in COMBS_6_5:
# #             s = evaluate_5card([cards[c[0]], cards[c[1]], cards[c[2]], cards[c[3]], cards[c[4]]])
# #             if s > best:
# #                 best = s
# #         return best
# #     raise ValueError(f"Invalid card count for evaluation: {n}")

# # def analyze_board_texture(board: List[int]) -> TextureProfile:
# #     if not board:
# #         return TextureProfile(
# #             high_rank=-1, is_paired=False, is_monotone=False, is_two_tone=False,
# #             is_rainbow=False, connectivity=0.0, wetness_score=0.0, elasticity_factor=0.0,
# #             favors_aggressor=False, favors_caller=False, turn_completes_draw=False,
# #             river_pairs_board=False, runout_dynamic_shift=0.0, is_scare_card=False,
# #             is_brick_runout=True
# #         )

# #     ranks = [c >> 2 for c in board]
# #     suits = [c & 3 for c in board]
# #     high_rank = max(ranks)
# #     is_paired = (len(set(ranks)) < len(ranks))
# #     suit_counts = [suits.count(s) for s in range(4)]
# #     max_suit = max(suit_counts)
# #     is_monotone = (max_suit >= 3)
# #     is_two_tone = (max_suit == 2 and len(board) == 3)
# #     is_rainbow = (max_suit <= 1 and len(board) == 3)

# #     unique_ranks = sorted(set(ranks))
# #     connectivity = 0.0
# #     if len(unique_ranks) >= 2:
# #         gaps = [unique_ranks[i+1] - unique_ranks[i] for i in range(len(unique_ranks)-1)]
# #         close_gaps = sum(1 for g in gaps if g <= 2)
# #         connectivity = min(1.0, close_gaps / float(len(unique_ranks)-1))

# #     wetness = 0.0
# #     if is_monotone:
# #         wetness += 0.50
# #     elif is_two_tone:
# #         wetness += 0.25
# #     wetness += connectivity * 0.40
# #     if not is_paired:
# #         wetness += 0.10
# #     wetness_score = min(1.0, wetness)

# #     elasticity = (connectivity * 0.45) + (0.40 if is_monotone else (0.20 if is_two_tone else 0.05))
# #     if is_paired:
# #         elasticity *= 0.60
# #     elasticity_factor = min(1.0, max(0.05, elasticity))

# #     favors_aggressor = (high_rank >= 10 and wetness_score <= 0.45)
# #     favors_caller = (high_rank <= 9 and connectivity >= 0.50)

# #     turn_completes_draw = False
# #     river_pairs_board = False
# #     runout_dynamic_shift = 0.0
# #     is_scare_card = False
# #     is_brick_runout = True

# #     if len(board) >= 4:
# #         flop_suits = [c & 3 for c in board[:3]]
# #         turn_suit = board[3] & 3
# #         if flop_suits.count(turn_suit) >= 2:
# #             turn_completes_draw = True
# #             is_scare_card = True
# #             is_brick_runout = False

# #         turn_rank = board[3] >> 2
# #         flop_high = max(c >> 2 for c in board[:3])
# #         if turn_rank >= 11 and turn_rank > flop_high:
# #             is_scare_card = True
# #             is_brick_runout = False

# #         runout_dynamic_shift = abs(wetness_score - 0.40)

# #     if len(board) == 5:
# #         river_rank = board[4] >> 2
# #         river_suit = board[4] & 3
# #         board_ranks_prev = [c >> 2 for c in board[:4]]
# #         if river_rank in board_ranks_prev:
# #             river_pairs_board = True

# #         turn_suits = [c & 3 for c in board[:4]]
# #         if turn_suits.count(river_suit) >= 2:
# #             is_scare_card = True
# #             is_brick_runout = False
# #         elif river_rank >= 11 and river_rank > max(board_ranks_prev):
# #             is_scare_card = True
# #             is_brick_runout = False

# #         b_uniq = sorted(set(ranks))
# #         for i in range(len(b_uniq) - 3):
# #             if b_uniq[i+3] - b_uniq[i] <= 4:
# #                 is_scare_card = True
# #                 is_brick_runout = False
# #                 break

# #     return TextureProfile(
# #         high_rank=high_rank, is_paired=is_paired, is_monotone=is_monotone,
# #         is_two_tone=is_two_tone, is_rainbow=is_rainbow, connectivity=connectivity,
# #         wetness_score=wetness_score, elasticity_factor=elasticity_factor,
# #         favors_aggressor=favors_aggressor, favors_caller=favors_caller,
# #         turn_completes_draw=turn_completes_draw, river_pairs_board=river_pairs_board,
# #         runout_dynamic_shift=runout_dynamic_shift, is_scare_card=is_scare_card,
# #         is_brick_runout=is_brick_runout
# #     )

# # def analyze_blockers(hole_cards: List[int], board: List[int]) -> BlockerProfile:
# #     if not board or not hole_cards or len(hole_cards) < 2:
# #         return BlockerProfile(False, False, False, False, 0.0)
# #     h_ranks = [c >> 2 for c in hole_cards]
# #     h_suits = [c & 3 for c in hole_cards]
# #     b_ranks = [c >> 2 for c in board]
# #     b_suits = [c & 3 for c in board]

# #     board_suit_counts = [b_suits.count(s) for s in range(4)]
# #     dominant_suit = -1
# #     for s in range(4):
# #         if board_suit_counts[s] >= 3:
# #             dominant_suit = s
# #             break
# #         elif board_suit_counts[s] == 2 and len(board) <= 4:
# #             dominant_suit = s

# #     has_nut_flush_blocker = False
# #     has_second_nut_blocker = False
# #     if dominant_suit != -1:
# #         board_ranks_of_suit = [b_ranks[j] for j in range(len(board)) if b_suits[j] == dominant_suit]
# #         avail_missing = sorted([r for r in range(13) if r not in board_ranks_of_suit], reverse=True)
# #         top_missing = avail_missing[0] if len(avail_missing) > 0 else 12
# #         second_missing = avail_missing[1] if len(avail_missing) > 1 else top_missing

# #         for i in range(2):
# #             if h_suits[i] == dominant_suit:
# #                 if h_ranks[i] == top_missing:
# #                     has_nut_flush_blocker = True
# #                 elif h_ranks[i] == second_missing:
# #                     has_second_nut_blocker = True

# #     unblocks_busted_draws = (dominant_suit != -1 and dominant_suit not in h_suits and len(board) == 5 and board_suit_counts[dominant_suit] >= 3)
# #     max_b = max(b_ranks)
# #     blocks_top_pair = (max_b in h_ranks)

# #     blocker_score = 0.0
# #     if has_nut_flush_blocker:
# #         blocker_score += 0.50
# #     if unblocks_busted_draws:
# #         blocker_score += 0.35
# #     if blocks_top_pair:
# #         blocker_score += 0.25

# #     return BlockerProfile(
# #         has_nut_flush_blocker=has_nut_flush_blocker,
# #         has_second_nut_blocker=has_second_nut_blocker,
# #         unblocks_busted_draws=unblocks_busted_draws,
# #         blocks_top_pair=blocks_top_pair,
# #         blocker_score=min(1.0, blocker_score)
# #     )

# # def categorize_hand_bucket(hole_cards: List[int], board: List[int]) -> HandBucket:
# #     """
# #     Categorizes hand bucket with strict Shared-Board vs Personal Holdings discrimination,
# #     correct poker hand hierarchy, draw recognition, and zero hallucinations.
# #     """
# #     if not hole_cards or len(hole_cards) < 2:
# #         return HandBucket(BUCKET_TRASH, 0.0, False, False)

# #     r0, r1 = hole_cards[0] >> 2, hole_cards[1] >> 2
# #     s0, s1 = hole_cards[0] & 3, hole_cards[1] & 3
# #     is_pocket_pair = (r0 == r1)

# #     if not board:
# #         high = max(r0, r1)
# #         score = (high / 12.0) * 0.5 + (0.5 if is_pocket_pair else 0.0)
# #         return HandBucket(BUCKET_STRONG_VALUE if (is_pocket_pair and high >= 9) else BUCKET_MARGINAL_MADE, score, False, False)

# #     eval_score = evaluate_hand(hole_cards + board)
# #     cat = eval_score // (10**10)
# #     b_ranks = [c >> 2 for c in board]
# #     max_b = max(b_ranks)
# #     all_ranks_sorted = sorted(set(b_ranks), reverse=True)

# #     cat_b = 0
# #     score_b = 0
# #     is_playing_board = False
# #     if len(board) == 5:
# #         score_b = evaluate_5card(board)
# #         cat_b = score_b // (10**10)
# #         is_playing_board = (eval_score == score_b)

# #     # 1. DRAWS: On Flop & Turn (len(board) < 5)
# #     flush_draw = False
# #     nut_flush_draw = False
# #     combo_draw = False
# #     oesd = False
# #     gutshot = False

# #     if len(board) < 5:
# #         all_suits = [c & 3 for c in (hole_cards + board)]
# #         for s in range(4):
# #             if all_suits.count(s) >= 4:
# #                 hero_has_suit = (s0 == s or s1 == s)
# #                 if hero_has_suit:
# #                     flush_draw = True
# #                     board_ranks_of_suit = [c >> 2 for c in board if (c & 3) == s]
# #                     missing_ranks = [r for r in range(13) if r not in board_ranks_of_suit]
# #                     top_missing = max(missing_ranks) if missing_ranks else 12
# #                     hero_suit_ranks = [c >> 2 for c in hole_cards if (c & 3) == s]
# #                     if top_missing in hero_suit_ranks:
# #                         nut_flush_draw = True

# #         cards = hole_cards + board
# #         rank_mask = 0
# #         hero_mask = 0
# #         for c in cards:
# #             r = c >> 2
# #             rank_mask |= (1 << (r + 1))
# #             if r == 12: rank_mask |= 1
# #         for c in hole_cards:
# #             r = c >> 2
# #             hero_mask |= (1 << (r + 1))
# #             if r == 12: hero_mask |= 1

# #         outs = set()
# #         for needed_rank in range(13):
# #             test_mask = rank_mask | (1 << (needed_rank + 1))
# #             if needed_rank == 12: test_mask |= 1
# #             for sh in range(10):
# #                 if ((test_mask >> sh) & 0x1F) == 0x1F:
# #                     straight_window = 0x1F << sh
# #                     if (straight_window & hero_mask) != 0:
# #                         outs.add(needed_rank)
# #                         break

# #         card_ranks = set(c >> 2 for c in cards)
# #         real_outs = outs - card_ranks
# #         num_ranks = len(real_outs)

# #         oesd = (num_ranks >= 2)
# #         gutshot = (num_ranks == 1)
# #         combo_draw = (flush_draw and (oesd or gutshot))

# #     # 2. SHARED BOARD HANDS (when hero does NOT improve the board's hand at river)
# #     if is_playing_board:
# #         if cat_b == 6:
# #             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.25, False, False)
# #         if cat_b == 5:
# #             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.25, False, False)
# #         if cat_b == 4:
# #             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.30, False, False)
# #         if cat_b == 7:
# #             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.20, False, False)

# #     # 3. STRAIGHT FLUSH (cat == 8)
# #     if cat == 8:
# #         return HandBucket(BUCKET_SUPER_NUTS, 0.99, nut_flush_draw, combo_draw)

# #     # 4. FOUR OF A KIND / QUADS (cat == 7)
# #     if cat == 7:
# #         if cat_b == 7 and is_playing_board:
# #             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.20, False, False)
# #         return HandBucket(BUCKET_SUPER_NUTS, 0.98, nut_flush_draw, combo_draw)

# #     # 5. FULL HOUSE (cat == 6)
# #     if cat == 6:
# #         if cat_b == 6 and is_playing_board:
# #             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.25, False, False)
# #         score = 0.94 if (r0 == max_b or r1 == max_b or (is_pocket_pair and r0 > min(b_ranks))) else 0.90
# #         return HandBucket(BUCKET_SUPER_NUTS, score, nut_flush_draw, combo_draw)

# #     # 6. FLUSH (cat == 5)
# #     if cat == 5:
# #         if cat_b == 5 and is_playing_board:
# #             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.25, False, False)

# #         flush_suit = Counter([c & 3 for c in (hole_cards + board)]).most_common(1)[0][0]
# #         hero_fl_ranks = [c >> 2 for c in hole_cards if (c & 3) == flush_suit]
# #         board_fl_ranks = [c >> 2 for c in board if (c & 3) == flush_suit]
        
# #         avail_missing = sorted([r for r in range(13) if r not in board_fl_ranks], reverse=True)
# #         top_fl_rank = avail_missing[0] if len(avail_missing) > 0 else 12
# #         second_fl_rank = avail_missing[1] if len(avail_missing) > 1 else top_fl_rank

# #         hero_max_fl = max(hero_fl_ranks) if hero_fl_ranks else 0

# #         if hero_max_fl == top_fl_rank:
# #             score = 0.96
# #             return HandBucket(BUCKET_SUPER_NUTS, score, nut_flush_draw, combo_draw)
# #         elif hero_max_fl == second_fl_rank:
# #             score = 0.92
# #             return HandBucket(BUCKET_SUPER_NUTS, score, nut_flush_draw, combo_draw)
# #         elif hero_max_fl >= 9:
# #             score = 0.84 + (hero_max_fl / 12.0) * 0.04
# #             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
# #         else:
# #             score = 0.78 + (hero_max_fl / 12.0) * 0.04
# #             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)

# #     # 7. STRAIGHT (cat == 4)
# #     if cat == 4:
# #         if cat_b == 4 and is_playing_board:
# #             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.30, False, False)
# #         straight_high = (eval_score % 10**10)
# #         b_counts = Counter(b_ranks)
# #         b_paired = any(count >= 2 for count in b_counts.values())
# #         if b_paired:
# #             score = 0.80 + (straight_high / 12.0) * 0.05
# #             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
# #         else:
# #             score = 0.88 + (straight_high / 12.0) * 0.06
# #             cat_name = BUCKET_SUPER_NUTS if straight_high >= 10 else BUCKET_STRONG_VALUE
# #             return HandBucket(cat_name, score, nut_flush_draw, combo_draw)

# #     # 8. THREE OF A KIND (cat == 3)
# #     if cat == 3:
# #         b_counts = Counter(b_ranks)
# #         if any(count >= 3 for count in b_counts.values()):
# #             high_k = max(r0, r1)
# #             score = 0.35 + (high_k / 12.0) * 0.20
# #             return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
# #         elif is_pocket_pair:
# #             score = 0.88 + (r0 / 12.0) * 0.05
# #             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
# #         else:
# #             paired_rank = r0 if r0 in b_ranks else r1
# #             kicker = r1 if paired_rank == r0 else r0
# #             score = 0.80 + (kicker / 12.0) * 0.06
# #             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)

# #     # 9. TWO PAIR (cat == 2)
# #     if cat == 2:
# #         b_counts = Counter(b_ranks)
# #         board_pair_count = sum(1 for count in b_counts.values() if count >= 2)
# #         if board_pair_count >= 2:
# #             high_k = max(r0, r1)
# #             if is_pocket_pair and r0 > min([r for r, c in b_counts.items() if c >= 2]):
# #                 return HandBucket(BUCKET_STRONG_VALUE, 0.75, nut_flush_draw, combo_draw)
# #             score = 0.30 + (high_k / 12.0) * 0.20
# #             return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
# #         elif board_pair_count == 1:
# #             paired_rank = r0 if r0 in b_ranks else r1
# #             kicker = r1 if paired_rank == r0 else r0
# #             if is_pocket_pair:
# #                 score = 0.82 if r0 > max_b else (0.72 + (r0 / 12.0) * 0.05)
# #                 return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
# #             score = 0.74 + (kicker / 12.0) * 0.04
# #             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
# #         else:
# #             high_pair = max(r0, r1)
# #             score = 0.80 + (high_pair / 12.0) * 0.04
# #             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)

# #     # 10. ONE PAIR (cat == 1)
# #     if cat == 1:
# #         if len(board) < 5 and flush_draw:
# #             return HandBucket(BUCKET_STRONG_VALUE, 0.82, nut_flush_draw, True)

# #         if is_pocket_pair:
# #             higher_board = sum(1 for br in all_ranks_sorted if br > r0)
# #             if higher_board == 0:
# #                 score = 0.82 + (r0 - max_b) * 0.02
# #                 return HandBucket(BUCKET_STRONG_VALUE, min(0.88, score), nut_flush_draw, combo_draw)
# #             elif higher_board == 1:
# #                 return HandBucket(BUCKET_STRONG_VALUE, 0.72, nut_flush_draw, combo_draw)
# #             elif higher_board == 2:
# #                 return HandBucket(BUCKET_MARGINAL_MADE, 0.58, nut_flush_draw, combo_draw)
# #             else:
# #                 return HandBucket(BUCKET_MARGINAL_MADE, 0.45, nut_flush_draw, combo_draw)
# #         else:
# #             pair_rank = r0 if r0 in b_ranks else r1
# #             kicker_rank = r1 if pair_rank == r0 else r0

# #             if pair_rank == max_b:
# #                 if kicker_rank >= 8:
# #                     score = 0.72 + (kicker_rank / 12.0) * 0.06
# #                     return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
# #                 else:
# #                     score = 0.62 + (kicker_rank / 12.0) * 0.05
# #                     return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
# #             elif len(all_ranks_sorted) >= 2 and pair_rank == all_ranks_sorted[1]:
# #                 score = 0.52 + (kicker_rank / 12.0) * 0.04
# #                 return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
# #             elif len(all_ranks_sorted) >= 3 and pair_rank == all_ranks_sorted[2]:
# #                 score = 0.44 + (kicker_rank / 12.0) * 0.03
# #                 return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
# #             else:
# #                 score = 0.36 + (kicker_rank / 12.0) * 0.03
# #                 return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)

# #     # 11. UNMADE HANDS & DRAWS (Flop/Turn)
# #     if combo_draw:
# #         return HandBucket(BUCKET_COMBO_DRAW, 0.65, nut_flush_draw, combo_draw)
# #     if flush_draw or oesd:
# #         score = 0.52 if nut_flush_draw else 0.45
# #         return HandBucket(BUCKET_STRONG_DRAW, score, nut_flush_draw, combo_draw)
# #     if gutshot:
# #         return HandBucket(BUCKET_WEAK_DRAW, 0.32, nut_flush_draw, combo_draw)

# #     has_high_blocker = (r0 >= 11 or r1 >= 11)
# #     if has_high_blocker:
# #         return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.20, nut_flush_draw, combo_draw)
# #     return HandBucket(BUCKET_TRASH, 0.08, False, False)

# # def compute_geometric_size(pot: int, eff_stack: int, streets_remaining: int) -> int:
# #     if streets_remaining <= 0 or pot <= 0 or eff_stack <= 0:
# #         return eff_stack
# #     ratio = 1.0 + (2.0 * eff_stack) / float(pot)
# #     f = (math.pow(ratio, 1.0 / float(streets_remaining)) - 1.0) / 2.0
# #     f = max(0.20, min(3.0, f))
# #     target_bet = int(pot * f)
# #     return max(100, min(eff_stack, target_bet))

# # def get_position_name(seat: int, button: int, num_players: int = 6) -> str:
# #     if num_players == 2:
# #         return "BTN/SB" if seat == button else "BB"
# #     offset = (seat - button) % num_players
# #     if offset == 0:
# #         return "BTN"
# #     if offset == 1:
# #         return "SB"
# #     if offset == 2:
# #         return "BB"
# #     if num_players == 6:
# #         mapping = {3: "UTG", 4: "MP", 5: "CO"}
# #         return mapping.get(offset, "MP")
# #     if num_players == 9:
# #         mapping = {3: "UTG", 4: "UTG+1", 5: "MP1", 6: "MP2", 7: "HJ", 8: "CO"}
# #         return mapping.get(offset, "MP")
# #     return f"MP{max(0, offset - 3)}"

# # def refund_uncalled_bets(investments: List[int], folded: List[bool]) -> Tuple[List[int], List[int]]:
# #     num_players = len(investments)
# #     refunds = [0] * num_players
# #     adj = investments[:]
# #     live = [i for i in range(num_players) if not folded[i]]

# #     if len(live) <= 1:
# #         if len(live) == 1:
# #             winner = live[0]
# #             other_bets = [adj[j] for j in range(num_players) if j != winner]
# #             max_other = max(other_bets) if other_bets else 0
# #             if adj[winner] > max_other:
# #                 excess = adj[winner] - max_other
# #                 refunds[winner] = excess
# #                 adj[winner] -= excess
# #         return refunds, adj

# #     for i in live:
# #         other_bets = [adj[j] for j in range(num_players) if j != i]
# #         max_other = max(other_bets) if other_bets else 0
# #         if adj[i] > max_other:
# #             excess = adj[i] - max_other
# #             refunds[i] += excess
# #             adj[i] -= excess

# #     return refunds, adj

# # def calculate_side_pots(investments: List[int], folded: List[bool]) -> List[Tuple[int, List[int]]]:
# #     num_players = len(investments)
# #     unique_levels = sorted(list(set(inv for inv in investments if inv > 0)))
# #     pots: List[Tuple[int, List[int]]] = []
# #     prev_level = 0
# #     orphan_dead_money = 0

# #     for level in unique_levels:
# #         tier_slice = level - prev_level
# #         tier_amount = 0
# #         eligible = []
# #         for i in range(num_players):
# #             if investments[i] >= level:
# #                 tier_amount += tier_slice
# #                 if not folded[i]:
# #                     eligible.append(i)
# #             elif investments[i] > prev_level:
# #                 tier_amount += (investments[i] - prev_level)

# #         if len(eligible) > 0:
# #             pots.append((tier_amount + orphan_dead_money, eligible))
# #             orphan_dead_money = 0
# #         else:
# #             orphan_dead_money += tier_amount
# #         prev_level = level

# #     if orphan_dead_money > 0 and len(pots) > 0:
# #         pots[-1] = (pots[-1][0] + orphan_dead_money, pots[-1][1])

# #     return pots

# # def resolve_pots_and_payouts(pots: List[Tuple[int, List[int]]], scores: List[int], button: int, num_players: int) -> List[int]:
# #     payouts = [0] * num_players
# #     for amount, eligible in pots:
# #         best_score = max(scores[i] for i in eligible)
# #         winners = [i for i in eligible if scores[i] == best_score]
# #         share = amount // len(winners)
# #         rem = amount % len(winners)
# #         for w in winners:
# #             payouts[w] += share
# #         if rem > 0:
# #             sorted_winners = sorted(winners, key=lambda p: (p - (button + 1)) % num_players)
# #             for i in range(rem):
# #                 payouts[sorted_winners[i]] += 1
# #     return payouts

# # def play_betting_round(street_idx: int,
# #                         button: int,
# #                         stacks: List[int],
# #                         street_bets: List[int],
# #                         total_bets: List[int],
# #                         folded: List[bool],
# #                         all_in: List[bool],
# #                         hole_cards: List[List[int]],
# #                         board: List[int],
# #                         strategies: List[BaseStrategy],
# #                         telemetry: Dict,
# #                         current_high_bet: int,
# #                         min_raise_diff: int,
# #                         last_aggressor: int,
# #                         preflop_pot_type: str,
# #                         street_action_history: Dict[int, List[Tuple[int, str, int]]]) -> Tuple[int, int, int]:
# #     num_players = len(stacks)
# #     if sum(not f for f in folded) <= 1:
# #         return current_high_bet, min_raise_diff, last_aggressor

# #     start_seat = button if (street_idx == STREET_PREFLOP and num_players == 2) else (
# #         (button + 3) % num_players if (street_idx == STREET_PREFLOP and num_players > 2) else (button + 1) % num_players
# #     )

# #     acted_this_round = [False] * num_players
# #     current_seat = start_seat
# #     raise_count = 0
# #     max_steps = 60
# #     step = 0
# #     texture = analyze_board_texture(board)

# #     while step < max_steps:
# #         step += 1
# #         live_count = sum(not folded[i] for i in range(num_players))
# #         if live_count <= 1:
# #             break

# #         eligible = [i for i in range(num_players) if not folded[i] and not all_in[i]]
# #         if len(eligible) == 0:
# #             break
# #         if len(eligible) == 1:
# #             lone_seat = eligible[0]
# #             if acted_this_round[lone_seat] and street_bets[lone_seat] == current_high_bet:
# #                 break

# #         round_settled = True
# #         for i in range(num_players):
# #             if not folded[i] and not all_in[i]:
# #                 if not acted_this_round[i] or street_bets[i] < current_high_bet:
# #                     round_settled = False
# #                     break
# #         if round_settled:
# #             break

# #         if folded[current_seat] or all_in[current_seat]:
# #             current_seat = (current_seat + 1) % num_players
# #             continue

# #         seat = current_seat
# #         to_call = max(0, current_high_bet - street_bets[seat])
# #         cur_pot = sum(total_bets)

# #         pot_before = cur_pot - to_call
# #         pot_odds = to_call / float(cur_pot + to_call) if (cur_pot + to_call) > 0 else 0.0
# #         alpha = to_call / float(cur_pot) if cur_pot > 0 else 0.33
# #         mdf = pot_before / float(cur_pot) if cur_pot > 0 else 1.0

# #         live_indices = [i for i in range(num_players) if not folded[i]]
# #         other_active_stacks = [stacks[j] for j in live_indices if j != seat]
# #         eff_stack = min(stacks[seat], max(other_active_stacks) if other_active_stacks else stacks[seat])
# #         spr = eff_stack / float(cur_pot) if cur_pot > 0 else 99.0
# #         min_raise_amount = current_high_bet + max(min_raise_diff, CONFIG_BB_AMOUNT)

# #         is_ip = (seat == max(live_indices, key=lambda x: (x - (button + 1)) % num_players))

# #         if last_aggressor == seat:
# #             hero_role = ROLE_RFI_AGGR
# #         elif street_idx == STREET_PREFLOP and to_call > 0:
# #             hero_role = ROLE_DEFENDER
# #         elif is_ip:
# #             hero_role = ROLE_CALLER_IP
# #         else:
# #             hero_role = ROLE_CALLER_OOP

# #         if street_idx == STREET_PREFLOP:
# #             if raise_count == 0 and current_high_bet <= CONFIG_BB_AMOUNT:
# #                 facing_action = STATE_CHECKED_TO if to_call == 0 else STATE_UNOPENED
# #             elif raise_count == 1:
# #                 facing_action = STATE_FACING_BET
# #             else:
# #                 facing_action = STATE_FACING_RAISE
# #         else:
# #             if to_call == 0:
# #                 facing_action = STATE_CHECKED_TO
# #             elif raise_count > 1 or current_high_bet > min_raise_diff:
# #                 facing_action = STATE_FACING_RAISE
# #             else:
# #                 facing_action = STATE_FACING_BET

# #         blockers = analyze_blockers(hole_cards[seat], board)
# #         bucket = categorize_hand_bucket(hole_cards[seat], board)
# #         streets_left = max(1, 4 - street_idx)
# #         geom_size = compute_geometric_size(cur_pot, eff_stack, streets_left) + street_bets[seat]

# #         sizes = ContinuousSizing(
# #             pot=cur_pot,
# #             effective_stack=eff_stack,
# #             current_high_bet=current_high_bet,
# #             player_street_bet=street_bets[seat],
# #             min_raise_amount=min_raise_amount,
# #             geometric_stack_off=geom_size
# #         )

# #         can = hand_to_canonical(hole_cards[seat][0], hole_cards[seat][1])
# #         can_idx = HAND_TO_IDX_169.get(can, 0)

# #         prev_line = LINE_NONE
# #         aggressor_seat = last_aggressor if (to_call > 0 and last_aggressor != seat) else seat

# #         if street_idx == STREET_TURN:
# #             flop_actions = street_action_history.get(STREET_FLOP, [])
# #             aggr_flop = [act for s_id, act, _ in flop_actions if s_id == aggressor_seat]
# #             if any("RAISE" in a for a in aggr_flop):
# #                 prev_line = LINE_SINGLE_BARREL
# #             elif any("CHECK" in a for a in aggr_flop):
# #                 prev_line = LINE_CHECK
# #         elif street_idx == STREET_RIVER:
# #             turn_actions = street_action_history.get(STREET_TURN, [])
# #             flop_actions = street_action_history.get(STREET_FLOP, [])
# #             aggr_turn = [act for s_id, act, _ in turn_actions if s_id == aggressor_seat]
# #             aggr_flop = [act for s_id, act, _ in flop_actions if s_id == aggressor_seat]
# #             if any("RAISE" in a for a in aggr_turn) and any("RAISE" in a for a in aggr_flop):
# #                 prev_line = LINE_DOUBLE_BARREL
# #             elif any("RAISE" in a for a in aggr_turn):
# #                 prev_line = LINE_SINGLE_BARREL
# #             else:
# #                 prev_line = LINE_CHECK

# #         facing_bet_fraction = float(to_call) / max(1.0, float(cur_pot))

# #         ctx = GameContext(
# #             seat=seat,
# #             position_name=get_position_name(seat, button, num_players),
# #             is_in_position=is_ip,
# #             hole_cards=hole_cards[seat],
# #             board=board,
# #             street=street_idx,
# #             street_name=STREET_NAMES[street_idx],
# #             pot=cur_pot,
# #             to_call=to_call,
# #             pot_odds=pot_odds,
# #             alpha=alpha,
# #             mdf=mdf,
# #             spr=spr,
# #             num_active_players=len(live_indices),
# #             preflop_pot_type=preflop_pot_type,
# #             hero_role=hero_role,
# #             facing_action=facing_action,
# #             texture=texture,
# #             blockers=blockers,
# #             bucket=bucket,
# #             sizes=sizes,
# #             canonical_hand=can,
# #             canonical_idx=can_idx,
# #             previous_street_action=prev_line,
# #             facing_bet_fraction=facing_bet_fraction,
# #             table_size=num_players,
# #             street_action_history=street_action_history
# #         )

# #         action = strategies[seat].act(ctx)
# #         acted_this_round[seat] = True

# #         if action.action_type == ACTION_RAISE and raise_count >= CONFIG_MAX_RAISES_PER_ROUND:
# #             action = Action(ACTION_CALL)

# #         if street_idx not in street_action_history:
# #             street_action_history[street_idx] = []

# #         if action.action_type == ACTION_FOLD:
# #             if to_call > 0:
# #                 folded[seat] = True
# #                 street_action_history[street_idx].append((seat, "FOLD", 0))
# #             else:
# #                 street_action_history[street_idx].append((seat, "CHECK", 0))
# #         elif action.action_type == ACTION_CHECK:
# #             if to_call > 0:
# #                 folded[seat] = True
# #                 street_action_history[street_idx].append((seat, "FOLD", 0))
# #             else:
# #                 street_action_history[street_idx].append((seat, "CHECK", 0))
# #         elif action.action_type == ACTION_CALL:
# #             call_cost = min(to_call, stacks[seat])
# #             stacks[seat] -= call_cost
# #             street_bets[seat] += call_cost
# #             total_bets[seat] += call_cost
# #             if stacks[seat] == 0:
# #                 all_in[seat] = True
# #             if street_idx == STREET_PREFLOP and call_cost > 0:
# #                 telemetry[seat]['vpip'] = True
# #             street_action_history[street_idx].append((seat, "CALL", call_cost))
# #         elif action.action_type == ACTION_RAISE:
# #             target = max(action.amount, min_raise_amount)
# #             additional = target - street_bets[seat]
# #             if additional >= stacks[seat]:
# #                 raise_amount = stacks[seat]
# #                 stacks[seat] = 0
# #                 all_in[seat] = True
# #                 new_street_bet = street_bets[seat] + raise_amount
# #                 if new_street_bet > current_high_bet:
# #                     raise_diff = new_street_bet - current_high_bet
# #                     if raise_diff >= min_raise_diff:
# #                         min_raise_diff = raise_diff
# #                         raise_count += 1
# #                     current_high_bet = new_street_bet
# #                     last_aggressor = seat
# #                 street_bets[seat] = new_street_bet
# #                 total_bets[seat] += raise_amount
# #                 street_action_history[street_idx].append((seat, "RAISE_ALLIN", new_street_bet))
# #             else:
# #                 raise_count += 1
# #                 stacks[seat] -= additional
# #                 new_street_bet = street_bets[seat] + additional
# #                 raise_diff = new_street_bet - current_high_bet
# #                 if raise_diff > min_raise_diff:
# #                     min_raise_diff = raise_diff
# #                 current_high_bet = new_street_bet
# #                 street_bets[seat] = new_street_bet
# #                 total_bets[seat] += additional
# #                 last_aggressor = seat
# #                 street_action_history[street_idx].append((seat, "RAISE", new_street_bet))

# #             if street_idx == STREET_PREFLOP:
# #                 telemetry[seat]['vpip'] = True
# #                 telemetry[seat]['pfr'] = True

# #         current_seat = (current_seat + 1) % num_players

# #     return current_high_bet, min_raise_diff, last_aggressor

# # def play_single_hand(strategies: List[BaseStrategy], stacks: List[int], button: int, num_players: Optional[int] = None, deck_seed: Optional[int] = None) -> Tuple[List[int], List[Dict]]:
# #     if deck_seed is not None:
# #         random.seed(deck_seed)
# #     if num_players is None:
# #         num_players = len(strategies)

# #     deck = list(range(52))
# #     random.shuffle(deck)
# #     initial_stacks = stacks[:]

# #     if num_players == 2:
# #         SB_SEAT = button
# #         BB_SEAT = (button + 1) % 2
# #     else:
# #         SB_SEAT = (button + 1) % num_players
# #         BB_SEAT = (button + 2) % num_players

# #     street_bets = [0] * num_players
# #     total_bets = [0] * num_players
# #     folded = [False] * num_players
# #     all_in = [False] * num_players

# #     sb_post = min(CONFIG_SB_AMOUNT, stacks[SB_SEAT])
# #     stacks[SB_SEAT] -= sb_post
# #     street_bets[SB_SEAT] = sb_post
# #     total_bets[SB_SEAT] = sb_post
# #     if stacks[SB_SEAT] == 0:
# #         all_in[SB_SEAT] = True

# #     bb_post = min(CONFIG_BB_AMOUNT, stacks[BB_SEAT])
# #     stacks[BB_SEAT] -= bb_post
# #     street_bets[BB_SEAT] = bb_post
# #     total_bets[BB_SEAT] = bb_post
# #     if stacks[BB_SEAT] == 0:
# #         all_in[BB_SEAT] = True

# #     hole_cards = [[deck[i*2], deck[i*2 + 1]] for i in range(num_players)]
# #     deck_idx = num_players * 2
# #     telemetry = [{'vpip': False, 'pfr': False, 'wtsd': False, 'wsd': False} for _ in range(num_players)]

# #     board: List[int] = []
# #     current_high_bet = max(sb_post, bb_post)
# #     min_raise_diff = CONFIG_BB_AMOUNT
# #     last_aggressor = BB_SEAT
# #     pot_type = POT_TYPE_SRP
# #     street_action_history: Dict[int, List[Tuple[int, str, int]]] = {}

# #     current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# #         STREET_PREFLOP, button, stacks, street_bets, total_bets, folded, all_in,
# #         hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# #         last_aggressor, pot_type, street_action_history
# #     )

# #     preflop_actions = street_action_history.get(STREET_PREFLOP, [])
# #     raise_count = sum(1 for _, act, _ in preflop_actions if "RAISE" in act)
# #     if raise_count >= 3 or current_high_bet > CONFIG_BB_AMOUNT * 10:
# #         pot_type = POT_TYPE_4BET
# #     elif raise_count >= 2 or current_high_bet >= CONFIG_BB_AMOUNT * 6:
# #         pot_type = POT_TYPE_3BET
# #     else:
# #         pot_type = POT_TYPE_SRP

# #     if sum(not f for f in folded) > 1:
# #         board += [deck[deck_idx], deck[deck_idx+1], deck[deck_idx+2]]
# #         deck_idx += 3
# #         street_bets = [0] * num_players
# #         current_high_bet = 0
# #         min_raise_diff = CONFIG_BB_AMOUNT
# #         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# #             STREET_FLOP, button, stacks, street_bets, total_bets, folded, all_in,
# #             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# #             last_aggressor, pot_type, street_action_history
# #         )

# #     if sum(not f for f in folded) > 1:
# #         board += [deck[deck_idx]]
# #         deck_idx += 1
# #         street_bets = [0] * num_players
# #         current_high_bet = 0
# #         min_raise_diff = CONFIG_BB_AMOUNT
# #         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# #             STREET_TURN, button, stacks, street_bets, total_bets, folded, all_in,
# #             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# #             last_aggressor, pot_type, street_action_history
# #         )

# #     if sum(not f for f in folded) > 1:
# #         board += [deck[deck_idx]]
# #         deck_idx += 1
# #         street_bets = [0] * num_players
# #         current_high_bet = 0
# #         min_raise_diff = CONFIG_BB_AMOUNT
# #         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
# #             STREET_RIVER, button, stacks, street_bets, total_bets, folded, all_in,
# #             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
# #             last_aggressor, pot_type, street_action_history
# #         )

# #     refunds, adj_total_bets = refund_uncalled_bets(total_bets, folded)
# #     for i in range(num_players):
# #         stacks[i] += refunds[i]

# #     live_players = [i for i in range(num_players) if not folded[i]]
# #     if len(live_players) == 1:
# #         winner = live_players[0]
# #         stacks[winner] += sum(adj_total_bets)
# #     else:
# #         while len(board) < 5:
# #             board.append(deck[deck_idx])
# #             deck_idx += 1
# #         for i in live_players:
# #             telemetry[i]['wtsd'] = True
# #         scores = [evaluate_7card_direct(hole_cards[i] + board) if not folded[i] else -1 for i in range(num_players)]
# #         pots = calculate_side_pots(adj_total_bets, folded)
# #         payouts = resolve_pots_and_payouts(pots, scores, button, num_players)
# #         for i in range(num_players):
# #             stacks[i] += payouts[i]
# #             if payouts[i] > 0 and not folded[i]:
# #                 telemetry[i]['wsd'] = True

# #     assert sum(stacks) == sum(initial_stacks), f"Invariant violation: before={sum(initial_stacks)}, after={sum(stacks)}"
# #     return stacks, telemetry

# #!/usr/bin/env python3
# # ==============================================================================
# # POKER GAME LOGIC, EVALUATION, TEXTURES, SIDE POTS & SUBGAME STATE MACHINE
# # Rigorous board-threat topology, relative equity discounting, hole-contribution
# # filtering, and strict zero-sum conservation.
# # ==============================================================================

# import math
# import random
# from collections import Counter
# from typing import Any, Dict, List, Optional, Set, Tuple

# from constants import (
#     ACTION_CALL,
#     ACTION_CHECK,
#     ACTION_FOLD,
#     ACTION_RAISE,
#     BUCKET_AIR_WITH_BLOCKERS,
#     BUCKET_COMBO_DRAW,
#     BUCKET_MARGINAL_MADE,
#     BUCKET_STRONG_DRAW,
#     BUCKET_STRONG_VALUE,
#     BUCKET_SUPER_NUTS,
#     BUCKET_TRASH,
#     BUCKET_WEAK_DRAW,
#     CONFIG_BB_AMOUNT,
#     CONFIG_MAX_RAISES_PER_ROUND,
#     CONFIG_SB_AMOUNT,
#     CONFIG_STARTING_STACK,
#     HAND_TO_IDX_169,
#     LINE_CHECK,
#     LINE_DOUBLE_BARREL,
#     LINE_NONE,
#     LINE_SINGLE_BARREL,
#     POT_TYPE_3BET,
#     POT_TYPE_4BET,
#     POT_TYPE_SRP,
#     RANK_CHARS,
#     ROLE_CALLER_IP,
#     ROLE_CALLER_OOP,
#     ROLE_DEFENDER,
#     ROLE_RFI_AGGR,
#     STATE_CHECKED_TO,
#     STATE_FACING_BET,
#     STATE_FACING_RAISE,
#     STATE_UNOPENED,
#     STREET_FLOP,
#     STREET_NAMES,
#     STREET_PREFLOP,
#     STREET_RIVER,
#     STREET_TURN,
#     SUIT_CHARS,
#     Action,
#     BaseStrategy,
#     BlockerProfile,
#     ContinuousSizing,
#     GameContext,
#     HandBucket,
#     TextureProfile,
#     card_to_str,
#     hand_to_canonical,
#     str_to_card,
# )

# COMBS_6_5: List[Tuple[int, ...]] = [
#     (0, 1, 2, 3, 4), (0, 1, 2, 3, 5), (0, 1, 2, 4, 5),
#     (0, 1, 3, 4, 5), (0, 2, 3, 4, 5), (1, 2, 3, 4, 5)
# ]


# def evaluate_5card(cards: List[int]) -> int:
#     r0, r1, r2, r3, r4 = cards[0] >> 2, cards[1] >> 2, cards[2] >> 2, cards[3] >> 2, cards[4] >> 2
#     s0, s1, s2, s3, s4 = cards[0] & 3, cards[1] & 3, cards[2] & 3, cards[3] & 3, cards[4] & 3
#     is_flush = (s0 == s1 == s2 == s3 == s4)
#     ranks = sorted([r0, r1, r2, r3, r4], reverse=True)

#     is_straight = False
#     straight_high = -1
#     if ranks[0] - ranks[4] == 4 and len(set(ranks)) == 5:
#         is_straight = True
#         straight_high = ranks[0]
#     elif ranks == [12, 3, 2, 1, 0]:
#         is_straight = True
#         straight_high = 3  # Ace-low wheel straight (5-high)

#     if is_flush and is_straight:
#         return 8 * 10**10 + straight_high

#     counts: Dict[int, int] = {}
#     for r in ranks:
#         counts[r] = counts.get(r, 0) + 1
#     grouped = sorted(counts.items(), key=lambda x: (x[1], x[0]), reverse=True)

#     if grouped[0][1] == 4:
#         return 7 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6
#     elif grouped[0][1] == 3 and grouped[1][1] == 2:
#         return 6 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6
#     elif is_flush:
#         return 5 * 10**10 + ranks[0]*10**8 + ranks[1]*10**6 + ranks[2]*10**4 + ranks[3]*10**2 + ranks[4]
#     elif is_straight:
#         return 4 * 10**10 + straight_high
#     elif grouped[0][1] == 3:
#         return 3 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4
#     elif grouped[0][1] == 2 and grouped[1][1] == 2:
#         return 2 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4
#     elif grouped[0][1] == 2:
#         return 1 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4 + grouped[3][0] * 10**2
#     else:
#         return 0 * 10**10 + ranks[0]*10**8 + ranks[1]*10**6 + ranks[2]*10**4 + ranks[3]*10**2 + ranks[4]


# def evaluate_7card_direct(cards: List[int]) -> int:
#     ranks = [c >> 2 for c in cards]
#     suits = [c & 3 for c in cards]
#     suit_counts = [0, 0, 0, 0]
#     for s in suits:
#         suit_counts[s] += 1
#     flush_suit = -1
#     for s in range(4):
#         if suit_counts[s] >= 5:
#             flush_suit = s
#             break

#     if flush_suit != -1:
#         flush_ranks = sorted([ranks[i] for i in range(7) if suits[i] == flush_suit], reverse=True)
#         distinct_flush_ranks = sorted(set(flush_ranks), reverse=True)
#         sf_high = -1
#         if 12 in distinct_flush_ranks and 0 in distinct_flush_ranks and 1 in distinct_flush_ranks and 2 in distinct_flush_ranks and 3 in distinct_flush_ranks:
#             sf_high = 3
#         for i in range(len(distinct_flush_ranks) - 4):
#             if distinct_flush_ranks[i] - distinct_flush_ranks[i+4] == 4:
#                 if distinct_flush_ranks[i] > sf_high:
#                     sf_high = distinct_flush_ranks[i]
#                 break
#         if sf_high != -1:
#             return 8 * 10**10 + sf_high
#         return 5 * 10**10 + flush_ranks[0]*10**8 + flush_ranks[1]*10**6 + flush_ranks[2]*10**4 + flush_ranks[3]*10**2 + flush_ranks[4]

#     rank_counts = [0] * 13
#     for r in ranks:
#         rank_counts[r] += 1

#     quads = -1
#     trips: List[int] = []
#     pairs: List[int] = []
#     for r in range(12, -1, -1):
#         cnt = rank_counts[r]
#         if cnt == 4:
#             quads = r
#         elif cnt == 3:
#             trips.append(r)
#         elif cnt == 2:
#             pairs.append(r)

#     if quads != -1:
#         kicker = max(r for r in ranks if r != quads)
#         return 7 * 10**10 + quads * 10**8 + kicker * 10**6
#     if len(trips) >= 2:
#         return 6 * 10**10 + trips[0] * 10**8 + trips[1] * 10**6
#     elif len(trips) == 1 and len(pairs) >= 1:
#         return 6 * 10**10 + trips[0] * 10**8 + pairs[0] * 10**6

#     distinct_ranks = [r for r in range(12, -1, -1) if rank_counts[r] > 0]
#     straight_high = -1
#     for i in range(len(distinct_ranks) - 4):
#         if distinct_ranks[i] - distinct_ranks[i+4] == 4:
#             straight_high = distinct_ranks[i]
#             break
#     if straight_high == -1 and (12 in distinct_ranks and 0 in distinct_ranks and 1 in distinct_ranks and 2 in distinct_ranks and 3 in distinct_ranks):
#         straight_high = 3
#     if straight_high != -1:
#         return 4 * 10**10 + straight_high

#     if len(trips) == 1:
#         kickers = sorted([r for r in ranks if r != trips[0]], reverse=True)[:2]
#         return 3 * 10**10 + trips[0] * 10**8 + kickers[0] * 10**6 + kickers[1] * 10**4
#     if len(pairs) >= 2:
#         p1, p2 = pairs[0], pairs[1]
#         kicker = max(r for r in ranks if r != p1 and r != p2)
#         return 2 * 10**10 + p1 * 10**8 + p2 * 10**6 + kicker * 10**4
#     if len(pairs) == 1:
#         p = pairs[0]
#         kickers = sorted([r for r in ranks if r != p], reverse=True)[:3]
#         return 1 * 10**10 + p * 10**8 + kickers[0] * 10**6 + kickers[1] * 10**4 + kickers[2] * 10**2

#     top5 = sorted(ranks, reverse=True)[:5]
#     return 0 * 10**10 + top5[0] * 10**8 + top5[1] * 10**6 + top5[2] * 10**4 + top5[3] * 10**2 + top5[4]


# def evaluate_hand(cards: List[int]) -> int:
#     n = len(cards)
#     if n == 7:
#         return evaluate_7card_direct(cards)
#     elif n == 5:
#         return evaluate_5card(cards)
#     elif n == 6:
#         best = -1
#         for c in COMBS_6_5:
#             s = evaluate_5card([cards[c[0]], cards[c[1]], cards[c[2]], cards[c[3]], cards[c[4]]])
#             if s > best:
#                 best = s
#         return best
#     raise ValueError(f"Invalid card count for evaluation: {n}")


# def analyze_board_texture(board: List[int]) -> TextureProfile:
#     if not board:
#         return TextureProfile()

#     ranks = [c >> 2 for c in board]
#     suits = [c & 3 for c in board]
#     high_rank = max(ranks)

#     b_counts = Counter(ranks)
#     pair_counts = sum(1 for cnt in b_counts.values() if cnt == 2)
#     is_trips = any(cnt >= 3 for cnt in b_counts.values())
#     is_two_pair = (pair_counts >= 2)
#     is_paired = (pair_counts >= 1 or is_trips)

#     suit_counts = Counter(suits)
#     max_suit_count = max(suit_counts.values()) if suit_counts else 0
#     dominant_suit = suit_counts.most_common(1)[0][0] if suit_counts else -1

#     is_five_flush = (max_suit_count >= 5)
#     is_four_flush = (max_suit_count == 4)
#     is_monotone = (max_suit_count >= 3 and len(board) == 3)
#     is_two_tone = (max_suit_count == 2 and len(board) == 3)
#     is_rainbow = (max_suit_count <= 1 and len(board) == 3)

#     unique_ranks = sorted(set(ranks))
#     connectivity = 0.0
#     if len(unique_ranks) >= 2:
#         gaps = [unique_ranks[i+1] - unique_ranks[i] for i in range(len(unique_ranks)-1)]
#         close_gaps = sum(1 for g in gaps if g <= 2)
#         connectivity = min(1.0, close_gaps / float(len(unique_ranks)-1))

#     # 4-Straight Detection on Board
#     is_four_straight = False
#     straight_high = -1
#     if len(unique_ranks) >= 4:
#         board_mask = 0
#         for r in unique_ranks:
#             board_mask |= (1 << (r + 1))
#             if r == 12:
#                 board_mask |= 1

#         for test_rank in range(13):
#             t_mask = board_mask | (1 << (test_rank + 1))
#             if test_rank == 12:
#                 t_mask |= 1
#             for sh in range(10):
#                 if ((t_mask >> sh) & 0x1F) == 0x1F:
#                     is_four_straight = True
#                     straight_high = max(straight_high, sh + 3)

#     wetness = 0.0
#     if is_five_flush or is_four_flush:
#         wetness += 0.65
#     elif is_monotone:
#         wetness += 0.45
#     elif is_two_tone:
#         wetness += 0.25

#     if is_four_straight:
#         wetness += 0.35
#     else:
#         wetness += connectivity * 0.30

#     if not is_paired:
#         wetness += 0.10
#     wetness_score = min(1.0, wetness)

#     elasticity = (connectivity * 0.40) + (0.35 if (is_four_flush or is_monotone) else 0.10)
#     if is_paired:
#         elasticity *= 0.60
#     elasticity_factor = min(1.0, max(0.05, elasticity))

#     favors_aggressor = (high_rank >= 10 and wetness_score <= 0.40)
#     favors_caller = (high_rank <= 9 and connectivity >= 0.50)

#     turn_completes_draw = False
#     river_pairs_board = False
#     is_scare_card = False
#     is_brick_runout = True

#     if len(board) >= 4:
#         flop_suits = [c & 3 for c in board[:3]]
#         turn_suit = board[3] & 3
#         if flop_suits.count(turn_suit) >= 2:
#             turn_completes_draw = True
#             is_scare_card = True
#             is_brick_runout = False

#         turn_rank = board[3] >> 2
#         flop_high = max(c >> 2 for c in board[:3])
#         if turn_rank >= 11 and turn_rank > flop_high:
#             is_scare_card = True
#             is_brick_runout = False

#     if len(board) == 5:
#         river_rank = board[4] >> 2
#         river_suit = board[4] & 3
#         board_ranks_prev = [c >> 2 for c in board[:4]]
#         if river_rank in board_ranks_prev:
#             river_pairs_board = True

#         turn_suits = [c & 3 for c in board[:4]]
#         if turn_suits.count(river_suit) >= 2 or is_four_flush or is_five_flush:
#             is_scare_card = True
#             is_brick_runout = False
#         elif river_rank >= 11 and river_rank > max(board_ranks_prev):
#             is_scare_card = True
#             is_brick_runout = False
#         elif is_four_straight:
#             is_scare_card = True
#             is_brick_runout = False

#     return TextureProfile(
#         high_rank=high_rank,
#         is_paired=is_paired,
#         is_two_pair=is_two_pair,
#         is_trips=is_trips,
#         is_monotone=is_monotone,
#         is_two_tone=is_two_tone,
#         is_rainbow=is_rainbow,
#         is_four_flush=is_four_flush,
#         is_five_flush=is_five_flush,
#         is_four_straight=is_four_straight,
#         flush_suit=dominant_suit if (is_four_flush or is_five_flush or is_monotone) else -1,
#         straight_high=straight_high,
#         connectivity=connectivity,
#         wetness_score=wetness_score,
#         elasticity_factor=elasticity_factor,
#         favors_aggressor=favors_aggressor,
#         favors_caller=favors_caller,
#         turn_completes_draw=turn_completes_draw,
#         river_pairs_board=river_pairs_board,
#         is_scare_card=is_scare_card,
#         is_brick_runout=is_brick_runout,
#     )


# def analyze_blockers(hole_cards: List[int], board: List[int]) -> BlockerProfile:
#     if not board or not hole_cards or len(hole_cards) < 2:
#         return BlockerProfile()

#     h_ranks = [c >> 2 for c in hole_cards]
#     h_suits = [c & 3 for c in hole_cards]
#     b_ranks = [c >> 2 for c in board]
#     b_suits = [c & 3 for c in board]

#     board_suit_counts = Counter(b_suits)
#     dominant_suit, max_suit_count = board_suit_counts.most_common(1)[0]

#     has_nut_flush_blocker = False
#     has_second_nut_blocker = False
#     if max_suit_count >= 2:
#         board_ranks_of_suit = [b_ranks[j] for j in range(len(board)) if b_suits[j] == dominant_suit]
#         avail_missing = sorted([r for r in range(13) if r not in board_ranks_of_suit], reverse=True)
#         top_missing = avail_missing[0] if len(avail_missing) > 0 else 12
#         second_missing = avail_missing[1] if len(avail_missing) > 1 else top_missing

#         for i in range(2):
#             if h_suits[i] == dominant_suit:
#                 if h_ranks[i] == top_missing:
#                     has_nut_flush_blocker = True
#                 elif h_ranks[i] == second_missing:
#                     has_second_nut_blocker = True

#     # Real unblocks_busted_draws: Strictly True ONLY if the flush DID NOT complete
#     # On 4-flush boards, flushes completed, so having no spade does NOT unblock a busted draw.
#     unblocks_busted_draws = False
#     if len(board) == 5:
#         flush_completed = (max_suit_count >= 4)
#         if not flush_completed and max_suit_count >= 2:
#             if dominant_suit not in h_suits:
#                 unblocks_busted_draws = True

#     max_b = max(b_ranks)
#     blocks_top_pair = (max_b in h_ranks)

#     blocker_score = 0.0
#     if has_nut_flush_blocker:
#         blocker_score += 0.50
#     if unblocks_busted_draws:
#         blocker_score += 0.35
#     if blocks_top_pair:
#         blocker_score += 0.25

#     return BlockerProfile(
#         has_nut_flush_blocker=has_nut_flush_blocker,
#         has_second_nut_blocker=has_second_nut_blocker,
#         unblocks_busted_draws=unblocks_busted_draws,
#         blocks_top_pair=blocks_top_pair,
#         blocker_score=min(1.0, blocker_score)
#     )


# def categorize_hand_bucket(hole_cards: List[int], board: List[int]) -> HandBucket:
#     """
#     Categorizes made and drawing holdings with full board-threat topology awareness:
#     Deflates overpairs, sets, and two-pairs on 4-flush and 4-straight runouts to prevent
#     costly over-commitment into nut boards.
#     """
#     if not hole_cards or len(hole_cards) < 2:
#         return HandBucket(BUCKET_TRASH, 0.0, False, False)

#     r0, r1 = hole_cards[0] >> 2, hole_cards[1] >> 2
#     s0, s1 = hole_cards[0] & 3, hole_cards[1] & 3
#     is_pocket_pair = (r0 == r1)

#     if not board:
#         high = max(r0, r1)
#         score = (high / 12.0) * 0.5 + (0.5 if is_pocket_pair else 0.0)
#         return HandBucket(BUCKET_STRONG_VALUE if (is_pocket_pair and high >= 9) else BUCKET_MARGINAL_MADE, score, False, False)

#     texture = analyze_board_texture(board)
#     eval_score = evaluate_hand(hole_cards + board)
#     cat = eval_score // (10**10)
#     b_ranks = [c >> 2 for c in board]
#     max_b = max(b_ranks)
#     all_ranks_sorted = sorted(set(b_ranks), reverse=True)

#     # Playing the board evaluation at river
#     cat_b = 0
#     score_b = 0
#     is_playing_board = False
#     if len(board) == 5:
#         score_b = evaluate_5card(board)
#         cat_b = score_b // (10**10)
#         is_playing_board = (eval_score == score_b)

#     # 1. Draws on Flop & Turn
#     flush_draw = False
#     nut_flush_draw = False
#     combo_draw = False
#     oesd = False
#     gutshot = False

#     if len(board) < 5:
#         all_suits = [c & 3 for c in (hole_cards + board)]
#         for s in range(4):
#             if all_suits.count(s) >= 4:
#                 hero_has_suit = (s0 == s or s1 == s)
#                 if hero_has_suit:
#                     flush_draw = True
#                     board_ranks_of_suit = [c >> 2 for c in board if (c & 3) == s]
#                     missing_ranks = [r for r in range(13) if r not in board_ranks_of_suit]
#                     top_missing = max(missing_ranks) if missing_ranks else 12
#                     hero_suit_ranks = [c >> 2 for c in hole_cards if (c & 3) == s]
#                     if top_missing in hero_suit_ranks:
#                         nut_flush_draw = True

#         cards = hole_cards + board
#         rank_mask = 0
#         hero_mask = 0
#         for c in cards:
#             r = c >> 2
#             rank_mask |= (1 << (r + 1))
#             if r == 12:
#                 rank_mask |= 1
#         for c in hole_cards:
#             r = c >> 2
#             hero_mask |= (1 << (r + 1))
#             if r == 12:
#                 hero_mask |= 1

#         outs = set()
#         for needed_rank in range(13):
#             test_mask = rank_mask | (1 << (needed_rank + 1))
#             if needed_rank == 12:
#                 test_mask |= 1
#             for sh in range(10):
#                 if ((test_mask >> sh) & 0x1F) == 0x1F:
#                     straight_window = 0x1F << sh
#                     if (straight_window & hero_mask) != 0:
#                         outs.add(needed_rank)
#                         break

#         card_ranks = set(c >> 2 for c in cards)
#         real_outs = outs - card_ranks
#         num_ranks = len(real_outs)

#         oesd = (num_ranks >= 2)
#         gutshot = (num_ranks == 1)
#         combo_draw = (flush_draw and (oesd or gutshot))

#     # 2. Strict Board-Dominance & Shared Board Handlers
#     if is_playing_board:
#         if cat_b in [4, 5, 6, 7]:
#             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.20 if cat_b == 7 else (0.25 if cat_b in [5, 6] else 0.30), False, False)

#     # 3. Four-Flush Board Threat Vector
#     if texture.is_four_flush or texture.is_five_flush:
#         dominant_suit = texture.flush_suit
#         hero_flush_cards = [c >> 2 for c in hole_cards if (c & 3) == dominant_suit]

#         # Case A: Hero holds NO cards of the flush suit
#         if not hero_flush_cards:
#             # Overpairs, sets, and two-pairs have zero flush capability.
#             # They are capped strictly at bluff-catchers (<= 0.25).
#             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.25, False, False, hole_cards_used=0, board_threat_level=0.90)

#         # Case B: Hero holds at least one card of the flush suit
#         board_fl_ranks = [c >> 2 for c in board if (c & 3) == dominant_suit]
#         avail_missing = sorted([r for r in range(13) if r not in board_fl_ranks], reverse=True)
#         top_fl_rank = avail_missing[0] if len(avail_missing) > 0 else 12
#         second_fl_rank = avail_missing[1] if len(avail_missing) > 1 else top_fl_rank
#         hero_max_fl = max(hero_flush_cards)

#         if hero_max_fl == top_fl_rank:
#             return HandBucket(BUCKET_SUPER_NUTS, 0.98, True, combo_draw, hole_cards_used=1, board_threat_level=0.0)
#         elif hero_max_fl == second_fl_rank:
#             return HandBucket(BUCKET_SUPER_NUTS, 0.92, False, combo_draw, hole_cards_used=1, board_threat_level=0.1)
#         elif hero_max_fl >= 9:
#             score = 0.78 + (hero_max_fl / 12.0) * 0.06
#             return HandBucket(BUCKET_STRONG_VALUE, score, False, combo_draw, hole_cards_used=1, board_threat_level=0.3)
#         else:
#             # Baby flush on 4-flush board is NOT strong value
#             score = 0.50 + (hero_max_fl / 12.0) * 0.05
#             return HandBucket(BUCKET_MARGINAL_MADE, score, False, combo_draw, hole_cards_used=1, board_threat_level=0.5)

#     # 4. Four-Straight Board Threat Vector
#     if texture.is_four_straight:
#         if cat < 4:
#             # Overpairs, sets, two pairs on 4-straight board capped at bluff-catchers (<= 0.35)
#             return HandBucket(BUCKET_MARGINAL_MADE, 0.32, nut_flush_draw, combo_draw, hole_cards_used=1, board_threat_level=0.80)

#         straight_high = eval_score % (10**10)
#         if straight_high >= texture.straight_high:
#             score = 0.92 if straight_high >= 10 else 0.86
#             return HandBucket(BUCKET_SUPER_NUTS, score, nut_flush_draw, combo_draw, hole_cards_used=1, board_threat_level=0.1)
#         else:
#             # Low end straight
#             return HandBucket(BUCKET_MARGINAL_MADE, 0.60, nut_flush_draw, combo_draw, hole_cards_used=1, board_threat_level=0.6)

#     # 5. Paired / Two-Pair Board Counterfeiting
#     if texture.is_two_pair:
#         if is_pocket_pair:
#             board_pairs = [r for r, count in Counter(b_ranks).items() if count == 2]
#             if r0 < min(board_pairs):
#                 # Underpair is counterfeited on a two-pair board (e.g. 33 on KK772)
#                 return HandBucket(BUCKET_TRASH, 0.12, nut_flush_draw, combo_draw, hole_cards_used=0, board_threat_level=0.7)

#     # 6. Standard Hand Hierarchy
#     if cat == 8:
#         return HandBucket(BUCKET_SUPER_NUTS, 0.99, nut_flush_draw, combo_draw)

#     if cat == 7:
#         if cat_b == 7 and is_playing_board:
#             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.20, False, False)
#         return HandBucket(BUCKET_SUPER_NUTS, 0.98, nut_flush_draw, combo_draw)

#     if cat == 6:
#         if cat_b == 6 and is_playing_board:
#             return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.25, False, False)
#         score = 0.94 if (r0 == max_b or r1 == max_b or (is_pocket_pair and r0 > min(b_ranks))) else 0.90
#         return HandBucket(BUCKET_SUPER_NUTS, score, nut_flush_draw, combo_draw)

#     if cat == 5:
#         flush_suit = Counter([c & 3 for c in (hole_cards + board)]).most_common(1)[0][0]
#         hero_fl_ranks = [c >> 2 for c in hole_cards if (c & 3) == flush_suit]
#         board_fl_ranks = [c >> 2 for c in board if (c & 3) == flush_suit]

#         avail_missing = sorted([r for r in range(13) if r not in board_fl_ranks], reverse=True)
#         top_fl_rank = avail_missing[0] if len(avail_missing) > 0 else 12
#         second_fl_rank = avail_missing[1] if len(avail_missing) > 1 else top_fl_rank
#         hero_max_fl = max(hero_fl_ranks) if hero_fl_ranks else 0

#         if hero_max_fl == top_fl_rank:
#             return HandBucket(BUCKET_SUPER_NUTS, 0.96, nut_flush_draw, combo_draw)
#         elif hero_max_fl == second_fl_rank:
#             return HandBucket(BUCKET_SUPER_NUTS, 0.92, nut_flush_draw, combo_draw)
#         elif hero_max_fl >= 9:
#             score = 0.84 + (hero_max_fl / 12.0) * 0.04
#             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
#         else:
#             score = 0.78 + (hero_max_fl / 12.0) * 0.04
#             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)

#     if cat == 4:
#         straight_high = (eval_score % 10**10)
#         score = 0.88 + (straight_high / 12.0) * 0.06
#         cat_name = BUCKET_SUPER_NUTS if straight_high >= 10 else BUCKET_STRONG_VALUE
#         return HandBucket(cat_name, score, nut_flush_draw, combo_draw)

#     if cat == 3:
#         b_counts = Counter(b_ranks)
#         if any(count >= 3 for count in b_counts.values()):
#             high_k = max(r0, r1)
#             score = 0.35 + (high_k / 12.0) * 0.20
#             return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
#         elif is_pocket_pair:
#             score = 0.88 + (r0 / 12.0) * 0.05
#             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
#         else:
#             paired_rank = r0 if r0 in b_ranks else r1
#             kicker = r1 if paired_rank == r0 else r0
#             score = 0.80 + (kicker / 12.0) * 0.06
#             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)

#     if cat == 2:
#         b_counts = Counter(b_ranks)
#         board_pair_count = sum(1 for count in b_counts.values() if count >= 2)
#         if board_pair_count >= 2:
#             high_k = max(r0, r1)
#             if is_pocket_pair and r0 > min([r for r, c in b_counts.items() if c >= 2]):
#                 return HandBucket(BUCKET_STRONG_VALUE, 0.75, nut_flush_draw, combo_draw)
#             score = 0.30 + (high_k / 12.0) * 0.20
#             return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
#         elif board_pair_count == 1:
#             paired_rank = r0 if r0 in b_ranks else r1
#             kicker = r1 if paired_rank == r0 else r0
#             if is_pocket_pair:
#                 score = 0.82 if r0 > max_b else (0.72 + (r0 / 12.0) * 0.05)
#                 return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
#             score = 0.74 + (kicker / 12.0) * 0.04
#             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
#         else:
#             high_pair = max(r0, r1)
#             score = 0.80 + (high_pair / 12.0) * 0.04
#             return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)

#     if cat == 1:
#         pair_rank = r0 if r0 in b_ranks else r1
#         kicker_rank = r1 if pair_rank == r0 else r0

#         # One Pair with flush draw on flop/turn:
#         # Top pair + flush draw is Strong Value (0.80).
#         # Underpair / Bottom pair + flush draw is a Combo Draw (0.60), not Strong Value.
#         if len(board) < 5 and flush_draw:
#             if (not is_pocket_pair and pair_rank == max_b) or (is_pocket_pair and r0 >= max_b):
#                 return HandBucket(BUCKET_STRONG_VALUE, 0.82, nut_flush_draw, True)
#             else:
#                 return HandBucket(BUCKET_COMBO_DRAW, 0.62, nut_flush_draw, True)

#         if is_pocket_pair:
#             higher_board = sum(1 for br in all_ranks_sorted if br > r0)
#             if higher_board == 0:
#                 score = 0.82 + (r0 - max_b) * 0.02
#                 return HandBucket(BUCKET_STRONG_VALUE, min(0.88, score), nut_flush_draw, combo_draw)
#             elif higher_board == 1:
#                 return HandBucket(BUCKET_STRONG_VALUE, 0.72, nut_flush_draw, combo_draw)
#             elif higher_board == 2:
#                 return HandBucket(BUCKET_MARGINAL_MADE, 0.58, nut_flush_draw, combo_draw)
#             else:
#                 return HandBucket(BUCKET_MARGINAL_MADE, 0.45, nut_flush_draw, combo_draw)
#         else:
#             if pair_rank == max_b:
#                 if kicker_rank >= 8:
#                     score = 0.72 + (kicker_rank / 12.0) * 0.06
#                     return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
#                 else:
#                     score = 0.62 + (kicker_rank / 12.0) * 0.05
#                     return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
#             elif len(all_ranks_sorted) >= 2 and pair_rank == all_ranks_sorted[1]:
#                 score = 0.52 + (kicker_rank / 12.0) * 0.04
#                 return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
#             elif len(all_ranks_sorted) >= 3 and pair_rank == all_ranks_sorted[2]:
#                 score = 0.44 + (kicker_rank / 12.0) * 0.03
#                 return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
#             else:
#                 score = 0.36 + (kicker_rank / 12.0) * 0.03
#                 return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)

#     # 7. Unmade Hands & Draws (Flop & Turn only)
#     if combo_draw:
#         return HandBucket(BUCKET_COMBO_DRAW, 0.65, nut_flush_draw, combo_draw)
#     if flush_draw or oesd:
#         score = 0.52 if nut_flush_draw else 0.45
#         return HandBucket(BUCKET_STRONG_DRAW, score, nut_flush_draw, combo_draw)
#     if gutshot:
#         return HandBucket(BUCKET_WEAK_DRAW, 0.32, nut_flush_draw, combo_draw)

#     has_high_blocker = (r0 >= 11 or r1 >= 11)
#     if has_high_blocker:
#         return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.20, nut_flush_draw, combo_draw)
#     return HandBucket(BUCKET_TRASH, 0.08, False, False)


# def compute_geometric_size(pot: int, eff_stack: int, streets_remaining: int) -> int:
#     if streets_remaining <= 0 or pot <= 0 or eff_stack <= 0:
#         return eff_stack
#     ratio = 1.0 + (2.0 * eff_stack) / float(pot)
#     f = (math.pow(ratio, 1.0 / float(streets_remaining)) - 1.0) / 2.0
#     f = max(0.20, min(3.0, f))
#     target_bet = int(pot * f)
#     return max(100, min(eff_stack, target_bet))


# def get_position_name(seat: int, button: int, num_players: int = 6) -> str:
#     if num_players == 2:
#         return "BTN/SB" if seat == button else "BB"
#     offset = (seat - button) % num_players
#     if offset == 0:
#         return "BTN"
#     if offset == 1:
#         return "SB"
#     if offset == 2:
#         return "BB"
#     if num_players == 6:
#         mapping = {3: "UTG", 4: "MP", 5: "CO"}
#         return mapping.get(offset, "MP")
#     if num_players == 9:
#         mapping = {3: "UTG", 4: "UTG+1", 5: "MP1", 6: "MP2", 7: "HJ", 8: "CO"}
#         return mapping.get(offset, "MP")
#     return f"MP{max(0, offset - 3)}"


# def refund_uncalled_bets(investments: List[int], folded: List[bool]) -> Tuple[List[int], List[int]]:
#     num_players = len(investments)
#     refunds = [0] * num_players
#     adj = investments[:]
#     live = [i for i in range(num_players) if not folded[i]]

#     if len(live) <= 1:
#         if len(live) == 1:
#             winner = live[0]
#             other_bets = [adj[j] for j in range(num_players) if j != winner]
#             max_other = max(other_bets) if other_bets else 0
#             if adj[winner] > max_other:
#                 excess = adj[winner] - max_other
#                 refunds[winner] = excess
#                 adj[winner] -= excess
#         return refunds, adj

#     for i in live:
#         other_bets = [adj[j] for j in range(num_players) if j != i]
#         max_other = max(other_bets) if other_bets else 0
#         if adj[i] > max_other:
#             excess = adj[i] - max_other
#             refunds[i] += excess
#             adj[i] -= excess

#     return refunds, adj


# def calculate_side_pots(investments: List[int], folded: List[bool]) -> List[Tuple[int, List[int]]]:
#     num_players = len(investments)
#     unique_levels = sorted(list(set(inv for inv in investments if inv > 0)))
#     pots: List[Tuple[int, List[int]]] = []
#     prev_level = 0
#     orphan_dead_money = 0

#     for level in unique_levels:
#         tier_slice = level - prev_level
#         tier_amount = 0
#         eligible = []
#         for i in range(num_players):
#             if investments[i] >= level:
#                 tier_amount += tier_slice
#                 if not folded[i]:
#                     eligible.append(i)
#             elif investments[i] > prev_level:
#                 tier_amount += (investments[i] - prev_level)

#         if len(eligible) > 0:
#             pots.append((tier_amount + orphan_dead_money, eligible))
#             orphan_dead_money = 0
#         else:
#             orphan_dead_money += tier_amount
#         prev_level = level

#     if orphan_dead_money > 0 and len(pots) > 0:
#         pots[-1] = (pots[-1][0] + orphan_dead_money, pots[-1][1])

#     return pots


# def resolve_pots_and_payouts(pots: List[Tuple[int, List[int]]], scores: List[int], button: int, num_players: int) -> List[int]:
#     payouts = [0] * num_players
#     for amount, eligible in pots:
#         best_score = max(scores[i] for i in eligible)
#         winners = [i for i in eligible if scores[i] == best_score]
#         share = amount // len(winners)
#         rem = amount % len(winners)
#         for w in winners:
#             payouts[w] += share
#         if rem > 0:
#             sorted_winners = sorted(winners, key=lambda p: (p - (button + 1)) % num_players)
#             for i in range(rem):
#                 payouts[sorted_winners[i]] += 1
#     return payouts


# def play_betting_round(street_idx: int,
#                         button: int,
#                         stacks: List[int],
#                         street_bets: List[int],
#                         total_bets: List[int],
#                         folded: List[bool],
#                         all_in: List[bool],
#                         hole_cards: List[List[int]],
#                         board: List[int],
#                         strategies: List[BaseStrategy],
#                         telemetry: Dict,
#                         current_high_bet: int,
#                         min_raise_diff: int,
#                         last_aggressor: int,
#                         preflop_pot_type: str,
#                         street_action_history: Dict[int, List[Tuple[int, str, int]]]) -> Tuple[int, int, int]:
#     num_players = len(stacks)
#     if sum(not f for f in folded) <= 1:
#         return current_high_bet, min_raise_diff, last_aggressor

#     start_seat = button if (street_idx == STREET_PREFLOP and num_players == 2) else (
#         (button + 3) % num_players if (street_idx == STREET_PREFLOP and num_players > 2) else (button + 1) % num_players
#     )

#     acted_this_round = [False] * num_players
#     current_seat = start_seat
#     raise_count = 0
#     max_steps = 60
#     step = 0
#     texture = analyze_board_texture(board)

#     while step < max_steps:
#         step += 1
#         live_count = sum(not folded[i] for i in range(num_players))
#         if live_count <= 1:
#             break

#         eligible = [i for i in range(num_players) if not folded[i] and not all_in[i]]
#         if len(eligible) == 0:
#             break
#         if len(eligible) == 1:
#             lone_seat = eligible[0]
#             if acted_this_round[lone_seat] and street_bets[lone_seat] == current_high_bet:
#                 break

#         round_settled = True
#         for i in range(num_players):
#             if not folded[i] and not all_in[i]:
#                 if not acted_this_round[i] or street_bets[i] < current_high_bet:
#                     round_settled = False
#                     break
#         if round_settled:
#             break

#         if folded[current_seat] or all_in[current_seat]:
#             current_seat = (current_seat + 1) % num_players
#             continue

#         seat = current_seat
#         to_call = max(0, current_high_bet - street_bets[seat])
#         cur_pot = sum(total_bets)

#         pot_before = cur_pot - to_call
#         pot_odds = to_call / float(cur_pot + to_call) if (cur_pot + to_call) > 0 else 0.0
#         alpha = to_call / float(cur_pot) if cur_pot > 0 else 0.33
#         mdf = pot_before / float(cur_pot) if cur_pot > 0 else 1.0

#         live_indices = [i for i in range(num_players) if not folded[i]]
#         other_active_stacks = [stacks[j] for j in live_indices if j != seat]
#         eff_stack = min(stacks[seat], max(other_active_stacks) if other_active_stacks else stacks[seat])
#         spr = eff_stack / float(cur_pot) if cur_pot > 0 else 99.0
#         min_raise_amount = current_high_bet + max(min_raise_diff, CONFIG_BB_AMOUNT)

#         is_ip = (seat == max(live_indices, key=lambda x: (x - (button + 1)) % num_players))

#         if last_aggressor == seat:
#             hero_role = ROLE_RFI_AGGR
#         elif street_idx == STREET_PREFLOP and to_call > 0:
#             hero_role = ROLE_DEFENDER
#         elif is_ip:
#             hero_role = ROLE_CALLER_IP
#         else:
#             hero_role = ROLE_CALLER_OOP

#         if street_idx == STREET_PREFLOP:
#             if raise_count == 0 and current_high_bet <= CONFIG_BB_AMOUNT:
#                 facing_action = STATE_CHECKED_TO if to_call == 0 else STATE_UNOPENED
#             elif raise_count == 1:
#                 facing_action = STATE_FACING_BET
#             else:
#                 facing_action = STATE_FACING_RAISE
#         else:
#             if to_call == 0:
#                 facing_action = STATE_CHECKED_TO
#             elif raise_count > 1 or current_high_bet > min_raise_diff:
#                 facing_action = STATE_FACING_RAISE
#             else:
#                 facing_action = STATE_FACING_BET

#         blockers = analyze_blockers(hole_cards[seat], board)
#         bucket = categorize_hand_bucket(hole_cards[seat], board)
#         streets_left = max(1, 4 - street_idx)
#         geom_size = compute_geometric_size(cur_pot, eff_stack, streets_left) + street_bets[seat]

#         sizes = ContinuousSizing(
#             pot=cur_pot,
#             effective_stack=eff_stack,
#             current_high_bet=current_high_bet,
#             player_street_bet=street_bets[seat],
#             min_raise_amount=min_raise_amount,
#             geometric_stack_off=geom_size
#         )

#         can = hand_to_canonical(hole_cards[seat][0], hole_cards[seat][1])
#         can_idx = HAND_TO_IDX_169.get(can, 0)

#         prev_line = LINE_NONE
#         aggressor_seat = last_aggressor if (to_call > 0 and last_aggressor != seat) else seat

#         if street_idx == STREET_TURN:
#             flop_actions = street_action_history.get(STREET_FLOP, [])
#             aggr_flop = [act for s_id, act, _ in flop_actions if s_id == aggressor_seat]
#             if any("RAISE" in a for a in aggr_flop):
#                 prev_line = LINE_SINGLE_BARREL
#             elif any("CHECK" in a for a in aggr_flop):
#                 prev_line = LINE_CHECK
#         elif street_idx == STREET_RIVER:
#             turn_actions = street_action_history.get(STREET_TURN, [])
#             flop_actions = street_action_history.get(STREET_FLOP, [])
#             aggr_turn = [act for s_id, act, _ in turn_actions if s_id == aggressor_seat]
#             aggr_flop = [act for s_id, act, _ in flop_actions if s_id == aggressor_seat]
#             if any("RAISE" in a for a in aggr_turn) and any("RAISE" in a for a in aggr_flop):
#                 prev_line = LINE_DOUBLE_BARREL
#             elif any("RAISE" in a for a in aggr_turn):
#                 prev_line = LINE_SINGLE_BARREL
#             else:
#                 prev_line = LINE_CHECK

#         facing_bet_fraction = float(to_call) / max(1.0, float(cur_pot))

#         ctx = GameContext(
#             seat=seat,
#             position_name=get_position_name(seat, button, num_players),
#             is_in_position=is_ip,
#             hole_cards=hole_cards[seat],
#             board=board,
#             street=street_idx,
#             street_name=STREET_NAMES[street_idx],
#             pot=cur_pot,
#             to_call=to_call,
#             pot_odds=pot_odds,
#             alpha=alpha,
#             mdf=mdf,
#             spr=spr,
#             num_active_players=len(live_indices),
#             preflop_pot_type=preflop_pot_type,
#             hero_role=hero_role,
#             facing_action=facing_action,
#             texture=texture,
#             blockers=blockers,
#             bucket=bucket,
#             sizes=sizes,
#             canonical_hand=can,
#             canonical_idx=can_idx,
#             previous_street_action=prev_line,
#             facing_bet_fraction=facing_bet_fraction,
#             table_size=num_players,
#             street_action_history=street_action_history
#         )

#         action = strategies[seat].act(ctx)
#         acted_this_round[seat] = True

#         if action.action_type == ACTION_RAISE and raise_count >= CONFIG_MAX_RAISES_PER_ROUND:
#             action = Action(ACTION_CALL)

#         if street_idx not in street_action_history:
#             street_action_history[street_idx] = []

#         if action.action_type == ACTION_FOLD:
#             if to_call > 0:
#                 folded[seat] = True
#                 street_action_history[street_idx].append((seat, "FOLD", 0))
#             else:
#                 street_action_history[street_idx].append((seat, "CHECK", 0))
#         elif action.action_type == ACTION_CHECK:
#             if to_call > 0:
#                 folded[seat] = True
#                 street_action_history[street_idx].append((seat, "FOLD", 0))
#             else:
#                 street_action_history[street_idx].append((seat, "CHECK", 0))
#         elif action.action_type == ACTION_CALL:
#             call_cost = min(to_call, stacks[seat])
#             stacks[seat] -= call_cost
#             street_bets[seat] += call_cost
#             total_bets[seat] += call_cost
#             if stacks[seat] == 0:
#                 all_in[seat] = True
#             if street_idx == STREET_PREFLOP and call_cost > 0:
#                 telemetry[seat]['vpip'] = True
#             street_action_history[street_idx].append((seat, "CALL", call_cost))
#         elif action.action_type == ACTION_RAISE:
#             target = max(action.amount, min_raise_amount)
#             additional = target - street_bets[seat]
#             if additional >= stacks[seat]:
#                 raise_amount = stacks[seat]
#                 stacks[seat] = 0
#                 all_in[seat] = True
#                 new_street_bet = street_bets[seat] + raise_amount
#                 if new_street_bet > current_high_bet:
#                     raise_diff = new_street_bet - current_high_bet
#                     if raise_diff >= min_raise_diff:
#                         min_raise_diff = raise_diff
#                         raise_count += 1
#                     current_high_bet = new_street_bet
#                     last_aggressor = seat
#                 street_bets[seat] = new_street_bet
#                 total_bets[seat] += raise_amount
#                 street_action_history[street_idx].append((seat, "RAISE_ALLIN", new_street_bet))
#             else:
#                 raise_count += 1
#                 stacks[seat] -= additional
#                 new_street_bet = street_bets[seat] + additional
#                 raise_diff = new_street_bet - current_high_bet
#                 if raise_diff > min_raise_diff:
#                     min_raise_diff = raise_diff
#                 current_high_bet = new_street_bet
#                 street_bets[seat] = new_street_bet
#                 total_bets[seat] += additional
#                 last_aggressor = seat
#                 street_action_history[street_idx].append((seat, "RAISE", new_street_bet))

#             if street_idx == STREET_PREFLOP:
#                 telemetry[seat]['vpip'] = True
#                 telemetry[seat]['pfr'] = True

#         current_seat = (current_seat + 1) % num_players

#     return current_high_bet, min_raise_diff, last_aggressor


# def play_single_hand(strategies: List[BaseStrategy], stacks: List[int], button: int, num_players: Optional[int] = None, deck_seed: Optional[int] = None) -> Tuple[List[int], List[Dict]]:
#     if deck_seed is not None:
#         random.seed(deck_seed)
#     if num_players is None:
#         num_players = len(strategies)

#     deck = list(range(52))
#     random.shuffle(deck)
#     initial_stacks = stacks[:]

#     if num_players == 2:
#         SB_SEAT = button
#         BB_SEAT = (button + 1) % 2
#     else:
#         SB_SEAT = (button + 1) % num_players
#         BB_SEAT = (button + 2) % num_players

#     street_bets = [0] * num_players
#     total_bets = [0] * num_players
#     folded = [False] * num_players
#     all_in = [False] * num_players

#     sb_post = min(CONFIG_SB_AMOUNT, stacks[SB_SEAT])
#     stacks[SB_SEAT] -= sb_post
#     street_bets[SB_SEAT] = sb_post
#     total_bets[SB_SEAT] = sb_post
#     if stacks[SB_SEAT] == 0:
#         all_in[SB_SEAT] = True

#     bb_post = min(CONFIG_BB_AMOUNT, stacks[BB_SEAT])
#     stacks[BB_SEAT] -= bb_post
#     street_bets[BB_SEAT] = bb_post
#     total_bets[BB_SEAT] = bb_post
#     if stacks[BB_SEAT] == 0:
#         all_in[BB_SEAT] = True

#     hole_cards = [[deck[i*2], deck[i*2 + 1]] for i in range(num_players)]
#     deck_idx = num_players * 2
#     telemetry = [{'vpip': False, 'pfr': False, 'wtsd': False, 'wsd': False} for _ in range(num_players)]

#     board: List[int] = []
#     current_high_bet = max(sb_post, bb_post)
#     min_raise_diff = CONFIG_BB_AMOUNT
#     last_aggressor = BB_SEAT
#     pot_type = POT_TYPE_SRP
#     street_action_history: Dict[int, List[Tuple[int, str, int]]] = {}

#     current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
#         STREET_PREFLOP, button, stacks, street_bets, total_bets, folded, all_in,
#         hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
#         last_aggressor, pot_type, street_action_history
#     )

#     preflop_actions = street_action_history.get(STREET_PREFLOP, [])
#     raise_count = sum(1 for _, act, _ in preflop_actions if "RAISE" in act)
#     if raise_count >= 3 or current_high_bet > CONFIG_BB_AMOUNT * 10:
#         pot_type = POT_TYPE_4BET
#     elif raise_count >= 2 or current_high_bet >= CONFIG_BB_AMOUNT * 6:
#         pot_type = POT_TYPE_3BET
#     else:
#         pot_type = POT_TYPE_SRP

#     if sum(not f for f in folded) > 1:
#         board += [deck[deck_idx], deck[deck_idx+1], deck[deck_idx+2]]
#         deck_idx += 3
#         street_bets = [0] * num_players
#         current_high_bet = 0
#         min_raise_diff = CONFIG_BB_AMOUNT
#         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
#             STREET_FLOP, button, stacks, street_bets, total_bets, folded, all_in,
#             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
#             last_aggressor, pot_type, street_action_history
#         )

#     if sum(not f for f in folded) > 1:
#         board += [deck[deck_idx]]
#         deck_idx += 1
#         street_bets = [0] * num_players
#         current_high_bet = 0
#         min_raise_diff = CONFIG_BB_AMOUNT
#         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
#             STREET_TURN, button, stacks, street_bets, total_bets, folded, all_in,
#             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
#             last_aggressor, pot_type, street_action_history
#         )

#     if sum(not f for f in folded) > 1:
#         board += [deck[deck_idx]]
#         deck_idx += 1
#         street_bets = [0] * num_players
#         current_high_bet = 0
#         min_raise_diff = CONFIG_BB_AMOUNT
#         current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
#             STREET_RIVER, button, stacks, street_bets, total_bets, folded, all_in,
#             hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
#             last_aggressor, pot_type, street_action_history
#         )

#     refunds, adj_total_bets = refund_uncalled_bets(total_bets, folded)
#     for i in range(num_players):
#         stacks[i] += refunds[i]

#     live_players = [i for i in range(num_players) if not folded[i]]
#     if len(live_players) == 1:
#         winner = live_players[0]
#         stacks[winner] += sum(adj_total_bets)
#     else:
#         while len(board) < 5:
#             board.append(deck[deck_idx])
#             deck_idx += 1
#         for i in live_players:
#             telemetry[i]['wtsd'] = True
#         scores = [evaluate_7card_direct(hole_cards[i] + board) if not folded[i] else -1 for i in range(num_players)]
#         pots = calculate_side_pots(adj_total_bets, folded)
#         payouts = resolve_pots_and_payouts(pots, scores, button, num_players)
#         for i in range(num_players):
#             stacks[i] += payouts[i]
#             if payouts[i] > 0 and not folded[i]:
#                 telemetry[i]['wsd'] = True

#     assert sum(stacks) == sum(initial_stacks), f"Invariant violation: before={sum(initial_stacks)}, after={sum(stacks)}"
#     return stacks, telemetry

#!/usr/bin/env python3
# ==============================================================================
# POKER GAME LOGIC, EVALUATION, TEXTURES, SIDE POTS & SUBGAME STATE MACHINE
# Comprehensive 3-flush, 4-flush, and straight board-threat topology.
# ==============================================================================

import math
import random
from collections import Counter
from typing import Any, Dict, List, Optional, Set, Tuple

from constants import (
    ACTION_CALL,
    ACTION_CHECK,
    ACTION_FOLD,
    ACTION_RAISE,
    BUCKET_AIR_WITH_BLOCKERS,
    BUCKET_COMBO_DRAW,
    BUCKET_MARGINAL_MADE,
    BUCKET_STRONG_DRAW,
    BUCKET_STRONG_VALUE,
    BUCKET_SUPER_NUTS,
    BUCKET_TRASH,
    BUCKET_WEAK_DRAW,
    CONFIG_BB_AMOUNT,
    CONFIG_MAX_RAISES_PER_ROUND,
    CONFIG_SB_AMOUNT,
    CONFIG_STARTING_STACK,
    HAND_TO_IDX_169,
    LINE_CHECK,
    LINE_DOUBLE_BARREL,
    LINE_NONE,
    LINE_SINGLE_BARREL,
    POT_TYPE_3BET,
    POT_TYPE_4BET,
    POT_TYPE_SRP,
    RANK_CHARS,
    ROLE_CALLER_IP,
    ROLE_CALLER_OOP,
    ROLE_DEFENDER,
    ROLE_RFI_AGGR,
    STATE_CHECKED_TO,
    STATE_FACING_BET,
    STATE_FACING_RAISE,
    STATE_UNOPENED,
    STREET_FLOP,
    STREET_NAMES,
    STREET_PREFLOP,
    STREET_RIVER,
    STREET_TURN,
    SUIT_CHARS,
    Action,
    BaseStrategy,
    BlockerProfile,
    ContinuousSizing,
    GameContext,
    HandBucket,
    TextureProfile,
    card_to_str,
    hand_to_canonical,
    str_to_card,
)

COMBS_6_5: List[Tuple[int, ...]] = [
    (0, 1, 2, 3, 4), (0, 1, 2, 3, 5), (0, 1, 2, 4, 5),
    (0, 1, 3, 4, 5), (0, 2, 3, 4, 5), (1, 2, 3, 4, 5)
]


def evaluate_5card(cards: List[int]) -> int:
    r0, r1, r2, r3, r4 = cards[0] >> 2, cards[1] >> 2, cards[2] >> 2, cards[3] >> 2, cards[4] >> 2
    s0, s1, s2, s3, s4 = cards[0] & 3, cards[1] & 3, cards[2] & 3, cards[3] & 3, cards[4] & 3
    is_flush = (s0 == s1 == s2 == s3 == s4)
    ranks = sorted([r0, r1, r2, r3, r4], reverse=True)

    is_straight = False
    straight_high = -1
    if ranks[0] - ranks[4] == 4 and len(set(ranks)) == 5:
        is_straight = True
        straight_high = ranks[0]
    elif ranks == [12, 3, 2, 1, 0]:
        is_straight = True
        straight_high = 3  # Ace-low wheel straight (5-high)

    if is_flush and is_straight:
        return 8 * 10**10 + straight_high

    counts: Dict[int, int] = {}
    for r in ranks:
        counts[r] = counts.get(r, 0) + 1
    grouped = sorted(counts.items(), key=lambda x: (x[1], x[0]), reverse=True)

    if grouped[0][1] == 4:
        return 7 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6
    elif grouped[0][1] == 3 and grouped[1][1] == 2:
        return 6 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6
    elif is_flush:
        return 5 * 10**10 + ranks[0]*10**8 + ranks[1]*10**6 + ranks[2]*10**4 + ranks[3]*10**2 + ranks[4]
    elif is_straight:
        return 4 * 10**10 + straight_high
    elif grouped[0][1] == 3:
        return 3 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4
    elif grouped[0][1] == 2 and grouped[1][1] == 2:
        return 2 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4
    elif grouped[0][1] == 2:
        return 1 * 10**10 + grouped[0][0] * 10**8 + grouped[1][0] * 10**6 + grouped[2][0] * 10**4 + grouped[3][0] * 10**2
    else:
        return 0 * 10**10 + ranks[0]*10**8 + ranks[1]*10**6 + ranks[2]*10**4 + ranks[3]*10**2 + ranks[4]


def evaluate_7card_direct(cards: List[int]) -> int:
    ranks = [c >> 2 for c in cards]
    suits = [c & 3 for c in cards]
    suit_counts = [0, 0, 0, 0]
    for s in suits:
        suit_counts[s] += 1
    flush_suit = -1
    for s in range(4):
        if suit_counts[s] >= 5:
            flush_suit = s
            break

    if flush_suit != -1:
        flush_ranks = sorted([ranks[i] for i in range(7) if suits[i] == flush_suit], reverse=True)
        distinct_flush_ranks = sorted(set(flush_ranks), reverse=True)
        sf_high = -1
        if 12 in distinct_flush_ranks and 0 in distinct_flush_ranks and 1 in distinct_flush_ranks and 2 in distinct_flush_ranks and 3 in distinct_flush_ranks:
            sf_high = 3
        for i in range(len(distinct_flush_ranks) - 4):
            if distinct_flush_ranks[i] - distinct_flush_ranks[i+4] == 4:
                if distinct_flush_ranks[i] > sf_high:
                    sf_high = distinct_flush_ranks[i]
                break
        if sf_high != -1:
            return 8 * 10**10 + sf_high
        return 5 * 10**10 + flush_ranks[0]*10**8 + flush_ranks[1]*10**6 + flush_ranks[2]*10**4 + flush_ranks[3]*10**2 + flush_ranks[4]

    rank_counts = [0] * 13
    for r in ranks:
        rank_counts[r] += 1

    quads = -1
    trips: List[int] = []
    pairs: List[int] = []
    for r in range(12, -1, -1):
        cnt = rank_counts[r]
        if cnt == 4:
            quads = r
        elif cnt == 3:
            trips.append(r)
        elif cnt == 2:
            pairs.append(r)

    if quads != -1:
        kicker = max(r for r in ranks if r != quads)
        return 7 * 10**10 + quads * 10**8 + kicker * 10**6
    if len(trips) >= 2:
        return 6 * 10**10 + trips[0] * 10**8 + trips[1] * 10**6
    elif len(trips) == 1 and len(pairs) >= 1:
        return 6 * 10**10 + trips[0] * 10**8 + pairs[0] * 10**6

    distinct_ranks = [r for r in range(12, -1, -1) if rank_counts[r] > 0]
    straight_high = -1
    for i in range(len(distinct_ranks) - 4):
        if distinct_ranks[i] - distinct_ranks[i+4] == 4:
            straight_high = distinct_ranks[i]
            break
    if straight_high == -1 and (12 in distinct_ranks and 0 in distinct_ranks and 1 in distinct_ranks and 2 in distinct_ranks and 3 in distinct_ranks):
        straight_high = 3
    if straight_high != -1:
        return 4 * 10**10 + straight_high

    if len(trips) == 1:
        kickers = sorted([r for r in ranks if r != trips[0]], reverse=True)[:2]
        return 3 * 10**10 + trips[0] * 10**8 + kickers[0] * 10**6 + kickers[1] * 10**4
    if len(pairs) >= 2:
        p1, p2 = pairs[0], pairs[1]
        kicker = max(r for r in ranks if r != p1 and r != p2)
        return 2 * 10**10 + p1 * 10**8 + p2 * 10**6 + kicker * 10**4
    if len(pairs) == 1:
        p = pairs[0]
        kickers = sorted([r for r in ranks if r != p], reverse=True)[:3]
        return 1 * 10**10 + p * 10**8 + kickers[0] * 10**6 + kickers[1] * 10**4 + kickers[2] * 10**2

    top5 = sorted(ranks, reverse=True)[:5]
    return 0 * 10**10 + top5[0] * 10**8 + top5[1] * 10**6 + top5[2] * 10**4 + top5[3] * 10**2 + top5[4]


def evaluate_hand(cards: List[int]) -> int:
    n = len(cards)
    if n == 7:
        return evaluate_7card_direct(cards)
    elif n == 5:
        return evaluate_5card(cards)
    elif n == 6:
        best = -1
        for c in COMBS_6_5:
            s = evaluate_5card([cards[c[0]], cards[c[1]], cards[c[2]], cards[c[3]], cards[c[4]]])
            if s > best:
                best = s
        return best
    raise ValueError(f"Invalid card count for evaluation: {n}")


def analyze_board_texture(board: List[int]) -> TextureProfile:
    if not board:
        return TextureProfile()

    ranks = [c >> 2 for c in board]
    suits = [c & 3 for c in board]
    high_rank = max(ranks)

    b_counts = Counter(ranks)
    pair_counts = sum(1 for cnt in b_counts.values() if cnt == 2)
    is_trips = any(cnt >= 3 for cnt in b_counts.values())
    is_two_pair = (pair_counts >= 2)
    is_paired = (pair_counts >= 1 or is_trips)

    suit_counts = Counter(suits)
    max_suit_count = max(suit_counts.values()) if suit_counts else 0
    dominant_suit = suit_counts.most_common(1)[0][0] if suit_counts else -1

    is_five_flush = (max_suit_count >= 5)
    is_four_flush = (max_suit_count == 4)
    is_monotone = (max_suit_count >= 3)
    is_two_tone = (max_suit_count == 2 and len(board) == 3)
    is_rainbow = (max_suit_count <= 1 and len(board) == 3)

    unique_ranks = sorted(set(ranks))
    connectivity = 0.0
    if len(unique_ranks) >= 2:
        gaps = [unique_ranks[i+1] - unique_ranks[i] for i in range(len(unique_ranks)-1)]
        close_gaps = sum(1 for g in gaps if g <= 2)
        connectivity = min(1.0, close_gaps / float(len(unique_ranks)-1))

    is_four_straight = False
    straight_high = -1
    if len(unique_ranks) >= 4:
        board_mask = 0
        for r in unique_ranks:
            board_mask |= (1 << (r + 1))
            if r == 12:
                board_mask |= 1

        for test_rank in range(13):
            t_mask = board_mask | (1 << (test_rank + 1))
            if test_rank == 12:
                t_mask |= 1
            for sh in range(10):
                if ((t_mask >> sh) & 0x1F) == 0x1F:
                    is_four_straight = True
                    straight_high = max(straight_high, sh + 3)

    wetness = 0.0
    if is_five_flush or is_four_flush:
        wetness += 0.65
    elif is_monotone:
        wetness += 0.45
    elif is_two_tone:
        wetness += 0.25

    if is_four_straight:
        wetness += 0.35
    else:
        wetness += connectivity * 0.30

    if not is_paired:
        wetness += 0.10
    wetness_score = min(1.0, wetness)

    elasticity = (connectivity * 0.40) + (0.35 if (is_four_flush or is_monotone) else 0.10)
    if is_paired:
        elasticity *= 0.60
    elasticity_factor = min(1.0, max(0.05, elasticity))

    favors_aggressor = (high_rank >= 10 and wetness_score <= 0.40)
    favors_caller = (high_rank <= 9 and connectivity >= 0.50)

    turn_completes_draw = False
    river_pairs_board = False
    is_scare_card = False
    is_brick_runout = True

    if len(board) >= 4:
        flop_suits = [c & 3 for c in board[:3]]
        turn_suit = board[3] & 3
        if flop_suits.count(turn_suit) >= 2:
            turn_completes_draw = True
            is_scare_card = True
            is_brick_runout = False

        turn_rank = board[3] >> 2
        flop_high = max(c >> 2 for c in board[:3])
        if turn_rank >= 11 and turn_rank > flop_high:
            is_scare_card = True
            is_brick_runout = False

    if len(board) == 5:
        river_rank = board[4] >> 2
        river_suit = board[4] & 3
        board_ranks_prev = [c >> 2 for c in board[:4]]
        if river_rank in board_ranks_prev:
            river_pairs_board = True

        turn_suits = [c & 3 for c in board[:4]]
        if turn_suits.count(river_suit) >= 2 or is_four_flush or is_five_flush:
            is_scare_card = True
            is_brick_runout = False
        elif river_rank >= 11 and river_rank > max(board_ranks_prev):
            is_scare_card = True
            is_brick_runout = False
        elif is_four_straight:
            is_scare_card = True
            is_brick_runout = False

    return TextureProfile(
        high_rank=high_rank,
        is_paired=is_paired,
        is_two_pair=is_two_pair,
        is_trips=is_trips,
        is_monotone=is_monotone,
        is_two_tone=is_two_tone,
        is_rainbow=is_rainbow,
        is_four_flush=is_four_flush,
        is_five_flush=is_five_flush,
        is_four_straight=is_four_straight,
        flush_suit=dominant_suit if (is_four_flush or is_five_flush or is_monotone) else -1,
        straight_high=straight_high,
        connectivity=connectivity,
        wetness_score=wetness_score,
        elasticity_factor=elasticity_factor,
        favors_aggressor=favors_aggressor,
        favors_caller=favors_caller,
        turn_completes_draw=turn_completes_draw,
        river_pairs_board=river_pairs_board,
        is_scare_card=is_scare_card,
        is_brick_runout=is_brick_runout,
    )


def analyze_blockers(hole_cards: List[int], board: List[int]) -> BlockerProfile:
    if not board or not hole_cards or len(hole_cards) < 2:
        return BlockerProfile()

    h_ranks = [c >> 2 for c in hole_cards]
    h_suits = [c & 3 for c in hole_cards]
    b_ranks = [c >> 2 for c in board]
    b_suits = [c & 3 for c in board]

    board_suit_counts = Counter(b_suits)
    dominant_suit, max_suit_count = board_suit_counts.most_common(1)[0]

    has_nut_flush_blocker = False
    has_second_nut_blocker = False
    if max_suit_count >= 2:
        board_ranks_of_suit = [b_ranks[j] for j in range(len(board)) if b_suits[j] == dominant_suit]
        avail_missing = sorted([r for r in range(13) if r not in board_ranks_of_suit], reverse=True)
        top_missing = avail_missing[0] if len(avail_missing) > 0 else 12
        second_missing = avail_missing[1] if len(avail_missing) > 1 else top_missing

        for i in range(2):
            if h_suits[i] == dominant_suit:
                if h_ranks[i] == top_missing:
                    has_nut_flush_blocker = True
                elif h_ranks[i] == second_missing:
                    has_second_nut_blocker = True

    # Real unblocks_busted_draws: Strictly True ONLY if flush DID NOT complete
    unblocks_busted_draws = False
    if len(board) == 5:
        flush_completed = (max_suit_count >= 4)
        if not flush_completed and max_suit_count >= 2:
            if dominant_suit not in h_suits:
                unblocks_busted_draws = True

    max_b = max(b_ranks)
    blocks_top_pair = (max_b in h_ranks)

    blocker_score = 0.0
    if has_nut_flush_blocker:
        blocker_score += 0.50
    if unblocks_busted_draws:
        blocker_score += 0.35
    if blocks_top_pair:
        blocker_score += 0.25

    return BlockerProfile(
        has_nut_flush_blocker=has_nut_flush_blocker,
        has_second_nut_blocker=has_second_nut_blocker,
        unblocks_busted_draws=unblocks_busted_draws,
        blocks_top_pair=blocks_top_pair,
        blocker_score=min(1.0, blocker_score),
    )


def categorize_hand_bucket(hole_cards: List[int], board: List[int]) -> HandBucket:
    """
    Categorizes holdings with strict board-threat discounting:
    Deflates overpairs, sets, and two-pairs on 3-flush, 4-flush, and straight runouts.
    Unmade draws are strictly barred from STRONG_VALUE.
    """
    if not hole_cards or len(hole_cards) < 2:
        return HandBucket(BUCKET_TRASH, 0.0, False, False)

    r0, r1 = hole_cards[0] >> 2, hole_cards[1] >> 2
    s0, s1 = hole_cards[0] & 3, hole_cards[1] & 3
    is_pocket_pair = (r0 == r1)

    if not board:
        high = max(r0, r1)
        score = (high / 12.0) * 0.5 + (0.5 if is_pocket_pair else 0.0)
        return HandBucket(BUCKET_STRONG_VALUE if (is_pocket_pair and high >= 9) else BUCKET_MARGINAL_MADE, score, False, False)

    texture = analyze_board_texture(board)
    eval_score = evaluate_hand(hole_cards + board)
    cat = eval_score // (10**10)
    b_ranks = [c >> 2 for c in board]
    max_b = max(b_ranks)
    all_ranks_sorted = sorted(set(b_ranks), reverse=True)

    cat_b = 0
    score_b = 0
    is_playing_board = False
    if len(board) == 5:
        score_b = evaluate_5card(board)
        cat_b = score_b // (10**10)
        is_playing_board = (eval_score == score_b)

    # 1. Draws on Flop & Turn
    flush_draw = False
    nut_flush_draw = False
    combo_draw = False
    oesd = False
    gutshot = False

    if len(board) < 5:
        all_suits = [c & 3 for c in (hole_cards + board)]
        for s in range(4):
            if all_suits.count(s) >= 4:
                hero_has_suit = (s0 == s or s1 == s)
                if hero_has_suit:
                    flush_draw = True
                    board_ranks_of_suit = [c >> 2 for c in board if (c & 3) == s]
                    missing_ranks = [r for r in range(13) if r not in board_ranks_of_suit]
                    top_missing = max(missing_ranks) if missing_ranks else 12
                    hero_suit_ranks = [c >> 2 for c in hole_cards if (c & 3) == s]
                    if top_missing in hero_suit_ranks:
                        nut_flush_draw = True

        cards = hole_cards + board
        rank_mask = 0
        hero_mask = 0
        for c in cards:
            r = c >> 2
            rank_mask |= (1 << (r + 1))
            if r == 12:
                rank_mask |= 1
        for c in hole_cards:
            r = c >> 2
            hero_mask |= (1 << (r + 1))
            if r == 12:
                hero_mask |= 1

        outs = set()
        for needed_rank in range(13):
            test_mask = rank_mask | (1 << (needed_rank + 1))
            if needed_rank == 12:
                test_mask |= 1
            for sh in range(10):
                if ((test_mask >> sh) & 0x1F) == 0x1F:
                    straight_window = 0x1F << sh
                    if (straight_window & hero_mask) != 0:
                        outs.add(needed_rank)
                        break

        card_ranks = set(c >> 2 for c in cards)
        real_outs = outs - card_ranks
        num_ranks = len(real_outs)

        oesd = (num_ranks >= 2)
        gutshot = (num_ranks == 1)
        combo_draw = (flush_draw and (oesd or gutshot))

    # 2. Playing the Board Handlers
    if is_playing_board:
        if cat_b in [4, 5, 6, 7]:
            return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.20 if cat_b == 7 else (0.25 if cat_b in [5, 6] else 0.30), False, False)

    # 3. Four-Flush & Five-Flush Threat Deflation
    if texture.is_four_flush or texture.is_five_flush:
        dominant_suit = texture.flush_suit
        hero_flush_cards = [c >> 2 for c in hole_cards if (c & 3) == dominant_suit]

        if not hero_flush_cards:
            # Overpairs, sets, and two-pairs without flush suit capped strictly at <= 0.25
            return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.25, False, False, hole_cards_used=0, board_threat_level=0.90)

        board_fl_ranks = [c >> 2 for c in board if (c & 3) == dominant_suit]
        avail_missing = sorted([r for r in range(13) if r not in board_fl_ranks], reverse=True)
        top_fl_rank = avail_missing[0] if len(avail_missing) > 0 else 12
        second_fl_rank = avail_missing[1] if len(avail_missing) > 1 else top_fl_rank
        hero_max_fl = max(hero_flush_cards)

        if hero_max_fl == top_fl_rank:
            return HandBucket(BUCKET_SUPER_NUTS, 0.98, True, combo_draw, hole_cards_used=1, board_threat_level=0.0)
        elif hero_max_fl == second_fl_rank:
            return HandBucket(BUCKET_SUPER_NUTS, 0.92, False, combo_draw, hole_cards_used=1, board_threat_level=0.1)
        elif hero_max_fl >= 9:
            score = 0.78 + (hero_max_fl / 12.0) * 0.06
            return HandBucket(BUCKET_STRONG_VALUE, score, False, combo_draw, hole_cards_used=1, board_threat_level=0.3)
        else:
            score = 0.50 + (hero_max_fl / 12.0) * 0.05
            return HandBucket(BUCKET_MARGINAL_MADE, score, False, combo_draw, hole_cards_used=1, board_threat_level=0.5)

    # 4. Three-Flush Threat Deflation (Turn & River)
    if len(board) >= 4 and texture.is_monotone:
        dominant_suit = texture.flush_suit
        hero_flush_cards = [c >> 2 for c in hole_cards if (c & 3) == dominant_suit]
        has_flush_card = len(hero_flush_cards) >= 1
        has_nut_fl_blocker = (12 in hero_flush_cards)

        # On 3-flush boards, one-pair hands without a flush card cannot be Strong Value!
        if cat == 1 and not has_flush_card:
            score = 0.40 if is_pocket_pair else 0.35
            return HandBucket(BUCKET_MARGINAL_MADE, score, False, combo_draw, hole_cards_used=1, board_threat_level=0.60)

        if cat == 2 and not has_flush_card:
            return HandBucket(BUCKET_MARGINAL_MADE, 0.50, False, combo_draw, hole_cards_used=2, board_threat_level=0.50)

    # 5. Four-Straight Board Threat Vector
    if texture.is_four_straight:
        if cat < 4:
            return HandBucket(BUCKET_MARGINAL_MADE, 0.32, nut_flush_draw, combo_draw, hole_cards_used=1, board_threat_level=0.80)

        straight_high = eval_score % (10**10)
        if straight_high >= texture.straight_high:
            score = 0.92 if straight_high >= 10 else 0.86
            return HandBucket(BUCKET_SUPER_NUTS, score, nut_flush_draw, combo_draw, hole_cards_used=1, board_threat_level=0.1)
        else:
            return HandBucket(BUCKET_MARGINAL_MADE, 0.60, nut_flush_draw, combo_draw, hole_cards_used=1, board_threat_level=0.6)

    # 6. Paired / Two-Pair Board Counterfeiting
    if texture.is_two_pair:
        if is_pocket_pair:
            board_pairs = [r for r, count in Counter(b_ranks).items() if count == 2]
            if r0 < min(board_pairs):
                return HandBucket(BUCKET_TRASH, 0.12, nut_flush_draw, combo_draw, hole_cards_used=0, board_threat_level=0.7)

    # 7. Standard Hand Hierarchy
    if cat == 8:
        return HandBucket(BUCKET_SUPER_NUTS, 0.99, nut_flush_draw, combo_draw)

    if cat == 7:
        if cat_b == 7 and is_playing_board:
            return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.20, False, False)
        return HandBucket(BUCKET_SUPER_NUTS, 0.98, nut_flush_draw, combo_draw)

    if cat == 6:
        if cat_b == 6 and is_playing_board:
            return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.25, False, False)
        score = 0.94 if (r0 == max_b or r1 == max_b or (is_pocket_pair and r0 > min(b_ranks))) else 0.90
        return HandBucket(BUCKET_SUPER_NUTS, score, nut_flush_draw, combo_draw)

    if cat == 5:
        flush_suit = Counter([c & 3 for c in (hole_cards + board)]).most_common(1)[0][0]
        hero_fl_ranks = [c >> 2 for c in hole_cards if (c & 3) == flush_suit]
        board_fl_ranks = [c >> 2 for c in board if (c & 3) == flush_suit]

        avail_missing = sorted([r for r in range(13) if r not in board_fl_ranks], reverse=True)
        top_fl_rank = avail_missing[0] if len(avail_missing) > 0 else 12
        second_fl_rank = avail_missing[1] if len(avail_missing) > 1 else top_fl_rank
        hero_max_fl = max(hero_fl_ranks) if hero_fl_ranks else 0

        if hero_max_fl == top_fl_rank:
            return HandBucket(BUCKET_SUPER_NUTS, 0.96, nut_flush_draw, combo_draw)
        elif hero_max_fl == second_fl_rank:
            return HandBucket(BUCKET_SUPER_NUTS, 0.92, nut_flush_draw, combo_draw)
        elif hero_max_fl >= 9:
            score = 0.84 + (hero_max_fl / 12.0) * 0.04
            return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
        else:
            score = 0.78 + (hero_max_fl / 12.0) * 0.04
            return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)

    if cat == 4:
        straight_high = (eval_score % 10**10)
        score = 0.88 + (straight_high / 12.0) * 0.06
        cat_name = BUCKET_SUPER_NUTS if straight_high >= 10 else BUCKET_STRONG_VALUE
        return HandBucket(cat_name, score, nut_flush_draw, combo_draw)

    if cat == 3:
        b_counts = Counter(b_ranks)
        if any(count >= 3 for count in b_counts.values()):
            high_k = max(r0, r1)
            score = 0.35 + (high_k / 12.0) * 0.20
            return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
        elif is_pocket_pair:
            score = 0.88 + (r0 / 12.0) * 0.05
            return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
        else:
            paired_rank = r0 if r0 in b_ranks else r1
            kicker = r1 if paired_rank == r0 else r0
            score = 0.80 + (kicker / 12.0) * 0.06
            return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)

    if cat == 2:
        b_counts = Counter(b_ranks)
        board_pair_count = sum(1 for count in b_counts.values() if count >= 2)
        if board_pair_count >= 2:
            high_k = max(r0, r1)
            if is_pocket_pair and r0 > min([r for r, c in b_counts.items() if c >= 2]):
                return HandBucket(BUCKET_STRONG_VALUE, 0.75, nut_flush_draw, combo_draw)
            score = 0.30 + (high_k / 12.0) * 0.20
            return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
        elif board_pair_count == 1:
            paired_rank = r0 if r0 in b_ranks else r1
            kicker = r1 if paired_rank == r0 else r0
            if is_pocket_pair:
                score = 0.82 if r0 > max_b else (0.72 + (r0 / 12.0) * 0.05)
                return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
            score = 0.74 + (kicker / 12.0) * 0.04
            return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
        else:
            high_pair = max(r0, r1)
            score = 0.80 + (high_pair / 12.0) * 0.04
            return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)

    if cat == 1:
        pair_rank = r0 if r0 in b_ranks else r1
        kicker_rank = r1 if pair_rank == r0 else r0

        if len(board) < 5 and flush_draw:
            if (not is_pocket_pair and pair_rank == max_b) or (is_pocket_pair and r0 >= max_b):
                return HandBucket(BUCKET_STRONG_VALUE, 0.75, nut_flush_draw, True)
            else:
                return HandBucket(BUCKET_COMBO_DRAW, 0.60, nut_flush_draw, True)

        if is_pocket_pair:
            higher_board = sum(1 for br in all_ranks_sorted if br > r0)
            if higher_board == 0:
                score = 0.82 + (r0 - max_b) * 0.02
                return HandBucket(BUCKET_STRONG_VALUE, min(0.88, score), nut_flush_draw, combo_draw)
            elif higher_board == 1:
                return HandBucket(BUCKET_MARGINAL_MADE, 0.65, nut_flush_draw, combo_draw)
            elif higher_board == 2:
                return HandBucket(BUCKET_MARGINAL_MADE, 0.55, nut_flush_draw, combo_draw)
            else:
                return HandBucket(BUCKET_MARGINAL_MADE, 0.42, nut_flush_draw, combo_draw)
        else:
            if pair_rank == max_b:
                if kicker_rank >= 8:
                    score = 0.72 + (kicker_rank / 12.0) * 0.06
                    return HandBucket(BUCKET_STRONG_VALUE, score, nut_flush_draw, combo_draw)
                else:
                    score = 0.62 + (kicker_rank / 12.0) * 0.05
                    return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
            elif len(all_ranks_sorted) >= 2 and pair_rank == all_ranks_sorted[1]:
                score = 0.52 + (kicker_rank / 12.0) * 0.04
                return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
            elif len(all_ranks_sorted) >= 3 and pair_rank == all_ranks_sorted[2]:
                score = 0.44 + (kicker_rank / 12.0) * 0.03
                return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)
            else:
                score = 0.36 + (kicker_rank / 12.0) * 0.03
                return HandBucket(BUCKET_MARGINAL_MADE, score, nut_flush_draw, combo_draw)

    # 8. Unmade Hands & Draws (Flop & Turn only)
    if combo_draw:
        return HandBucket(BUCKET_COMBO_DRAW, 0.62, nut_flush_draw, combo_draw)
    if flush_draw or oesd:
        score = 0.50 if nut_flush_draw else 0.44
        return HandBucket(BUCKET_STRONG_DRAW, score, nut_flush_draw, combo_draw)
    if gutshot:
        return HandBucket(BUCKET_WEAK_DRAW, 0.30, nut_flush_draw, combo_draw)

    has_high_blocker = (r0 >= 11 or r1 >= 11)
    if has_high_blocker:
        return HandBucket(BUCKET_AIR_WITH_BLOCKERS, 0.20, nut_flush_draw, combo_draw)
    return HandBucket(BUCKET_TRASH, 0.08, False, False)


def compute_geometric_size(pot: int, eff_stack: int, streets_remaining: int) -> int:
    if streets_remaining <= 0 or pot <= 0 or eff_stack <= 0:
        return eff_stack
    ratio = 1.0 + (2.0 * eff_stack) / float(pot)
    f = (math.pow(ratio, 1.0 / float(streets_remaining)) - 1.0) / 2.0
    f = max(0.20, min(3.0, f))
    target_bet = int(pot * f)
    return max(100, min(eff_stack, target_bet))


def get_position_name(seat: int, button: int, num_players: int = 6) -> str:
    if num_players == 2:
        return "BTN/SB" if seat == button else "BB"
    offset = (seat - button) % num_players
    if offset == 0:
        return "BTN"
    if offset == 1:
        return "SB"
    if offset == 2:
        return "BB"
    if num_players == 6:
        mapping = {3: "UTG", 4: "MP", 5: "CO"}
        return mapping.get(offset, "MP")
    if num_players == 9:
        mapping = {3: "UTG", 4: "UTG+1", 5: "MP1", 6: "MP2", 7: "HJ", 8: "CO"}
        return mapping.get(offset, "MP")
    return f"MP{max(0, offset - 3)}"


def refund_uncalled_bets(investments: List[int], folded: List[bool]) -> Tuple[List[int], List[int]]:
    num_players = len(investments)
    refunds = [0] * num_players
    adj = investments[:]
    live = [i for i in range(num_players) if not folded[i]]

    if len(live) <= 1:
        if len(live) == 1:
            winner = live[0]
            other_bets = [adj[j] for j in range(num_players) if j != winner]
            max_other = max(other_bets) if other_bets else 0
            if adj[winner] > max_other:
                excess = adj[winner] - max_other
                refunds[winner] = excess
                adj[winner] -= excess
        return refunds, adj

    for i in live:
        other_bets = [adj[j] for j in range(num_players) if j != i]
        max_other = max(other_bets) if other_bets else 0
        if adj[i] > max_other:
            excess = adj[i] - max_other
            refunds[i] += excess
            adj[i] -= excess

    return refunds, adj


def calculate_side_pots(investments: List[int], folded: List[bool]) -> List[Tuple[int, List[int]]]:
    num_players = len(investments)
    unique_levels = sorted(list(set(inv for inv in investments if inv > 0)))
    pots: List[Tuple[int, List[int]]] = []
    prev_level = 0
    orphan_dead_money = 0

    for level in unique_levels:
        tier_slice = level - prev_level
        tier_amount = 0
        eligible = []
        for i in range(num_players):
            if investments[i] >= level:
                tier_amount += tier_slice
                if not folded[i]:
                    eligible.append(i)
            elif investments[i] > prev_level:
                tier_amount += (investments[i] - prev_level)

        if len(eligible) > 0:
            pots.append((tier_amount + orphan_dead_money, eligible))
            orphan_dead_money = 0
        else:
            orphan_dead_money += tier_amount
        prev_level = level

    if orphan_dead_money > 0 and len(pots) > 0:
        pots[-1] = (pots[-1][0] + orphan_dead_money, pots[-1][1])

    return pots


def resolve_pots_and_payouts(pots: List[Tuple[int, List[int]]], scores: List[int], button: int, num_players: int) -> List[int]:
    payouts = [0] * num_players
    for amount, eligible in pots:
        best_score = max(scores[i] for i in eligible)
        winners = [i for i in eligible if scores[i] == best_score]
        share = amount // len(winners)
        rem = amount % len(winners)
        for w in winners:
            payouts[w] += share
        if rem > 0:
            sorted_winners = sorted(winners, key=lambda p: (p - (button + 1)) % num_players)
            for i in range(rem):
                payouts[sorted_winners[i]] += 1
    return payouts


def play_betting_round(street_idx: int,
                        button: int,
                        stacks: List[int],
                        street_bets: List[int],
                        total_bets: List[int],
                        folded: List[bool],
                        all_in: List[bool],
                        hole_cards: List[List[int]],
                        board: List[int],
                        strategies: List[BaseStrategy],
                        telemetry: Dict,
                        current_high_bet: int,
                        min_raise_diff: int,
                        last_aggressor: int,
                        preflop_pot_type: str,
                        street_action_history: Dict[int, List[Tuple[int, str, int]]]) -> Tuple[int, int, int]:
    num_players = len(stacks)
    if sum(not f for f in folded) <= 1:
        return current_high_bet, min_raise_diff, last_aggressor

    start_seat = button if (street_idx == STREET_PREFLOP and num_players == 2) else (
        (button + 3) % num_players if (street_idx == STREET_PREFLOP and num_players > 2) else (button + 1) % num_players
    )

    acted_this_round = [False] * num_players
    current_seat = start_seat
    raise_count = 0
    max_steps = 60
    step = 0
    texture = analyze_board_texture(board)

    while step < max_steps:
        step += 1
        live_count = sum(not folded[i] for i in range(num_players))
        if live_count <= 1:
            break

        eligible = [i for i in range(num_players) if not folded[i] and not all_in[i]]
        if len(eligible) == 0:
            break
        if len(eligible) == 1:
            lone_seat = eligible[0]
            if acted_this_round[lone_seat] and street_bets[lone_seat] == current_high_bet:
                break

        round_settled = True
        for i in range(num_players):
            if not folded[i] and not all_in[i]:
                if not acted_this_round[i] or street_bets[i] < current_high_bet:
                    round_settled = False
                    break
        if round_settled:
            break

        if folded[current_seat] or all_in[current_seat]:
            current_seat = (current_seat + 1) % num_players
            continue

        seat = current_seat
        to_call = max(0, current_high_bet - street_bets[seat])
        cur_pot = sum(total_bets)

        pot_before = cur_pot - to_call
        pot_odds = to_call / float(cur_pot + to_call) if (cur_pot + to_call) > 0 else 0.0
        alpha = to_call / float(cur_pot) if cur_pot > 0 else 0.33
        mdf = pot_before / float(cur_pot) if cur_pot > 0 else 1.0

        live_indices = [i for i in range(num_players) if not folded[i]]
        other_active_stacks = [stacks[j] for j in live_indices if j != seat]
        eff_stack = min(stacks[seat], max(other_active_stacks) if other_active_stacks else stacks[seat])
        spr = eff_stack / float(cur_pot) if cur_pot > 0 else 99.0
        min_raise_amount = current_high_bet + max(min_raise_diff, CONFIG_BB_AMOUNT)

        is_ip = (seat == max(live_indices, key=lambda x: (x - (button + 1)) % num_players))

        if last_aggressor == seat:
            hero_role = ROLE_RFI_AGGR
        elif street_idx == STREET_PREFLOP and to_call > 0:
            hero_role = ROLE_DEFENDER
        elif is_ip:
            hero_role = ROLE_CALLER_IP
        else:
            hero_role = ROLE_CALLER_OOP

        if street_idx == STREET_PREFLOP:
            if raise_count == 0 and current_high_bet <= CONFIG_BB_AMOUNT:
                facing_action = STATE_CHECKED_TO if to_call == 0 else STATE_UNOPENED
            elif raise_count == 1:
                facing_action = STATE_FACING_BET
            else:
                facing_action = STATE_FACING_RAISE
        else:
            if to_call == 0:
                facing_action = STATE_CHECKED_TO
            elif raise_count > 1 or current_high_bet > min_raise_diff:
                facing_action = STATE_FACING_RAISE
            else:
                facing_action = STATE_FACING_BET

        blockers = analyze_blockers(hole_cards[seat], board)
        bucket = categorize_hand_bucket(hole_cards[seat], board)
        streets_left = max(1, 4 - street_idx)
        geom_size = compute_geometric_size(cur_pot, eff_stack, streets_left) + street_bets[seat]

        sizes = ContinuousSizing(
            pot=cur_pot,
            effective_stack=eff_stack,
            current_high_bet=current_high_bet,
            player_street_bet=street_bets[seat],
            min_raise_amount=min_raise_amount,
            geometric_stack_off=geom_size
        )

        can = hand_to_canonical(hole_cards[seat][0], hole_cards[seat][1])
        can_idx = HAND_TO_IDX_169.get(can, 0)

        prev_line = LINE_NONE
        aggressor_seat = last_aggressor if (to_call > 0 and last_aggressor != seat) else seat

        if street_idx == STREET_TURN:
            flop_actions = street_action_history.get(STREET_FLOP, [])
            aggr_flop = [act for s_id, act, _ in flop_actions if s_id == aggressor_seat]
            if any("RAISE" in a for a in aggr_flop):
                prev_line = LINE_SINGLE_BARREL
            elif any("CHECK" in a for a in aggr_flop):
                prev_line = LINE_CHECK
        elif street_idx == STREET_RIVER:
            turn_actions = street_action_history.get(STREET_TURN, [])
            flop_actions = street_action_history.get(STREET_FLOP, [])
            aggr_turn = [act for s_id, act, _ in turn_actions if s_id == aggressor_seat]
            aggr_flop = [act for s_id, act, _ in flop_actions if s_id == aggressor_seat]
            if any("RAISE" in a for a in aggr_turn) and any("RAISE" in a for a in aggr_flop):
                prev_line = LINE_DOUBLE_BARREL
            elif any("RAISE" in a for a in aggr_turn):
                prev_line = LINE_SINGLE_BARREL
            else:
                prev_line = LINE_CHECK

        facing_bet_fraction = float(to_call) / max(1.0, float(cur_pot))

        ctx = GameContext(
            seat=seat,
            position_name=get_position_name(seat, button, num_players),
            is_in_position=is_ip,
            hole_cards=hole_cards[seat],
            board=board,
            street=street_idx,
            street_name=STREET_NAMES[street_idx],
            pot=cur_pot,
            to_call=to_call,
            pot_odds=pot_odds,
            alpha=alpha,
            mdf=mdf,
            spr=spr,
            num_active_players=len(live_indices),
            preflop_pot_type=preflop_pot_type,
            hero_role=hero_role,
            facing_action=facing_action,
            texture=texture,
            blockers=blockers,
            bucket=bucket,
            sizes=sizes,
            canonical_hand=can,
            canonical_idx=can_idx,
            previous_street_action=prev_line,
            facing_bet_fraction=facing_bet_fraction,
            table_size=num_players,
            street_action_history=street_action_history
        )

        action = strategies[seat].act(ctx)
        acted_this_round[seat] = True

        if action.action_type == ACTION_RAISE and raise_count >= CONFIG_MAX_RAISES_PER_ROUND:
            action = Action(ACTION_CALL)

        if street_idx not in street_action_history:
            street_action_history[street_idx] = []

        if action.action_type == ACTION_FOLD:
            if to_call > 0:
                folded[seat] = True
                street_action_history[street_idx].append((seat, "FOLD", 0))
            else:
                street_action_history[street_idx].append((seat, "CHECK", 0))
        elif action.action_type == ACTION_CHECK:
            if to_call > 0:
                folded[seat] = True
                street_action_history[street_idx].append((seat, "FOLD", 0))
            else:
                street_action_history[street_idx].append((seat, "CHECK", 0))
        elif action.action_type == ACTION_CALL:
            call_cost = min(to_call, stacks[seat])
            stacks[seat] -= call_cost
            street_bets[seat] += call_cost
            total_bets[seat] += call_cost
            if stacks[seat] == 0:
                all_in[seat] = True
            if street_idx == STREET_PREFLOP and call_cost > 0:
                telemetry[seat]['vpip'] = True
            street_action_history[street_idx].append((seat, "CALL", call_cost))
        elif action.action_type == ACTION_RAISE:
            target = max(action.amount, min_raise_amount)
            additional = target - street_bets[seat]
            if additional >= stacks[seat]:
                raise_amount = stacks[seat]
                stacks[seat] = 0
                all_in[seat] = True
                new_street_bet = street_bets[seat] + raise_amount
                if new_street_bet > current_high_bet:
                    raise_diff = new_street_bet - current_high_bet
                    if raise_diff >= min_raise_diff:
                        min_raise_diff = raise_diff
                        raise_count += 1
                    current_high_bet = new_street_bet
                    last_aggressor = seat
                street_bets[seat] = new_street_bet
                total_bets[seat] += raise_amount
                street_action_history[street_idx].append((seat, "RAISE_ALLIN", new_street_bet))
            else:
                raise_count += 1
                stacks[seat] -= additional
                new_street_bet = street_bets[seat] + additional
                raise_diff = new_street_bet - current_high_bet
                if raise_diff > min_raise_diff:
                    min_raise_diff = raise_diff
                current_high_bet = new_street_bet
                street_bets[seat] = new_street_bet
                total_bets[seat] += additional
                last_aggressor = seat
                street_action_history[street_idx].append((seat, "RAISE", new_street_bet))

            if street_idx == STREET_PREFLOP:
                telemetry[seat]['vpip'] = True
                telemetry[seat]['pfr'] = True

        current_seat = (current_seat + 1) % num_players

    return current_high_bet, min_raise_diff, last_aggressor


def play_single_hand(strategies: List[BaseStrategy], stacks: List[int], button: int, num_players: Optional[int] = None, deck_seed: Optional[int] = None) -> Tuple[List[int], List[Dict]]:
    if deck_seed is not None:
        random.seed(deck_seed)
    if num_players is None:
        num_players = len(strategies)

    deck = list(range(52))
    random.shuffle(deck)
    initial_stacks = stacks[:]

    if num_players == 2:
        SB_SEAT = button
        BB_SEAT = (button + 1) % 2
    else:
        SB_SEAT = (button + 1) % num_players
        BB_SEAT = (button + 2) % num_players

    street_bets = [0] * num_players
    total_bets = [0] * num_players
    folded = [False] * num_players
    all_in = [False] * num_players

    sb_post = min(CONFIG_SB_AMOUNT, stacks[SB_SEAT])
    stacks[SB_SEAT] -= sb_post
    street_bets[SB_SEAT] = sb_post
    total_bets[SB_SEAT] = sb_post
    if stacks[SB_SEAT] == 0:
        all_in[SB_SEAT] = True

    bb_post = min(CONFIG_BB_AMOUNT, stacks[BB_SEAT])
    stacks[BB_SEAT] -= bb_post
    street_bets[BB_SEAT] = bb_post
    total_bets[BB_SEAT] = bb_post
    if stacks[BB_SEAT] == 0:
        all_in[BB_SEAT] = True

    hole_cards = [[deck[i*2], deck[i*2 + 1]] for i in range(num_players)]
    deck_idx = num_players * 2
    telemetry = [{'vpip': False, 'pfr': False, 'wtsd': False, 'wsd': False} for _ in range(num_players)]

    board: List[int] = []
    current_high_bet = max(sb_post, bb_post)
    min_raise_diff = CONFIG_BB_AMOUNT
    last_aggressor = BB_SEAT
    pot_type = POT_TYPE_SRP
    street_action_history: Dict[int, List[Tuple[int, str, int]]] = {}

    current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
        STREET_PREFLOP, button, stacks, street_bets, total_bets, folded, all_in,
        hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
        last_aggressor, pot_type, street_action_history
    )

    preflop_actions = street_action_history.get(STREET_PREFLOP, [])
    raise_count = sum(1 for _, act, _ in preflop_actions if "RAISE" in act)
    if raise_count >= 3 or current_high_bet > CONFIG_BB_AMOUNT * 10:
        pot_type = POT_TYPE_4BET
    elif raise_count >= 2 or current_high_bet >= CONFIG_BB_AMOUNT * 6:
        pot_type = POT_TYPE_3BET
    else:
        pot_type = POT_TYPE_SRP

    if sum(not f for f in folded) > 1:
        board += [deck[deck_idx], deck[deck_idx+1], deck[deck_idx+2]]
        deck_idx += 3
        street_bets = [0] * num_players
        current_high_bet = 0
        min_raise_diff = CONFIG_BB_AMOUNT
        current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
            STREET_FLOP, button, stacks, street_bets, total_bets, folded, all_in,
            hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
            last_aggressor, pot_type, street_action_history
        )

    if sum(not f for f in folded) > 1:
        board += [deck[deck_idx]]
        deck_idx += 1
        street_bets = [0] * num_players
        current_high_bet = 0
        min_raise_diff = CONFIG_BB_AMOUNT
        current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
            STREET_TURN, button, stacks, street_bets, total_bets, folded, all_in,
            hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
            last_aggressor, pot_type, street_action_history
        )

    if sum(not f for f in folded) > 1:
        board += [deck[deck_idx]]
        deck_idx += 1
        street_bets = [0] * num_players
        current_high_bet = 0
        min_raise_diff = CONFIG_BB_AMOUNT
        current_high_bet, min_raise_diff, last_aggressor = play_betting_round(
            STREET_RIVER, button, stacks, street_bets, total_bets, folded, all_in,
            hole_cards, board, strategies, telemetry, current_high_bet, min_raise_diff,
            last_aggressor, pot_type, street_action_history
        )

    refunds, adj_total_bets = refund_uncalled_bets(total_bets, folded)
    for i in range(num_players):
        stacks[i] += refunds[i]

    live_players = [i for i in range(num_players) if not folded[i]]
    if len(live_players) == 1:
        winner = live_players[0]
        stacks[winner] += sum(adj_total_bets)
    else:
        while len(board) < 5:
            board.append(deck[deck_idx])
            deck_idx += 1
        for i in live_players:
            telemetry[i]['wtsd'] = True
        scores = [evaluate_7card_direct(hole_cards[i] + board) if not folded[i] else -1 for i in range(num_players)]
        pots = calculate_side_pots(adj_total_bets, folded)
        payouts = resolve_pots_and_payouts(pots, scores, button, num_players)
        for i in range(num_players):
            stacks[i] += payouts[i]
            if payouts[i] > 0 and not folded[i]:
                telemetry[i]['wsd'] = True

    assert sum(stacks) == sum(initial_stacks), f"Invariant violation: before={sum(initial_stacks)}, after={sum(stacks)}"
    return stacks, telemetry