
# # # # #!/usr/bin/env python3
# # # # # ==============================================================================
# # # # # LIVE POKER BOT RUNNER: PURE API ACTUATION ENGINE & DETAILED HUD
# # # # # Evaluates Fast State OCR, Decides Strategy Action, & Displays Full Context
# # # # # ==============================================================================

# # # # import argparse
# # # # import datetime
# # # # import json
# # # # import os
# # # # import random
# # # # import re
# # # # import time
# # # # from typing import Any, Dict, List, Optional, Tuple

# # # # import requests
# # # # from rich.console import Console
# # # # from rich.layout import Layout
# # # # from rich.live import Live
# # # # from rich.panel import Panel
# # # # from rich.table import Table
# # # # from rich.text import Text

# # # # from constants import (
# # # #     ACTION_CALL,
# # # #     ACTION_CHECK,
# # # #     ACTION_FOLD,
# # # #     ACTION_RAISE,
# # # #     CONFIG_BB_AMOUNT,
# # # #     HAND_TO_IDX_169,
# # # #     LINE_NONE,
# # # #     LINE_SINGLE_BARREL,
# # # #     LINE_DOUBLE_BARREL,
# # # #     LINE_CHECK,
# # # #     Action,
# # # #     ContinuousSizing,
# # # #     GameContext,
# # # #     hand_to_canonical,
# # # #     str_to_card,
# # # #     card_to_str,
# # # # )
# # # # from poker_logic import (
# # # #     analyze_blockers,
# # # #     analyze_board_texture,
# # # #     categorize_hand_bucket,
# # # #     compute_geometric_size,
# # # # )
# # # # from strategies import ALL_STRATEGIES
# # # # from strategy_helpers import StrategyGenome, create_strategy_from_genome

# # # # CONSOLE = Console()
# # # # DEFAULT_API_URL = "http://127.0.0.1:8594"
# # # # TRANSCRIPT_FILE = "poker_session_transcript.txt"


# # # # class SessionTranscriptLogger:
# # # #     def __init__(self, filepath: str = TRANSCRIPT_FILE):
# # # #         self.filepath = filepath
# # # #         with open(self.filepath, "a", encoding="utf-8") as f:
# # # #             f.write("\n" + "=" * 105 + "\n")
# # # #             f.write(f"POKER BOT SESSION INITIALIZED: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
# # # #             f.write("=" * 105 + "\n\n")

# # # #     def log_turn(
# # # #         self,
# # # #         street: str,
# # # #         hero_cards: str,
# # # #         board_cards: str,
# # # #         pot: int,
# # # #         stack: int,
# # # #         to_call: int,
# # # #         decision_verb: str,
# # # #         target_amt: float,
# # # #         dispatch_status: str,
# # # #         elapsed_sec: float,
# # # #         strategy_name: str,
# # # #         details: str
# # # #     ):
# # # #         now_str = datetime.datetime.now().strftime("%H:%M:%S")
# # # #         facing_str = f"${to_call:,}" if to_call > 0 else "Check ($0)"

# # # #         line = (
# # # #             f"[{now_str}] {street:<8} | HERO: {hero_cards:<7} | BOARD: {board_cards:<18} | "
# # # #             f"POT: ${pot:<7,d} | FACING: {facing_str:<12} | STACK: ${stack:<7,d} | "
# # # #             f"ACTION: {decision_verb:<7} ({details}) | {dispatch_status} [{elapsed_sec:.2f}s] | "
# # # #             f"STRAT: {strategy_name}\n"
# # # #         )

# # # #         with open(self.filepath, "a", encoding="utf-8") as f:
# # # #             f.write(line)
# # # #             f.flush()


# # # # def parse_cards_from_string(text: Any) -> List[int]:
# # # #     if not text:
# # # #         return []
# # # #     s = str(text).replace("♠", "s").replace("♥", "h").replace("♦", "d").replace("♣", "c")
# # # #     s = re.sub(r"(?i)\b10", "T", s)
# # # #     cards = []
# # # #     for token in re.findall(r"([2-9TJQKA][shdc])", s, re.I):
# # # #         try:
# # # #             cards.append(str_to_card(token.upper()))
# # # #         except Exception:
# # # #             pass
# # # #     return cards


# # # # def find_best_strategy(target_name: Optional[str] = None) -> Tuple[Any, str]:
# # # #     if target_name:
# # # #         for strat_cls in ALL_STRATEGIES:
# # # #             try:
# # # #                 instance = strat_cls()
# # # #                 if instance.name.lower() == target_name.lower():
# # # #                     return instance, f"{instance.name} (Loaded from Roster)"
# # # #             except Exception:
# # # #                 pass

# # # #         CONSOLE.print(f"[bold red]Strategy '{target_name}' not found! Checking fallback...[/bold red]")
# # # #         time.sleep(1)

# # # #     preferred_flagships = [
# # # #         "OnlineExploitative_ValueMonster",
# # # #         "LAG_Crusher_SuitedConnectorTitan",
# # # #         "StickyStation_ImpliedOddsPro",
# # # #         "DeepStack_SetmineSpecialist",
# # # #         "NoFold_ActionWarrior"
# # # #     ]
# # # #     for pref in preferred_flagships:
# # # #         for strat_cls in ALL_STRATEGIES:
# # # #             try:
# # # #                 instance = strat_cls()
# # # #                 if instance.name == pref:
# # # #                     return instance, f"{instance.name} (Flagship Action Strategy)"
# # # #             except Exception:
# # # #                 pass

# # # #     if os.path.exists("champion_genome.json"):
# # # #         try:
# # # #             with open("champion_genome.json", "r") as f:
# # # #                 data = json.load(f)
# # # #             valid_fields = StrategyGenome.__dataclass_fields__.keys()
# # # #             filtered = {k: v for k, v in data.items() if k in valid_fields}
# # # #             g = StrategyGenome(**filtered)
# # # #             strategy_cls = create_strategy_from_genome(g)
# # # #             return strategy_cls(), f"{g.name} (Loaded from Champion JSON)"
# # # #         except Exception:
# # # #             pass

# # # #     if ALL_STRATEGIES:
# # # #         inst = ALL_STRATEGIES[0]()
# # # #         return inst, f"{inst.name} (Default First Strategy)"

# # # #     raise RuntimeError("No strategies could be loaded!")


# # # # def build_live_game_context(
# # # #     state_payload: Dict[str, Any], default_stack: float = 10000.0, hand_history: dict = None
# # # # ) -> Tuple[Optional[GameContext], Dict[str, Any]]:
# # # #     table_state = state_payload.get("state", {})
# # # #     slider_meta = state_payload.get("slider_meta", {})
# # # #     buttons = state_payload.get("buttons", [])
# # # #     actions = state_payload.get("actions", {})
# # # #     is_hero_turn = state_payload.get("is_hero_turn", False)
# # # #     status = state_payload.get("status", "")

# # # #     pot = int(float(table_state.get("Pot_Amount") or 150.0))
# # # #     raw_stack = float(table_state.get("Hero_Stack_Amount") or 0.0)
# # # #     stack = int(raw_stack) if (1.0 <= raw_stack <= 100_000_000.0) else int(default_stack)

# # # #     if not is_hero_turn or status != "action_needed":
# # # #         return None, {"reason": "Waiting for turn...", "stack": stack, "pot": pot}

# # # #     hole_cards = parse_cards_from_string(table_state.get("Hero_Cards", ""))
# # # #     if len(hole_cards) < 2:
# # # #         return None, {"reason": "Waiting for hole cards...", "stack": stack, "pot": pot}

# # # #     board_cards = parse_cards_from_string(table_state.get("Community_Cards", ""))

# # # #     to_call = int(float(table_state.get("To_Call", 0.0) or 0.0))
# # # #     can_check_val = to_call == 0

# # # #     street = 0 if len(board_cards) < 3 else (1 if len(board_cards) == 3 else (2 if len(board_cards) == 4 else 3))
# # # #     facing_action = "CHECKED_TO" if can_check_val else ("FACING_BET" if to_call > 0 else "UNOPENED")

# # # #     texture = analyze_board_texture(board_cards)
# # # #     blockers = analyze_blockers(hole_cards, board_cards)
# # # #     bucket = categorize_hand_bucket(hole_cards, board_cards)

# # # #     min_raise = int(float(slider_meta.get("min_bet") or (to_call * 2 if to_call > 0 else 20)))
# # # #     geom_size = compute_geometric_size(pot, stack, max(1, 4 - street))

# # # #     sizes = ContinuousSizing(
# # # #         pot=pot,
# # # #         effective_stack=stack,
# # # #         current_high_bet=to_call,
# # # #         player_street_bet=0,
# # # #         min_raise_amount=min_raise,
# # # #         geometric_stack_off=geom_size,
# # # #     )

# # # #     can = hand_to_canonical(hole_cards[0], hole_cards[1])
# # # #     can_idx = HAND_TO_IDX_169.get(can, 0)

# # # #     is_in_position = False if (street >= 1 and to_call > 0) else True
# # # #     position_name = "BTN" if is_in_position else "BB"

# # # #     if street == 0:
# # # #         hero_role = "RFI_AGGR" if to_call == 0 else "DEFENDER"
# # # #     else:
# # # #         hero_role = "RFI_AGGR" if (can_check_val and is_in_position) else ("DEFENDER" if to_call > 0 else "CALLER_OOP")

# # # #     prev_line = LINE_NONE
# # # #     if hand_history and "street_actions" in hand_history:
# # # #         actions_by_street = hand_history["street_actions"]
# # # #         if street == 2:
# # # #             prev_line = LINE_SINGLE_BARREL if "RAISE" in actions_by_street.get(1, []) else LINE_CHECK
# # # #         elif street == 3:
# # # #             if "RAISE" in actions_by_street.get(1, []) and "RAISE" in actions_by_street.get(2, []):
# # # #                 prev_line = LINE_DOUBLE_BARREL
# # # #             elif "RAISE" in actions_by_street.get(2, []):
# # # #                 prev_line = LINE_SINGLE_BARREL
# # # #             else:
# # # #                 prev_line = LINE_CHECK

# # # #     ctx = GameContext(
# # # #         seat=0,
# # # #         position_name=position_name,
# # # #         is_in_position=is_in_position,
# # # #         hole_cards=hole_cards,
# # # #         board=board_cards,
# # # #         street=street,
# # # #         street_name=["PREFLOP", "FLOP", "TURN", "RIVER", "SHOWDOWN"][street],
# # # #         pot=pot,
# # # #         to_call=to_call,
# # # #         pot_odds=float(to_call) / max(1.0, float(pot + to_call)),
# # # #         alpha=float(to_call) / max(1.0, float(pot + 2 * to_call)),
# # # #         mdf=float(pot) / max(1.0, float(pot + to_call)),
# # # #         spr=float(stack) / max(1.0, float(pot)),
# # # #         num_active_players=2,
# # # #         preflop_pot_type="SRP",
# # # #         hero_role=hero_role,
# # # #         facing_action=facing_action,
# # # #         texture=texture,
# # # #         blockers=blockers,
# # # #         bucket=bucket,
# # # #         sizes=sizes,
# # # #         canonical_hand=can,
# # # #         canonical_idx=can_idx,
# # # #         previous_street_action=prev_line,
# # # #         facing_bet_fraction=float(to_call) / max(1.0, float(pot)),
# # # #         street_action_history=hand_history.get("street_actions", {}) if hand_history else {},
# # # #     )

# # # #     has_raise_or_bet = bool(actions.get("raise") or actions.get("bet") or actions.get("all_in"))
# # # #     has_slot_3 = len(buttons) >= 3
# # # #     can_raise_avail = (has_raise_or_bet or has_slot_3) and (slider_meta.get("exists", False) or has_slot_3)
# # # #     can_call_avail = bool(actions.get("call")) or any(b.get("type") == "call" or b.get("is_call") for b in buttons)
# # # #     can_check_avail = bool(actions.get("check")) or (to_call == 0) or any(b.get("type") == "check" or b.get("is_check") for b in buttons)
# # # #     can_fold_avail = bool(actions.get("fold")) or any(b.get("type") == "fold" or b.get("is_fold") for b in buttons) or len(buttons) >= 1

# # # #     meta = {
# # # #         "pot": pot,
# # # #         "stack": stack,
# # # #         "to_call": to_call,
# # # #         "can_check": can_check_avail,
# # # #         "can_call": can_call_avail,
# # # #         "can_raise": can_raise_avail,
# # # #         "can_fold": can_fold_avail,
# # # #         "buttons": buttons,
# # # #         "actions": actions,
# # # #         "slider_exists": slider_meta.get("exists", False) and len(buttons) >= 3,
# # # #         "min_bet": min_raise,
# # # #         "max_bet": float(slider_meta.get("max_bet") or stack),
# # # #         "timestamp": state_payload.get("timestamp", time.time()),
# # # #     }
# # # #     return ctx, meta


# # # # class LivePokerBotRunner:
# # # #     def __init__(self, api_url: str = DEFAULT_API_URL, strategy_name: Optional[str] = None):
# # # #         self.api_url = api_url.rstrip("/")
# # # #         self.session = requests.Session()
# # # #         self.strategy, self.strategy_desc = find_best_strategy(strategy_name)
# # # #         self.logger = SessionTranscriptLogger()
# # # #         self.initial_stack: Optional[float] = None
# # # #         self.current_stack: float = 10000.0
# # # #         self.hands_played: int = 0
# # # #         self.action_history: List[Dict[str, Any]] = []
# # # #         self.last_acted_signature: str = ""
# # # #         self.current_hand_memory: Dict[str, Any] = {"hand_id": None, "street_actions": {}}

# # # #     def fetch_state(self) -> Tuple[bool, Optional[Dict[str, Any]], str]:
# # # #         try:
# # # #             resp = self.session.get(f"{self.api_url}/state", timeout=0.8)
# # # #             if resp.status_code == 200:
# # # #                 return True, resp.json(), "API Connected"
# # # #         except Exception:
# # # #             pass
# # # #         return False, None, "Waiting for poker_bot_api.py on port 8594..."

# # # #     def dispatch_action(self, action: str) -> bool:
# # # #         try:
# # # #             resp = self.session.post(f"{self.api_url}/action/click", json={"action": action}, timeout=8.0)
# # # #             return resp.status_code == 200
# # # #         except Exception:
# # # #             return False

# # # #     def dispatch_bet(self, amount: float, min_bet: float, max_stack: float) -> bool:
# # # #         try:
# # # #             payload = {"target_bet": amount, "min_bet": min_bet, "max_stack": max_stack, "confirm": True}
# # # #             resp = self.session.post(f"{self.api_url}/action/bet", json=payload, timeout=8.0)
# # # #             return resp.status_code == 200
# # # #         except Exception:
# # # #             return False

# # # #     def build_dashboard(self, live_data: Optional[Dict[str, Any]], status_msg: str) -> Layout:
# # # #         layout = Layout()
# # # #         layout.split_column(
# # # #             Layout(name="header", size=4),
# # # #             Layout(name="main", ratio=1),
# # # #             Layout(name="footer", size=10),
# # # #         )

# # # #         header_text = Text()
# # # #         header_text.append("♠ PRO NLHE API-ACTUATED LIVE BOT (REAL-TIME CONTEXT LOG)\n", style="bold gold1")
# # # #         header_text.append(f"Strategy: {self.strategy_desc} | Live Transcript: {TRANSCRIPT_FILE}", style="dim cyan")
# # # #         layout["header"].update(Panel(header_text, style="grey23"))

# # # #         net_chips = self.current_stack - (self.initial_stack or self.current_stack)
# # # #         net_bb = net_chips / float(CONFIG_BB_AMOUNT)
# # # #         net_color = "bold green" if net_chips >= 0 else "bold red"
# # # #         net_sign = "+" if net_chips >= 0 else ""

# # # #         table = Table(title="Session Bankroll & Metrics", show_lines=True, header_style="bold magenta")
# # # #         table.add_column("Property", style="cyan", width=22)
# # # #         table.add_column("Live State Value", style="white")

# # # #         table.add_row("Engine Status", f"[bold yellow]{status_msg}[/bold yellow]")
# # # #         table.add_row("Current Stack", f"${self.current_stack:,.0f}")
# # # #         table.add_row("Session P/L", f"[{net_color}]{net_sign}${net_chips:,.0f} ({net_sign}{net_bb:.1f} bb)[/{net_color}]")
# # # #         table.add_row("Decisions Taken", str(self.hands_played))

