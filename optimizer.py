
# # # ==============================================================================
# # # ELITE-SEEDED ADVERSARIAL GENOME OPTIMIZER (--optimize MODE)
# # # Progressive Survivor League with Deep Subgame DNA & Pre-Seeded Breeding
# # # ==============================================================================

# # import json
# # import os
# # import random
# # import time
# # from dataclasses import dataclass
# # from typing import List, Dict, Tuple, Optional, Type

# # from constants import CONFIG_STARTING_STACK, CONFIG_BB_AMOUNT, BaseStrategy
# # from strategy_helpers import StrategyGenome, create_strategy_from_genome, load_vaulted_genomes
# # from poker_logic import play_single_hand

# # import strategies

# # def create_random_genome(name: str) -> StrategyGenome:
# #     return StrategyGenome(
# #         name=name,
# #         open_size_ip=round(random.uniform(2.20, 3.50), 2),
# #         open_size_oop=round(random.uniform(2.30, 3.80), 2),
# #         three_bet_multiplier=round(random.uniform(2.50, 4.20), 2),
# #         three_bet_extra_chips=random.choice([60, 90, 100, 120, 150]),
# #         three_bet_bluff_freq=round(random.uniform(0.35, 0.65), 2),
# #         cbet_base_fraction=round(random.uniform(0.20, 0.45), 2),
# #         cbet_elasticity_slope=round(random.uniform(0.30, 0.75), 2),
# #         dry_cbet_freq=round(random.uniform(0.70, 0.95), 2),
# #         flop_check_raise_freq=round(random.uniform(0.30, 0.60), 2),
# #         flop_float_freq=round(random.uniform(0.20, 0.50), 2),
# #         turn_probe_freq_blank=round(random.uniform(0.60, 0.85), 2),
# #         turn_probe_freq_scare=round(random.uniform(0.25, 0.55), 2),
# #         turn_probe_size_blank=round(random.uniform(0.35, 0.60), 2),
# #         turn_probe_size_scare=round(random.uniform(0.65, 1.15), 2),
# #         turn_barrel_freq_blank=round(random.uniform(0.50, 0.75), 2),
# #         turn_barrel_freq_scare=round(random.uniform(0.30, 0.60), 2),
# #         turn_barrel_size_blank=round(random.uniform(0.45, 0.70), 2),
# #         turn_barrel_size_scare=round(random.uniform(0.65, 1.10), 2),
# #         turn_semi_bluff_freq=round(random.uniform(0.35, 0.60), 2),
# #         river_value_fraction=round(random.uniform(0.55, 1.20), 2),
# #         river_thin_value_freq=round(random.uniform(0.08, 0.22), 2),
# #         river_thin_value_fraction=round(random.uniform(0.20, 0.38), 2),
# #         river_bluff_alpha_blank=round(random.uniform(0.68, 0.85), 2),
# #         river_bluff_alpha_scare=round(random.uniform(0.75, 0.95), 2),
# #         river_overbet_jam_blank_freq=round(random.uniform(0.05, 0.25), 2),
# #         river_overbet_jam_scare_freq=round(random.uniform(0.15, 0.45), 2),
# #         defense_mdf_vs_single_barrel=round(random.uniform(0.85, 1.05), 2),
# #         defense_mdf_vs_double_barrel=round(random.uniform(0.75, 0.95), 2),
# #         defense_mdf_vs_triple_barrel=round(random.uniform(0.60, 0.85), 2),
# #         river_call_small_threshold=round(random.uniform(0.25, 0.45), 2),
# #         river_call_medium_threshold=round(random.uniform(0.45, 0.65), 2),
# #         river_call_large_threshold=round(random.uniform(0.65, 0.85), 2),
# #         mdf_unblocker_weight=round(random.uniform(0.75, 0.95), 2),
# #         enable_dry_slowplay_trap=random.choice([False, False, True]),
# #         enable_oop_check_raise_trap=True,
# #         enable_blocker_pure_bluffs=True,
# #         enable_float_and_stab=True,
# #         enable_multiway_contraction=True,
# #         enable_spr_allin_commit=True,
# #         enable_unblocker_river_calls=True
# #     )

# # def mutate_genome(parent: StrategyGenome, child_name: str, mutation_rate: float = 0.20) -> StrategyGenome:
# #     def mutate_float(val: float, low: float, high: float, scale: float = 0.05) -> float:
# #         if random.random() < mutation_rate:
# #             delta = random.gauss(0, scale)
# #             return round(max(low, min(high, val + delta)), 3)
# #         return val

# #     def mutate_bool(val: bool) -> bool:
# #         return (not val) if random.random() < (mutation_rate * 0.3) else val

# #     return StrategyGenome(
# #         name=child_name,
# #         open_size_ip=mutate_float(parent.open_size_ip, 2.20, 3.50, 0.1),
# #         open_size_oop=mutate_float(parent.open_size_oop, 2.30, 3.80, 0.1),
# #         three_bet_multiplier=mutate_float(parent.three_bet_multiplier, 2.50, 4.20, 0.15),
# #         three_bet_extra_chips=random.choice([60, 90, 100, 120, 150]) if random.random() < mutation_rate else parent.three_bet_extra_chips,
# #         three_bet_bluff_freq=mutate_float(parent.three_bet_bluff_freq, 0.35, 0.65, 0.05),
# #         cbet_base_fraction=mutate_float(parent.cbet_base_fraction, 0.20, 0.45, 0.04),
# #         cbet_elasticity_slope=mutate_float(parent.cbet_elasticity_slope, 0.30, 0.75, 0.05),
# #         dry_cbet_freq=mutate_float(parent.dry_cbet_freq, 0.70, 0.95, 0.04),
# #         flop_check_raise_freq=mutate_float(parent.flop_check_raise_freq, 0.30, 0.60, 0.05),
# #         flop_float_freq=mutate_float(parent.flop_float_freq, 0.20, 0.50, 0.05),
# #         turn_probe_freq_blank=mutate_float(parent.turn_probe_freq_blank, 0.60, 0.85, 0.05),
# #         turn_probe_freq_scare=mutate_float(parent.turn_probe_freq_scare, 0.25, 0.55, 0.05),
# #         turn_probe_size_blank=mutate_float(parent.turn_probe_size_blank, 0.35, 0.60, 0.04),
# #         turn_probe_size_scare=mutate_float(parent.turn_probe_size_scare, 0.65, 1.15, 0.08),
# #         turn_barrel_freq_blank=mutate_float(parent.turn_barrel_freq_blank, 0.50, 0.75, 0.05),
# #         turn_barrel_freq_scare=mutate_float(parent.turn_barrel_freq_scare, 0.30, 0.60, 0.05),
# #         turn_barrel_size_blank=mutate_float(parent.turn_barrel_size_blank, 0.45, 0.70, 0.05),
# #         turn_barrel_size_scare=mutate_float(parent.turn_barrel_size_scare, 0.65, 1.10, 0.08),
# #         turn_semi_bluff_freq=mutate_float(parent.turn_semi_bluff_freq, 0.35, 0.60, 0.04),
# #         river_value_fraction=mutate_float(parent.river_value_fraction, 0.55, 1.20, 0.08),
# #         river_thin_value_freq=mutate_float(parent.river_thin_value_freq, 0.08, 0.22, 0.03),
# #         river_thin_value_fraction=mutate_float(parent.river_thin_value_fraction, 0.20, 0.38, 0.03),
# #         river_bluff_alpha_blank=mutate_float(parent.river_bluff_alpha_blank, 0.68, 0.85, 0.03),
# #         river_bluff_alpha_scare=mutate_float(parent.river_bluff_alpha_scare, 0.75, 0.95, 0.03),
# #         river_overbet_jam_blank_freq=mutate_float(parent.river_overbet_jam_blank_freq, 0.05, 0.25, 0.03),
# #         river_overbet_jam_scare_freq=mutate_float(parent.river_overbet_jam_scare_freq, 0.15, 0.45, 0.05),
# #         defense_mdf_vs_single_barrel=mutate_float(parent.defense_mdf_vs_single_barrel, 0.85, 1.05, 0.04),
# #         defense_mdf_vs_double_barrel=mutate_float(parent.defense_mdf_vs_double_barrel, 0.75, 0.95, 0.04),
# #         defense_mdf_vs_triple_barrel=mutate_float(parent.defense_mdf_vs_triple_barrel, 0.60, 0.85, 0.04),
# #         river_call_small_threshold=mutate_float(parent.river_call_small_threshold, 0.25, 0.45, 0.03),
# #         river_call_medium_threshold=mutate_float(parent.river_call_medium_threshold, 0.45, 0.65, 0.03),
# #         river_call_large_threshold=mutate_float(parent.river_call_large_threshold, 0.65, 0.85, 0.03),
# #         mdf_unblocker_weight=mutate_float(parent.mdf_unblocker_weight, 0.75, 0.95, 0.04),
# #         enable_dry_slowplay_trap=mutate_bool(parent.enable_dry_slowplay_trap),
# #         enable_oop_check_raise_trap=mutate_bool(parent.enable_oop_check_raise_trap),
# #         enable_blocker_pure_bluffs=mutate_bool(parent.enable_blocker_pure_bluffs),
# #         enable_float_and_stab=mutate_bool(parent.enable_float_and_stab),
# #         enable_multiway_contraction=parent.enable_multiway_contraction,
# #         enable_spr_allin_commit=parent.enable_spr_allin_commit,
# #         enable_unblocker_river_calls=parent.enable_unblocker_river_calls,
# #         spr_commit_threshold=mutate_float(parent.spr_commit_threshold, 1.70, 2.30, 0.05)
# #     )

# # def crossover_genomes(p1: StrategyGenome, p2: StrategyGenome, child_name: str) -> StrategyGenome:
# #     choose = lambda a, b: a if random.random() < 0.5 else b
# #     return StrategyGenome(
# #         name=child_name,
# #         open_size_ip=choose(p1.open_size_ip, p2.open_size_ip),
# #         open_size_oop=choose(p1.open_size_oop, p2.open_size_oop),
# #         three_bet_multiplier=choose(p1.three_bet_multiplier, p2.three_bet_multiplier),
# #         three_bet_extra_chips=choose(p1.three_bet_extra_chips, p2.three_bet_extra_chips),
# #         three_bet_bluff_freq=choose(p1.three_bet_bluff_freq, p2.three_bet_bluff_freq),
# #         cbet_base_fraction=choose(p1.cbet_base_fraction, p2.cbet_base_fraction),
# #         cbet_elasticity_slope=choose(p1.cbet_elasticity_slope, p2.cbet_elasticity_slope),
# #         dry_cbet_freq=choose(p1.dry_cbet_freq, p2.dry_cbet_freq),
# #         flop_check_raise_freq=choose(p1.flop_check_raise_freq, p2.flop_check_raise_freq),
# #         flop_float_freq=choose(p1.flop_float_freq, p2.flop_float_freq),
# #         turn_probe_freq_blank=choose(p1.turn_probe_freq_blank, p2.turn_probe_freq_blank),
# #         turn_probe_freq_scare=choose(p1.turn_probe_freq_scare, p2.turn_probe_freq_scare),
# #         turn_probe_size_blank=choose(p1.turn_probe_size_blank, p2.turn_probe_size_blank),
# #         turn_probe_size_scare=choose(p1.turn_probe_size_scare, p2.turn_probe_size_scare),
# #         turn_barrel_freq_blank=choose(p1.turn_barrel_freq_blank, p2.turn_barrel_freq_blank),
# #         turn_barrel_freq_scare=choose(p1.turn_barrel_freq_scare, p2.turn_barrel_freq_scare),
# #         turn_barrel_size_blank=choose(p1.turn_barrel_size_blank, p2.turn_barrel_size_blank),
# #         turn_barrel_size_scare=choose(p1.turn_barrel_size_scare, p2.turn_barrel_size_scare),
# #         turn_semi_bluff_freq=choose(p1.turn_semi_bluff_freq, p2.turn_semi_bluff_freq),
# #         river_value_fraction=choose(p1.river_value_fraction, p2.river_value_fraction),
# #         river_thin_value_freq=choose(p1.river_thin_value_freq, p2.river_thin_value_freq),
# #         river_thin_value_fraction=choose(p1.river_thin_value_fraction, p2.river_thin_value_fraction),
# #         river_bluff_alpha_blank=choose(p1.river_bluff_alpha_blank, p2.river_bluff_alpha_blank),
# #         river_bluff_alpha_scare=choose(p1.river_bluff_alpha_scare, p2.river_bluff_alpha_scare),
# #         river_overbet_jam_blank_freq=choose(p1.river_overbet_jam_blank_freq, p2.river_overbet_jam_blank_freq),
# #         river_overbet_jam_scare_freq=choose(p1.river_overbet_jam_scare_freq, p2.river_overbet_jam_scare_freq),
# #         defense_mdf_vs_single_barrel=choose(p1.defense_mdf_vs_single_barrel, p2.defense_mdf_vs_single_barrel),
# #         defense_mdf_vs_double_barrel=choose(p1.defense_mdf_vs_double_barrel, p2.defense_mdf_vs_double_barrel),
# #         defense_mdf_vs_triple_barrel=choose(p1.defense_mdf_vs_triple_barrel, p2.defense_mdf_vs_triple_barrel),
# #         river_call_small_threshold=choose(p1.river_call_small_threshold, p2.river_call_small_threshold),
# #         river_call_medium_threshold=choose(p1.river_call_medium_threshold, p2.river_call_medium_threshold),
# #         river_call_large_threshold=choose(p1.river_call_large_threshold, p2.river_call_large_threshold),
# #         mdf_unblocker_weight=choose(p1.mdf_unblocker_weight, p2.mdf_unblocker_weight),
# #         enable_dry_slowplay_trap=choose(p1.enable_dry_slowplay_trap, p2.enable_dry_slowplay_trap),
# #         enable_oop_check_raise_trap=choose(p1.enable_oop_check_raise_trap, p2.enable_oop_check_raise_trap),
# #         enable_blocker_pure_bluffs=choose(p1.enable_blocker_pure_bluffs, p2.enable_blocker_pure_bluffs),
# #         enable_float_and_stab=choose(p1.enable_float_and_stab, p2.enable_float_and_stab),
# #         enable_multiway_contraction=True,
# #         enable_spr_allin_commit=True,
# #         enable_unblocker_river_calls=True,
# #         spr_commit_threshold=choose(p1.spr_commit_threshold, p2.spr_commit_threshold)
# #     )

# # @dataclass
# # class GenomeEvaluationResult:
# #     genome: StrategyGenome
# #     fitness_score: float
# #     final_stage: str
# #     stage_level: int
# #     stages_played: int
# #     total_hands: int
# #     net_chips: int
# #     bb_100: float
# #     vpip_pct: float
# #     pfr_pct: float
# #     wsd_pct: float

# # def evaluate_adversarial_fitness(population: List[StrategyGenome], locked_bosses: List[Type[BaseStrategy]], hands_per_stage: int = 2500, gen_idx: int = 1) -> List[GenomeEvaluationResult]:
# #     mutator_classes = [create_strategy_from_genome(g) for g in population]
# #     mutator_map = {c().name: g for c, g in zip(mutator_classes, population)}
# #     current_classes = mutator_classes[:]

# #     cum_hands: Dict[str, int] = {g.name: 0 for g in population}
# #     cum_chips: Dict[str, int] = {g.name: 0 for g in population}
# #     cum_vpip: Dict[str, int] = {g.name: 0 for g in population}
# #     cum_pfr: Dict[str, int] = {g.name: 0 for g in population}
# #     cum_wtsd: Dict[str, int] = {g.name: 0 for g in population}
# #     cum_wsd: Dict[str, int] = {g.name: 0 for g in population}
# #     stage_level: Dict[str, int] = {g.name: 1 for g in population}
# #     stage_reached: Dict[str, str] = {g.name: "Round 1 Cut" for g in population}
# #     stages_played: Dict[str, int] = {g.name: 0 for g in population}

# #     stage_idx = 1

# #     while len(current_classes) > 1:
# #         n_curr = len(current_classes)
# #         sample_bosses = random.sample(locked_bosses, min(len(locked_bosses), n_curr))
# #         mixed_classes = current_classes + sample_bosses

# #         instances = [c() for c in mixed_classes]
# #         t_stage = time.time()

# #         if n_curr == 2:
# #             formats = [2]
# #             stage_title = f"STAGE {stage_idx} (FINAL): 1v1 HEADS-UP SHOWDOWN"
# #         elif n_curr <= 4:
# #             formats = [2, 3, 4]
# #             stage_title = f"STAGE {stage_idx} (SEMIFINALS): FINAL FOUR"
# #         elif n_curr <= 8:
# #             formats = [2, 3, 6]
# #             stage_title = f"STAGE {stage_idx}: ELITE EIGHT"
# #         else:
# #             formats = [2, 3, 6, 9]
# #             stage_title = f"STAGE {stage_idx}: ROUND OF {n_curr}"

# #         stacks = {s.name: CONFIG_STARTING_STACK for s in instances}
# #         stage_delta: Dict[str, int] = {s.name: 0 for s in instances}

# #         for h in range(hands_per_stage):
# #             req_n = formats[h % len(formats)]
# #             sel_n = min(req_n, len(instances))
# #             selected = random.sample(instances, sel_n)
# #             button = h % sel_n

# #             for s in selected:
# #                 if stacks[s.name] < 200:
# #                     stacks[s.name] = CONFIG_STARTING_STACK

# #             pre_st = [stacks[s.name] for s in selected]
# #             post_st, telemetry = play_single_hand(selected, pre_st[:], button, num_players=sel_n)

# #             for i, s in enumerate(selected):
# #                 d = post_st[i] - pre_st[i]
# #                 stacks[s.name] = post_st[i]
# #                 stage_delta[s.name] += d

# #                 if s.name in mutator_map:
# #                     cum_hands[s.name] += 1
# #                     cum_chips[s.name] += d
# #                     if telemetry[i]['vpip']: cum_vpip[s.name] += 1
# #                     if telemetry[i]['pfr']: cum_pfr[s.name] += 1
# #                     if telemetry[i]['wtsd']: cum_wtsd[s.name] += 1
# #                     if telemetry[i]['wsd']: cum_wsd[s.name] += 1

# #         for s in instances:
# #             if s.name in mutator_map:
# #                 stages_played[s.name] += 1

# #         stage_time = time.time() - t_stage

# #         mutator_deltas = {c().name: stage_delta[c().name] for c in current_classes}
# #         ranked_mutators = sorted(current_classes, key=lambda c: mutator_deltas[c().name], reverse=True)
# #         leader_s = ranked_mutators[0]().name
# #         leader_net = mutator_deltas[leader_s]

# #         if n_curr == 2:
# #             champ_name = ranked_mutators[0]().name
# #             runner_name = ranked_mutators[1]().name
# #             stage_level[champ_name] = 99
# #             stage_level[runner_name] = 98
# #             stage_reached[champ_name] = "1st Place (CHAMPION)"
# #             stage_reached[runner_name] = "2nd Place (Runner-Up)"

# #             print(f"    >>> {stage_title} in {stage_time:.2f}s")
# #             print(f"        Heads-Up Winner: {champ_name} ({leader_net:+,} chips)")
# #             print(f"        Heads-Up Runner: {runner_name} ({mutator_deltas[runner_name]:+,} chips)")
# #             break

# #         advance_n = max(2, n_curr // 2)
# #         survivors = ranked_mutators[:advance_n]
# #         eliminated = ranked_mutators[advance_n:]

# #         cut_label = f"Stage {stage_idx} Cut (Top {n_curr})"
# #         for c in eliminated:
# #             name = c().name
# #             stage_level[name] = stage_idx
# #             stage_reached[name] = cut_label

# #         print(f"    >>> {stage_title} in {stage_time:.2f}s | Mutator Leader: {leader_s} ({leader_net:+,} chips)")
# #         print(f"        Cut: Top {advance_n} advance to Stage {stage_idx + 1} ({len(eliminated)} genomes eliminated)")

# #         current_classes = survivors
# #         stage_idx += 1

# #     results: List[GenomeEvaluationResult] = []
# #     for g in population:
# #         name = g.name
# #         hands = cum_hands[name]
# #         chips = cum_chips[name]
# #         bb100 = (chips / float(CONFIG_BB_AMOUNT)) * (100.0 / hands) if hands > 0 else 0.0
# #         vpip = (cum_vpip[name] / hands * 100.0) if hands > 0 else 0.0
# #         pfr = (cum_pfr[name] / hands * 100.0) if hands > 0 else 0.0
# #         wsd = (cum_wsd[name] / cum_wtsd[name] * 100.0) if cum_wtsd[name] > 0 else 0.0

# #         fitness = (stage_level[name] * 1000.0) + (bb100 * 15.0) + (wsd * 2.0)

# #         results.append(GenomeEvaluationResult(
# #             genome=g,
# #             fitness_score=fitness,
# #             final_stage=stage_reached[name],
# #             stage_level=stage_level[name],
# #             stages_played=stages_played[name],
# #             total_hands=hands,
# #             net_chips=chips,
# #             bb_100=bb100,
# #             vpip_pct=vpip,
# #             pfr_pct=pfr,
# #             wsd_pct=wsd
# #         ))

# #     return sorted(results, key=lambda r: (r.stage_level, r.fitness_score), reverse=True)

# # def seed_elite_population(pop_size: int = 32) -> List[StrategyGenome]:
# #     """
# #     ELITE SEEDING:
# #     Extracts top genomes from champion_genome.json, the genomes/ vault,
# #     and strategies.py rather than starting from raw random noise.
# #     """
# #     seeds: List[StrategyGenome] = []

# #     # 1. Load active champion if available
# #     if os.path.exists("champion_genome.json"):
# #         try:
# #             with open("champion_genome.json", "r") as f:
# #                 d = json.load(f)
# #                 seeds.append(StrategyGenome(**d))
# #         except Exception: pass

# #     # 2. Load vaulted historical champions
# #     vault_dir = "genomes"
# #     if os.path.exists(vault_dir):
# #         for fn in sorted(os.listdir(vault_dir)):
# #             if fn.endswith(".json"):
# #                 try:
# #                     with open(os.path.join(vault_dir, fn), "r") as f:
# #                         d = json.load(f)
# #                         seeds.append(StrategyGenome(**d))
# #                 except Exception: pass

# #     # 3. Create initial population seeded from champions + targeted mutations
# #     population: List[StrategyGenome] = []
    
# #     # Add unmutated elite seeds
# #     for i, s in enumerate(seeds[:pop_size // 4]):
# #         cloned = StrategyGenome(**s.__dict__)
# #         cloned.name = f"Seed_Elite_{i+1:02d}"
# #         population.append(cloned)

# #     # Breed mutations from elite seeds
# #     while len(population) < (pop_size * 3 // 4) and seeds:
# #         parent = random.choice(seeds)
# #         mutated = mutate_genome(parent, f"Seed_Mutant_{len(population)+1:02d}", mutation_rate=0.18)
# #         population.append(mutated)

# #     # Fill remainder with fresh exploratory genomes
# #     while len(population) < pop_size:
# #         population.append(create_random_genome(f"Explorer_{len(population)+1:02d}"))

# #     return population