# # # #         if live_data and "state" in live_data:
# # # #             st = live_data["state"]
# # # #             to_call_val = float(st.get("To_Call", 0.0) or 0.0)
# # # #             facing_str = f"[bold red]${to_call_val:,.0f}[/bold red]" if to_call_val > 0 else "[bold green]Check ($0)[/bold green]"
# # # #             table.add_row("Total Pot", f"${float(st.get('Pot_Amount', 0.0) or 0.0):,.0f}")
# # # #             table.add_row("Facing Bet (To Call)", facing_str)
# # # #             table.add_row("Hero Cards", f"[bold green]{st.get('Hero_Cards', 'None')}[/bold green]")
# # # #             table.add_row("Community Board", f"[bold cyan]{st.get('Community_Cards') or 'Preflop'}[/bold cyan]")

# # # #         layout["main"].update(table)

# # # #         hist_table = Table(show_header=True, header_style="bold cyan", box=None, expand=True)
# # # #         hist_table.add_column("Time", width=8, style="dim")
# # # #         hist_table.add_column("Street", width=8, style="yellow")
# # # #         hist_table.add_column("Hero", width=8, style="bold green")
# # # #         hist_table.add_column("Board Cards", width=16, style="cyan")
# # # #         hist_table.add_column("Pot", width=10, style="magenta")
# # # #         hist_table.add_column("Facing Bet", width=13, style="red")
# # # #         hist_table.add_column("Action Taken", width=22, style="bold green")
# # # #         hist_table.add_column("Result", width=8, style="white")

# # # #         for item in self.action_history[-5:]:
# # # #             hist_table.add_row(
# # # #                 item.get("time", ""),
# # # #                 item.get("street", ""),
# # # #                 item.get("hero", ""),
# # # #                 item.get("board", ""),
# # # #                 item.get("pot", ""),
# # # #                 item.get("facing", ""),
# # # #                 item.get("action", ""),
# # # #                 item.get("status", "")
# # # #             )

# # # #         layout["footer"].update(Panel(hist_table, title="Recent Dispatched Actions & Full Table Context", style="grey23"))
# # # #         return layout

# # # #     def run(self):
# # # #         with Live(console=CONSOLE, screen=True, auto_refresh=False) as live_display:
# # # #             while True:
# # # #                 try:
# # # #                     has_state, data, status_msg = self.fetch_state()
# # # #                     if not has_state or not data:
# # # #                         live_display.update(self.build_dashboard(None, status_msg))
# # # #                         live_display.refresh()
# # # #                         time.sleep(0.3)
# # # #                         continue

# # # #                     ctx, meta = build_live_game_context(data, default_stack=self.current_stack, hand_history=self.current_hand_memory)

# # # #                     if meta.get("stack") and meta["stack"] > 0:
# # # #                         self.current_stack = meta["stack"]
# # # #                         if self.initial_stack is None:
# # # #                             self.initial_stack = self.current_stack

# # # #                     if ctx is None:
# # # #                         status_msg = meta.get("reason", "Waiting for turn...")
# # # #                         live_display.update(self.build_dashboard(data, status_msg))
# # # #                         live_display.refresh()
# # # #                         time.sleep(0.2)
# # # #                         continue

# # # #                     turn_sig = f"{ctx.pot}_{ctx.to_call}_{ctx.street}_{ctx.canonical_hand}_{len(ctx.board)}"
# # # #                     if turn_sig == self.last_acted_signature:
# # # #                         live_display.update(self.build_dashboard(data, "Action already dispatched. Awaiting dealer..."))
# # # #                         live_display.refresh()
# # # #                         time.sleep(0.3)
# # # #                         continue

# # # #                     current_hand_key = f"{ctx.canonical_hand}"
# # # #                     if self.current_hand_memory.get("hand_id") != current_hand_key:
# # # #                         self.current_hand_memory = {"hand_id": current_hand_key, "street_actions": {}}

# # # #                     # 1. Strategy Evaluation
# # # #                     t_eval_start = time.time()
# # # #                     decision: Action = self.strategy.act(ctx)
# # # #                     act_type = decision.action_type
# # # #                     act_amount = float(decision.amount)
# # # #                     now_str = time.strftime("%H:%M:%S")

# # # #                     street_num = ctx.street
# # # #                     if street_num not in self.current_hand_memory["street_actions"]:
# # # #                         self.current_hand_memory["street_actions"][street_num] = []

# # # #                     # 2. Gatekeeper: Fallback from Raise to Call when only Call is rendered
# # # #                     if act_type == ACTION_RAISE and not meta.get("can_raise", False):
# # # #                         if meta.get("can_call", False) or ctx.to_call > 0:
# # # #                             CONSOLE.print(
# # # #                                 f"[bold yellow]Strategy wanted RAISE (${act_amount:,.0f}), but no Raise button is rendered "
# # # #                                 f"(facing shove/all-in). Falling back to CALL (${ctx.to_call:,.0f}).[/bold yellow]"
# # # #                             )
# # # #                             act_type = ACTION_CALL
# # # #                         elif meta.get("can_check", False) or ctx.to_call == 0:
# # # #                             act_type = ACTION_CHECK
# # # #                         else:
# # # #                             act_type = ACTION_FOLD

# # # #                     elif act_type == ACTION_CHECK and not meta.get("can_check", False):
# # # #                         if ctx.to_call > 0:
# # # #                             act_type = ACTION_FOLD

# # # #                     elif act_type == ACTION_CALL and not meta.get("can_call", False):
# # # #                         if meta.get("can_check", False) or ctx.to_call == 0:
# # # #                             act_type = ACTION_CHECK

# # # #                     # 3. Execution & Dispatch
# # # #                     if act_type == ACTION_CHECK:
# # # #                         target = "check"
# # # #                         detail = "Check"
# # # #                         success = self.dispatch_action(target)
# # # #                         if success:
# # # #                             self.current_hand_memory["street_actions"][street_num].append("CHECK")

# # # #                     elif act_type == ACTION_CALL:
# # # #                         target = "call"
# # # #                         detail = f"Call ${ctx.to_call:,.0f}"
# # # #                         success = self.dispatch_action(target)
# # # #                         if success:
# # # #                             self.current_hand_memory["street_actions"][street_num].append("CALL")

# # # #                     elif act_type == ACTION_RAISE:
# # # #                         max_stack_avail = float(meta["max_bet"])
# # # #                         min_bet_avail = float(meta["min_bet"])
# # # #                         target_bet = min(act_amount, max_stack_avail)
# # # #                         is_all_in = (target_bet >= max_stack_avail or act_amount >= max_stack_avail)

# # # #                         if meta.get("slider_exists"):
# # # #                             target = "all_in" if is_all_in else "raise"
# # # #                             detail = f"All-In ${max_stack_avail:,.0f}" if is_all_in else f"Raise to ${target_bet:,.0f}"
# # # #                             success = self.dispatch_bet(target_bet, min_bet_avail, max_stack_avail)
# # # #                             if not success:
# # # #                                 success = self.dispatch_action("raise")
# # # #                         else:
# # # #                             target = "all_in" if is_all_in else "raise"
# # # #                             detail = f"All-In ${max_stack_avail:,.0f}" if is_all_in else f"Raise ${min_bet_avail:,.0f}"
# # # #                             success = self.dispatch_action("raise")

# # # #                         if success:
# # # #                             self.current_hand_memory["street_actions"][street_num].append("RAISE")

# # # #                     else:
# # # #                         target = "fold"
# # # #                         detail = "Fold"
# # # #                         success = self.dispatch_action(target)
# # # #                         if success:
# # # #                             self.current_hand_memory["street_actions"][street_num].append("FOLD")

# # # #                     elapsed_total = time.time() - t_eval_start

# # # #                     hero_cards_str = " ".join([card_to_str(c) for c in ctx.hole_cards])
# # # #                     board_cards_str = " ".join([card_to_str(c) for c in ctx.board]) if ctx.board else "[Preflop]"
# # # #                     facing_bet_str = f"${ctx.to_call:,}" if ctx.to_call > 0 else "Check ($0)"
# # # #                     pot_str = f"${ctx.pot:,}"

# # # #                     # 4. Transcript Output
# # # #                     self.logger.log_turn(
# # # #                         street=ctx.street_name,
# # # #                         hero_cards=hero_cards_str,
# # # #                         board_cards=board_cards_str,
# # # #                         pot=ctx.pot,
# # # #                         stack=meta["stack"],
# # # #                         to_call=ctx.to_call,
# # # #                         decision_verb=target.upper(),
# # # #                         target_amt=act_amount,
# # # #                         dispatch_status="SUCCESS" if success else "FAILED",
# # # #                         elapsed_sec=elapsed_total,
# # # #                         strategy_name=self.strategy.name,
# # # #                         details=detail
# # # #                     )

# # # #                     if success:
# # # #                         self.last_acted_signature = turn_sig
# # # #                         self.hands_played += 1

# # # #                     self.action_history.append({
# # # #                         "time": now_str,
# # # #                         "street": ctx.street_name,
# # # #                         "hero": hero_cards_str,
# # # #                         "board": board_cards_str,
# # # #                         "pot": pot_str,
# # # #                         "facing": facing_bet_str,
# # # #                         "action": detail,
# # # #                         "status": "[bold green]OK[/bold green]" if success else "[bold red]FAILED[/bold red]",
# # # #                     })

# # # #                     status_msg_hud = f"Dispatched: {target.upper()} ({detail}) | Hero: {hero_cards_str} | Pot: {pot_str}"
# # # #                     live_display.update(self.build_dashboard(data, status_msg_hud))
# # # #                     live_display.refresh()
# # # #                     time.sleep(1.0)

# # # #                 except KeyboardInterrupt:
# # # #                     break
# # # #                 except Exception as ex:
# # # #                     CONSOLE.print(f"[bold red]Runner Error:[/bold red] {ex}")
# # # #                     time.sleep(1.0)


# # # # if __name__ == "__main__":
# # # #     parser = argparse.ArgumentParser(description="Live Poker Bot Strategy Runner")
# # # #     parser.add_argument("--strategy", type=str, default=None, help="Strategy class name (e.g. OnlineExploitative_ValueMonster)")
# # # #     args = parser.parse_args()

# # # #     runner = LivePokerBotRunner(strategy_name=args.strategy)
# # # #     runner.run()

# # # #!/usr/bin/env python3
# # # # ==============================================================================
# # # # LIVE POKER BOT RUNNER: PURE API ACTUATION ENGINE & DETAILED HUD
# # # # Fixed: Zero-Call Free-Check Safety Guard, Preflop State Discrimination, Draw Continuations
# # # # ==============================================================================

# # # import argparse
# # # import datetime
# # # import json
# # # import os
# # # import random
# # # import re
# # # import time
# # # from typing import Any, Dict, List, Optional, Tuple

# # # import requests
# # # from rich.console import Console
# # # from rich.layout import Layout
# # # from rich.live import Live
# # # from rich.panel import Panel
# # # from rich.table import Table
# # # from rich.text import Text

# # # from constants import (
# # #     ACTION_CALL,
# # #     ACTION_CHECK,
# # #     ACTION_FOLD,
# # #     ACTION_RAISE,
# # #     CONFIG_BB_AMOUNT,
# # #     HAND_TO_IDX_169,
# # #     LINE_NONE,
# # #     LINE_SINGLE_BARREL,
# # #     LINE_DOUBLE_BARREL,
# # #     LINE_CHECK,
# # #     Action,
# # #     ContinuousSizing,
# # #     GameContext,
# # #     hand_to_canonical,
# # #     str_to_card,
# # #     card_to_str,
# # # )
# # # from poker_logic import (
# # #     analyze_blockers,
# # #     analyze_board_texture,
# # #     categorize_hand_bucket,
# # #     compute_geometric_size,
# # # )
# # # from strategies import ALL_STRATEGIES
# # # from strategy_helpers import StrategyGenome, create_strategy_from_genome

# # # CONSOLE = Console()
# # # DEFAULT_API_URL = "http://127.0.0.1:8594"
# # # TRANSCRIPT_FILE = "poker_session_transcript.txt"


# # # class SessionTranscriptLogger:
# # #     def __init__(self, filepath: str = TRANSCRIPT_FILE):
# # #         self.filepath = filepath
# # #         with open(self.filepath, "a", encoding="utf-8") as f:
# # #             f.write("\n" + "=" * 105 + "\n")
# # #             f.write(f"POKER BOT SESSION INITIALIZED: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
# # #             f.write("=" * 105 + "\n\n")

# # #     def log_turn(
# # #         self,
# # #         street: str,
# # #         hero_cards: str,
# # #         board_cards: str,
# # #         pot: int,
# # #         stack: int,
# # #         to_call: int,
# # #         decision_verb: str,
# # #         target_amt: float,
# # #         dispatch_status: str,
# # #         elapsed_sec: float,
# # #         strategy_name: str,
# # #         details: str
# # #     ):
# # #         now_str = datetime.datetime.now().strftime("%H:%M:%S")
# # #         facing_str = f"${to_call:,}" if to_call > 0 else "Check ($0)"

# # #         line = (
# # #             f"[{now_str}] {street:<8} | HERO: {hero_cards:<7} | BOARD: {board_cards:<18} | "
# # #             f"POT: ${pot:<7,d} | FACING: {facing_str:<12} | STACK: ${stack:<7,d} | "
# # #             f"ACTION: {decision_verb:<7} ({details}) | {dispatch_status} [{elapsed_sec:.2f}s] | "
# # #             f"STRAT: {strategy_name}\n"
# # #         )

# # #         with open(self.filepath, "a", encoding="utf-8") as f:
# # #             f.write(line)
# # #             f.flush()


# # # def parse_cards_from_string(text: Any) -> List[int]:
# # #     if not text:
# # #         return []
# # #     s = str(text).replace("♠", "s").replace("♥", "h").replace("♦", "d").replace("♣", "c")
# # #     s = re.sub(r"(?i)\b10", "T", s)
# # #     cards = []
# # #     for token in re.findall(r"([2-9TJQKA][shdc])", s, re.I):
# # #         try:
# # #             cards.append(str_to_card(token.upper()))
# # #         except Exception:
# # #             pass
# # #     return cards


# # # def find_best_strategy(target_name: Optional[str] = None) -> Tuple[Any, str]:
# # #     if target_name:
# # #         for strat_cls in ALL_STRATEGIES:
# # #             try:
# # #                 instance = strat_cls()
# # #                 if instance.name.lower() == target_name.lower():
# # #                     return instance, f"{instance.name} (Loaded from Roster)"
# # #             except Exception:
# # #                 pass

# # #         CONSOLE.print(f"[bold red]Strategy '{target_name}' not found! Checking fallback...[/bold red]")
# # #         time.sleep(1)

# # #     preferred_flagships = [
# # #         "Apex_Predator_GTO_Exploiter",
# # #         "LinearValue_Sledgehammer",
# # #         "GTO_Subgame_Equilibrium",
# # #         "HeadsUp_HyperTitan",
# # #         "Adaptive_Exploit_NodeLocker"
# # #     ]
# # #     for pref in preferred_flagships:
# # #         for strat_cls in ALL_STRATEGIES:
# # #             try:
# # #                 instance = strat_cls()
# # #                 if instance.name == pref:
# # #                     return instance, f"{instance.name} (Flagship Action Strategy)"
# # #             except Exception:
# # #                 pass

# # #     if os.path.exists("champion_genome.json"):
# # #         try:
# # #             with open("champion_genome.json", "r") as f:
# # #                 data = json.load(f)
# # #             valid_fields = StrategyGenome.__dataclass_fields__.keys()
# # #             filtered = {k: v for k, v in data.items() if k in valid_fields}
# # #             g = StrategyGenome(**filtered)
# # #             strategy_cls = create_strategy_from_genome(g)
# # #             return strategy_cls(), f"{g.name} (Loaded from Champion JSON)"
# # #         except Exception:
# # #             pass

# # #     if ALL_STRATEGIES:
# # #         inst = ALL_STRATEGIES[0]()
# # #         return inst, f"{inst.name} (Default First Strategy)"

# # #     raise RuntimeError("No strategies could be loaded!")


# # # def build_live_game_context(
# # #     state_payload: Dict[str, Any], default_stack: float = 10000.0, hand_history: dict = None
# # # ) -> Tuple[Optional[GameContext], Dict[str, Any]]:
# # #     table_state = state_payload.get("state", {})
# # #     slider_meta = state_payload.get("slider_meta", {})
# # #     buttons = state_payload.get("buttons", [])
# # #     actions = state_payload.get("actions", {})
# # #     is_hero_turn = state_payload.get("is_hero_turn", False)
# # #     status = state_payload.get("status", "")