# # def print_generation_leaderboard(results: List[GenomeEvaluationResult], top_n: int = 8):
# #     print("\n" + "-" * 115)
# #     print(f"{'GENERATION TOP SURVIVORS LEADERBOARD':^115}")
# #     print("-" * 115)
# #     header = f"{'Rank':<5}{'Genome Name':<24}{'Stage Reached':<22}{'Net Chips':<13}{'bb/100':<10}{'W$SD%':<8}{'3B-Mult':<9}{'3B-Blf%':<9}{'Riv-α':<7}{'MDF-Unb':<8}"
# #     print(header)
# #     print("-" * 115)

# #     for rank, r in enumerate(results[:top_n], 1):
# #         g = r.genome
# #         sign = "+" if r.net_chips > 0 else ""
# #         chips_str = f"{sign}{r.net_chips:,}"
# #         bb_str = f"{sign}{r.bb_100:.2f}"
# #         print(f"#{rank:<4}{g.name:<24}{r.final_stage:<22}{chips_str:<13}{bb_str:<10}{r.wsd_pct:>5.1f}%   {g.three_bet_multiplier:>4.2f}x   {g.three_bet_bluff_freq*100:>5.1f}%   {g.river_bluff_alpha_blank:>4.2f}   {g.mdf_unblocker_weight:>5.2f}")
# #     print("-" * 115)

# # def print_champion_dna_blueprint(g: StrategyGenome, title: str = "GLOBAL CHAMPION DNA BLUEPRINT"):
# #     print("\n" + "=" * 85)
# #     print(f"  [GENOME DNA BLUEPRINT] {title}: {g.name}")
# #     print("=" * 85)
# #     print("  • PREFLOP PARAMETERS:")
# #     print(f"      Open Sizing:       IP: {g.open_size_ip:.2f}bb | OOP: {g.open_size_oop:.2f}bb")
# #     print(f"      3-Betting:         {g.three_bet_multiplier:.2f}x sizing (+{g.three_bet_extra_chips} chips) | Bluff Frequency: {g.three_bet_bluff_freq*100:.1f}%")
# #     print("  • FLOP CONTINUATION & AMBUSH:")
# #     print(f"      Dry Texture C-Bet: {g.dry_cbet_freq*100:.1f}% freq | Base Size: {g.cbet_base_fraction*100:.1f}% pot | Elastic Slope: {g.cbet_elasticity_slope:.2f}")
# #     print(f"      OOP Check-Raise:   {g.flop_check_raise_freq*100:.1f}% trap freq | Float in Position: {g.flop_float_freq*100:.1f}%")
# #     print("  • SUBGAME TURN TENSORS (BLANK VS SCARE):")
# #     print(f"      Probe on Blank:    {g.turn_probe_freq_blank*100:.1f}% freq ({g.turn_probe_size_blank*100:.1f}% pot) | Probe on Scare: {g.turn_probe_freq_scare*100:.1f}% ({g.turn_probe_size_scare*100:.1f}% pot)")
# #     print(f"      Barrel on Blank:   {g.turn_barrel_freq_blank*100:.1f}% freq ({g.turn_barrel_size_blank*100:.1f}% pot) | Barrel on Scare:{g.turn_barrel_freq_scare*100:.1f}% ({g.turn_barrel_size_scare*100:.1f}% pot)")
# #     print("  • SUBGAME RIVER TENSORS (BLANK VS SCARE):")
# #     print(f"      Bluff on Blank:    α x {g.river_bluff_alpha_blank:.2f} | Bluff on Scare: α x {g.river_bluff_alpha_scare:.2f}")
# #     print(f"      Overbet Jam Freq:  Blank: {g.river_overbet_jam_blank_freq*100:.1f}% | Scare: {g.river_overbet_jam_scare_freq*100:.1f}%")
# #     print("  • DEFENSE MATRIX & LINE-MEMORY MDF:")
# #     print(f"      MDF Defense:       Single-Barrel: {g.defense_mdf_vs_single_barrel:.2f}x | Double: {g.defense_mdf_vs_double_barrel:.2f}x | Triple: {g.defense_mdf_vs_triple_barrel:.2f}x")
# #     print(f"      Calling Matrix:    Small Bet Threshold: {g.river_call_small_threshold:.2f} | Med: {g.river_call_medium_threshold:.2f} | Large: {g.river_call_large_threshold:.2f}")
# #     print(f"      Overbet Defense:   Unblockers Only: {g.river_call_overbet_unblocker_only} | Weight: {g.mdf_unblocker_weight:.2f}")
# #     print(f"      Commitment Shove:  SPR <= {g.spr_commit_threshold:.2f} | Slowplay Trapping Active: {g.enable_dry_slowplay_trap}")
# #     print("=" * 85)

# # def print_population_drift_telemetry(population: List[StrategyGenome]):
# #     n = float(len(population))
# #     mean_3b_mult = sum(g.three_bet_multiplier for g in population) / n
# #     mean_3b_bluff = sum(g.three_bet_bluff_freq for g in population) / n * 100.0
# #     mean_cbet_freq = sum(g.dry_cbet_freq for g in population) / n * 100.0
# #     mean_probe_blank = sum(g.turn_probe_freq_blank for g in population) / n * 100.0
# #     mean_probe_scare = sum(g.turn_probe_freq_scare for g in population) / n * 100.0
# #     mean_alpha_blank = sum(g.river_bluff_alpha_blank for g in population) / n
# #     mean_alpha_scare = sum(g.river_bluff_alpha_scare for g in population) / n

# #     print("  [POPULATION GENETIC CONVERGENCE]")
# #     print(f"    • 3B-Multiplier:       {mean_3b_mult:.2f}x        | 3B-Bluff:             {mean_3b_bluff:.1f}%")
# #     print(f"    • Flop C-Bet:          {mean_cbet_freq:.1f}%        | Flop Check-Raise:     {sum(g.flop_check_raise_freq for g in population)/n*100.0:.1f}%")
# #     print(f"    • Turn Probe (Blank):  {mean_probe_blank:.1f}%        | Turn Probe (Scare):   {mean_probe_scare:.1f}%")
# #     print(f"    • River Alpha (Blank): {mean_alpha_blank:.2f}         | River Alpha (Scare):  {mean_alpha_scare:.2f}")

# # def run_evolutionary_optimization(generations: int = 5, pop_size: int = 32, hands_per_stage: int = 2500):
# #     os.makedirs("genomes", exist_ok=True)
# #     print("\n" + "=" * 95)
# #     print("     ♠ PRO NLHE ELITE-SEEDED ADVERSARIAL GENOME OPTIMIZER (--optimize)")
# #     print(f"     Generations: {generations} | Population: {pop_size} Genomes | Hands/Stage: {hands_per_stage:,}")
# #     print("=" * 95)

# #     print(">>> Seeding Generation 0 from Top Vaulted Champions & Strategy Baseline...")
# #     population = seed_elite_population(pop_size=pop_size)
# #     print(f"    Seeded {len(population)} elite chromosomes successfully.")

# #     best_overall_result: Optional[GenomeEvaluationResult] = None
# #     all_time_hall_of_fame: List[GenomeEvaluationResult] = []

# #     locked_bosses = strategies.ALL_STRATEGIES[:]
# #     print(f"Loaded {len(locked_bosses)} Locked Bosses from Arena Roster & Vault.")

# #     t_total_start = time.time()

# #     for gen in range(1, generations + 1):
# #         print(f"\n{'='*95}")
# #         print(f"GENERATION {gen} / {generations} — RUNNING ADVERSARIAL 50% CUT GAUNTLET LEAGUE")
# #         print(f"{'='*95}")

# #         results = evaluate_adversarial_fitness(population, locked_bosses, hands_per_stage=hands_per_stage, gen_idx=gen)
# #         champ_res = results[0]

# #         print_generation_leaderboard(results, top_n=8)
# #         print_population_drift_telemetry(population)

# #         is_new_best = False
# #         if best_overall_result is None or champ_res.fitness_score > best_overall_result.fitness_score:
# #             best_overall_result = champ_res
# #             is_new_best = True

# #         all_time_hall_of_fame.append(champ_res)
# #         all_time_hall_of_fame = sorted(all_time_hall_of_fame, key=lambda r: (r.stage_level, r.fitness_score), reverse=True)[:5]

# #         title = f"GENERATION {gen} CHAMPION" + (" [NEW GLOBAL RECORD]" if is_new_best else "")
# #         print_champion_dna_blueprint(champ_res.genome, title=title)

# #         # ADVERSARIAL LOCK-IN: Save Champion to Vault & add to Boss Pool
# #         timestamp = int(time.time())
# #         bb_str = f"{champ_res.bb_100:.1f}bb".replace(".", "p")
# #         filename = f"genomes/champion_G{gen}_{bb_str}_{timestamp}.json"

# #         champ_res.genome.name = f"Evolved_Boss_G{gen}_{bb_str}"
# #         with open(filename, "w") as f:
# #             json.dump(champ_res.genome.__dict__, f, indent=2)

# #         # Also update champion_genome.json for immediate live use
# #         with open("champion_genome.json", "w") as f:
# #             json.dump(champ_res.genome.__dict__, f, indent=2)

# #         new_boss_cls = create_strategy_from_genome(champ_res.genome)
# #         locked_bosses.append(new_boss_cls)
# #         print(f"    [VAULTED] Champion added to Boss Pool and saved to '{filename}'")

# #         if gen == generations:
# #             break

# #         survivors = [r.genome for r in results[:pop_size // 2]]
# #         next_generation: List[StrategyGenome] = []

# #         elite_count = max(2, pop_size // 4)
# #         for i, elite_g in enumerate(survivors[:elite_count]):
# #             cloned = StrategyGenome(**elite_g.__dict__)
# #             cloned.name = f"Elite_G{gen}_{i+1:02d}"
# #             next_generation.append(cloned)

# #         child_idx = len(next_generation) + 1
# #         while len(next_generation) < pop_size:
# #             p1 = random.choice(survivors)
# #             p2 = random.choice(survivors)
# #             child_name = f"Mutator_G{gen}_{child_idx:02d}"

# #             if random.random() < 0.70:
# #                 child = crossover_genomes(p1, p2, child_name)
# #             else:
# #                 child = mutate_genome(p1, child_name, mutation_rate=0.20)

# #             child = mutate_genome(child, child_name, mutation_rate=0.15)
# #             next_generation.append(child)
# #             child_idx += 1

# #         population = next_generation

# #     total_time = time.time() - t_total_start

# #     print("\n" + "=" * 95)
# #     print("                    ADVERSARIAL EVOLUTIONARY SEARCH COMPLETE!")
# #     print(f"     Total Runtime: {total_time:.2f}s | Average Gen Time: {total_time/generations:.2f}s")
# #     print("=" * 95)

# #     if best_overall_result:
# #         print_champion_dna_blueprint(best_overall_result.genome, title="ULTIMATE APEX CHAMPION (OPTIMAL CONVERGENCE)")

# #     print("\n" + "-" * 95)
# #     print(f"{'ALL-TIME GENERATION CHAMPIONS HALL OF FAME':^95}")
# #     print("-" * 95)
# #     header = f"{'Rank':<5}{'Genome Name':<30}{'Final Finish':<24}{'Net Chips':<14}{'bb/100':<10}{'W$SD%':<8}"
# #     print(header)
# #     print("-" * 95)
# #     for r_idx, r in enumerate(all_time_hall_of_fame, 1):
# #         sign = "+" if r.net_chips > 0 else ""
# #         print(f"#{r_idx:<4}{r.genome.name:<30}{r.final_stage:<24}{sign}{r.net_chips:<13,}{sign}{r.bb_100:.2f}     {r.wsd_pct:>5.1f}%")
# #     print("-" * 95)
# #     print(f"Vaulted champions will automatically be loaded in future simulations.")
# #     print("The championship genome is now ready to play in the main arena and web GUI!\n")



# # ==============================================================================
# # ELITE-SEEDED ADVERSARIAL GENOME OPTIMIZER (--optimize MODE)
# # Progressive Survivor League with Deep Subgame DNA & Pre-Seeded Breeding
# # ==============================================================================