# # #     pot = int(float(table_state.get("Pot_Amount") or 150.0))
# # #     raw_stack = float(table_state.get("Hero_Stack_Amount") or 0.0)
# # #     stack = int(raw_stack) if (1.0 <= raw_stack <= 100_000_000.0) else int(default_stack)

# # #     if not is_hero_turn or status != "action_needed":
# # #         return None, {"reason": "Waiting for turn...", "stack": stack, "pot": pot}

# # #     hole_cards = parse_cards_from_string(table_state.get("Hero_Cards", ""))
# # #     if len(hole_cards) < 2:
# # #         return None, {"reason": "Waiting for hole cards...", "stack": stack, "pot": pot}

# # #     board_cards = parse_cards_from_string(table_state.get("Community_Cards", ""))

# # #     to_call = int(float(table_state.get("To_Call", 0.0) or 0.0))
# # #     can_check_val = (to_call == 0) or any(b.get("type") == "check" or b.get("is_check") for b in buttons)

# # #     street = 0 if len(board_cards) < 3 else (1 if len(board_cards) == 3 else (2 if len(board_cards) == 4 else 3))

# # #     # Preflop State Discrimination: Correctly differentiate UNOPENED vs FACING_BET
# # #     if street == 0:
# # #         if can_check_val:
# # #             facing_action = "CHECKED_TO"
# # #         elif to_call <= 200 and pot <= 600:
# # #             facing_action = "UNOPENED"
# # #         else:
# # #             facing_action = "FACING_BET"
# # #     else:
# # #         facing_action = "CHECKED_TO" if can_check_val else "FACING_BET"

# # #     texture = analyze_board_texture(board_cards)
# # #     blockers = analyze_blockers(hole_cards, board_cards)
# # #     bucket = categorize_hand_bucket(hole_cards, board_cards)

# # #     min_raise = int(float(slider_meta.get("min_bet") or (to_call * 2 if to_call > 0 else 20)))
# # #     geom_size = compute_geometric_size(pot, stack, max(1, 4 - street))

# # #     sizes = ContinuousSizing(
# # #         pot=pot,
# # #         effective_stack=stack,
# # #         current_high_bet=to_call,
# # #         player_street_bet=0,
# # #         min_raise_amount=min_raise,
# # #         geometric_stack_off=geom_size,
# # #     )

# # #     can = hand_to_canonical(hole_cards[0], hole_cards[1])
# # #     can_idx = HAND_TO_IDX_169.get(can, 0)

# # #     is_in_position = False if (street >= 1 and to_call > 0) else True
# # #     position_name = "BTN" if is_in_position else "BB"

# # #     if street == 0:
# # #         hero_role = "RFI_AGGR" if (can_check_val or facing_action == "UNOPENED") else "DEFENDER"
# # #     else:
# # #         hero_role = "RFI_AGGR" if (can_check_val and is_in_position) else ("DEFENDER" if to_call > 0 else "CALLER_OOP")

# # #     prev_line = LINE_NONE
# # #     if hand_history and "street_actions" in hand_history:
# # #         actions_by_street = hand_history["street_actions"]
# # #         if street == 2:
# # #             prev_line = LINE_SINGLE_BARREL if "RAISE" in actions_by_street.get(1, []) else LINE_CHECK
# # #         elif street == 3:
# # #             if "RAISE" in actions_by_street.get(1, []) and "RAISE" in actions_by_street.get(2, []):
# # #                 prev_line = LINE_DOUBLE_BARREL
# # #             elif "RAISE" in actions_by_street.get(2, []):
# # #                 prev_line = LINE_SINGLE_BARREL
# # #             else:
# # #                 prev_line = LINE_CHECK

# # #     ctx = GameContext(
# # #         seat=0,
# # #         position_name=position_name,
# # #         is_in_position=is_in_position,
# # #         hole_cards=hole_cards,
# # #         board=board_cards,
# # #         street=street,
# # #         street_name=["PREFLOP", "FLOP", "TURN", "RIVER", "SHOWDOWN"][street],
# # #         pot=pot,
# # #         to_call=to_call,
# # #         pot_odds=float(to_call) / max(1.0, float(pot + to_call)),
# # #         alpha=float(to_call) / max(1.0, float(pot + 2 * to_call)),
# # #         mdf=float(pot) / max(1.0, float(pot + to_call)),
# # #         spr=float(stack) / max(1.0, float(pot)),
# # #         num_active_players=2,
# # #         preflop_pot_type="SRP",
# # #         hero_role=hero_role,
# # #         facing_action=facing_action,
# # #         texture=texture,
# # #         blockers=blockers,
# # #         bucket=bucket,
# # #         sizes=sizes,
# # #         canonical_hand=can,
# # #         canonical_idx=can_idx,
# # #         previous_street_action=prev_line,
# # #         facing_bet_fraction=float(to_call) / max(1.0, float(pot)),
# # #         table_size=2,
# # #         street_action_history=hand_history.get("street_actions", {}) if hand_history else {},
# # #     )

# # #     has_raise_or_bet = bool(actions.get("raise") or actions.get("bet") or actions.get("all_in"))
# # #     has_slot_3 = len(buttons) >= 3
# # #     can_raise_avail = (has_raise_or_bet or has_slot_3) and (slider_meta.get("exists", False) or has_slot_3)
# # #     can_call_avail = bool(actions.get("call")) or any(b.get("type") == "call" or b.get("is_call") for b in buttons)
# # #     can_check_avail = can_check_val or bool(actions.get("check"))
# # #     can_fold_avail = bool(actions.get("fold")) or any(b.get("type") == "fold" or b.get("is_fold") for b in buttons) or len(buttons) >= 1

# # #     meta = {
# # #         "pot": pot,
# # #         "stack": stack,
# # #         "to_call": to_call,
# # #         "can_check": can_check_avail,
# # #         "can_call": can_call_avail,
# # #         "can_raise": can_raise_avail,
# # #         "can_fold": can_fold_avail,
# # #         "buttons": buttons,
# # #         "actions": actions,
# # #         "slider_exists": slider_meta.get("exists", False) and len(buttons) >= 3,
# # #         "min_bet": min_raise,
# # #         "max_bet": float(slider_meta.get("max_bet") or stack),
# # #         "timestamp": state_payload.get("timestamp", time.time()),
# # #     }
# # #     return ctx, meta


# # # class LivePokerBotRunner:
# # #     def __init__(self, api_url: str = DEFAULT_API_URL, strategy_name: Optional[str] = None):
# # #         self.api_url = api_url.rstrip("/")
# # #         self.session = requests.Session()
# # #         self.strategy, self.strategy_desc = find_best_strategy(strategy_name)
# # #         self.logger = SessionTranscriptLogger()
# # #         self.initial_stack: Optional[float] = None
# # #         self.current_stack: float = 10000.0
# # #         self.hands_played: int = 0
# # #         self.action_history: List[Dict[str, Any]] = []
# # #         self.last_acted_signature: str = ""
# # #         self.current_hand_memory: Dict[str, Any] = {"hand_id": None, "street_actions": {}}

# # #     def fetch_state(self) -> Tuple[bool, Optional[Dict[str, Any]], str]:
# # #         try:
# # #             resp = self.session.get(f"{self.api_url}/state", timeout=0.8)
# # #             if resp.status_code == 200:
# # #                 return True, resp.json(), "API Connected"
# # #         except Exception:
# # #             pass
# # #         return False, None, "Waiting for poker_bot_api.py on port 8594..."

# # #     def dispatch_action(self, action: str) -> bool:
# # #         try:
# # #             resp = self.session.post(f"{self.api_url}/action/click", json={"action": action}, timeout=8.0)
# # #             return resp.status_code == 200
# # #         except Exception:
# # #             return False

# # #     def dispatch_bet(self, amount: float, min_bet: float, max_stack: float) -> bool:
# # #         try:
# # #             payload = {"target_bet": amount, "min_bet": min_bet, "max_stack": max_stack, "confirm": True}
# # #             resp = self.session.post(f"{self.api_url}/action/bet", json=payload, timeout=8.0)
# # #             return resp.status_code == 200
# # #         except Exception:
# # #             return False

# # #     def build_dashboard(self, live_data: Optional[Dict[str, Any]], status_msg: str) -> Layout:
# # #         layout = Layout()
# # #         layout.split_column(
# # #             Layout(name="header", size=4),
# # #             Layout(name="main", ratio=1),
# # #             Layout(name="footer", size=10),
# # #         )

# # #         header_text = Text()
# # #         header_text.append("♠ PRO NLHE API-ACTUATED LIVE BOT (REAL-TIME CONTEXT LOG)\n", style="bold gold1")
# # #         header_text.append(f"Strategy: {self.strategy_desc} | Live Transcript: {TRANSCRIPT_FILE}", style="dim cyan")
# # #         layout["header"].update(Panel(header_text, style="grey23"))

# # #         net_chips = self.current_stack - (self.initial_stack or self.current_stack)
# # #         net_bb = net_chips / float(CONFIG_BB_AMOUNT)
# # #         net_color = "bold green" if net_chips >= 0 else "bold red"
# # #         net_sign = "+" if net_chips >= 0 else ""

# # #         table = Table(title="Session Bankroll & Metrics", show_lines=True, header_style="bold magenta")
# # #         table.add_column("Property", style="cyan", width=22)
# # #         table.add_column("Live State Value", style="white")

# # #         table.add_row("Engine Status", f"[bold yellow]{status_msg}[/bold yellow]")
# # #         table.add_row("Current Stack", f"${self.current_stack:,.0f}")
# # #         table.add_row("Session P/L", f"[{net_color}]{net_sign}${net_chips:,.0f} ({net_sign}{net_bb:.1f} bb)[/{net_color}]")
# # #         table.add_row("Decisions Taken", str(self.hands_played))

# # #         if live_data and "state" in live_data:
# # #             st = live_data["state"]
# # #             to_call_val = float(st.get("To_Call", 0.0) or 0.0)
# # #             facing_str = f"[bold red]${to_call_val:,.0f}[/bold red]" if to_call_val > 0 else "[bold green]Check ($0)[/bold green]"
# # #             table.add_row("Total Pot", f"${float(st.get('Pot_Amount', 0.0) or 0.0):,.0f}")
# # #             table.add_row("Facing Bet (To Call)", facing_str)
# # #             table.add_row("Hero Cards", f"[bold green]{st.get('Hero_Cards', 'None')}[/bold green]")
# # #             table.add_row("Community Board", f"[bold cyan]{st.get('Community_Cards') or 'Preflop'}[/bold cyan]")

# # #         layout["main"].update(table)

# # #         hist_table = Table(show_header=True, header_style="bold cyan", box=None, expand=True)
# # #         hist_table.add_column("Time", width=8, style="dim")
# # #         hist_table.add_column("Street", width=8, style="yellow")
# # #         hist_table.add_column("Hero", width=8, style="bold green")
# # #         hist_table.add_column("Board Cards", width=16, style="cyan")
# # #         hist_table.add_column("Pot", width=10, style="magenta")
# # #         hist_table.add_column("Facing Bet", width=13, style="red")
# # #         hist_table.add_column("Action Taken", width=22, style="bold green")
# # #         hist_table.add_column("Result", width=8, style="white")

# # #         for item in self.action_history[-5:]:
# # #             hist_table.add_row(
# # #                 item.get("time", ""),
# # #                 item.get("street", ""),
# # #                 item.get("hero", ""),
# # #                 item.get("board", ""),
# # #                 item.get("pot", ""),
# # #                 item.get("facing", ""),
# # #                 item.get("action", ""),
# # #                 item.get("status", "")
# # #             )

# # #         layout["footer"].update(Panel(hist_table, title="Recent Dispatched Actions & Full Table Context", style="grey23"))
# # #         return layout

# # #     def run(self):
# # #         with Live(console=CONSOLE, screen=True, auto_refresh=False) as live_display:
# # #             while True:
# # #                 try:
# # #                     has_state, data, status_msg = self.fetch_state()
# # #                     if not has_state or not data:
# # #                         live_display.update(self.build_dashboard(None, status_msg))
# # #                         live_display.refresh()
# # #                         time.sleep(0.3)
# # #                         continue

# # #                     ctx, meta = build_live_game_context(data, default_stack=self.current_stack, hand_history=self.current_hand_memory)

# # #                     if meta.get("stack") and meta["stack"] > 0:
# # #                         self.current_stack = meta["stack"]
# # #                         if self.initial_stack is None:
# # #                             self.initial_stack = self.current_stack

# # #                     if ctx is None:
# # #                         status_msg = meta.get("reason", "Waiting for turn...")
# # #                         live_display.update(self.build_dashboard(data, status_msg))
# # #                         live_display.refresh()
# # #                         time.sleep(0.2)
# # #                         continue

# # #                     turn_sig = f"{ctx.pot}_{ctx.to_call}_{ctx.street}_{ctx.canonical_hand}_{len(ctx.board)}"
# # #                     if turn_sig == self.last_acted_signature:
# # #                         live_display.update(self.build_dashboard(data, "Action already dispatched. Awaiting dealer..."))
# # #                         live_display.refresh()
# # #                         time.sleep(0.3)
# # #                         continue

# # #                     current_hand_key = f"{ctx.canonical_hand}"
# # #                     if self.current_hand_memory.get("hand_id") != current_hand_key:
# # #                         self.current_hand_memory = {"hand_id": current_hand_key, "street_actions": {}}

# # #                     # 1. Strategy Evaluation
# # #                     t_eval_start = time.time()
# # #                     decision: Action = self.strategy.act(ctx)
# # #                     act_type = decision.action_type
# # #                     act_amount = float(decision.amount)
# # #                     now_str = time.strftime("%H:%M:%S")

# # #                     street_num = ctx.street
# # #                     if street_num not in self.current_hand_memory["street_actions"]:
# # #                         self.current_hand_memory["street_actions"][street_num] = []

# # #                     # 2. Gatekeeper: Ironclad Rules of Real Poker
# # #                     # Rule A: NEVER fold when you can check for free!
# # #                     if act_type == ACTION_FOLD and (meta.get("can_check", False) or ctx.to_call == 0):
# # #                         CONSOLE.print("[bold cyan]Strategy proposed FOLD facing Check ($0). Corrected to CHECK.[/bold cyan]")
# # #                         act_type = ACTION_CHECK

# # #                     # Rule B: Fallback from Raise to Call when only Call is rendered (facing shove/all-in)
# # #                     if act_type == ACTION_RAISE and not meta.get("can_raise", False):
# # #                         if meta.get("can_call", False) or ctx.to_call > 0:
# # #                             CONSOLE.print(
# # #                                 f"[bold yellow]Strategy wanted RAISE (${act_amount:,.0f}), but no Raise button is rendered "
# # #                                 f"(facing shove/all-in). Falling back to CALL (${ctx.to_call:,.0f}).[/bold yellow]"
# # #                             )
# # #                             act_type = ACTION_CALL
# # #                         elif meta.get("can_check", False) or ctx.to_call == 0:
# # #                             act_type = ACTION_CHECK
# # #                         else:
# # #                             act_type = ACTION_CALL

# # #                     elif act_type == ACTION_CHECK and not meta.get("can_check", False):
# # #                         if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE, BUCKET_COMBO_DRAW]:
# # #                             act_type = ACTION_CALL
# # #                         elif ctx.to_call > 0:
# # #                             act_type = ACTION_FOLD

# # #                     elif act_type == ACTION_CALL and not meta.get("can_call", False):
# # #                         if meta.get("can_check", False) or ctx.to_call == 0:
# # #                             act_type = ACTION_CHECK

# # #                     # 3. Execution & Dispatch
# # #                     if act_type == ACTION_CHECK:
# # #                         target = "check"
# # #                         detail = "Check"
# # #                         success = self.dispatch_action(target)
# # #                         if success:
# # #                             self.current_hand_memory["street_actions"][street_num].append("CHECK")

# # #                     elif act_type == ACTION_CALL:
# # #                         target = "call"
# # #                         detail = f"Call ${ctx.to_call:,.0f}"
# # #                         success = self.dispatch_action(target)
# # #                         if success:
# # #                             self.current_hand_memory["street_actions"][street_num].append("CALL")

# # #                     elif act_type == ACTION_RAISE:
# # #                         max_stack_avail = float(meta["max_bet"])
# # #                         min_bet_avail = float(meta["min_bet"])
# # #                         target_bet = min(act_amount, max_stack_avail)
# # #                         is_all_in = (target_bet >= max_stack_avail or act_amount >= max_stack_avail)

# # #                         if meta.get("slider_exists"):
# # #                             target = "all_in" if is_all_in else "raise"
# # #                             detail = f"All-In ${max_stack_avail:,.0f}" if is_all_in else f"Raise to ${target_bet:,.0f}"
# # #                             success = self.dispatch_bet(target_bet, min_bet_avail, max_stack_avail)
# # #                             if not success:
# # #                                 success = self.dispatch_action("raise")
# # #                         else:
# # #                             target = "all_in" if is_all_in else "raise"
# # #                             detail = f"All-In ${max_stack_avail:,.0f}" if is_all_in else f"Raise ${min_bet_avail:,.0f}"
# # #                             success = self.dispatch_action("raise")

# # #                         if success:
# # #                             self.current_hand_memory["street_actions"][street_num].append("RAISE")

# # #                     else:
# # #                         target = "fold"
# # #                         detail = "Fold"
# # #                         success = self.dispatch_action(target)
# # #                         if success:
# # #                             self.current_hand_memory["street_actions"][street_num].append("FOLD")

# # #                     elapsed_total = time.time() - t_eval_start

# # #                     hero_cards_str = " ".join([card_to_str(c) for c in ctx.hole_cards])
# # #                     board_cards_str = " ".join([card_to_str(c) for c in ctx.board]) if ctx.board else "[Preflop]"
# # #                     facing_bet_str = f"${ctx.to_call:,}" if ctx.to_call > 0 else "Check ($0)"
# # #                     pot_str = f"${ctx.pot:,}"

# # #                     # 4. Transcript Output
# # #                     self.logger.log_turn(
# # #                         street=ctx.street_name,
# # #                         hero_cards=hero_cards_str,
# # #                         board_cards=board_cards_str,
# # #                         pot=ctx.pot,
# # #                         stack=meta["stack"],
# # #                         to_call=ctx.to_call,
# # #                         decision_verb=target.upper(),
# # #                         target_amt=act_amount,
# # #                         dispatch_status="SUCCESS" if success else "FAILED",
# # #                         elapsed_sec=elapsed_total,
# # #                         strategy_name=self.strategy.name,
# # #                         details=detail
# # #                     )

# # #                     if success:
# # #                         self.last_acted_signature = turn_sig
# # #                         self.hands_played += 1

# # #                     self.action_history.append({
# # #                         "time": now_str,
# # #                         "street": ctx.street_name,
# # #                         "hero": hero_cards_str,
# # #                         "board": board_cards_str,
# # #                         "pot": pot_str,
# # #                         "facing": facing_bet_str,
# # #                         "action": detail,
# # #                         "status": "[bold green]OK[/bold green]" if success else "[bold red]FAILED[/bold red]",
# # #                     })

# # #                     status_msg_hud = f"Dispatched: {target.upper()} ({detail}) | Hero: {hero_cards_str} | Pot: {pot_str}"
# # #                     live_display.update(self.build_dashboard(data, status_msg_hud))
# # #                     live_display.refresh()
# # #                     time.sleep(1.0)

# # #                 except KeyboardInterrupt:
# # #                     break
# # #                 except Exception as ex:
# # #                     CONSOLE.print(f"[bold red]Runner Error:[/bold red] {ex}")
# # #                     time.sleep(1.0)


# # # if __name__ == "__main__":
# # #     parser = argparse.ArgumentParser(description="Live Poker Bot Strategy Runner")
# # #     parser.add_argument("--strategy", type=str, default=None, help="Strategy class name (e.g. Apex_Predator_GTO_Exploiter)")
# # #     args = parser.parse_args()

# # #     runner = LivePokerBotRunner(strategy_name=args.strategy)
# # #     runner.run()


# # #!/usr/bin/env python3
# # # ==============================================================================
# # # LIVE POKER BOT RUNNER: PURE API ACTUATION ENGINE & DETAILED HUD
# # # Supports Roster Strategies, Champion Genomes, and Vault Genomes Dynamically
# # # ==============================================================================

# # import argparse
# # import datetime
# # import json
# # import os
# # import random
# # import re
# # import time
# # from typing import Any, Dict, List, Optional, Tuple

# # import requests
# # from rich.console import Console
# # from rich.layout import Layout
# # from rich.live import Live
# # from rich.panel import Panel
# # from rich.table import Table
# # from rich.text import Text

# # from constants import (
# #     ACTION_CALL,
# #     ACTION_CHECK,
# #     ACTION_FOLD,
# #     ACTION_RAISE,
# #     CONFIG_BB_AMOUNT,
# #     HAND_TO_IDX_169,
# #     LINE_NONE,
# #     LINE_SINGLE_BARREL,
# #     LINE_DOUBLE_BARREL,
# #     LINE_CHECK,
# #     Action,
# #     ContinuousSizing,
# #     GameContext,
# #     hand_to_canonical,
# #     str_to_card,
# #     card_to_str,
# # )
# # from poker_logic import (
# #     analyze_blockers,
# #     analyze_board_texture,
# #     categorize_hand_bucket,
# #     compute_geometric_size,
# # )
# # from strategies import ALL_STRATEGIES
# # from strategy_helpers import StrategyGenome, create_strategy_from_genome

# # CONSOLE = Console()
# # DEFAULT_API_URL = "http://127.0.0.1:8594"
# # TRANSCRIPT_FILE = "poker_session_transcript.txt"
# # VAULT_DIR = "genomes"
# # CHAMPION_FILE = "champion_genome.json"


# # class SessionTranscriptLogger:
# #     def __init__(self, filepath: str = TRANSCRIPT_FILE):
# #         self.filepath = filepath
# #         with open(self.filepath, "a", encoding="utf-8") as f:
# #             f.write("\n" + "=" * 105 + "\n")
# #             f.write(f"POKER BOT SESSION INITIALIZED: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
# #             f.write("=" * 105 + "\n\n")

# #     def log_turn(
# #         self,
# #         street: str,
# #         hero_cards: str,
# #         board_cards: str,
# #         pot: int,
# #         stack: int,
# #         to_call: int,
# #         decision_verb: str,
# #         target_amt: float,
# #         dispatch_status: str,
# #         elapsed_sec: float,
# #         strategy_name: str,
# #         details: str
# #     ):
# #         now_str = datetime.datetime.now().strftime("%H:%M:%S")
# #         facing_str = f"${to_call:,}" if to_call > 0 else "Check ($0)"

# #         line = (
# #             f"[{now_str}] {street:<8} | HERO: {hero_cards:<7} | BOARD: {board_cards:<18} | "
# #             f"POT: ${pot:<7,d} | FACING: {facing_str:<12} | STACK: ${stack:<7,d} | "
# #             f"ACTION: {decision_verb:<7} ({details}) | {dispatch_status} [{elapsed_sec:.2f}s] | "
# #             f"STRAT: {strategy_name}\n"
# #         )

# #         with open(self.filepath, "a", encoding="utf-8") as f:
# #             f.write(line)
# #             f.flush()


# # def parse_cards_from_string(text: Any) -> List[int]:
# #     if not text:
# #         return []
# #     s = str(text).replace("♠", "s").replace("♥", "h").replace("♦", "d").replace("♣", "c")
# #     s = re.sub(r"(?i)\b10", "T", s)
# #     cards = []
# #     for token in re.findall(r"([2-9TJQKA][shdc])", s, re.I):
# #         try:
# #             cards.append(str_to_card(token.upper()))
# #         except Exception:
# #             pass
# #     return cards


# # def find_best_strategy(target_name: Optional[str] = None) -> Tuple[Any, str]:
# #     """
# #     Resolves strategy with zero-failure lookup:
# #     1. Searches loaded ALL_STRATEGIES roster.
# #     2. Searches champion_genome.json.
# #     3. Scans genomes/ vault for matching names or filenames.
# #     4. Falls back to active champion or top winning flagship.
# #     """
# #     valid_fields = StrategyGenome.__dataclass_fields__.keys()

# #     if target_name:
# #         target_clean = target_name.strip().lower()

# #         # 1. Search in ALL_STRATEGIES roster
# #         for strat_cls in ALL_STRATEGIES:
# #             try:
# #                 instance = strat_cls()
# #                 if instance.name.lower() == target_clean or target_clean in instance.name.lower():
# #                     return instance, f"{instance.name} (Loaded from Roster)"
# #             except Exception:
# #                 pass

# #         # 2. Check active champion_genome.json
# #         if os.path.exists(CHAMPION_FILE):
# #             try:
# #                 with open(CHAMPION_FILE, "r") as f:
# #                     d = json.load(f)
# #                 c_name = d.get("name", "").lower()
# #                 if c_name == target_clean or target_clean in c_name or target_clean in ["champion", "champion_genome"]:
# #                     filtered = {k: v for k, v in d.items() if k in valid_fields}
# #                     g = StrategyGenome(**filtered)
# #                     cls = create_strategy_from_genome(g)
# #                     return cls(), f"{g.name} (Loaded from {CHAMPION_FILE})"
# #             except Exception:
# #                 pass

# #         # 3. Search genomes/ vault directly
# #         if os.path.exists(VAULT_DIR):
# #             for fn in sorted(os.listdir(VAULT_DIR)):
# #                 if fn.endswith(".json"):
# #                     try:
# #                         fpath = os.path.join(VAULT_DIR, fn)
# #                         with open(fpath, "r") as f:
# #                             d = json.load(f)
# #                         g_name = d.get("name", "").lower()
# #                         base_fn = os.path.splitext(fn)[0].lower()
# #                         if (
# #                             g_name == target_clean
# #                             or target_clean in g_name
# #                             or base_fn == target_clean
# #                             or target_clean in base_fn
# #                         ):
# #                             filtered = {k: v for k, v in d.items() if k in valid_fields}
# #                             g = StrategyGenome(**filtered)
# #                             cls = create_strategy_from_genome(g)
# #                             return cls(), f"{g.name} (Loaded from {VAULT_DIR}/{fn})"
# #                     except Exception:
# #                         pass

# #         CONSOLE.print(f"[bold yellow]Strategy '{target_name}' not matched directly. Checking champion and flagships...[/bold yellow]")

# #     # 4. Fallback: Load active champion genome if available
# #     if os.path.exists(CHAMPION_FILE):
# #         try:
# #             with open(CHAMPION_FILE, "r") as f:
# #                 d = json.load(f)
# #             filtered = {k: v for k, v in d.items() if k in valid_fields}
# #             g = StrategyGenome(**filtered)
# #             cls = create_strategy_from_genome(g)
# #             return cls(), f"{g.name} (Active Champion)"
# #         except Exception:
# #             pass

# #     # 5. Fallback: Preferred flagships in roster
# #     preferred_flagships = [
# #         "Evolved_Boss_G5_113p1bb",
# #         "Evolved_Boss_G4_58p1bb",
# #         "Evolved_Boss_G3_47p3bb",
# #         "LinearValue_Sledgehammer",
# #         "Apex_Predator_GTO_Exploiter",
# #         "Doug_Polk_HeadsUpMaestro"
# #     ]
# #     for pref in preferred_flagships:
# #         for strat_cls in ALL_STRATEGIES:
# #             try:
# #                 instance = strat_cls()
# #                 if instance.name.lower() == pref.lower():
# #                     return instance, f"{instance.name} (Flagship Winner)"
# #             except Exception:
# #                 pass

# #     if ALL_STRATEGIES:
# #         inst = ALL_STRATEGIES[0]()
# #         return inst, f"{inst.name} (Roster Default)"

# #     raise RuntimeError("No strategies could be loaded!")


# # def build_live_game_context(
# #     state_payload: Dict[str, Any], default_stack: float = 10000.0, hand_history: dict = None
# # ) -> Tuple[Optional[GameContext], Dict[str, Any]]:
# #     table_state = state_payload.get("state", {})
# #     slider_meta = state_payload.get("slider_meta", {})
# #     buttons = state_payload.get("buttons", [])
# #     actions = state_payload.get("actions", {})
# #     is_hero_turn = state_payload.get("is_hero_turn", False)
# #     status = state_payload.get("status", "")

# #     pot = int(float(table_state.get("Pot_Amount") or 150.0))
# #     raw_stack = float(table_state.get("Hero_Stack_Amount") or 0.0)
# #     stack = int(raw_stack) if (1.0 <= raw_stack <= 100_000_000.0) else int(default_stack)

# #     if not is_hero_turn or status != "action_needed":
# #         return None, {"reason": "Waiting for turn...", "stack": stack, "pot": pot}

# #     hole_cards = parse_cards_from_string(table_state.get("Hero_Cards", ""))
# #     if len(hole_cards) < 2:
# #         return None, {"reason": "Waiting for hole cards...", "stack": stack, "pot": pot}

# #     board_cards = parse_cards_from_string(table_state.get("Community_Cards", ""))

# #     to_call = int(float(table_state.get("To_Call", 0.0) or 0.0))
# #     can_check_val = (to_call == 0) or any(b.get("type") == "check" or b.get("is_check") for b in buttons)

# #     street = 0 if len(board_cards) < 3 else (1 if len(board_cards) == 3 else (2 if len(board_cards) == 4 else 3))

# #     # Preflop State Discrimination: Correctly differentiate UNOPENED vs FACING_BET
# #     if street == 0:
# #         if can_check_val:
# #             facing_action = "CHECKED_TO"
# #         elif to_call <= 200 and pot <= 600:
# #             facing_action = "UNOPENED"
# #         else:
# #             facing_action = "FACING_BET"
# #     else:
# #         facing_action = "CHECKED_TO" if can_check_val else "FACING_BET"

# #     texture = analyze_board_texture(board_cards)
# #     blockers = analyze_blockers(hole_cards, board_cards)
# #     bucket = categorize_hand_bucket(hole_cards, board_cards)

# #     min_raise = int(float(slider_meta.get("min_bet") or (to_call * 2 if to_call > 0 else 20)))
# #     geom_size = compute_geometric_size(pot, stack, max(1, 4 - street))

# #     sizes = ContinuousSizing(
# #         pot=pot,
# #         effective_stack=stack,
# #         current_high_bet=to_call,
# #         player_street_bet=0,
# #         min_raise_amount=min_raise,
# #         geometric_stack_off=geom_size,
# #     )

# #     can = hand_to_canonical(hole_cards[0], hole_cards[1])
# #     can_idx = HAND_TO_IDX_169.get(can, 0)

# #     is_in_position = False if (street >= 1 and to_call > 0) else True
# #     position_name = "BTN" if is_in_position else "BB"

# #     if street == 0:
# #         hero_role = "RFI_AGGR" if (can_check_val or facing_action == "UNOPENED") else "DEFENDER"
# #     else:
# #         hero_role = "RFI_AGGR" if (can_check_val and is_in_position) else ("DEFENDER" if to_call > 0 else "CALLER_OOP")

# #     prev_line = LINE_NONE
# #     if hand_history and "street_actions" in hand_history:
# #         actions_by_street = hand_history["street_actions"]
# #         if street == 2:
# #             prev_line = LINE_SINGLE_BARREL if "RAISE" in actions_by_street.get(1, []) else LINE_CHECK
# #         elif street == 3:
# #             if "RAISE" in actions_by_street.get(1, []) and "RAISE" in actions_by_street.get(2, []):
# #                 prev_line = LINE_DOUBLE_BARREL
# #             elif "RAISE" in actions_by_street.get(2, []):
# #                 prev_line = LINE_SINGLE_BARREL
# #             else:
# #                 prev_line = LINE_CHECK

# #     ctx = GameContext(
# #         seat=0,
# #         position_name=position_name,
# #         is_in_position=is_in_position,
# #         hole_cards=hole_cards,
# #         board=board_cards,
# #         street=street,
# #         street_name=["PREFLOP", "FLOP", "TURN", "RIVER", "SHOWDOWN"][street],
# #         pot=pot,
# #         to_call=to_call,
# #         pot_odds=float(to_call) / max(1.0, float(pot + to_call)),
# #         alpha=float(to_call) / max(1.0, float(pot + 2 * to_call)),
# #         mdf=float(pot) / max(1.0, float(pot + to_call)),
# #         spr=float(stack) / max(1.0, float(pot)),
# #         num_active_players=2,
# #         preflop_pot_type="SRP",
# #         hero_role=hero_role,
# #         facing_action=facing_action,
# #         texture=texture,
# #         blockers=blockers,
# #         bucket=bucket,
# #         sizes=sizes,
# #         canonical_hand=can,
# #         canonical_idx=can_idx,
# #         previous_street_action=prev_line,
# #         facing_bet_fraction=float(to_call) / max(1.0, float(pot)),
# #         table_size=2,
# #         street_action_history=hand_history.get("street_actions", {}) if hand_history else {},
# #     )