# import argparse
# import json
# import os
# import random
# import time
# from dataclasses import dataclass
# from typing import List, Dict, Tuple, Optional, Type

# from constants import CONFIG_STARTING_STACK, CONFIG_BB_AMOUNT, BaseStrategy
# from strategy_helpers import StrategyGenome, create_strategy_from_genome, load_vaulted_genomes
# from poker_logic import play_single_hand

# import strategies

# def create_random_genome(name: str) -> StrategyGenome:
#     return StrategyGenome(
#         name=name,
#         open_size_ip=round(random.uniform(2.20, 3.50), 2),
#         open_size_oop=round(random.uniform(2.30, 3.80), 2),
#         three_bet_multiplier=round(random.uniform(2.50, 4.20), 2),
#         three_bet_extra_chips=random.choice([60, 90, 100, 120, 150]),
#         three_bet_bluff_freq=round(random.uniform(0.35, 0.65), 2),
#         cbet_base_fraction=round(random.uniform(0.20, 0.45), 2),
#         cbet_elasticity_slope=round(random.uniform(0.30, 0.75), 2),
#         dry_cbet_freq=round(random.uniform(0.70, 0.95), 2),
#         flop_check_raise_freq=round(random.uniform(0.30, 0.60), 2),
#         flop_float_freq=round(random.uniform(0.20, 0.50), 2),
#         turn_probe_freq_blank=round(random.uniform(0.60, 0.85), 2),
#         turn_probe_freq_scare=round(random.uniform(0.25, 0.55), 2),
#         turn_probe_size_blank=round(random.uniform(0.35, 0.60), 2),
#         turn_probe_size_scare=round(random.uniform(0.65, 1.15), 2),
#         turn_barrel_freq_blank=round(random.uniform(0.50, 0.75), 2),
#         turn_barrel_freq_scare=round(random.uniform(0.30, 0.60), 2),
#         turn_barrel_size_blank=round(random.uniform(0.45, 0.70), 2),
#         turn_barrel_size_scare=round(random.uniform(0.65, 1.10), 2),
#         turn_semi_bluff_freq=round(random.uniform(0.35, 0.60), 2),
#         river_value_fraction=round(random.uniform(0.55, 1.20), 2),
#         river_thin_value_freq=round(random.uniform(0.08, 0.22), 2),
#         river_thin_value_fraction=round(random.uniform(0.20, 0.38), 2),
#         river_bluff_alpha_blank=round(random.uniform(0.68, 0.85), 2),
#         river_bluff_alpha_scare=round(random.uniform(0.75, 0.95), 2),
#         river_overbet_jam_blank_freq=round(random.uniform(0.05, 0.25), 2),
#         river_overbet_jam_scare_freq=round(random.uniform(0.15, 0.45), 2),
#         defense_mdf_vs_single_barrel=round(random.uniform(0.85, 1.05), 2),
#         defense_mdf_vs_double_barrel=round(random.uniform(0.75, 0.95), 2),
#         defense_mdf_vs_triple_barrel=round(random.uniform(0.60, 0.85), 2),
#         river_call_small_threshold=round(random.uniform(0.25, 0.45), 2),
#         river_call_medium_threshold=round(random.uniform(0.45, 0.65), 2),
#         river_call_large_threshold=round(random.uniform(0.65, 0.85), 2),
#         mdf_unblocker_weight=round(random.uniform(0.75, 0.95), 2),
#         enable_dry_slowplay_trap=random.choice([False, False, True]),
#         enable_oop_check_raise_trap=True,
#         enable_blocker_pure_bluffs=True,
#         enable_float_and_stab=True,
#         enable_multiway_contraction=True,
#         enable_spr_allin_commit=True,
#         enable_unblocker_river_calls=True,
#         spr_commit_threshold=round(random.uniform(1.70, 2.30), 2)
#     )

# def mutate_genome(parent: StrategyGenome, child_name: str, mutation_rate: float = 0.20) -> StrategyGenome:
#     def mutate_float(val: float, low: float, high: float, scale: float = 0.05) -> float:
#         if random.random() < mutation_rate:
#             delta = random.gauss(0, scale)
#             return round(max(low, min(high, val + delta)), 3)
#         return val

#     def mutate_bool(val: bool) -> bool:
#         return (not val) if random.random() < (mutation_rate * 0.3) else val

#     return StrategyGenome(
#         name=child_name,
#         open_size_ip=mutate_float(parent.open_size_ip, 2.20, 3.50, 0.1),
#         open_size_oop=mutate_float(parent.open_size_oop, 2.30, 3.80, 0.1),
#         three_bet_multiplier=mutate_float(parent.three_bet_multiplier, 2.50, 4.20, 0.15),
#         three_bet_extra_chips=random.choice([60, 90, 100, 120, 150]) if random.random() < mutation_rate else parent.three_bet_extra_chips,
#         three_bet_bluff_freq=mutate_float(parent.three_bet_bluff_freq, 0.35, 0.65, 0.05),
#         cbet_base_fraction=mutate_float(parent.cbet_base_fraction, 0.20, 0.45, 0.04),
#         cbet_elasticity_slope=mutate_float(parent.cbet_elasticity_slope, 0.30, 0.75, 0.05),
#         dry_cbet_freq=mutate_float(parent.dry_cbet_freq, 0.70, 0.95, 0.04),
#         flop_check_raise_freq=mutate_float(parent.flop_check_raise_freq, 0.30, 0.60, 0.05),
#         flop_float_freq=mutate_float(parent.flop_float_freq, 0.20, 0.50, 0.05),
#         turn_probe_freq_blank=mutate_float(parent.turn_probe_freq_blank, 0.60, 0.85, 0.05),
#         turn_probe_freq_scare=mutate_float(parent.turn_probe_freq_scare, 0.25, 0.55, 0.05),
#         turn_probe_size_blank=mutate_float(parent.turn_probe_size_blank, 0.35, 0.60, 0.04),
#         turn_probe_size_scare=mutate_float(parent.turn_probe_size_scare, 0.65, 1.15, 0.08),
#         turn_barrel_freq_blank=mutate_float(parent.turn_barrel_freq_blank, 0.50, 0.75, 0.05),
#         turn_barrel_freq_scare=mutate_float(parent.turn_barrel_freq_scare, 0.30, 0.60, 0.05),
#         turn_barrel_size_blank=mutate_float(parent.turn_barrel_size_blank, 0.45, 0.70, 0.05),
#         turn_barrel_size_scare=mutate_float(parent.turn_barrel_size_scare, 0.65, 1.10, 0.08),
#         turn_semi_bluff_freq=mutate_float(parent.turn_semi_bluff_freq, 0.35, 0.60, 0.04),
#         river_value_fraction=mutate_float(parent.river_value_fraction, 0.55, 1.20, 0.08),
#         river_thin_value_freq=mutate_float(parent.river_thin_value_freq, 0.08, 0.22, 0.03),
#         river_thin_value_fraction=mutate_float(parent.river_thin_value_fraction, 0.20, 0.38, 0.03),
#         river_bluff_alpha_blank=mutate_float(parent.river_bluff_alpha_blank, 0.68, 0.85, 0.03),
#         river_bluff_alpha_scare=mutate_float(parent.river_bluff_alpha_scare, 0.75, 0.95, 0.03),
#         river_overbet_jam_blank_freq=mutate_float(parent.river_overbet_jam_blank_freq, 0.05, 0.25, 0.03),
#         river_overbet_jam_scare_freq=mutate_float(parent.river_overbet_jam_scare_freq, 0.15, 0.45, 0.05),
#         defense_mdf_vs_single_barrel=mutate_float(parent.defense_mdf_vs_single_barrel, 0.85, 1.05, 0.04),
#         defense_mdf_vs_double_barrel=mutate_float(parent.defense_mdf_vs_double_barrel, 0.75, 0.95, 0.04),
#         defense_mdf_vs_triple_barrel=mutate_float(parent.defense_mdf_vs_triple_barrel, 0.60, 0.85, 0.04),
#         river_call_small_threshold=mutate_float(parent.river_call_small_threshold, 0.25, 0.45, 0.03),
#         river_call_medium_threshold=mutate_float(parent.river_call_medium_threshold, 0.45, 0.65, 0.03),
#         river_call_large_threshold=mutate_float(parent.river_call_large_threshold, 0.65, 0.85, 0.03),
#         mdf_unblocker_weight=mutate_float(parent.mdf_unblocker_weight, 0.75, 0.95, 0.04),
#         enable_dry_slowplay_trap=mutate_bool(parent.enable_dry_slowplay_trap),
#         enable_oop_check_raise_trap=mutate_bool(parent.enable_oop_check_raise_trap),
#         enable_blocker_pure_bluffs=mutate_bool(parent.enable_blocker_pure_bluffs),
#         enable_float_and_stab=mutate_bool(parent.enable_float_and_stab),
#         enable_multiway_contraction=parent.enable_multiway_contraction,
#         enable_spr_allin_commit=parent.enable_spr_allin_commit,
#         enable_unblocker_river_calls=parent.enable_unblocker_river_calls,
#         spr_commit_threshold=mutate_float(parent.spr_commit_threshold, 1.70, 2.30, 0.05)
#     )

# def crossover_genomes(p1: StrategyGenome, p2: StrategyGenome, child_name: str) -> StrategyGenome:
#     choose = lambda a, b: a if random.random() < 0.5 else b
#     return StrategyGenome(
#         name=child_name,
#         open_size_ip=choose(p1.open_size_ip, p2.open_size_ip),
#         open_size_oop=choose(p1.open_size_oop, p2.open_size_oop),
#         three_bet_multiplier=choose(p1.three_bet_multiplier, p2.three_bet_multiplier),
#         three_bet_extra_chips=choose(p1.three_bet_extra_chips, p2.three_bet_extra_chips),
#         three_bet_bluff_freq=choose(p1.three_bet_bluff_freq, p2.three_bet_bluff_freq),
#         cbet_base_fraction=choose(p1.cbet_base_fraction, p2.cbet_base_fraction),
#         cbet_elasticity_slope=choose(p1.cbet_elasticity_slope, p2.cbet_elasticity_slope),
#         dry_cbet_freq=choose(p1.dry_cbet_freq, p2.dry_cbet_freq),
#         flop_check_raise_freq=choose(p1.flop_check_raise_freq, p2.flop_check_raise_freq),
#         flop_float_freq=choose(p1.flop_float_freq, p2.flop_float_freq),
#         turn_probe_freq_blank=choose(p1.turn_probe_freq_blank, p2.turn_probe_freq_blank),
#         turn_probe_freq_scare=choose(p1.turn_probe_freq_scare, p2.turn_probe_freq_scare),
#         turn_probe_size_blank=choose(p1.turn_probe_size_blank, p2.turn_probe_size_blank),
#         turn_probe_size_scare=choose(p1.turn_probe_size_scare, p2.turn_probe_size_scare),
#         turn_barrel_freq_blank=choose(p1.turn_barrel_freq_blank, p2.turn_barrel_freq_blank),
#         turn_barrel_freq_scare=choose(p1.turn_barrel_freq_scare, p2.turn_barrel_freq_scare),
#         turn_barrel_size_blank=choose(p1.turn_barrel_size_blank, p2.turn_barrel_size_blank),
#         turn_barrel_size_scare=choose(p1.turn_barrel_size_scare, p2.turn_barrel_size_scare),
#         turn_semi_bluff_freq=choose(p1.turn_semi_bluff_freq, p2.turn_semi_bluff_freq),
#         river_value_fraction=choose(p1.river_value_fraction, p2.river_value_fraction),
#         river_thin_value_freq=choose(p1.river_thin_value_freq, p2.river_thin_value_freq),
#         river_thin_value_fraction=choose(p1.river_thin_value_fraction, p2.river_thin_value_fraction),
#         river_bluff_alpha_blank=choose(p1.river_bluff_alpha_blank, p2.river_bluff_alpha_blank),
#         river_bluff_alpha_scare=choose(p1.river_bluff_alpha_scare, p2.river_bluff_alpha_scare),
#         river_overbet_jam_blank_freq=choose(p1.river_overbet_jam_blank_freq, p2.river_overbet_jam_blank_freq),
#         river_overbet_jam_scare_freq=choose(p1.river_overbet_jam_scare_freq, p2.river_overbet_jam_scare_freq),
#         defense_mdf_vs_single_barrel=choose(p1.defense_mdf_vs_single_barrel, p2.defense_mdf_vs_single_barrel),
#         defense_mdf_vs_double_barrel=choose(p1.defense_mdf_vs_double_barrel, p2.defense_mdf_vs_double_barrel),
#         defense_mdf_vs_triple_barrel=choose(p1.defense_mdf_vs_triple_barrel, p2.defense_mdf_vs_triple_barrel),
#         river_call_small_threshold=choose(p1.river_call_small_threshold, p2.river_call_small_threshold),
#         river_call_medium_threshold=choose(p1.river_call_medium_threshold, p2.river_call_medium_threshold),
#         river_call_large_threshold=choose(p1.river_call_large_threshold, p2.river_call_large_threshold),
#         mdf_unblocker_weight=choose(p1.mdf_unblocker_weight, p2.mdf_unblocker_weight),
#         enable_dry_slowplay_trap=choose(p1.enable_dry_slowplay_trap, p2.enable_dry_slowplay_trap),
#         enable_oop_check_raise_trap=choose(p1.enable_oop_check_raise_trap, p2.enable_oop_check_raise_trap),
#         enable_blocker_pure_bluffs=choose(p1.enable_blocker_pure_bluffs, p2.enable_blocker_pure_bluffs),
#         enable_float_and_stab=choose(p1.enable_float_and_stab, p2.enable_float_and_stab),
#         enable_multiway_contraction=True,
#         enable_spr_allin_commit=True,
#         enable_unblocker_river_calls=True,
#         spr_commit_threshold=choose(p1.spr_commit_threshold, p2.spr_commit_threshold)
#     )