# #     has_raise_or_bet = bool(actions.get("raise") or actions.get("bet") or actions.get("all_in"))
# #     has_slot_3 = len(buttons) >= 3
# #     can_raise_avail = (has_raise_or_bet or has_slot_3) and (slider_meta.get("exists", False) or has_slot_3)
# #     can_call_avail = bool(actions.get("call")) or any(b.get("type") == "call" or b.get("is_call") for b in buttons)
# #     can_check_avail = can_check_val or bool(actions.get("check"))
# #     can_fold_avail = bool(actions.get("fold")) or any(b.get("type") == "fold" or b.get("is_fold") for b in buttons) or len(buttons) >= 1

# #     meta = {
# #         "pot": pot,
# #         "stack": stack,
# #         "to_call": to_call,
# #         "can_check": can_check_avail,
# #         "can_call": can_call_avail,
# #         "can_raise": can_raise_avail,
# #         "can_fold": can_fold_avail,
# #         "buttons": buttons,
# #         "actions": actions,
# #         "slider_exists": slider_meta.get("exists", False) and len(buttons) >= 3,
# #         "min_bet": min_raise,
# #         "max_bet": float(slider_meta.get("max_bet") or stack),
# #         "timestamp": state_payload.get("timestamp", time.time()),
# #     }
# #     return ctx, meta


# # class LivePokerBotRunner:
# #     def __init__(self, api_url: str = DEFAULT_API_URL, strategy_name: Optional[str] = None):
# #         self.api_url = api_url.rstrip("/")
# #         self.session = requests.Session()
# #         self.strategy, self.strategy_desc = find_best_strategy(strategy_name)
# #         self.logger = SessionTranscriptLogger()
# #         self.initial_stack: Optional[float] = None
# #         self.current_stack: float = 10000.0
# #         self.hands_played: int = 0
# #         self.action_history: List[Dict[str, Any]] = []
# #         self.last_acted_signature: str = ""
# #         self.current_hand_memory: Dict[str, Any] = {"hand_id": None, "street_actions": {}}

# #     def fetch_state(self) -> Tuple[bool, Optional[Dict[str, Any]], str]:
# #         try:
# #             resp = self.session.get(f"{self.api_url}/state", timeout=0.8)
# #             if resp.status_code == 200:
# #                 return True, resp.json(), "API Connected"
# #         except Exception:
# #             pass
# #         return False, None, "Waiting for poker_bot_api.py on port 8594..."

# #     def dispatch_action(self, action: str) -> bool:
# #         try:
# #             resp = self.session.post(f"{self.api_url}/action/click", json={"action": action}, timeout=8.0)
# #             return resp.status_code == 200
# #         except Exception:
# #             return False

# #     def dispatch_bet(self, amount: float, min_bet: float, max_stack: float) -> bool:
# #         try:
# #             payload = {"target_bet": amount, "min_bet": min_bet, "max_stack": max_stack, "confirm": True}
# #             resp = self.session.post(f"{self.api_url}/action/bet", json=payload, timeout=8.0)
# #             return resp.status_code == 200
# #         except Exception:
# #             return False

# #     def build_dashboard(self, live_data: Optional[Dict[str, Any]], status_msg: str) -> Layout:
# #         layout = Layout()
# #         layout.split_column(
# #             Layout(name="header", size=4),
# #             Layout(name="main", ratio=1),
# #             Layout(name="footer", size=10),
# #         )

# #         header_text = Text()
# #         header_text.append("♠ PRO NLHE API-ACTUATED LIVE BOT (REAL-TIME CONTEXT LOG)\n", style="bold gold1")
# #         header_text.append(f"Strategy: {self.strategy_desc} | Live Transcript: {TRANSCRIPT_FILE}", style="dim cyan")
# #         layout["header"].update(Panel(header_text, style="grey23"))

# #         net_chips = self.current_stack - (self.initial_stack or self.current_stack)
# #         net_bb = net_chips / float(CONFIG_BB_AMOUNT)
# #         net_color = "bold green" if net_chips >= 0 else "bold red"
# #         net_sign = "+" if net_chips >= 0 else ""

# #         table = Table(title="Session Bankroll & Metrics", show_lines=True, header_style="bold magenta")
# #         table.add_column("Property", style="cyan", width=22)
# #         table.add_column("Live State Value", style="white")

# #         table.add_row("Engine Status", f"[bold yellow]{status_msg}[/bold yellow]")
# #         table.add_row("Current Stack", f"${self.current_stack:,.0f}")
# #         table.add_row("Session P/L", f"[{net_color}]{net_sign}${net_chips:,.0f} ({net_sign}{net_bb:.1f} bb)[/{net_color}]")
# #         table.add_row("Decisions Taken", str(self.hands_played))

# #         if live_data and "state" in live_data:
# #             st = live_data["state"]
# #             to_call_val = float(st.get("To_Call", 0.0) or 0.0)
# #             facing_str = f"[bold red]${to_call_val:,.0f}[/bold red]" if to_call_val > 0 else "[bold green]Check ($0)[/bold green]"
# #             table.add_row("Total Pot", f"${float(st.get('Pot_Amount', 0.0) or 0.0):,.0f}")
# #             table.add_row("Facing Bet (To Call)", facing_str)
# #             table.add_row("Hero Cards", f"[bold green]{st.get('Hero_Cards', 'None')}[/bold green]")
# #             table.add_row("Community Board", f"[bold cyan]{st.get('Community_Cards') or 'Preflop'}[/bold cyan]")

# #         layout["main"].update(table)

# #         hist_table = Table(show_header=True, header_style="bold cyan", box=None, expand=True)
# #         hist_table.add_column("Time", width=8, style="dim")
# #         hist_table.add_column("Street", width=8, style="yellow")
# #         hist_table.add_column("Hero", width=8, style="bold green")
# #         hist_table.add_column("Board Cards", width=16, style="cyan")
# #         hist_table.add_column("Pot", width=10, style="magenta")
# #         hist_table.add_column("Facing Bet", width=13, style="red")
# #         hist_table.add_column("Action Taken", width=22, style="bold green")
# #         hist_table.add_column("Result", width=8, style="white")

# #         for item in self.action_history[-5:]:
# #             hist_table.add_row(
# #                 item.get("time", ""),
# #                 item.get("street", ""),
# #                 item.get("hero", ""),
# #                 item.get("board", ""),
# #                 item.get("pot", ""),
# #                 item.get("facing", ""),
# #                 item.get("action", ""),
# #                 item.get("status", "")
# #             )

# #         layout["footer"].update(Panel(hist_table, title="Recent Dispatched Actions & Full Table Context", style="grey23"))
# #         return layout

# #     def run(self):
# #         with Live(console=CONSOLE, screen=True, auto_refresh=False) as live_display:
# #             while True:
# #                 try:
# #                     has_state, data, status_msg = self.fetch_state()
# #                     if not has_state or not data:
# #                         live_display.update(self.build_dashboard(None, status_msg))
# #                         live_display.refresh()
# #                         time.sleep(0.3)
# #                         continue

# #                     ctx, meta = build_live_game_context(data, default_stack=self.current_stack, hand_history=self.current_hand_memory)

# #                     if meta.get("stack") and meta["stack"] > 0:
# #                         self.current_stack = meta["stack"]
# #                         if self.initial_stack is None:
# #                             self.initial_stack = self.current_stack

# #                     if ctx is None:
# #                         status_msg = meta.get("reason", "Waiting for turn...")
# #                         live_display.update(self.build_dashboard(data, status_msg))
# #                         live_display.refresh()
# #                         time.sleep(0.2)
# #                         continue

# #                     turn_sig = f"{ctx.pot}_{ctx.to_call}_{ctx.street}_{ctx.canonical_hand}_{len(ctx.board)}"
# #                     if turn_sig == self.last_acted_signature:
# #                         live_display.update(self.build_dashboard(data, "Action already dispatched. Awaiting dealer..."))
# #                         live_display.refresh()
# #                         time.sleep(0.3)
# #                         continue

# #                     current_hand_key = f"{ctx.canonical_hand}"
# #                     if self.current_hand_memory.get("hand_id") != current_hand_key:
# #                         self.current_hand_memory = {"hand_id": current_hand_key, "street_actions": {}}

# #                     # 1. Strategy Evaluation
# #                     t_eval_start = time.time()
# #                     decision: Action = self.strategy.act(ctx)
# #                     act_type = decision.action_type
# #                     act_amount = float(decision.amount)
# #                     now_str = time.strftime("%H:%M:%S")

# #                     street_num = ctx.street
# #                     if street_num not in self.current_hand_memory["street_actions"]:
# #                         self.current_hand_memory["street_actions"][street_num] = []

# #                     # 2. Gatekeeper: Ironclad Rules of Real Poker
# #                     # Rule A: NEVER fold when you can check for free!
# #                     if act_type == ACTION_FOLD and (meta.get("can_check", False) or ctx.to_call == 0):
# #                         CONSOLE.print("[bold cyan]Strategy proposed FOLD facing Check ($0). Corrected to CHECK.[/bold cyan]")
# #                         act_type = ACTION_CHECK

# #                     # Rule B: Fallback from Raise to Call when only Call is rendered (facing shove/all-in)
# #                     if act_type == ACTION_RAISE and not meta.get("can_raise", False):
# #                         if meta.get("can_call", False) or ctx.to_call > 0:
# #                             CONSOLE.print(
# #                                 f"[bold yellow]Strategy wanted RAISE (${act_amount:,.0f}), but no Raise button is rendered "
# #                                 f"(facing shove/all-in). Falling back to CALL (${ctx.to_call:,.0f}).[/bold yellow]"
# #                             )
# #                             act_type = ACTION_CALL
# #                         elif meta.get("can_check", False) or ctx.to_call == 0:
# #                             act_type = ACTION_CHECK
# #                         else:
# #                             act_type = ACTION_CALL

# #                     elif act_type == ACTION_CHECK and not meta.get("can_check", False):
# #                         if ctx.bucket.category_name in [BUCKET_SUPER_NUTS, BUCKET_STRONG_VALUE, BUCKET_COMBO_DRAW]:
# #                             act_type = ACTION_CALL
# #                         elif ctx.to_call > 0:
# #                             act_type = ACTION_FOLD

# #                     elif act_type == ACTION_CALL and not meta.get("can_call", False):
# #                         if meta.get("can_check", False) or ctx.to_call == 0:
# #                             act_type = ACTION_CHECK

# #                     # 3. Execution & Dispatch
# #                     if act_type == ACTION_CHECK:
# #                         target = "check"
# #                         detail = "Check"
# #                         success = self.dispatch_action(target)
# #                         if success:
# #                             self.current_hand_memory["street_actions"][street_num].append("CHECK")

# #                     elif act_type == ACTION_CALL:
# #                         target = "call"
# #                         detail = f"Call ${ctx.to_call:,.0f}"
# #                         success = self.dispatch_action(target)
# #                         if success:
# #                             self.current_hand_memory["street_actions"][street_num].append("CALL")

# #                     elif act_type == ACTION_RAISE:
# #                         max_stack_avail = float(meta["max_bet"])
# #                         min_bet_avail = float(meta["min_bet"])
# #                         target_bet = min(act_amount, max_stack_avail)
# #                         is_all_in = (target_bet >= max_stack_avail or act_amount >= max_stack_avail)

# #                         if meta.get("slider_exists"):
# #                             target = "all_in" if is_all_in else "raise"
# #                             detail = f"All-In ${max_stack_avail:,.0f}" if is_all_in else f"Raise to ${target_bet:,.0f}"
# #                             success = self.dispatch_bet(target_bet, min_bet_avail, max_stack_avail)
# #                             if not success:
# #                                 success = self.dispatch_action("raise")
# #                         else:
# #                             target = "all_in" if is_all_in else "raise"
# #                             detail = f"All-In ${max_stack_avail:,.0f}" if is_all_in else f"Raise ${min_bet_avail:,.0f}"
# #                             success = self.dispatch_action("raise")

# #                         if success:
# #                             self.current_hand_memory["street_actions"][street_num].append("RAISE")

# #                     else:
# #                         target = "fold"
# #                         detail = "Fold"
# #                         success = self.dispatch_action(target)
# #                         if success:
# #                             self.current_hand_memory["street_actions"][street_num].append("FOLD")

# #                     elapsed_total = time.time() - t_eval_start

# #                     hero_cards_str = " ".join([card_to_str(c) for c in ctx.hole_cards])
# #                     board_cards_str = " ".join([card_to_str(c) for c in ctx.board]) if ctx.board else "[Preflop]"
# #                     facing_bet_str = f"${ctx.to_call:,}" if ctx.to_call > 0 else "Check ($0)"
# #                     pot_str = f"${ctx.pot:,}"

# #                     # 4. Transcript Output
# #                     self.logger.log_turn(
# #                         street=ctx.street_name,
# #                         hero_cards=hero_cards_str,
# #                         board_cards=board_cards_str,
# #                         pot=ctx.pot,
# #                         stack=meta["stack"],
# #                         to_call=ctx.to_call,
# #                         decision_verb=target.upper(),
# #                         target_amt=act_amount,
# #                         dispatch_status="SUCCESS" if success else "FAILED",
# #                         elapsed_sec=elapsed_total,
# #                         strategy_name=self.strategy.name,
# #                         details=detail
# #                     )

# #                     if success:
# #                         self.last_acted_signature = turn_sig
# #                         self.hands_played += 1

# #                     self.action_history.append({
# #                         "time": now_str,
# #                         "street": ctx.street_name,
# #                         "hero": hero_cards_str,
# #                         "board": board_cards_str,
# #                         "pot": pot_str,
# #                         "facing": facing_bet_str,
# #                         "action": detail,
# #                         "status": "[bold green]OK[/bold green]" if success else "[bold red]FAILED[/bold red]",
# #                     })

# #                     status_msg_hud = f"Dispatched: {target.upper()} ({detail}) | Hero: {hero_cards_str} | Pot: {pot_str}"
# #                     live_display.update(self.build_dashboard(data, status_msg_hud))
# #                     live_display.refresh()
# #                     time.sleep(1.0)

# #                 except KeyboardInterrupt:
# #                     break
# #                 except Exception as ex:
# #                     CONSOLE.print(f"[bold red]Runner Error:[/bold red] {ex}")
# #                     time.sleep(1.0)


# # if __name__ == "__main__":
# #     parser = argparse.ArgumentParser(description="Live Poker Bot Strategy Runner")
# #     parser.add_argument("--strategy", type=str, default=None, help="Strategy class name (e.g. Apex_Predator_GTO_Exploiter)")
# #     args = parser.parse_args()

# #     runner = LivePokerBotRunner(strategy_name=args.strategy)
# #     runner.run()

# #!/usr/bin/env python3
# # ==============================================================================
# # LIVE POKER BOT RUNNER: PURE API ACTUATION ENGINE & DETAILED HUD
# # True seat-position tracking, persistent aggressor memory, gatekeeper safety repair.
# # ==============================================================================

# import argparse
# import datetime
# import json
# import os
# import random
# import re
# import time
# from typing import Any, Dict, List, Optional, Tuple

# import requests
# from rich.console import Console
# from rich.layout import Layout
# from rich.live import Live
# from rich.panel import Panel
# from rich.table import Table
# from rich.text import Text

# from constants import (
#     ACTION_CALL,
#     ACTION_CHECK,
#     ACTION_FOLD,
#     ACTION_RAISE,
#     BUCKET_COMBO_DRAW,
#     BUCKET_MARGINAL_MADE,
#     BUCKET_STRONG_DRAW,
#     BUCKET_STRONG_VALUE,
#     BUCKET_SUPER_NUTS,
#     CONFIG_BB_AMOUNT,
#     HAND_TO_IDX_169,
#     LINE_CHECK,
#     LINE_DOUBLE_BARREL,
#     LINE_NONE,
#     LINE_SINGLE_BARREL,
#     Action,
#     ContinuousSizing,
#     GameContext,
#     card_to_str,
#     hand_to_canonical,
#     str_to_card,
# )
# from poker_logic import (
#     analyze_blockers,
#     analyze_board_texture,
#     categorize_hand_bucket,
#     compute_geometric_size,
# )
# from strategies import ALL_STRATEGIES
# from strategy_helpers import StrategyGenome, create_strategy_from_genome