# @dataclass
# class GenomeEvaluationResult:
#     genome: StrategyGenome
#     fitness_score: float
#     final_stage: str
#     stage_level: int
#     stages_played: int
#     total_hands: int
#     net_chips: int
#     bb_100: float
#     vpip_pct: float
#     pfr_pct: float
#     wsd_pct: float

# def evaluate_adversarial_fitness(population: List[StrategyGenome], locked_bosses: List[Type[BaseStrategy]], hands_per_stage: int = 2500, gen_idx: int = 1) -> List[GenomeEvaluationResult]:
#     mutator_classes = [create_strategy_from_genome(g) for g in population]
#     mutator_map = {c().name: g for c, g in zip(mutator_classes, population)}
#     current_classes = mutator_classes[:]

#     cum_hands: Dict[str, int] = {g.name: 0 for g in population}
#     cum_chips: Dict[str, int] = {g.name: 0 for g in population}
#     cum_vpip: Dict[str, int] = {g.name: 0 for g in population}
#     cum_pfr: Dict[str, int] = {g.name: 0 for g in population}
#     cum_wtsd: Dict[str, int] = {g.name: 0 for g in population}
#     cum_wsd: Dict[str, int] = {g.name: 0 for g in population}
#     stage_level: Dict[str, int] = {g.name: 1 for g in population}
#     stage_reached: Dict[str, str] = {g.name: "Round 1 Cut" for g in population}
#     stages_played: Dict[str, int] = {g.name: 0 for g in population}

#     stage_idx = 1

#     while len(current_classes) > 1:
#         n_curr = len(current_classes)
#         sample_bosses = random.sample(locked_bosses, min(len(locked_bosses), n_curr)) if locked_bosses else []
#         mixed_classes = current_classes + sample_bosses

#         instances = [c() for c in mixed_classes]
#         t_stage = time.time()

#         if n_curr == 2:
#             formats = [2]
#             stage_title = f"STAGE {stage_idx} (FINAL): 1v1 HEADS-UP SHOWDOWN"
#         elif n_curr <= 4:
#             formats = [2, 3, 4]
#             stage_title = f"STAGE {stage_idx} (SEMIFINALS): FINAL FOUR"
#         elif n_curr <= 8:
#             formats = [2, 3, 6]
#             stage_title = f"STAGE {stage_idx}: ELITE EIGHT"
#         else:
#             formats = [2, 3, 6, 9]
#             stage_title = f"STAGE {stage_idx}: ROUND OF {n_curr}"

#         stacks = {s.name: CONFIG_STARTING_STACK for s in instances}
#         stage_delta: Dict[str, int] = {s.name: 0 for s in instances}

#         for h in range(hands_per_stage):
#             req_n = formats[h % len(formats)]
#             sel_n = min(req_n, len(instances))
#             selected = random.sample(instances, sel_n)
#             button = h % sel_n

#             for s in selected:
#                 if stacks[s.name] < 200:
#                     stacks[s.name] = CONFIG_STARTING_STACK

#             pre_st = [stacks[s.name] for s in selected]
#             post_st, telemetry = play_single_hand(selected, pre_st[:], button, num_players=sel_n)

#             for i, s in enumerate(selected):
#                 d = post_st[i] - pre_st[i]
#                 stacks[s.name] = post_st[i]
#                 stage_delta[s.name] += d

#                 if s.name in mutator_map:
#                     cum_hands[s.name] += 1
#                     cum_chips[s.name] += d
#                     if telemetry[i]['vpip']: cum_vpip[s.name] += 1
#                     if telemetry[i]['pfr']: cum_pfr[s.name] += 1
#                     if telemetry[i]['wtsd']: cum_wtsd[s.name] += 1
#                     if telemetry[i]['wsd']: cum_wsd[s.name] += 1

#         for s in instances:
#             if s.name in mutator_map:
#                 stages_played[s.name] += 1

#         stage_time = time.time() - t_stage

#         mutator_deltas = {c().name: stage_delta[c().name] for c in current_classes}
#         ranked_mutators = sorted(current_classes, key=lambda c: mutator_deltas[c().name], reverse=True)
#         leader_s = ranked_mutators[0]().name
#         leader_net = mutator_deltas[leader_s]

#         if n_curr == 2:
#             champ_name = ranked_mutators[0]().name
#             runner_name = ranked_mutators[1]().name
#             stage_level[champ_name] = 99
#             stage_level[runner_name] = 98
#             stage_reached[champ_name] = "1st Place (CHAMPION)"
#             stage_reached[runner_name] = "2nd Place (Runner-Up)"

#             print(f"    >>> {stage_title} in {stage_time:.2f}s")
#             print(f"        Heads-Up Winner: {champ_name} ({leader_net:+,} chips)")
#             print(f"        Heads-Up Runner: {runner_name} ({mutator_deltas[runner_name]:+,} chips)")
#             break

#         advance_n = max(2, n_curr // 2)
#         survivors = ranked_mutators[:advance_n]
#         eliminated = ranked_mutators[advance_n:]

#         cut_label = f"Stage {stage_idx} Cut (Top {n_curr})"
#         for c in eliminated:
#             name = c().name
#             stage_level[name] = stage_idx
#             stage_reached[name] = cut_label

#         print(f"    >>> {stage_title} in {stage_time:.2f}s | Mutator Leader: {leader_s} ({leader_net:+,} chips)")
#         print(f"        Cut: Top {advance_n} advance to Stage {stage_idx + 1} ({len(eliminated)} genomes eliminated)")

#         current_classes = survivors
#         stage_idx += 1

#     results: List[GenomeEvaluationResult] = []
#     for g in population:
#         name = g.name
#         hands = cum_hands[name]
#         chips = cum_chips[name]
#         bb100 = (chips / float(CONFIG_BB_AMOUNT)) * (100.0 / hands) if hands > 0 else 0.0
#         vpip = (cum_vpip[name] / hands * 100.0) if hands > 0 else 0.0
#         pfr = (cum_pfr[name] / hands * 100.0) if hands > 0 else 0.0
#         wsd = (cum_wsd[name] / cum_wtsd[name] * 100.0) if cum_wtsd[name] > 0 else 0.0

#         fitness = (stage_level[name] * 1000.0) + (bb100 * 15.0) + (wsd * 2.0)

#         results.append(GenomeEvaluationResult(
#             genome=g,
#             fitness_score=fitness,
#             final_stage=stage_reached[name],
#             stage_level=stage_level[name],
#             stages_played=stages_played[name],
#             total_hands=hands,
#             net_chips=chips,
#             bb_100=bb100,
#             vpip_pct=vpip,
#             pfr_pct=pfr,
#             wsd_pct=wsd
#         ))

#     return sorted(results, key=lambda r: (r.stage_level, r.fitness_score), reverse=True)

# def seed_elite_population(pop_size: int = 32) -> List[StrategyGenome]:
#     seeds: List[StrategyGenome] = []
#     valid_fields = StrategyGenome.__dataclass_fields__.keys()

#     if os.path.exists("champion_genome.json"):
#         try:
#             with open("champion_genome.json", "r") as f:
#                 d = json.load(f)
#                 filtered = {k: v for k, v in d.items() if k in valid_fields}
#                 seeds.append(StrategyGenome(**filtered))
#         except Exception:
#             pass

#     vault_dir = "genomes"
#     if os.path.exists(vault_dir):
#         for fn in sorted(os.listdir(vault_dir)):
#             if fn.endswith(".json"):
#                 try:
#                     with open(os.path.join(vault_dir, fn), "r") as f:
#                         d = json.load(f)
#                         filtered = {k: v for k, v in d.items() if k in valid_fields}
#                         seeds.append(StrategyGenome(**filtered))
#                 except Exception:
#                     pass

#     population: List[StrategyGenome] = []

#     for i, s in enumerate(seeds[:pop_size // 4]):
#         cloned = StrategyGenome(**s.__dict__)
#         cloned.name = f"Seed_Elite_{i+1:02d}"
#         population.append(cloned)

#     while len(population) < (pop_size * 3 // 4) and seeds:
#         parent = random.choice(seeds)
#         mutated = mutate_genome(parent, f"Seed_Mutant_{len(population)+1:02d}", mutation_rate=0.18)
#         population.append(mutated)

#     while len(population) < pop_size:
#         population.append(create_random_genome(f"Explorer_{len(population)+1:02d}"))

#     return population

# def print_generation_leaderboard(results: List[GenomeEvaluationResult], top_n: int = 8):
#     print("\n" + "-" * 115)
#     print(f"{'GENERATION TOP SURVIVORS LEADERBOARD':^115}")
#     print("-" * 115)
#     header = f"{'Rank':<5}{'Genome Name':<24}{'Stage Reached':<22}{'Net Chips':<13}{'bb/100':<10}{'W$SD%':<8}{'3B-Mult':<9}{'3B-Blf%':<9}{'Riv-α':<7}{'MDF-Unb':<8}"
#     print(header)
#     print("-" * 115)

#     for rank, r in enumerate(results[:top_n], 1):
#         g = r.genome
#         sign = "+" if r.net_chips > 0 else ""
#         chips_str = f"{sign}{r.net_chips:,}"
#         bb_str = f"{sign}{r.bb_100:.2f}"
#         print(f"#{rank:<4}{g.name:<24}{r.final_stage:<22}{chips_str:<13}{bb_str:<10}{r.wsd_pct:>5.1f}%   {g.three_bet_multiplier:>4.2f}x   {g.three_bet_bluff_freq*100:>5.1f}%   {g.river_bluff_alpha_blank:>4.2f}   {g.mdf_unblocker_weight:>5.2f}")
#     print("-" * 115)