# CONSOLE = Console()
# DEFAULT_API_URL = "http://127.0.0.1:8594"
# TRANSCRIPT_FILE = "poker_session_transcript.txt"
# VAULT_DIR = "genomes"
# CHAMPION_FILE = "champion_genome.json"


# class SessionTranscriptLogger:
#     def __init__(self, filepath: str = TRANSCRIPT_FILE):
#         self.filepath = filepath
#         with open(self.filepath, "a", encoding="utf-8") as f:
#             f.write("\n" + "=" * 105 + "\n")
#             f.write(f"POKER BOT SESSION INITIALIZED: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
#             f.write("=" * 105 + "\n\n")

#     def log_turn(
#         self,
#         street: str,
#         hero_cards: str,
#         board_cards: str,
#         pot: int,
#         stack: int,
#         to_call: int,
#         decision_verb: str,
#         target_amt: float,
#         dispatch_status: str,
#         elapsed_sec: float,
#         strategy_name: str,
#         details: str,
#     ):
#         now_str = datetime.datetime.now().strftime("%H:%M:%S")
#         facing_str = f"${to_call:,}" if to_call > 0 else "Check ($0)"

#         line = (
#             f"[{now_str}] {street:<8} | HERO: {hero_cards:<7} | BOARD: {board_cards:<18} | "
#             f"POT: ${pot:<7,d} | FACING: {facing_str:<12} | STACK: ${stack:<7,d} | "
#             f"ACTION: {decision_verb:<7} ({details}) | {dispatch_status} [{elapsed_sec:.2f}s] | "
#             f"STRAT: {strategy_name}\n"
#         )

#         with open(self.filepath, "a", encoding="utf-8") as f:
#             f.write(line)
#             f.flush()


# def parse_cards_from_string(text: Any) -> List[int]:
#     if not text:
#         return []
#     s = str(text).replace("♠", "s").replace("♥", "h").replace("♦", "d").replace("♣", "c")
#     s = re.sub(r"(?i)\b10", "T", s)
#     cards = []
#     for token in re.findall(r"([2-9TJQKA][shdc])", s, re.I):
#         try:
#             cards.append(str_to_card(token.upper()))
#         except Exception:
#             pass
#     return cards


# def find_best_strategy(target_name: Optional[str] = None) -> Tuple[Any, str]:
#     valid_fields = StrategyGenome.__dataclass_fields__.keys()

#     if target_name:
#         target_clean = target_name.strip().lower()
#         for strat_cls in ALL_STRATEGIES:
#             try:
#                 instance = strat_cls()
#                 if instance.name.lower() == target_clean or target_clean in instance.name.lower():
#                     return instance, f"{instance.name} (Loaded from Roster)"
#             except Exception:
#                 pass

#         if os.path.exists(CHAMPION_FILE):
#             try:
#                 with open(CHAMPION_FILE, "r", encoding="utf-8") as f:
#                     d = json.load(f)
#                 c_name = d.get("name", "").lower()
#                 if c_name == target_clean or target_clean in c_name or target_clean in ["champion", "champion_genome"]:
#                     filtered = {k: v for k, v in d.items() if k in valid_fields}
#                     g = StrategyGenome(**filtered)
#                     cls = create_strategy_from_genome(g)
#                     return cls(), f"{g.name} (Loaded from {CHAMPION_FILE})"
#             except Exception:
#                 pass

#     if os.path.exists(CHAMPION_FILE):
#         try:
#             with open(CHAMPION_FILE, "r", encoding="utf-8") as f:
#                 d = json.load(f)
#             filtered = {k: v for k, v in d.items() if k in valid_fields}
#             g = StrategyGenome(**filtered)
#             cls = create_strategy_from_genome(g)
#             return cls(), f"{g.name} (Active Champion)"
#         except Exception:
#             pass

#     if ALL_STRATEGIES:
#         inst = ALL_STRATEGIES[0]()
#         return inst, f"{inst.name} (Roster Default)"

#     raise RuntimeError("No strategies could be loaded!")


# def build_live_game_context(
#     state_payload: Dict[str, Any], default_stack: float = 10000.0, hand_history: Optional[Dict[str, Any]] = None
# ) -> Tuple[Optional[GameContext], Dict[str, Any]]:
#     table_state = state_payload.get("state", {})
#     slider_meta = state_payload.get("slider_meta", {})
#     buttons = state_payload.get("buttons", [])
#     actions = state_payload.get("actions", {})
#     is_hero_turn = state_payload.get("is_hero_turn", False)
#     status = state_payload.get("status", "")

#     pot = int(float(table_state.get("Pot_Amount") or 150.0))
#     raw_stack = float(table_state.get("Hero_Stack_Amount") or 0.0)
#     stack = int(raw_stack) if (1.0 <= raw_stack <= 100_000_000.0) else int(default_stack)

#     if not is_hero_turn or status != "action_needed":
#         return None, {"reason": "Waiting for turn...", "stack": stack, "pot": pot}

#     hole_cards = parse_cards_from_string(table_state.get("Hero_Cards", ""))
#     if len(hole_cards) < 2:
#         return None, {"reason": "Waiting for hole cards...", "stack": stack, "pot": pot}

#     board_cards = parse_cards_from_string(table_state.get("Community_Cards", ""))
#     to_call = int(float(table_state.get("To_Call", 0.0) or 0.0))
#     can_check_val = (to_call == 0) or any(b.get("type") == "check" or b.get("is_check") for b in buttons)

#     street = 0 if len(board_cards) < 3 else (1 if len(board_cards) == 3 else (2 if len(board_cards) == 4 else 3))

#     # Preflop State Discrimination
#     if street == 0:
#         if can_check_val:
#             facing_action = "CHECKED_TO"
#         elif to_call <= 200 and pot <= 600:
#             facing_action = "UNOPENED"
#         else:
#             facing_action = "FACING_BET"
#     else:
#         facing_action = "CHECKED_TO" if can_check_val else "FACING_BET"

#     texture = analyze_board_texture(board_cards)
#     blockers = analyze_blockers(hole_cards, board_cards)
#     bucket = categorize_hand_bucket(hole_cards, board_cards)

#     min_raise = int(float(slider_meta.get("min_bet") or (to_call * 2 if to_call > 0 else 20)))
#     geom_size = compute_geometric_size(pot, stack, max(1, 4 - street))

#     sizes = ContinuousSizing(
#         pot=pot,
#         effective_stack=stack,
#         current_high_bet=to_call,
#         player_street_bet=0,
#         min_raise_amount=min_raise,
#         geometric_stack_off=geom_size,
#     )

#     can = hand_to_canonical(hole_cards[0], hole_cards[1])
#     can_idx = HAND_TO_IDX_169.get(can, 0)

#     # True Seat Position Calculation
#     # In Heads-Up (2-Max): Facing an unopened pot or SB complete means Hero is in BB (acting second preflop).
#     # If to_call > 0 and unraised, Hero on Button posted SB and acts first.
#     if street == 0:
#         if facing_action == "UNOPENED":
#             is_in_position = True
#             position_name = "BTN"
#         elif can_check_val:
#             is_in_position = False
#             position_name = "BB"
#         else:
#             is_in_position = False
#             position_name = "BB"
#     else:
#         is_in_position = (to_call == 0 and can_check_val)
#         position_name = "BTN" if is_in_position else "BB"

#     # Persistent Aggressor Memory across streets
#     was_preflop_aggr = False
#     if hand_history and "was_preflop_aggressor" in hand_history:
#         was_preflop_aggr = hand_history["was_preflop_aggressor"]

#     if street == 0:
#         hero_role = "RFI_AGGR" if (can_check_val or facing_action == "UNOPENED") else "DEFENDER"
#     else:
#         if was_preflop_aggr:
#             hero_role = "RFI_AGGR"
#         else:
#             hero_role = "CALLER_IP" if is_in_position else "CALLER_OOP"

#     prev_line = LINE_NONE
#     if hand_history and "street_actions" in hand_history:
#         actions_by_street = hand_history["street_actions"]
#         if street == 2:
#             prev_line = LINE_SINGLE_BARREL if "RAISE" in actions_by_street.get(1, []) else LINE_CHECK
#         elif street == 3:
#             if "RAISE" in actions_by_street.get(1, []) and "RAISE" in actions_by_street.get(2, []):
#                 prev_line = LINE_DOUBLE_BARREL
#             elif "RAISE" in actions_by_street.get(2, []):
#                 prev_line = LINE_SINGLE_BARREL
#             else:
#                 prev_line = LINE_CHECK

#     # Screen-scraped pot parity: The displayed pot already contains the facing bet
#     pot_before_call = max(0, pot - to_call)
#     alpha = float(to_call) / max(1.0, float(pot))
#     mdf = float(pot_before_call) / max(1.0, float(pot))

#     ctx = GameContext(
#         seat=0,
#         position_name=position_name,
#         is_in_position=is_in_position,
#         hole_cards=hole_cards,
#         board=board_cards,
#         street=street,
#         street_name=["PREFLOP", "FLOP", "TURN", "RIVER", "SHOWDOWN"][street],
#         pot=pot,
#         to_call=to_call,
#         pot_odds=float(to_call) / max(1.0, float(pot + to_call)),
#         alpha=alpha,
#         mdf=mdf,
#         spr=float(stack) / max(1.0, float(pot)),
#         num_active_players=2,
#         preflop_pot_type="SRP",
#         hero_role=hero_role,
#         facing_action=facing_action,
#         texture=texture,
#         blockers=blockers,
#         bucket=bucket,
#         sizes=sizes,
#         canonical_hand=can,
#         canonical_idx=can_idx,
#         previous_street_action=prev_line,
#         facing_bet_fraction=float(to_call) / max(1.0, float(pot)),
#         table_size=2,
#         street_action_history=hand_history.get("street_actions", {}) if hand_history else {},
#     )

#     has_raise_or_bet = bool(actions.get("raise") or actions.get("bet") or actions.get("all_in"))
#     has_slot_3 = len(buttons) >= 3
#     can_raise_avail = (has_raise_or_bet or has_slot_3) and (slider_meta.get("exists", False) or has_slot_3)
#     can_call_avail = bool(actions.get("call")) or any(b.get("type") == "call" or b.get("is_call") for b in buttons)
#     can_check_avail = can_check_val or bool(actions.get("check"))
#     can_fold_avail = bool(actions.get("fold")) or any(b.get("type") == "fold" or b.get("is_fold") for b in buttons) or len(buttons) >= 1

#     meta = {
#         "pot": pot,
#         "stack": stack,
#         "to_call": to_call,
#         "can_check": can_check_avail,
#         "can_call": can_call_avail,
#         "can_raise": can_raise_avail,
#         "can_fold": can_fold_avail,
#         "buttons": buttons,
#         "actions": actions,
#         "slider_exists": slider_meta.get("exists", False) and len(buttons) >= 3,
#         "min_bet": min_raise,
#         "max_bet": float(slider_meta.get("max_bet") or stack),
#         "timestamp": state_payload.get("timestamp", time.time()),
#     }
#     return ctx, meta


# class LivePokerBotRunner:
#     def __init__(self, api_url: str = DEFAULT_API_URL, strategy_name: Optional[str] = None):
#         self.api_url = api_url.rstrip("/")
#         self.session = requests.Session()
#         self.strategy, self.strategy_desc = find_best_strategy(strategy_name)
#         self.logger = SessionTranscriptLogger()
#         self.initial_stack: Optional[float] = None
#         self.current_stack: float = 10000.0
#         self.hands_played: int = 0
#         self.action_history: List[Dict[str, Any]] = []
#         self.last_acted_signature: str = ""
#         self.current_hand_memory: Dict[str, Any] = {
#             "hand_id": None,
#             "street_actions": {},
#             "was_preflop_aggressor": False,
#         }

#     def fetch_state(self) -> Tuple[bool, Optional[Dict[str, Any]], str]:
#         try:
#             resp = self.session.get(f"{self.api_url}/state", timeout=0.8)
#             if resp.status_code == 200:
#                 return True, resp.json(), "API Connected"
#         except Exception:
#             pass
#         return False, None, "Waiting for poker_bot_api.py on port 8594..."

#     def dispatch_action(self, action: str) -> bool:
#         try:
#             resp = self.session.post(f"{self.api_url}/action/click", json={"action": action}, timeout=8.0)
#             return resp.status_code == 200
#         except Exception:
#             return False

#     def dispatch_bet(self, amount: float, min_bet: float, max_stack: float) -> bool:
#         try:
#             payload = {"target_bet": amount, "min_bet": min_bet, "max_stack": max_stack, "confirm": True}
#             resp = self.session.post(f"{self.api_url}/action/bet", json=payload, timeout=8.0)
#             return resp.status_code == 200
#         except Exception:
#             return False

#     def build_dashboard(self, live_data: Optional[Dict[str, Any]], status_msg: str) -> Layout:
#         layout = Layout()
#         layout.split_column(
#             Layout(name="header", size=4),
#             Layout(name="main", ratio=1),
#             Layout(name="footer", size=10),
#         )

#         header_text = Text()
#         header_text.append("♠ PRO NLHE API-ACTUATED LIVE BOT (HARDENED ENGINE)\n", style="bold gold1")
#         header_text.append(f"Strategy: {self.strategy_desc} | Live Transcript: {TRANSCRIPT_FILE}", style="dim cyan")
#         layout["header"].update(Panel(header_text, style="grey23"))

#         net_chips = self.current_stack - (self.initial_stack or self.current_stack)
#         net_bb = net_chips / float(CONFIG_BB_AMOUNT)
#         net_color = "bold green" if net_chips >= 0 else "bold red"
#         net_sign = "+" if net_chips >= 0 else ""

#         table = Table(title="Session Bankroll & Metrics", show_lines=True, header_style="bold magenta")
#         table.add_column("Property", style="cyan", width=22)
#         table.add_column("Live State Value", style="white")

#         table.add_row("Engine Status", f"[bold yellow]{status_msg}[/bold yellow]")
#         table.add_row("Current Stack", f"${self.current_stack:,.0f}")
#         table.add_row("Session P/L", f"[{net_color}]{net_sign}${net_chips:,.0f} ({net_sign}{net_bb:.1f} bb)[/{net_color}]")
#         table.add_row("Decisions Taken", str(self.hands_played))

#         if live_data and "state" in live_data:
#             st = live_data["state"]
#             to_call_val = float(st.get("To_Call", 0.0) or 0.0)
#             facing_str = f"[bold red]${to_call_val:,.0f}[/bold red]" if to_call_val > 0 else "[bold green]Check ($0)[/bold green]"
#             table.add_row("Total Pot", f"${float(st.get('Pot_Amount', 0.0) or 0.0):,.0f}")
#             table.add_row("Facing Bet (To Call)", facing_str)
#             table.add_row("Hero Cards", f"[bold green]{st.get('Hero_Cards', 'None')}[/bold green]")
#             table.add_row("Community Board", f"[bold cyan]{st.get('Community_Cards') or 'Preflop'}[/bold cyan]")

#         layout["main"].update(table)

#         hist_table = Table(show_header=True, header_style="bold cyan", box=None, expand=True)
#         hist_table.add_column("Time", width=8, style="dim")
#         hist_table.add_column("Street", width=8, style="yellow")
#         hist_table.add_column("Hero", width=8, style="bold green")
#         hist_table.add_column("Board Cards", width=16, style="cyan")
#         hist_table.add_column("Pot", width=10, style="magenta")
#         hist_table.add_column("Facing Bet", width=13, style="red")
#         hist_table.add_column("Action Taken", width=22, style="bold green")
#         hist_table.add_column("Result", width=8, style="white")

#         for item in self.action_history[-5:]:
#             hist_table.add_row(
#                 item.get("time", ""),
#                 item.get("street", ""),
#                 item.get("hero", ""),
#                 item.get("board", ""),
#                 item.get("pot", ""),
#                 item.get("facing", ""),
#                 item.get("action", ""),
#                 item.get("status", ""),
#             )

#         layout["footer"].update(Panel(hist_table, title="Recent Dispatched Actions & Table Context", style="grey23"))
#         return layout

#     def run(self):
#         with Live(console=CONSOLE, screen=True, auto_refresh=False) as live_display:
#             while True:
#                 try:
#                     has_state, data, status_msg = self.fetch_state()
#                     if not has_state or not data:
#                         live_display.update(self.build_dashboard(None, status_msg))
#                         live_display.refresh()
#                         time.sleep(0.3)
#                         continue