# def print_champion_dna_blueprint(g: StrategyGenome, title: str = "GLOBAL CHAMPION DNA BLUEPRINT"):
#     print("\n" + "=" * 85)
#     print(f"  [GENOME DNA BLUEPRINT] {title}: {g.name}")
#     print("=" * 85)
#     print("  • PREFLOP PARAMETERS:")
#     print(f"      Open Sizing:       IP: {g.open_size_ip:.2f}bb | OOP: {g.open_size_oop:.2f}bb")
#     print(f"      3-Betting:         {g.three_bet_multiplier:.2f}x sizing (+{g.three_bet_extra_chips} chips) | Bluff Frequency: {g.three_bet_bluff_freq*100:.1f}%")
#     print("  • FLOP CONTINUATION & AMBUSH:")
#     print(f"      Dry Texture C-Bet: {g.dry_cbet_freq*100:.1f}% freq | Base Size: {g.cbet_base_fraction*100:.1f}% pot | Elastic Slope: {g.cbet_elasticity_slope:.2f}")
#     print(f"      OOP Check-Raise:   {g.flop_check_raise_freq*100:.1f}% trap freq | Float in Position: {g.flop_float_freq*100:.1f}%")
#     print("  • SUBGAME TURN TENSORS (BLANK VS SCARE):")
#     print(f"      Probe on Blank:    {g.turn_probe_freq_blank*100:.1f}% freq ({g.turn_probe_size_blank*100:.1f}% pot) | Probe on Scare: {g.turn_probe_freq_scare*100:.1f}% ({g.turn_probe_size_scare*100:.1f}% pot)")
#     print(f"      Barrel on Blank:   {g.turn_barrel_freq_blank*100:.1f}% freq ({g.turn_barrel_size_blank*100:.1f}% pot) | Barrel on Scare:{g.turn_barrel_freq_scare*100:.1f}% ({g.turn_barrel_size_scare*100:.1f}% pot)")
#     print("  • SUBGAME RIVER TENSORS (BLANK VS SCARE):")
#     print(f"      Bluff on Blank:    α x {g.river_bluff_alpha_blank:.2f} | Bluff on Scare: α x {g.river_bluff_alpha_scare:.2f}")
#     print(f"      Overbet Jam Freq:  Blank: {g.river_overbet_jam_blank_freq*100:.1f}% | Scare: {g.river_overbet_jam_scare_freq*100:.1f}%")
#     print("  • DEFENSE MATRIX & LINE-MEMORY MDF:")
#     print(f"      MDF Defense:       Single-Barrel: {g.defense_mdf_vs_single_barrel:.2f}x | Double: {g.defense_mdf_vs_double_barrel:.2f}x | Triple: {g.defense_mdf_vs_triple_barrel:.2f}x")
#     print(f"      Calling Matrix:    Small Bet Threshold: {g.river_call_small_threshold:.2f} | Med: {g.river_call_medium_threshold:.2f} | Large: {g.river_call_large_threshold:.2f}")
#     print(f"      Overbet Defense:   Unblockers Only: {g.river_call_overbet_unblocker_only} | Weight: {g.mdf_unblocker_weight:.2f}")
#     print(f"      Commitment Shove:  SPR <= {g.spr_commit_threshold:.2f} | Slowplay Trapping Active: {g.enable_dry_slowplay_trap}")
#     print("=" * 85)

# def print_population_drift_telemetry(population: List[StrategyGenome]):
#     n = float(len(population))
#     mean_3b_mult = sum(g.three_bet_multiplier for g in population) / n
#     mean_3b_bluff = sum(g.three_bet_bluff_freq for g in population) / n * 100.0
#     mean_cbet_freq = sum(g.dry_cbet_freq for g in population) / n * 100.0
#     mean_probe_blank = sum(g.turn_probe_freq_blank for g in population) / n * 100.0
#     mean_probe_scare = sum(g.turn_probe_freq_scare for g in population) / n * 100.0
#     mean_alpha_blank = sum(g.river_bluff_alpha_blank for g in population) / n
#     mean_alpha_scare = sum(g.river_bluff_alpha_scare for g in population) / n

#     print("  [POPULATION GENETIC CONVERGENCE]")
#     print(f"    • 3B-Multiplier:       {mean_3b_mult:.2f}x        | 3B-Bluff:             {mean_3b_bluff:.1f}%")
#     print(f"    • Flop C-Bet:          {mean_cbet_freq:.1f}%        | Flop Check-Raise:     {sum(g.flop_check_raise_freq for g in population)/n*100.0:.1f}%")
#     print(f"    • Turn Probe (Blank):  {mean_probe_blank:.1f}%        | Turn Probe (Scare):   {mean_probe_scare:.1f}%")
#     print(f"    • River Alpha (Blank): {mean_alpha_blank:.2f}         | River Alpha (Scare):  {mean_alpha_scare:.2f}")

# def run_evolutionary_optimization(generations: int = 5, pop_size: int = 32, hands_per_stage: int = 2500):
#     os.makedirs("genomes", exist_ok=True)
#     print("\n" + "=" * 95)
#     print("     ♠ PRO NLHE ELITE-SEEDED ADVERSARIAL GENOME OPTIMIZER (--optimize)")
#     print(f"     Generations: {generations} | Population: {pop_size} Genomes | Hands/Stage: {hands_per_stage:,}")
#     print("=" * 95)

#     print(">>> Seeding Generation 0 from Top Vaulted Champions & Strategy Baseline...")
#     population = seed_elite_population(pop_size=pop_size)
#     print(f"    Seeded {len(population)} elite chromosomes successfully.")

#     best_overall_result: Optional[GenomeEvaluationResult] = None
#     all_time_hall_of_fame: List[GenomeEvaluationResult] = []

#     locked_bosses = strategies.ALL_STRATEGIES[:]
#     print(f"Loaded {len(locked_bosses)} Locked Bosses from Arena Roster & Vault.")

#     t_total_start = time.time()

#     for gen in range(1, generations + 1):
#         print(f"\n{'='*95}")
#         print(f"GENERATION {gen} / {generations} — RUNNING ADVERSARIAL 50% CUT GAUNTLET LEAGUE")
#         print(f"{'='*95}")

#         results = evaluate_adversarial_fitness(population, locked_bosses, hands_per_stage=hands_per_stage, gen_idx=gen)
#         champ_res = results[0]

#         print_generation_leaderboard(results, top_n=8)
#         print_population_drift_telemetry(population)

#         is_new_best = False
#         if best_overall_result is None or champ_res.fitness_score > best_overall_result.fitness_score:
#             best_overall_result = champ_res
#             is_new_best = True

#         all_time_hall_of_fame.append(champ_res)
#         all_time_hall_of_fame = sorted(all_time_hall_of_fame, key=lambda r: (r.stage_level, r.fitness_score), reverse=True)[:5]

#         title = f"GENERATION {gen} CHAMPION" + (" [NEW GLOBAL RECORD]" if is_new_best else "")
#         print_champion_dna_blueprint(champ_res.genome, title=title)

#         timestamp = int(time.time())
#         bb_str = f"{champ_res.bb_100:.1f}bb".replace(".", "p")
#         filename = f"genomes/champion_G{gen}_{bb_str}_{timestamp}.json"

#         champ_res.genome.name = f"Evolved_Boss_G{gen}_{bb_str}"
#         with open(filename, "w") as f:
#             json.dump(champ_res.genome.__dict__, f, indent=2)

#         with open("champion_genome.json", "w") as f:
#             json.dump(champ_res.genome.__dict__, f, indent=2)

#         new_boss_cls = create_strategy_from_genome(champ_res.genome)
#         locked_bosses.append(new_boss_cls)
#         print(f"    [VAULTED] Champion added to Boss Pool and saved to '{filename}'")

#         if gen == generations:
#             break

#         survivors = [r.genome for r in results[:pop_size // 2]]
#         next_generation: List[StrategyGenome] = []

#         elite_count = max(2, pop_size // 4)
#         for i, elite_g in enumerate(survivors[:elite_count]):
#             cloned = StrategyGenome(**elite_g.__dict__)
#             cloned.name = f"Elite_G{gen}_{i+1:02d}"
#             next_generation.append(cloned)

#         child_idx = len(next_generation) + 1
#         while len(next_generation) < pop_size:
#             p1 = random.choice(survivors)
#             p2 = random.choice(survivors)
#             child_name = f"Mutator_G{gen}_{child_idx:02d}"

#             if random.random() < 0.70:
#                 child = crossover_genomes(p1, p2, child_name)
#             else:
#                 child = mutate_genome(p1, child_name, mutation_rate=0.20)

#             child = mutate_genome(child, child_name, mutation_rate=0.15)
#             next_generation.append(child)
#             child_idx += 1

#         population = next_generation

#     total_time = time.time() - t_total_start

#     print("\n" + "=" * 95)
#     print("                    ADVERSARIAL EVOLUTIONARY SEARCH COMPLETE!")
#     print(f"     Total Runtime: {total_time:.2f}s | Average Gen Time: {total_time/generations:.2f}s")
#     print("=" * 95)

#     if best_overall_result:
#         print_champion_dna_blueprint(best_overall_result.genome, title="ULTIMATE APEX CHAMPION (OPTIMAL CONVERGENCE)")

#     print("\n" + "-" * 95)
#     print(f"{'ALL-TIME GENERATION CHAMPIONS HALL OF FAME':^95}")
#     print("-" * 95)
#     header = f"{'Rank':<5}{'Genome Name':<30}{'Final Finish':<24}{'Net Chips':<14}{'bb/100':<10}{'W$SD%':<8}"
#     print(header)
#     print("-" * 95)
#     for r_idx, r in enumerate(all_time_hall_of_fame, 1):
#         sign = "+" if r.net_chips > 0 else ""
#         print(f"#{r_idx:<4}{r.genome.name:<30}{r.final_stage:<24}{sign}{r.net_chips:<13,}{sign}{r.bb_100:.2f}     {r.wsd_pct:>5.1f}%")
#     print("-" * 95)
#     print("Vaulted champions will automatically be loaded in future simulations.")
#     print("The championship genome is now ready to play in the main arena and web GUI!\n")

# if __name__ == "__main__":
#     parser = argparse.ArgumentParser(description="Elite-Seeded Adversarial Genome Optimizer")
#     parser.add_argument("--generations", type=int, default=5, help="Number of evolutionary generations")
#     parser.add_argument("--pop-size", type=int, default=32, help="Population size")
#     parser.add_argument("--hands", type=int, default=2500, help="Hands per tournament stage")
#     args = parser.parse_args()

#     run_evolutionary_optimization(generations=args.generations, pop_size=args.pop_size, hands_per_stage=args.hands)

#!/usr/bin/env python3
# ==============================================================================
# ELITE-SEEDED ADVERSARIAL GENOME OPTIMIZER (--optimize MODE)
# Win-rate (EV) anchored fitness, normalized deep-stack hand evaluation.
# ==============================================================================

import argparse
import json
import os
import random
import time
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Type

from constants import CONFIG_BB_AMOUNT, CONFIG_STARTING_STACK, BaseStrategy
from poker_logic import play_single_hand
from strategy_helpers import StrategyGenome, create_strategy_from_genome

import strategies