#                     # OCR Glitch Defense: Cache last known valid stack
#                     ctx, meta = build_live_game_context(data, default_stack=self.current_stack, hand_history=self.current_hand_memory)

#                     if meta.get("stack") and meta["stack"] > 0:
#                         self.current_stack = meta["stack"]
#                         if self.initial_stack is None:
#                             self.initial_stack = self.current_stack

#                     if ctx is None:
#                         status_msg = meta.get("reason", "Waiting for turn...")
#                         live_display.update(self.build_dashboard(data, status_msg))
#                         live_display.refresh()
#                         time.sleep(0.2)
#                         continue

#                     turn_sig = f"{ctx.pot}_{ctx.to_call}_{ctx.street}_{ctx.canonical_hand}_{len(ctx.board)}"
#                     if turn_sig == self.last_acted_signature:
#                         live_display.update(self.build_dashboard(data, "Action already dispatched. Awaiting dealer..."))
#                         live_display.refresh()
#                         time.sleep(0.3)
#                         continue

#                     current_hand_key = f"{ctx.canonical_hand}"
#                     if self.current_hand_memory.get("hand_id") != current_hand_key:
#                         self.current_hand_memory = {
#                             "hand_id": current_hand_key,
#                             "street_actions": {},
#                             "was_preflop_aggressor": False,
#                         }

#                     # 1. Strategy Evaluation
#                     t_eval_start = time.time()
#                     decision: Action = self.strategy.act(ctx)
#                     act_type = decision.action_type
#                     act_amount = float(decision.amount)
#                     now_str = time.strftime("%H:%M:%S")

#                     street_num = ctx.street
#                     if street_num not in self.current_hand_memory["street_actions"]:
#                         self.current_hand_memory["street_actions"][street_num] = []

#                     # 2. Gatekeeper: Mathematical Rules of Poker
#                     # Rule A: NEVER fold when checking is free
#                     if act_type == ACTION_FOLD and (meta.get("can_check", False) or ctx.to_call == 0):
#                         act_type = ACTION_CHECK

#                     # Rule B: Fallback from Raise to Call when facing all-in / shove
#                     if act_type == ACTION_RAISE and not meta.get("can_raise", False):
#                         if meta.get("can_call", False) or ctx.to_call > 0:
#                             act_type = ACTION_CALL
#                         elif meta.get("can_check", False) or ctx.to_call == 0:
#                             act_type = ACTION_CHECK
#                         else:
#                             act_type = ACTION_CALL

#                     # Rule C: Gated Check-to-Call Conversion (Never fold Top Pair or Nut Draws to min-bets)
#                     elif act_type == ACTION_CHECK and not meta.get("can_check", False):
#                         is_cheap_bet = ctx.to_call <= CONFIG_BB_AMOUNT * 2 or ctx.facing_bet_fraction <= 0.25
#                         has_playable_equity = ctx.bucket.category_name in [
#                             BUCKET_SUPER_NUTS,
#                             BUCKET_STRONG_VALUE,
#                             BUCKET_COMBO_DRAW,
#                             BUCKET_STRONG_DRAW,
#                         ] or (ctx.bucket.category_name == BUCKET_MARGINAL_MADE and ctx.bucket.rank_score >= 0.40)

#                         if is_cheap_bet or has_playable_equity:
#                             act_type = ACTION_CALL
#                         elif ctx.to_call > 0:
#                             act_type = ACTION_FOLD

#                     elif act_type == ACTION_CALL and not meta.get("can_call", False):
#                         if meta.get("can_check", False) or ctx.to_call == 0:
#                             act_type = ACTION_CHECK

#                     # 3. Execution & Dispatch
#                     if act_type == ACTION_CHECK:
#                         target = "check"
#                         detail = "Check"
#                         success = self.dispatch_action(target)
#                         if success:
#                             self.current_hand_memory["street_actions"][street_num].append("CHECK")

#                     elif act_type == ACTION_CALL:
#                         target = "call"
#                         detail = f"Call ${ctx.to_call:,.0f}"
#                         success = self.dispatch_action(target)
#                         if success:
#                             self.current_hand_memory["street_actions"][street_num].append("CALL")

#                     elif act_type == ACTION_RAISE:
#                         max_stack_avail = float(meta["max_bet"])
#                         min_bet_avail = float(meta["min_bet"])
#                         target_bet = min(act_amount, max_stack_avail)
#                         is_all_in = target_bet >= max_stack_avail or act_amount >= max_stack_avail

#                         if meta.get("slider_exists"):
#                             target = "all_in" if is_all_in else "raise"
#                             detail = f"All-In ${max_stack_avail:,.0f}" if is_all_in else f"Raise to ${target_bet:,.0f}"
#                             success = self.dispatch_bet(target_bet, min_bet_avail, max_stack_avail)
#                             if not success:
#                                 success = self.dispatch_action("raise")
#                         else:
#                             target = "all_in" if is_all_in else "raise"
#                             detail = f"All-In ${max_stack_avail:,.0f}" if is_all_in else f"Raise ${min_bet_avail:,.0f}"
#                             success = self.dispatch_action("raise")

#                         if success:
#                             self.current_hand_memory["street_actions"][street_num].append("RAISE")
#                             if street_num == 0:
#                                 self.current_hand_memory["was_preflop_aggressor"] = True

#                     else:
#                         target = "fold"
#                         detail = "Fold"
#                         success = self.dispatch_action(target)
#                         if success:
#                             self.current_hand_memory["street_actions"][street_num].append("FOLD")

#                     elapsed_total = time.time() - t_eval_start

#                     hero_cards_str = " ".join([card_to_str(c) for c in ctx.hole_cards])
#                     board_cards_str = " ".join([card_to_str(c) for c in ctx.board]) if ctx.board else "[Preflop]"
#                     facing_bet_str = f"${ctx.to_call:,}" if ctx.to_call > 0 else "Check ($0)"
#                     pot_str = f"${ctx.pot:,}"

#                     self.logger.log_turn(
#                         street=ctx.street_name,
#                         hero_cards=hero_cards_str,
#                         board_cards=board_cards_str,
#                         pot=ctx.pot,
#                         stack=meta["stack"],
#                         to_call=ctx.to_call,
#                         decision_verb=target.upper(),
#                         target_amt=act_amount,
#                         dispatch_status="SUCCESS" if success else "FAILED",
#                         elapsed_sec=elapsed_total,
#                         strategy_name=self.strategy.name,
#                         details=detail,
#                     )

#                     if success:
#                         self.last_acted_signature = turn_sig
#                         self.hands_played += 1

#                     self.action_history.append({
#                         "time": now_str,
#                         "street": ctx.street_name,
#                         "hero": hero_cards_str,
#                         "board": board_cards_str,
#                         "pot": pot_str,
#                         "facing": facing_bet_str,
#                         "action": detail,
#                         "status": "[bold green]OK[/bold green]" if success else "[bold red]FAILED[/bold red]",
#                     })

#                     status_msg_hud = f"Dispatched: {target.upper()} ({detail}) | Hero: {hero_cards_str} | Pot: {pot_str}"
#                     live_display.update(self.build_dashboard(data, status_msg_hud))
#                     live_display.refresh()
#                     time.sleep(1.0)

#                 except KeyboardInterrupt:
#                     break
#                 except Exception as ex:
#                     CONSOLE.print(f"[bold red]Runner Error:[/bold red] {ex}")
#                     time.sleep(1.0)


# if __name__ == "__main__":
#     parser = argparse.ArgumentParser(description="Live Poker Bot Strategy Runner")
#     parser.add_argument("--strategy", type=str, default=None, help="Strategy class name")
#     args = parser.parse_args()

#     runner = LivePokerBotRunner(strategy_name=args.strategy)
#     runner.run()

#!/usr/bin/env python3
# ==============================================================================
# LIVE POKER BOT RUNNER: PURE API ACTUATION ENGINE & DETAILED HUD
# Failsafe against accidental All-In clicks when slider is missing.
# True seat-position tracking, persistent aggressor memory, gatekeeper safety repair.
# ==============================================================================

import argparse
import datetime
import json
import os
import random
import re
import time
from typing import Any, Dict, List, Optional, Tuple

import requests
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from constants import (
    ACTION_CALL,
    ACTION_CHECK,
    ACTION_FOLD,
    ACTION_RAISE,
    BUCKET_COMBO_DRAW,
    BUCKET_MARGINAL_MADE,
    BUCKET_STRONG_DRAW,
    BUCKET_STRONG_VALUE,
    BUCKET_SUPER_NUTS,
    CONFIG_BB_AMOUNT,
    HAND_TO_IDX_169,
    LINE_CHECK,
    LINE_DOUBLE_BARREL,
    LINE_NONE,
    LINE_SINGLE_BARREL,
    Action,
    ContinuousSizing,
    GameContext,
    card_to_str,
    hand_to_canonical,
    str_to_card,
)
from poker_logic import (
    analyze_blockers,
    analyze_board_texture,
    categorize_hand_bucket,
    compute_geometric_size,
)
from strategies import ALL_STRATEGIES
from strategy_helpers import StrategyGenome, create_strategy_from_genome

CONSOLE = Console()
DEFAULT_API_URL = "http://127.0.0.1:8594"
TRANSCRIPT_FILE = "poker_session_transcript.txt"
VAULT_DIR = "genomes"
CHAMPION_FILE = "champion_genome.json"