def create_random_genome(name: str) -> StrategyGenome:
    return StrategyGenome(
        name=name,
        open_size_ip=round(random.uniform(2.20, 3.50), 2),
        open_size_oop=round(random.uniform(2.30, 3.80), 2),
        three_bet_multiplier=round(random.uniform(2.60, 4.00), 2),
        three_bet_extra_chips=random.choice([80, 100, 120, 140]),
        three_bet_bluff_freq=round(random.uniform(0.35, 0.60), 2),
        cbet_base_fraction=round(random.uniform(0.25, 0.45), 2),
        cbet_elasticity_slope=round(random.uniform(0.35, 0.70), 2),
        dry_cbet_freq=round(random.uniform(0.75, 0.95), 2),
        flop_check_raise_freq=round(random.uniform(0.30, 0.55), 2),
        flop_float_freq=round(random.uniform(0.25, 0.50), 2),
        turn_probe_freq_blank=round(random.uniform(0.60, 0.85), 2),
        turn_probe_freq_scare=round(random.uniform(0.25, 0.50), 2),
        turn_probe_size_blank=round(random.uniform(0.40, 0.65), 2),
        turn_probe_size_scare=round(random.uniform(0.65, 1.05), 2),
        turn_barrel_freq_blank=round(random.uniform(0.50, 0.75), 2),
        turn_barrel_freq_scare=round(random.uniform(0.30, 0.55), 2),
        turn_barrel_size_blank=round(random.uniform(0.45, 0.70), 2),
        turn_barrel_size_scare=round(random.uniform(0.65, 1.00), 2),
        turn_semi_bluff_freq=round(random.uniform(0.35, 0.60), 2),
        river_value_fraction=round(random.uniform(0.55, 1.10), 2),
        river_thin_value_freq=round(random.uniform(0.15, 0.35), 2),
        river_thin_value_fraction=round(random.uniform(0.25, 0.45), 2),
        river_bluff_alpha_blank=round(random.uniform(0.65, 0.85), 2),
        river_bluff_alpha_scare=round(random.uniform(0.75, 0.95), 2),
        river_overbet_jam_blank_freq=round(random.uniform(0.05, 0.25), 2),
        river_overbet_jam_scare_freq=round(random.uniform(0.15, 0.40), 2),
        defense_mdf_vs_single_barrel=round(random.uniform(0.85, 1.05), 2),
        defense_mdf_vs_double_barrel=round(random.uniform(0.75, 0.95), 2),
        defense_mdf_vs_triple_barrel=round(random.uniform(0.65, 0.85), 2),
        river_call_small_threshold=round(random.uniform(0.25, 0.45), 2),
        river_call_medium_threshold=round(random.uniform(0.45, 0.65), 2),
        river_call_large_threshold=round(random.uniform(0.65, 0.85), 2),
        mdf_unblocker_weight=round(random.uniform(0.75, 0.95), 2),
        enable_dry_slowplay_trap=random.choice([False, True]),
        enable_oop_check_raise_trap=True,
        enable_blocker_pure_bluffs=True,
        enable_float_and_stab=True,
        enable_multiway_contraction=True,
        enable_spr_allin_commit=True,
        enable_unblocker_river_calls=True,
        spr_commit_threshold=round(random.uniform(1.80, 2.30), 2),
    )


def mutate_genome(parent: StrategyGenome, child_name: str, mutation_rate: float = 0.20) -> StrategyGenome:
    def mutate_float(val: float, low: float, high: float, scale: float = 0.05) -> float:
        if random.random() < mutation_rate:
            delta = random.gauss(0, scale)
            return round(max(low, min(high, val + delta)), 3)
        return val

    def mutate_bool(val: bool) -> bool:
        return (not val) if random.random() < (mutation_rate * 0.3) else val

    return StrategyGenome(
        name=child_name,
        open_size_ip=mutate_float(parent.open_size_ip, 2.20, 3.50, 0.1),
        open_size_oop=mutate_float(parent.open_size_oop, 2.30, 3.80, 0.1),
        three_bet_multiplier=mutate_float(parent.three_bet_multiplier, 2.60, 4.00, 0.15),
        three_bet_extra_chips=random.choice([80, 100, 120, 140]) if random.random() < mutation_rate else parent.three_bet_extra_chips,
        three_bet_bluff_freq=mutate_float(parent.three_bet_bluff_freq, 0.35, 0.60, 0.05),
        cbet_base_fraction=mutate_float(parent.cbet_base_fraction, 0.25, 0.45, 0.04),
        cbet_elasticity_slope=mutate_float(parent.cbet_elasticity_slope, 0.35, 0.70, 0.05),
        dry_cbet_freq=mutate_float(parent.dry_cbet_freq, 0.75, 0.95, 0.04),
        flop_check_raise_freq=mutate_float(parent.flop_check_raise_freq, 0.30, 0.55, 0.05),
        flop_float_freq=mutate_float(parent.flop_float_freq, 0.25, 0.50, 0.05),
        turn_probe_freq_blank=mutate_float(parent.turn_probe_freq_blank, 0.60, 0.85, 0.05),
        turn_probe_freq_scare=mutate_float(parent.turn_probe_freq_scare, 0.25, 0.50, 0.05),
        turn_probe_size_blank=mutate_float(parent.turn_probe_size_blank, 0.40, 0.65, 0.04),
        turn_probe_size_scare=mutate_float(parent.turn_probe_size_scare, 0.65, 1.05, 0.08),
        turn_barrel_freq_blank=mutate_float(parent.turn_barrel_freq_blank, 0.50, 0.75, 0.05),
        turn_barrel_freq_scare=mutate_float(parent.turn_barrel_freq_scare, 0.30, 0.55, 0.05),
        turn_barrel_size_blank=mutate_float(parent.turn_barrel_size_blank, 0.45, 0.70, 0.05),
        turn_barrel_size_scare=mutate_float(parent.turn_barrel_size_scare, 0.65, 1.00, 0.08),
        turn_semi_bluff_freq=mutate_float(parent.turn_semi_bluff_freq, 0.35, 0.60, 0.04),
        river_value_fraction=mutate_float(parent.river_value_fraction, 0.55, 1.10, 0.08),
        river_thin_value_freq=mutate_float(parent.river_thin_value_freq, 0.15, 0.35, 0.03),
        river_thin_value_fraction=mutate_float(parent.river_thin_value_fraction, 0.25, 0.45, 0.03),
        river_bluff_alpha_blank=mutate_float(parent.river_bluff_alpha_blank, 0.65, 0.85, 0.03),
        river_bluff_alpha_scare=mutate_float(parent.river_bluff_alpha_scare, 0.75, 0.95, 0.03),
        river_overbet_jam_blank_freq=mutate_float(parent.river_overbet_jam_blank_freq, 0.05, 0.25, 0.03),
        river_overbet_jam_scare_freq=mutate_float(parent.river_overbet_jam_scare_freq, 0.15, 0.40, 0.05),
        defense_mdf_vs_single_barrel=mutate_float(parent.defense_mdf_vs_single_barrel, 0.85, 1.05, 0.04),
        defense_mdf_vs_double_barrel=mutate_float(parent.defense_mdf_vs_double_barrel, 0.75, 0.95, 0.04),
        defense_mdf_vs_triple_barrel=mutate_float(parent.defense_mdf_vs_triple_barrel, 0.65, 0.85, 0.04),
        river_call_small_threshold=mutate_float(parent.river_call_small_threshold, 0.25, 0.45, 0.03),
        river_call_medium_threshold=mutate_float(parent.river_call_medium_threshold, 0.45, 0.65, 0.03),
        river_call_large_threshold=mutate_float(parent.river_call_large_threshold, 0.65, 0.85, 0.03),
        mdf_unblocker_weight=mutate_float(parent.mdf_unblocker_weight, 0.75, 0.95, 0.04),
        enable_dry_slowplay_trap=mutate_bool(parent.enable_dry_slowplay_trap),
        enable_oop_check_raise_trap=mutate_bool(parent.enable_oop_check_raise_trap),
        enable_blocker_pure_bluffs=True,
        enable_float_and_stab=True,
        enable_multiway_contraction=True,
        enable_spr_allin_commit=True,
        enable_unblocker_river_calls=True,
        spr_commit_threshold=mutate_float(parent.spr_commit_threshold, 1.80, 2.30, 0.05),
    )


def crossover_genomes(p1: StrategyGenome, p2: StrategyGenome, child_name: str) -> StrategyGenome:
    choose = lambda a, b: a if random.random() < 0.5 else b
    return StrategyGenome(
        name=child_name,
        open_size_ip=choose(p1.open_size_ip, p2.open_size_ip),
        open_size_oop=choose(p1.open_size_oop, p2.open_size_oop),
        three_bet_multiplier=choose(p1.three_bet_multiplier, p2.three_bet_multiplier),
        three_bet_extra_chips=choose(p1.three_bet_extra_chips, p2.three_bet_extra_chips),
        three_bet_bluff_freq=choose(p1.three_bet_bluff_freq, p2.three_bet_bluff_freq),
        cbet_base_fraction=choose(p1.cbet_base_fraction, p2.cbet_base_fraction),
        cbet_elasticity_slope=choose(p1.cbet_elasticity_slope, p2.cbet_elasticity_slope),
        dry_cbet_freq=choose(p1.dry_cbet_freq, p2.dry_cbet_freq),
        flop_check_raise_freq=choose(p1.flop_check_raise_freq, p2.flop_check_raise_freq),
        flop_float_freq=choose(p1.flop_float_freq, p2.flop_float_freq),
        turn_probe_freq_blank=choose(p1.turn_probe_freq_blank, p2.turn_probe_freq_blank),
        turn_probe_freq_scare=choose(p1.turn_probe_freq_scare, p2.turn_probe_freq_scare),
        turn_probe_size_blank=choose(p1.turn_probe_size_blank, p2.turn_probe_size_blank),
        turn_probe_size_scare=choose(p1.turn_probe_size_scare, p2.turn_probe_size_scare),
        turn_barrel_freq_blank=choose(p1.turn_barrel_freq_blank, p2.turn_barrel_freq_blank),
        turn_barrel_freq_scare=choose(p1.turn_barrel_freq_scare, p2.turn_barrel_freq_scare),
        turn_barrel_size_blank=choose(p1.turn_barrel_size_blank, p2.turn_barrel_size_blank),
        turn_barrel_size_scare=choose(p1.turn_barrel_size_scare, p2.turn_barrel_size_scare),
        turn_semi_bluff_freq=choose(p1.turn_semi_bluff_freq, p2.turn_semi_bluff_freq),
        river_value_fraction=choose(p1.river_value_fraction, p2.river_value_fraction),
        river_thin_value_freq=choose(p1.river_thin_value_freq, p2.river_thin_value_freq),
        river_thin_value_fraction=choose(p1.river_thin_value_fraction, p2.river_thin_value_fraction),
        river_bluff_alpha_blank=choose(p1.river_bluff_alpha_blank, p2.river_bluff_alpha_blank),
        river_bluff_alpha_scare=choose(p1.river_bluff_alpha_scare, p2.river_bluff_alpha_scare),
        river_overbet_jam_blank_freq=choose(p1.river_overbet_jam_blank_freq, p2.river_overbet_jam_blank_freq),
        river_overbet_jam_scare_freq=choose(p1.river_overbet_jam_scare_freq, p2.river_overbet_jam_scare_freq),
        defense_mdf_vs_single_barrel=choose(p1.defense_mdf_vs_single_barrel, p2.defense_mdf_vs_single_barrel),
        defense_mdf_vs_double_barrel=choose(p1.defense_mdf_vs_double_barrel, p2.defense_mdf_vs_double_barrel),
        defense_mdf_vs_triple_barrel=choose(p1.defense_mdf_vs_triple_barrel, p2.defense_mdf_vs_triple_barrel),
        river_call_small_threshold=choose(p1.river_call_small_threshold, p2.river_call_small_threshold),
        river_call_medium_threshold=choose(p1.river_call_medium_threshold, p2.river_call_medium_threshold),
        river_call_large_threshold=choose(p1.river_call_large_threshold, p2.river_call_large_threshold),
        mdf_unblocker_weight=choose(p1.mdf_unblocker_weight, p2.mdf_unblocker_weight),
        enable_dry_slowplay_trap=choose(p1.enable_dry_slowplay_trap, p2.enable_dry_slowplay_trap),
        enable_oop_check_raise_trap=choose(p1.enable_oop_check_raise_trap, p2.enable_oop_check_raise_trap),
        enable_blocker_pure_bluffs=True,
        enable_float_and_stab=True,
        enable_multiway_contraction=True,
        enable_spr_allin_commit=True,
        enable_unblocker_river_calls=True,
        spr_commit_threshold=choose(p1.spr_commit_threshold, p2.spr_commit_threshold),
    )


@dataclass
class GenomeEvaluationResult:
    genome: StrategyGenome
    fitness_score: float
    final_stage: str
    stage_level: int
    stages_played: int
    total_hands: int
    net_chips: int
    bb_100: float
    vpip_pct: float
    pfr_pct: float
    wsd_pct: float


def evaluate_adversarial_fitness(
    population: List[StrategyGenome], locked_bosses: List[Type[BaseStrategy]], hands_per_stage: int = 2500, gen_idx: int = 1
) -> List[GenomeEvaluationResult]:
    mutator_classes = [create_strategy_from_genome(g) for g in population]
    mutator_map = {c().name: g for c, g in zip(mutator_classes, population)}
    current_classes = mutator_classes[:]

    cum_hands: Dict[str, int] = {g.name: 0 for g in population}
    cum_chips: Dict[str, int] = {g.name: 0 for g in population}
    cum_vpip: Dict[str, int] = {g.name: 0 for g in population}
    cum_pfr: Dict[str, int] = {g.name: 0 for g in population}
    cum_wtsd: Dict[str, int] = {g.name: 0 for g in population}
    cum_wsd: Dict[str, int] = {g.name: 0 for g in population}
    stage_level: Dict[str, int] = {g.name: 1 for g in population}
    stage_reached: Dict[str, str] = {g.name: "Round 1 Cut" for g in population}
    stages_played: Dict[str, int] = {g.name: 0 for g in population}

    stage_idx = 1

    while len(current_classes) > 1:
        n_curr = len(current_classes)
        sample_bosses = random.sample(locked_bosses, min(len(locked_bosses), n_curr)) if locked_bosses else []
        mixed_classes = current_classes + sample_bosses

        instances = [c() for c in mixed_classes]
        t_stage = time.time()

        if n_curr == 2:
            formats = [2]
            stage_title = f"STAGE {stage_idx} (FINAL): 1v1 HEADS-UP SHOWDOWN"
        elif n_curr <= 4:
            formats = [2, 3, 4]
            stage_title = f"STAGE {stage_idx} (SEMIFINALS): FINAL FOUR"
        elif n_curr <= 8:
            formats = [2, 3, 6]
            stage_title = f"STAGE {stage_idx}: ELITE EIGHT"
        else:
            formats = [2, 3, 6, 9]
            stage_title = f"STAGE {stage_idx}: ROUND OF {n_curr}"

        stacks = {s.name: CONFIG_STARTING_STACK for s in instances}
        stage_delta: Dict[str, int] = {s.name: 0 for s in instances}

        for h in range(hands_per_stage):
            req_n = formats[h % len(formats)]
            sel_n = min(req_n, len(instances))
            selected = random.sample(instances, sel_n)
            button = h % sel_n

            # Deep-stack normalization: Rebuy when stack drops below 25 bb
            for s in selected:
                if stacks[s.name] < CONFIG_BB_AMOUNT * 25:
                    stacks[s.name] = CONFIG_STARTING_STACK

            pre_st = [stacks[s.name] for s in selected]
            post_st, telemetry = play_single_hand(selected, pre_st[:], button, num_players=sel_n)

            for i, s in enumerate(selected):
                d = post_st[i] - pre_st[i]
                stacks[s.name] = post_st[i]
                stage_delta[s.name] += d

                if s.name in mutator_map:
                    cum_hands[s.name] += 1
                    cum_chips[s.name] += d
                    if telemetry[i]["vpip"]:
                        cum_vpip[s.name] += 1
                    if telemetry[i]["pfr"]:
                        cum_pfr[s.name] += 1
                    if telemetry[i]["wtsd"]:
                        cum_wtsd[s.name] += 1
                    if telemetry[i]["wsd"]:
                        cum_wsd[s.name] += 1

        for s in instances:
            if s.name in mutator_map:
                stages_played[s.name] += 1

        stage_time = time.time() - t_stage

        mutator_deltas = {c().name: stage_delta[c().name] for c in current_classes}
        ranked_mutators = sorted(current_classes, key=lambda c: mutator_deltas[c().name], reverse=True)
        leader_s = ranked_mutators[0]().name
        leader_net = mutator_deltas[leader_s]

        if n_curr == 2:
            champ_name = ranked_mutators[0]().name
            runner_name = ranked_mutators[1]().name
            stage_level[champ_name] = 99
            stage_level[runner_name] = 98
            stage_reached[champ_name] = "1st Place (CHAMPION)"
            stage_reached[runner_name] = "2nd Place (Runner-Up)"

            print(f"    >>> {stage_title} in {stage_time:.2f}s")
            print(f"        Heads-Up Winner: {champ_name} ({leader_net:+,} chips)")
            print(f"        Heads-Up Runner: {runner_name} ({mutator_deltas[runner_name]:+,} chips)")
            break

        advance_n = max(2, n_curr // 2)
        survivors = ranked_mutators[:advance_n]
        eliminated = ranked_mutators[advance_n:]

        cut_label = f"Stage {stage_idx} Cut (Top {n_curr})"
        for c in eliminated:
            name = c().name
            stage_level[name] = stage_idx
            stage_reached[name] = cut_label

        print(f"    >>> {stage_title} in {stage_time:.2f}s | Mutator Leader: {leader_s} ({leader_net:+,} chips)")
        print(f"        Cut: Top {advance_n} advance to Stage {stage_idx + 1} ({len(eliminated)} genomes eliminated)")

        current_classes = survivors
        stage_idx += 1

    results: List[GenomeEvaluationResult] = []
    for g in population:
        name = g.name
        hands = cum_hands[name]
        chips = cum_chips[name]
        bb100 = (chips / float(CONFIG_BB_AMOUNT)) * (100.0 / hands) if hands > 0 else 0.0
        vpip = (cum_vpip[name] / hands * 100.0) if hands > 0 else 0.0
        pfr = (cum_pfr[name] / hands * 100.0) if hands > 0 else 0.0
        wsd = (cum_wsd[name] / cum_wtsd[name] * 100.0) if cum_wtsd[name] > 0 else 0.0

        # EV-Anchored Fitness: Rewards win rate while honoring progression
        fitness = (bb100 * 50.0) + (stage_level[name] * 150.0) + (wsd * 5.0)

        results.append(
            GenomeEvaluationResult(
                genome=g,
                fitness_score=fitness,
                final_stage=stage_reached[name],
                stage_level=stage_level[name],
                stages_played=stages_played[name],
                total_hands=hands,
                net_chips=chips,
                bb_100=bb100,
                vpip_pct=vpip,
                pfr_pct=pfr,
                wsd_pct=wsd,
            )
        )

    return sorted(results, key=lambda r: (r.stage_level, r.fitness_score), reverse=True)


def seed_elite_population(pop_size: int = 32) -> List[StrategyGenome]:
    seeds: List[StrategyGenome] = []
    valid_fields = StrategyGenome.__dataclass_fields__.keys()

    if os.path.exists("champion_genome.json"):
        try:
            with open("champion_genome.json", "r", encoding="utf-8") as f:
                d = json.load(f)
                filtered = {k: v for k, v in d.items() if k in valid_fields}
                seeds.append(StrategyGenome(**filtered))
        except Exception:
            pass

    vault_dir = "genomes"
    if os.path.exists(vault_dir):
        for fn in sorted(os.listdir(vault_dir)):
            if fn.endswith(".json"):
                try:
                    with open(os.path.join(vault_dir, fn), "r", encoding="utf-8") as f:
                        d = json.load(f)
                        filtered = {k: v for k, v in d.items() if k in valid_fields}
                        seeds.append(StrategyGenome(**filtered))
                except Exception:
                    pass

    population: List[StrategyGenome] = []

    for i, s in enumerate(seeds[: pop_size // 4]):
        cloned = StrategyGenome(**s.__dict__)
        cloned.name = f"Seed_Elite_{i+1:02d}"
        population.append(cloned)

    while len(population) < (pop_size * 3 // 4) and seeds:
        parent = random.choice(seeds)
        mutated = mutate_genome(parent, f"Seed_Mutant_{len(population)+1:02d}", mutation_rate=0.18)
        population.append(mutated)

    while len(population) < pop_size:
        population.append(create_random_genome(f"Explorer_{len(population)+1:02d}"))

    return population


def run_evolutionary_optimization(generations: int = 5, pop_size: int = 32, hands_per_stage: int = 2500):
    os.makedirs("genomes", exist_ok=True)
    print("\n" + "=" * 95)
    print("     ♠ PRO NLHE EV-ANCHORED ADVERSARIAL GENOME OPTIMIZER")
    print(f"     Generations: {generations} | Population: {pop_size} Genomes | Hands/Stage: {hands_per_stage:,}")
    print("=" * 95)

    population = seed_elite_population(pop_size=pop_size)
    best_overall_result: Optional[GenomeEvaluationResult] = None
    locked_bosses = strategies.ALL_STRATEGIES[:]

    t_total_start = time.time()

    for gen in range(1, generations + 1):
        print(f"\n{'='*95}")
        print(f"GENERATION {gen} / {generations} — RUNNING ADVERSARIAL GAUNTLET")
        print(f"{'='*95}")

        results = evaluate_adversarial_fitness(population, locked_bosses, hands_per_stage=hands_per_stage, gen_idx=gen)
        champ_res = results[0]

        if best_overall_result is None or champ_res.fitness_score > best_overall_result.fitness_score:
            best_overall_result = champ_res

        timestamp = int(time.time())
        bb_str = f"{champ_res.bb_100:.1f}bb".replace(".", "p").replace("-", "neg_")
        champ_name = f"Evolved_Boss_G{gen}_{bb_str}"
        filename = f"genomes/champion_G{gen}_{bb_str}_{timestamp}.json"

        champ_res.genome.name = champ_name
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(champ_res.genome.__dict__, f, indent=2)

        with open("champion_genome.json", "w", encoding="utf-8") as f:
            json.dump(champ_res.genome.__dict__, f, indent=2)

        new_boss_cls = create_strategy_from_genome(champ_res.genome)
        locked_bosses.append(new_boss_cls)

        if gen == generations:
            break

        survivors = [r.genome for r in results[: pop_size // 2]]
        next_generation: List[StrategyGenome] = []

        elite_count = max(2, pop_size // 4)
        for i, elite_g in enumerate(survivors[:elite_count]):
            cloned = StrategyGenome(**elite_g.__dict__)
            cloned.name = f"Elite_G{gen}_{i+1:02d}"
            next_generation.append(cloned)

        child_idx = len(next_generation) + 1
        while len(next_generation) < pop_size:
            p1 = random.choice(survivors)
            p2 = random.choice(survivors)
            child_name = f"Mutator_G{gen}_{child_idx:02d}"

            if random.random() < 0.70:
                child = crossover_genomes(p1, p2, child_name)
            else:
                child = mutate_genome(p1, child_name, mutation_rate=0.20)

            next_generation.append(child)
            child_idx += 1

        population = next_generation

    total_time = time.time() - t_total_start
    print("\n" + "=" * 95)
    print(f"ADVERSARIAL SEARCH COMPLETE! Total Runtime: {total_time:.2f}s")
    print(f"Active champion saved to 'champion_genome.json'.")
    print("=" * 95)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Elite-Seeded Adversarial Genome Optimizer")
    parser.add_argument("--generations", type=int, default=5, help="Number of generations")
    parser.add_argument("--pop-size", type=int, default=32, help="Population size")
    parser.add_argument("--hands", type=int, default=2500, help="Hands per stage")
    args = parser.parse_args()

    run_evolutionary_optimization(generations=args.generations, pop_size=args.pop_size, hands_per_stage=args.hands)