class SessionTranscriptLogger:
    def __init__(self, filepath: str = TRANSCRIPT_FILE):
        self.filepath = filepath
        with open(self.filepath, "a", encoding="utf-8") as f:
            f.write("\n" + "=" * 105 + "\n")
            f.write(f"POKER BOT SESSION INITIALIZED: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 105 + "\n\n")

    def log_turn(
        self,
        street: str,
        hero_cards: str,
        board_cards: str,
        pot: int,
        stack: int,
        to_call: int,
        decision_verb: str,
        target_amt: float,
        dispatch_status: str,
        elapsed_sec: float,
        strategy_name: str,
        details: str,
    ):
        now_str = datetime.datetime.now().strftime("%H:%M:%S")
        facing_str = f"${to_call:,}" if to_call > 0 else "Check ($0)"

        line = (
            f"[{now_str}] {street:<8} | HERO: {hero_cards:<7} | BOARD: {board_cards:<18} | "
            f"POT: ${pot:<7,d} | FACING: {facing_str:<12} | STACK: ${stack:<7,d} | "
            f"ACTION: {decision_verb:<7} ({details}) | {dispatch_status} [{elapsed_sec:.2f}s] | "
            f"STRAT: {strategy_name}\n"
        )

        with open(self.filepath, "a", encoding="utf-8") as f:
            f.write(line)
            f.flush()


def parse_cards_from_string(text: Any) -> List[int]:
    if not text:
        return []
    s = str(text).replace("♠", "s").replace("♥", "h").replace("♦", "d").replace("♣", "c")
    s = re.sub(r"(?i)\b10", "T", s)
    cards = []
    for token in re.findall(r"([2-9TJQKA][shdc])", s, re.I):
        try:
            cards.append(str_to_card(token.upper()))
        except Exception:
            pass
    return cards


def find_best_strategy(target_name: Optional[str] = None) -> Tuple[Any, str]:
    valid_fields = StrategyGenome.__dataclass_fields__.keys()

    if target_name:
        target_clean = target_name.strip().lower()
        for strat_cls in ALL_STRATEGIES:
            try:
                instance = strat_cls()
                if instance.name.lower() == target_clean or target_clean in instance.name.lower():
                    return instance, f"{instance.name} (Loaded from Roster)"
            except Exception:
                pass

        if os.path.exists(CHAMPION_FILE):
            try:
                with open(CHAMPION_FILE, "r", encoding="utf-8") as f:
                    d = json.load(f)
                c_name = d.get("name", "").lower()
                if c_name == target_clean or target_clean in c_name or target_clean in ["champion", "champion_genome"]:
                    filtered = {k: v for k, v in d.items() if k in valid_fields}
                    g = StrategyGenome(**filtered)
                    cls = create_strategy_from_genome(g)
                    return cls(), f"{g.name} (Loaded from {CHAMPION_FILE})"
            except Exception:
                pass

    if os.path.exists(CHAMPION_FILE):
        try:
            with open(CHAMPION_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
            filtered = {k: v for k, v in d.items() if k in valid_fields}
            g = StrategyGenome(**filtered)
            cls = create_strategy_from_genome(g)
            return cls(), f"{g.name} (Active Champion)"
        except Exception:
            pass

    if ALL_STRATEGIES:
        inst = ALL_STRATEGIES[0]()
        return inst, f"{inst.name} (Roster Default)"

    raise RuntimeError("No strategies could be loaded!")


def build_live_game_context(
    state_payload: Dict[str, Any], default_stack: float = 10000.0, hand_history: Optional[Dict[str, Any]] = None
) -> Tuple[Optional[GameContext], Dict[str, Any]]:
    table_state = state_payload.get("state", {})
    slider_meta = state_payload.get("slider_meta", {})
    buttons = state_payload.get("buttons", [])
    actions = state_payload.get("actions", {})
    is_hero_turn = state_payload.get("is_hero_turn", False)
    status = state_payload.get("status", "")

    pot = int(float(table_state.get("Pot_Amount") or 150.0))
    raw_stack = float(table_state.get("Hero_Stack_Amount") or 0.0)
    stack = int(raw_stack) if (1.0 <= raw_stack <= 100_000_000.0) else int(default_stack)

    if not is_hero_turn or status != "action_needed":
        return None, {"reason": "Waiting for turn...", "stack": stack, "pot": pot}

    hole_cards = parse_cards_from_string(table_state.get("Hero_Cards", ""))
    if len(hole_cards) < 2:
        return None, {"reason": "Waiting for hole cards...", "stack": stack, "pot": pot}

    board_cards = parse_cards_from_string(table_state.get("Community_Cards", ""))
    to_call = int(float(table_state.get("To_Call", 0.0) or 0.0))
    can_check_val = (to_call == 0) or any(b.get("type") == "check" or b.get("is_check") for b in buttons)

    street = 0 if len(board_cards) < 3 else (1 if len(board_cards) == 3 else (2 if len(board_cards) == 4 else 3))

    if street == 0:
        if can_check_val:
            facing_action = "CHECKED_TO"
        elif to_call <= 200 and pot <= 600:
            facing_action = "UNOPENED"
        else:
            facing_action = "FACING_BET"
    else:
        facing_action = "CHECKED_TO" if can_check_val else "FACING_BET"

    texture = analyze_board_texture(board_cards)
    blockers = analyze_blockers(hole_cards, board_cards)
    bucket = categorize_hand_bucket(hole_cards, board_cards)

    min_raise = int(float(slider_meta.get("min_bet") or (to_call * 2 if to_call > 0 else 20)))
    geom_size = compute_geometric_size(pot, stack, max(1, 4 - street))

    sizes = ContinuousSizing(
        pot=pot,
        effective_stack=stack,
        current_high_bet=to_call,
        player_street_bet=0,
        min_raise_amount=min_raise,
        geometric_stack_off=geom_size,
    )

    can = hand_to_canonical(hole_cards[0], hole_cards[1])
    can_idx = HAND_TO_IDX_169.get(can, 0)

    # True Seat Position Calculation
    if street == 0:
        if facing_action == "UNOPENED":
            is_in_position = True
            position_name = "BTN"
        elif can_check_val:
            is_in_position = False
            position_name = "BB"
        else:
            is_in_position = False
            position_name = "BB"
    else:
        is_in_position = (to_call == 0 and can_check_val)
        position_name = "BTN" if is_in_position else "BB"

    # Persistent Aggressor Memory
    was_preflop_aggr = False
    if hand_history and "was_preflop_aggressor" in hand_history:
        was_preflop_aggr = hand_history["was_preflop_aggressor"]

    if street == 0:
        hero_role = "RFI_AGGR" if (can_check_val or facing_action == "UNOPENED") else "DEFENDER"
    else:
        if was_preflop_aggr:
            hero_role = "RFI_AGGR"
        else:
            hero_role = "CALLER_IP" if is_in_position else "CALLER_OOP"

    prev_line = LINE_NONE
    if hand_history and "street_actions" in hand_history:
        actions_by_street = hand_history["street_actions"]
        if street == 2:
            prev_line = LINE_SINGLE_BARREL if "RAISE" in actions_by_street.get(1, []) else LINE_CHECK
        elif street == 3:
            if "RAISE" in actions_by_street.get(1, []) and "RAISE" in actions_by_street.get(2, []):
                prev_line = LINE_DOUBLE_BARREL
            elif "RAISE" in actions_by_street.get(2, []):
                prev_line = LINE_SINGLE_BARREL
            else:
                prev_line = LINE_CHECK

    pot_before_call = max(0, pot - to_call)
    alpha = float(to_call) / max(1.0, float(pot))
    mdf = float(pot_before_call) / max(1.0, float(pot))

    ctx = GameContext(
        seat=0,
        position_name=position_name,
        is_in_position=is_in_position,
        hole_cards=hole_cards,
        board=board_cards,
        street=street,
        street_name=["PREFLOP", "FLOP", "TURN", "RIVER", "SHOWDOWN"][street],
        pot=pot,
        to_call=to_call,
        pot_odds=float(to_call) / max(1.0, float(pot + to_call)),
        alpha=alpha,
        mdf=mdf,
        spr=float(stack) / max(1.0, float(pot)),
        num_active_players=2,
        preflop_pot_type="SRP",
        hero_role=hero_role,
        facing_action=facing_action,
        texture=texture,
        blockers=blockers,
        bucket=bucket,
        sizes=sizes,
        canonical_hand=can,
        canonical_idx=can_idx,
        previous_street_action=prev_line,
        facing_bet_fraction=float(to_call) / max(1.0, float(pot)),
        table_size=2,
        street_action_history=hand_history.get("street_actions", {}) if hand_history else {},
    )

    has_raise_or_bet = bool(actions.get("raise") or actions.get("bet") or actions.get("all_in"))
    has_slot_3 = len(buttons) >= 3
    can_raise_avail = (has_raise_or_bet or has_slot_3) and (slider_meta.get("exists", False) or has_slot_3)
    can_call_avail = bool(actions.get("call")) or any(b.get("type") == "call" or b.get("is_call") for b in buttons)
    can_check_avail = can_check_val or bool(actions.get("check"))
    can_fold_avail = bool(actions.get("fold")) or any(b.get("type") == "fold" or b.get("is_fold") for b in buttons) or len(buttons) >= 1

    meta = {
        "pot": pot,
        "stack": stack,
        "to_call": to_call,
        "can_check": can_check_avail,
        "can_call": can_call_avail,
        "can_raise": can_raise_avail,
        "can_fold": can_fold_avail,
        "buttons": buttons,
        "actions": actions,
        "slider_exists": slider_meta.get("exists", False) and len(buttons) >= 3,
        "min_bet": min_raise,
        "max_bet": float(slider_meta.get("max_bet") or stack),
        "timestamp": state_payload.get("timestamp", time.time()),
    }
    return ctx, meta


class LivePokerBotRunner:
    def __init__(self, api_url: str = DEFAULT_API_URL, strategy_name: Optional[str] = None):
        self.api_url = api_url.rstrip("/")
        self.session = requests.Session()
        self.strategy, self.strategy_desc = find_best_strategy(strategy_name)
        self.logger = SessionTranscriptLogger()
        self.initial_stack: Optional[float] = None
        self.current_stack: float = 10000.0
        self.hands_played: int = 0
        self.action_history: List[Dict[str, Any]] = []
        self.last_acted_signature: str = ""
        self.current_hand_memory: Dict[str, Any] = {
            "hand_id": None,
            "street_actions": {},
            "was_preflop_aggressor": False,
        }

    def fetch_state(self) -> Tuple[bool, Optional[Dict[str, Any]], str]:
        try:
            resp = self.session.get(f"{self.api_url}/state", timeout=0.8)
            if resp.status_code == 200:
                return True, resp.json(), "API Connected"
        except Exception:
            pass
        return False, None, "Waiting for poker_bot_api.py on port 8594..."

    def dispatch_action(self, action: str) -> bool:
        try:
            resp = self.session.post(f"{self.api_url}/action/click", json={"action": action}, timeout=8.0)
            return resp.status_code == 200
        except Exception:
            return False

    def dispatch_bet(self, amount: float, min_bet: float, max_stack: float) -> bool:
        try:
            payload = {"target_bet": amount, "min_bet": min_bet, "max_stack": max_stack, "confirm": True}
            resp = self.session.post(f"{self.api_url}/action/bet", json=payload, timeout=8.0)
            return resp.status_code == 200
        except Exception:
            return False

    def build_dashboard(self, live_data: Optional[Dict[str, Any]], status_msg: str) -> Layout:
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=4),
            Layout(name="main", ratio=1),
            Layout(name="footer", size=10),
        )

        header_text = Text()
        header_text.append("♠ PRO NLHE API-ACTUATED LIVE BOT (FAILSAFE SHIELD ACTIVE)\n", style="bold gold1")
        header_text.append(f"Strategy: {self.strategy_desc} | Live Transcript: {TRANSCRIPT_FILE}", style="dim cyan")
        layout["header"].update(Panel(header_text, style="grey23"))

        net_chips = self.current_stack - (self.initial_stack or self.current_stack)
        net_bb = net_chips / float(CONFIG_BB_AMOUNT)
        net_color = "bold green" if net_chips >= 0 else "bold red"
        net_sign = "+" if net_chips >= 0 else ""

        table = Table(title="Session Bankroll & Metrics", show_lines=True, header_style="bold magenta")
        table.add_column("Property", style="cyan", width=22)
        table.add_column("Live State Value", style="white")

        table.add_row("Engine Status", f"[bold yellow]{status_msg}[/bold yellow]")
        table.add_row("Current Stack", f"${self.current_stack:,.0f}")
        table.add_row("Session P/L", f"[{net_color}]{net_sign}${net_chips:,.0f} ({net_sign}{net_bb:.1f} bb)[/{net_color}]")
        table.add_row("Decisions Taken", str(self.hands_played))

        if live_data and "state" in live_data:
            st = live_data["state"]
            to_call_val = float(st.get("To_Call", 0.0) or 0.0)
            facing_str = f"[bold red]${to_call_val:,.0f}[/bold red]" if to_call_val > 0 else "[bold green]Check ($0)[/bold green]"
            table.add_row("Total Pot", f"${float(st.get('Pot_Amount', 0.0) or 0.0):,.0f}")
            table.add_row("Facing Bet (To Call)", facing_str)
            table.add_row("Hero Cards", f"[bold green]{st.get('Hero_Cards', 'None')}[/bold green]")
            table.add_row("Community Board", f"[bold cyan]{st.get('Community_Cards') or 'Preflop'}[/bold cyan]")

        layout["main"].update(table)

        hist_table = Table(show_header=True, header_style="bold cyan", box=None, expand=True)
        hist_table.add_column("Time", width=8, style="dim")
        hist_table.add_column("Street", width=8, style="yellow")
        hist_table.add_column("Hero", width=8, style="bold green")
        hist_table.add_column("Board Cards", width=16, style="cyan")
        hist_table.add_column("Pot", width=10, style="magenta")
        hist_table.add_column("Facing Bet", width=13, style="red")
        hist_table.add_column("Action Taken", width=22, style="bold green")
        hist_table.add_column("Result", width=8, style="white")

        for item in self.action_history[-5:]:
            hist_table.add_row(
                item.get("time", ""),
                item.get("street", ""),
                item.get("hero", ""),
                item.get("board", ""),
                item.get("pot", ""),
                item.get("facing", ""),
                item.get("action", ""),
                item.get("status", ""),
            )

        layout["footer"].update(Panel(hist_table, title="Recent Dispatched Actions & Table Context", style="grey23"))
        return layout

    def run(self):
        with Live(console=CONSOLE, screen=True, auto_refresh=False) as live_display:
            while True:
                try:
                    has_state, data, status_msg = self.fetch_state()
                    if not has_state or not data:
                        live_display.update(self.build_dashboard(None, status_msg))
                        live_display.refresh()
                        time.sleep(0.3)
                        continue

                    ctx, meta = build_live_game_context(data, default_stack=self.current_stack, hand_history=self.current_hand_memory)

                    if meta.get("stack") and meta["stack"] > 0:
                        self.current_stack = meta["stack"]
                        if self.initial_stack is None:
                            self.initial_stack = self.current_stack

                    if ctx is None:
                        status_msg = meta.get("reason", "Waiting for turn...")
                        live_display.update(self.build_dashboard(data, status_msg))
                        live_display.refresh()
                        time.sleep(0.2)
                        continue

                    turn_sig = f"{ctx.pot}_{ctx.to_call}_{ctx.street}_{ctx.canonical_hand}_{len(ctx.board)}"
                    if turn_sig == self.last_acted_signature:
                        live_display.update(self.build_dashboard(data, "Action already dispatched. Awaiting dealer..."))
                        live_display.refresh()
                        time.sleep(0.3)
                        continue

                    current_hand_key = f"{ctx.canonical_hand}"
                    if self.current_hand_memory.get("hand_id") != current_hand_key:
                        self.current_hand_memory = {
                            "hand_id": current_hand_key,
                            "street_actions": {},
                            "was_preflop_aggressor": False,
                        }

                    # 1. Strategy Evaluation
                    t_eval_start = time.time()
                    decision: Action = self.strategy.act(ctx)
                    act_type = decision.action_type
                    act_amount = float(decision.amount)
                    now_str = time.strftime("%H:%M:%S")

                    street_num = ctx.street
                    if street_num not in self.current_hand_memory["street_actions"]:
                        self.current_hand_memory["street_actions"][street_num] = []

                    # 2. Gatekeeper: Mathematical Rules of Poker
                    # Rule A: NEVER fold when checking is free
                    if act_type == ACTION_FOLD and (meta.get("can_check", False) or ctx.to_call == 0):
                        act_type = ACTION_CHECK

                    # Rule B: Fallback from Raise to Call when facing all-in / shove
                    if act_type == ACTION_RAISE and not meta.get("can_raise", False):
                        if meta.get("can_call", False) or ctx.to_call > 0:
                            act_type = ACTION_CALL
                        elif meta.get("can_check", False) or ctx.to_call == 0:
                            act_type = ACTION_CHECK
                        else:
                            act_type = ACTION_CALL

                    # Rule C: Gated Check-to-Call Conversion (Never fold Top Pair or Nut Draws to cheap bets)
                    elif act_type == ACTION_CHECK and not meta.get("can_check", False):
                        is_cheap_bet = ctx.to_call <= CONFIG_BB_AMOUNT * 2 or ctx.facing_bet_fraction <= 0.25
                        has_playable_equity = ctx.bucket.category_name in [
                            BUCKET_SUPER_NUTS,
                            BUCKET_STRONG_VALUE,
                            BUCKET_COMBO_DRAW,
                            BUCKET_STRONG_DRAW,
                        ] or (ctx.bucket.category_name == BUCKET_MARGINAL_MADE and ctx.bucket.rank_score >= 0.40)

                        if is_cheap_bet or has_playable_equity:
                            act_type = ACTION_CALL
                        elif ctx.to_call > 0:
                            act_type = ACTION_FOLD

                    elif act_type == ACTION_CALL and not meta.get("can_call", False):
                        if meta.get("can_check", False) or ctx.to_call == 0:
                            act_type = ACTION_CHECK

                    # 3. Execution & Dispatch with Failsafe Protection
                    if act_type == ACTION_CHECK:
                        target = "check"
                        detail = "Check"
                        success = self.dispatch_action(target)
                        if success:
                            self.current_hand_memory["street_actions"][street_num].append("CHECK")

                    elif act_type == ACTION_CALL:
                        target = "call"
                        detail = f"Call ${ctx.to_call:,.0f}"
                        success = self.dispatch_action(target)
                        if success:
                            self.current_hand_memory["street_actions"][street_num].append("CALL")

                    elif act_type == ACTION_RAISE:
                        max_stack_avail = float(meta["max_bet"])
                        min_bet_avail = float(meta["min_bet"])
                        target_bet = min(act_amount, max_stack_avail)
                        is_all_in = target_bet >= max_stack_avail or act_amount >= max_stack_avail

                        if meta.get("slider_exists"):
                            target = "all_in" if is_all_in else "raise"
                            detail = f"All-In ${max_stack_avail:,.0f}" if is_all_in else f"Raise to ${target_bet:,.0f}"
                            success = self.dispatch_bet(target_bet, min_bet_avail, max_stack_avail)
                            if not success:
                                # Slider dispatch failed: only click Button 3 if it was an intentional shove!
                                if is_all_in:
                                    success = self.dispatch_action("raise")
                                else:
                                    # Fall back to Call/Check to prevent accidental 100bb all-in jam
                                    CONSOLE.print("[bold yellow]Slider dispatch failed for non-shove bet. Falling back to CALL.[/bold yellow]")
                                    target = "call" if ctx.to_call > 0 else "check"
                                    detail = f"Call ${ctx.to_call:,.0f} (Failsafe)" if ctx.to_call > 0 else "Check (Failsafe)"
                                    success = self.dispatch_action(target)
                        else:
                            # CRITICAL FAILSAFE: If slider was NOT detected, NEVER click Button 3 blindly!
                            # On poker tables, Button 3 with no slider is the ALL-IN button.
                            if is_all_in:
                                target = "all_in"
                                detail = f"All-In ${max_stack_avail:,.0f}"
                                success = self.dispatch_action("raise")
                            else:
                                CONSOLE.print(
                                    f"[bold yellow]Slider not detected and target (${target_bet:,.0f}) is NOT All-In. "
                                    f"Failsafe engaged: Calling ${ctx.to_call:,.0f} to avoid accidental shove.[/bold yellow]"
                                )
                                if meta.get("can_call", False) and ctx.to_call > 0:
                                    target = "call"
                                    detail = f"Call ${ctx.to_call:,.0f} (Failsafe)"
                                    success = self.dispatch_action("call")
                                elif meta.get("can_check", False) or ctx.to_call == 0:
                                    target = "check"
                                    detail = "Check (Failsafe)"
                                    success = self.dispatch_action("check")
                                else:
                                    target = "fold"
                                    detail = "Fold (Failsafe)"
                                    success = self.dispatch_action("fold")

                        if success:
                            self.current_hand_memory["street_actions"][street_num].append("RAISE")
                            if street_num == 0:
                                self.current_hand_memory["was_preflop_aggressor"] = True

                    else:
                        target = "fold"
                        detail = "Fold"
                        success = self.dispatch_action(target)
                        if success:
                            self.current_hand_memory["street_actions"][street_num].append("FOLD")

                    elapsed_total = time.time() - t_eval_start

                    hero_cards_str = " ".join([card_to_str(c) for c in ctx.hole_cards])
                    board_cards_str = " ".join([card_to_str(c) for c in ctx.board]) if ctx.board else "[Preflop]"
                    facing_bet_str = f"${ctx.to_call:,}" if ctx.to_call > 0 else "Check ($0)"
                    pot_str = f"${ctx.pot:,}"

                    self.logger.log_turn(
                        street=ctx.street_name,
                        hero_cards=hero_cards_str,
                        board_cards=board_cards_str,
                        pot=ctx.pot,
                        stack=meta["stack"],
                        to_call=ctx.to_call,
                        decision_verb=target.upper(),
                        target_amt=act_amount,
                        dispatch_status="SUCCESS" if success else "FAILED",
                        elapsed_sec=elapsed_total,
                        strategy_name=self.strategy.name,
                        details=detail,
                    )

                    if success:
                        self.last_acted_signature = turn_sig
                        self.hands_played += 1

                    self.action_history.append({
                        "time": now_str,
                        "street": ctx.street_name,
                        "hero": hero_cards_str,
                        "board": board_cards_str,
                        "pot": pot_str,
                        "facing": facing_bet_str,
                        "action": detail,
                        "status": "[bold green]OK[/bold green]" if success else "[bold red]FAILED[/bold red]",
                    })

                    status_msg_hud = f"Dispatched: {target.upper()} ({detail}) | Hero: {hero_cards_str} | Pot: {pot_str}"
                    live_display.update(self.build_dashboard(data, status_msg_hud))
                    live_display.refresh()
                    time.sleep(1.0)

                except KeyboardInterrupt:
                    break
                except Exception as ex:
                    CONSOLE.print(f"[bold red]Runner Error:[/bold red] {ex}")
                    time.sleep(1.0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Live Poker Bot Strategy Runner")
    parser.add_argument("--strategy", type=str, default=None, help="Strategy class name")
    args = parser.parse_args()

    runner = LivePokerBotRunner(strategy_name=args.strategy)
    runner.run()