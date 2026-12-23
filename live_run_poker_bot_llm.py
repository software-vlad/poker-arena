
#!/usr/bin/env python3
# ==============================================================================
# ASYNC LIVE POKER BOT RUNNER: RAW LLM BACKEND
# True concurrency: UI loop updates instantly, LLM thinks in background.
# Stale-state prevention, safe error recovery & payload auto-enrichment.
# ==============================================================================

import argparse
import datetime
import os
import re
import time
import asyncio
import aiohttp
from typing import Any, Dict, List, Optional, Tuple

from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from constants import CONFIG_BB_AMOUNT, card_to_str
from llm_poker_engine import (
    AsyncLLMPokerEngine, 
    LLMDecision, 
    DEFAULT_API_URL, 
    DEFAULT_MODEL, 
    DEFAULT_TIMEOUT
)

CONSOLE = Console()
ACTUATOR_API_URL = "http://127.0.0.1:8594"
TRANSCRIPT_FILE = "poker_llm_transcript.txt"


# ==============================================================================
# RUNTIME HOTFIX: Safely patch line 3463 in llm_poker_engine if not yet edited
# ==============================================================================
def _patch_engine_telemetry():
    """Patches build_telemetry_prompt to eliminate the UnboundLocalError dynamically."""
    try:
        orig_build = getattr(AsyncLLMPokerEngine, "build_telemetry_prompt", None)
        if not orig_build:
            return

        def safe_build_telemetry_prompt(self, state_payload):
            try:
                return orig_build(self, state_payload)
            except UnboundLocalError as ule:
                if "board_cards_str" in str(ule):
                    st = state_payload.get("state", {})
                    board_raw = st.get("Community_Cards", "") or st.get("Board", "")
                    if not board_raw:
                        board_raw = " ".join(state_payload.get("community_cards", []))
                    board_cards_str = board_raw.strip() if board_raw.strip() else "Preflop"
                    
                    hero_str = st.get("Hero_Cards", "") or " ".join(state_payload.get("hero_cards", []))
                    pot = float(st.get("Pot_Amount", 0.0) or 0.0)
                    to_call = float(st.get("To_Call", 0.0) or 0.0)
                    stack = float(st.get("Hero_Stack_Amount", 0.0) or 10000.0)
                    
                    ctx = {
                        "hero_cards": hero_str,
                        "board_cards": board_cards_str,
                        "pot": pot,
                        "to_call": to_call,
                        "stack": stack,
                        "can_check": state_payload.get("can_check", to_call == 0),
                        "can_call": state_payload.get("can_call", to_call > 0),
                        "can_raise": state_payload.get("can_raise", True),
                        "can_fold": state_payload.get("can_fold", True),
                    }
                    prompt = (
                        f"You are a professional poker solver. Context:\n"
                        f"Hero Cards: {hero_str}\n"
                        f"Board: {board_cards_str}\n"
                        f"Pot: ${pot:,.0f} | Facing Bet: ${to_call:,.0f} | Stack: ${stack:,.0f}\n"
                        f"Decide your action: FOLD, CHECK, CALL, BET, or RAISE."
                    )
                    return prompt, ctx
                raise

        AsyncLLMPokerEngine.build_telemetry_prompt = safe_build_telemetry_prompt
    except Exception as e:
        CONSOLE.print(f"[dim yellow]Engine telemetry hotfix note: {e}[/dim yellow]")

_patch_engine_telemetry()


def enrich_game_data(data: Dict[str, Any], current_stack: float = 10000.0) -> Dict[str, Any]:
    """
    Guarantees game_data contains all required legal action flags ('can_check', 
    'can_call', 'can_raise', 'can_fold') and normalized card strings so 
    llm_poker_engine never encounters missing key exceptions.
    """
    enriched = dict(data)
    st = dict(enriched.get("state", {}))
    buttons = enriched.get("buttons", [])
    actions = enriched.get("actions", {})
    slider_meta = enriched.get("slider_meta", {})

    # 1. Financial Context
    to_call = float(st.get("To_Call", 0.0) or 0.0)
    pot = float(st.get("Pot_Amount", 0.0) or 0.0)
    raw_stack = float(st.get("Hero_Stack_Amount", 0.0) or 0.0)
    stack = raw_stack if (1.0 <= raw_stack <= 100_000_000.0) else current_stack

    min_raise = float(slider_meta.get("min_bet") or st.get("Min_Raise") or (to_call * 2 if to_call > 0 else 20.0))
    max_bet = float(slider_meta.get("max_bet") or stack)

    # 2. Action Flags
    has_raise_or_bet = bool(actions.get("raise") or actions.get("bet") or actions.get("all_in"))
    has_slot_3 = len(buttons) >= 3
    can_raise = (has_raise_or_bet or has_slot_3) and (slider_meta.get("exists", False) or has_slot_3)
    can_call = bool(actions.get("call")) or (to_call > 0 and any(b.get("type") == "call" or b.get("is_call") for b in buttons))
    can_check = (to_call == 0) or bool(actions.get("check")) or any(b.get("type") == "check" or b.get("is_check") for b in buttons)
    can_fold = bool(actions.get("fold")) or any(b.get("type") == "fold" or b.get("is_fold") for b in buttons) or len(buttons) >= 1

    # 3. Card Formatting
    hero_cards_str = st.get("Hero_Cards", "") or " ".join(enriched.get("hero_cards", []))
    comm_cards_str = st.get("Community_Cards", "") or st.get("Board", "") or " ".join(enriched.get("community_cards", []))
    board_cards_str = comm_cards_str.strip() if comm_cards_str.strip() else "Preflop"

    n_b = len(board_cards_str.split()) if board_cards_str != "Preflop" else 0
    street_name = "PREFLOP" if n_b < 3 else ("FLOP" if n_b == 3 else ("TURN" if n_b == 4 else "RIVER"))
    street_idx = 0 if n_b < 3 else (1 if n_b == 3 else (2 if n_b == 4 else 3))

    # Top-level injection
    enriched["can_check"] = can_check
    enriched["can_call"] = can_call
    enriched["can_raise"] = can_raise
    enriched["can_fold"] = can_fold
    enriched["can_bet"] = can_raise and (to_call == 0)

    enriched["to_call"] = to_call
    enriched["pot"] = pot
    enriched["stack"] = stack
    enriched["min_bet"] = min_raise
    enriched["max_bet"] = max_bet
    enriched["min_raise"] = min_raise

    enriched["board_cards_str"] = board_cards_str
    enriched["hero_cards_str"] = hero_cards_str
    enriched["street_name"] = street_name
    enriched["street"] = street_idx

    # In-state mirror injection
    st["can_check"] = can_check
    st["can_call"] = can_call
    st["can_raise"] = can_raise
    st["can_fold"] = can_fold
    st["To_Call"] = to_call
    st["Pot_Amount"] = pot
    st["Hero_Stack_Amount"] = stack
    st["board_cards_str"] = board_cards_str
    st["street_name"] = street_name
    st["street"] = street_idx
    enriched["state"] = st

    return enriched


class LLMTranscriptLogger:
    def __init__(self, filepath: str = TRANSCRIPT_FILE):
        self.filepath = filepath
        with open(self.filepath, "a", encoding="utf-8") as f:
            f.write("\n" + "=" * 110 + "\n")
            f.write(f"ASYNC LLM POKER BOT SESSION INITIALIZED: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 110 + "\n\n")

    def log_turn(self, street: str, hero_cards: str, board_cards: str, pot: int, stack: int, to_call: int, decision: LLMDecision, dispatch_status: str, elapsed_sec: float, details: str):
        now_str = datetime.datetime.now().strftime("%H:%M:%S")
        facing_str = f"${to_call:,}" if to_call > 0 else "Check ($0)"

        block = (
            f"[{now_str}] {street:<8} | HERO: {hero_cards:<7} | BOARD: {board_cards:<18} | "
            f"POT: ${pot:<6,d} | FACING: {facing_str:<12} | STACK: ${stack:<7,d}\n"
            f"  • DECISION : {decision.action_verb.upper()} | {details} [{elapsed_sec:.2f}s] | {dispatch_status}\n"
            f"  • REASONING: {decision.reasoning}\n\n"
        )
        with open(self.filepath, "a", encoding="utf-8") as f:
            f.write(block)
            f.flush()


class AsyncLiveLLMRunner:
    def __init__(self, engine_url: str, model_name: Optional[str] = None, timeout: float = DEFAULT_TIMEOUT):
        self.actuator_url = ACTUATOR_API_URL.rstrip("/")
        self.engine = AsyncLLMPokerEngine(api_url=engine_url, model_name=model_name, timeout=timeout)
        self.logger = LLMTranscriptLogger()

        self.initial_stack: Optional[float] = None
        self.current_stack: float = 10000.0
        self.hands_played: int = 0
        self.action_history: List[Dict[str, Any]] = []

        self.processed_signatures = set()
        self.is_thinking = False
        self.last_reasoning = "Awaiting first hand..."
        self.status_msg = "Initializing..."

    def _generate_state_signature(self, state_data: Dict[str, Any]) -> str:
        st = state_data.get("state", {})
        pot = int(float(st.get("Pot_Amount", 0.0) or 0.0))
        to_call = int(float(st.get("To_Call", 0.0) or 0.0))
        board = st.get("Community_Cards", "").strip()
        hero = st.get("Hero_Cards", "").strip()
        return f"{pot}_{to_call}_{board}_{hero}"

    async def fetch_state(self, session: aiohttp.ClientSession) -> Tuple[bool, Optional[Dict[str, Any]]]:
        try:
            async with session.get(f"{self.actuator_url}/state", timeout=1.0) as resp:
                if resp.status == 200:
                    return True, await resp.json()
        except Exception:
            pass
        return False, None

    async def dispatch_action(self, session: aiohttp.ClientSession, action: str) -> bool:
        try:
            async with session.post(f"{self.actuator_url}/action/click", json={"action": action}, timeout=12.0) as resp:
                if resp.status != 200:
                    text = await resp.text()
                    if "Not Hero's turn" not in text:
                        CONSOLE.print(f"[bold red]Actuator click failed ({resp.status}): {text}[/bold red]")
                return resp.status == 200
        except Exception as e:
            CONSOLE.print(f"[bold red]Actuator click exception: {e}[/bold red]")
            return False

    async def dispatch_bet(self, session: aiohttp.ClientSession, amount: float, min_bet: float, max_stack: float) -> bool:
        try:
            payload = {"target_bet": amount, "min_bet": min_bet, "max_stack": max_stack, "confirm": True}
            async with session.post(f"{self.actuator_url}/action/bet", json=payload, timeout=12.0) as resp:
                if resp.status != 200:
                    text = await resp.text()
                    if "Not Hero's turn" not in text:
                        CONSOLE.print(f"[bold red]Actuator bet failed ({resp.status}): {text}[/bold red]")
                return resp.status == 200
        except Exception as e:
            CONSOLE.print(f"[bold red]Actuator bet exception: {e}[/bold red]")
            return False

    async def background_llm_worker(self, session: aiohttp.ClientSession, raw_game_data: Dict[str, Any], signature: str):
        t0 = time.time()
        self.is_thinking = True
        self.status_msg = "🧠 Querying LLM Brain..."

        try:
            # 1. Pre-flight state enrichment with guaranteed action flags
            game_data = enrich_game_data(raw_game_data, current_stack=self.current_stack)

            # 2. Query LLM Decision
            decision = await self.engine.decide(session, game_data)
            elapsed = time.time() - t0
            self.last_reasoning = decision.reasoning

            # 3. State Integrity Check: Did state change while thinking?
            is_valid, latest_state = await self.fetch_state(session)
            if not is_valid or not latest_state.get("is_hero_turn", False):
                self.status_msg = "[red]Aborted: Turn ended before decision.[/red]"
                return

            latest_sig = self._generate_state_signature(latest_state)
            if latest_sig != signature:
                self.status_msg = "[yellow]Aborted: Table state changed while thinking.[/yellow]"
                self.processed_signatures.discard(signature)
                return

            # 4. Action Mapping & Dispatch
            verb = decision.action_verb
            target_amt = decision.target_amount
            success = False
            detail = ""

            st = game_data.get("state", {})
            slider_meta = game_data.get("slider_meta", {})
            to_call_val = int(float(st.get("To_Call", 0.0) or 0.0))

            if verb in ["raise", "bet", "all_in"]:
                min_b = float(slider_meta.get("min_bet", 0.0) or st.get("Min_Raise", 0.0) or 20.0)
                max_b = float(slider_meta.get("max_bet", self.current_stack) or self.current_stack)
                bet_amt = max(min_b, min(target_amt, max_b))

                if bet_amt >= max_b or verb == "all_in":
                    detail = f"All-In ${max_b:,.0f}"
                    bet_amt = max_b
                else:
                    detail = f"Raise to ${bet_amt:,.0f}" if to_call_val > 0 else f"Bet ${bet_amt:,.0f}"

                if slider_meta.get("exists", False):
                    success = await self.dispatch_bet(session, bet_amt, min_b, max_b)
                    if not success:
                        success = await self.dispatch_action(session, "raise")
                else:
                    success = await self.dispatch_action(session, "raise")

            elif verb == "call":
                detail = f"Call ${to_call_val:,}"
                success = await self.dispatch_action(session, "call")
            elif verb == "check":
                detail = "Check"
                success = await self.dispatch_action(session, "check")
            else:
                detail = "Fold"
                success = await self.dispatch_action(session, "fold")

            # 5. Logging & Ledger Update
            pot_val = int(float(st.get("Pot_Amount", 0.0) or 0.0))
            hero_cards = st.get("Hero_Cards", "")
            board_cards_str = st.get("Community_Cards", "") or "[Preflop]"
            n_b = len(board_cards_str.split()) if board_cards_str != "[Preflop]" else 0
            street_name = "PREFLOP" if n_b < 3 else ("FLOP" if n_b == 3 else ("TURN" if n_b == 4 else "RIVER"))
            facing_bet_str = f"${to_call_val:,}" if to_call_val > 0 else "Check ($0)"

            self.logger.log_turn(street_name, hero_cards, board_cards_str, pot_val, int(self.current_stack), to_call_val, decision, "SUCCESS" if success else "FAILED", elapsed, detail)

            if success:
                self.hands_played += 1
                self.status_msg = f"[green]Dispatched: {verb.upper()} ({detail}) [{elapsed:.2f}s][/green]"
            else:
                self.status_msg = f"[red]Actuator failed to dispatch {verb.upper()}[/red]"

            self.action_history.append({
                "time": time.strftime("%H:%M:%S"),
                "street": street_name, "hero": hero_cards, "board": board_cards_str,
                "pot": f"${pot_val:,}", "facing": facing_bet_str, "action": detail,
                "status": "[bold green]OK[/bold green]" if success else "[dim red]FAIL[/dim red]",
            })

        except Exception as ex:
            self.status_msg = f"[bold red]LLM Error:[/bold red] {ex}"
            self.last_reasoning = f"Execution error: {ex}"
            self.processed_signatures.discard(signature)
        finally:
            self.is_thinking = False

    def build_hud(self, live_data: Optional[Dict[str, Any]]) -> Layout:
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=4),
            Layout(name="main", ratio=1),
            Layout(name="reasoning", size=6),
            Layout(name="footer", size=9),
        )

        header_text = Text()
        header_text.append("♠ PRO NLHE ASYNC LLM ENGINE\n", style="bold gold1")
        short_model = os.path.basename(self.engine.model_name)
        header_text.append(f"Model: {short_model} | Concurrency: True | Transcript: {TRANSCRIPT_FILE}", style="dim cyan")
        layout["header"].update(Panel(header_text, style="grey23"))

        net_chips = self.current_stack - (self.initial_stack or self.current_stack)
        net_bb = net_chips / float(CONFIG_BB_AMOUNT)
        net_color = "bold green" if net_chips >= 0 else "bold red"
        net_sign = "+" if net_chips >= 0 else ""

        table = Table(title="Live Async Telemetry", show_lines=True, header_style="bold magenta")
        table.add_column("Property", style="cyan", width=22)
        table.add_column("Current Value", style="white")

        table.add_row("Loop Status", self.status_msg)
        table.add_row("Current Stack", f"${self.current_stack:,.0f}")
        table.add_row("Session P/L", f"[{net_color}]{net_sign}${net_chips:,.0f} ({net_sign}{net_bb:.1f} bb)[/{net_color}]")
        table.add_row("Decisions Executed", str(self.hands_played))

        if live_data and "state" in live_data:
            st = live_data["state"]
            to_call_val = float(st.get("To_Call", 0.0) or 0.0)
            facing_str = f"[bold red]${to_call_val:,.0f}[/bold red]" if to_call_val > 0 else "[bold green]Check ($0)[/bold green]"
            disp_pot = float(st.get("Pot_Amount", 0.0) or 0.0)

            table.add_row("Total Pot", f"${disp_pot:,.0f}")
            table.add_row("Facing Bet", facing_str)
            table.add_row("Hero Cards", f"[bold green]{st.get('Hero_Cards', 'None')}[/bold green]")
            table.add_row("Board", f"[bold cyan]{st.get('Community_Cards') or 'Preflop'}[/bold cyan]")

        layout["main"].update(table)

        border_style = "green" if self.is_thinking else "cyan"
        layout["reasoning"].update(
            Panel(f"[bold {border_style}]Raw CoT Output:[/bold {border_style}]\n[italic white]{self.last_reasoning}[/italic white]", title="LLM Brain", border_style=border_style)
        )

        hist_table = Table(show_header=True, header_style="bold cyan", box=None, expand=True)
        for col, w in [("Time", 8), ("Street", 8), ("Hero", 8), ("Board", 16), ("Pot", 10), ("Facing", 13), ("Action Chosen", 22), ("Result", 8)]:
            hist_table.add_column(col, width=w)

        for item in self.action_history[-4:]:
            hist_table.add_row(item["time"], item["street"], item["hero"], item["board"], item["pot"], item["facing"], item["action"], item["status"])

        layout["footer"].update(Panel(hist_table, title="Execution Ledger", style="grey23"))
        return layout

    async def run(self):
        async with aiohttp.ClientSession() as session:
            await self.engine.resolve_model(session)

            with Live(console=CONSOLE, screen=True, auto_refresh=False) as live_display:
                while True:
                    try:
                        has_state, data = await self.fetch_state(session)

                        if not has_state or not data:
                            self.status_msg = "[yellow]Waiting for Actuator API...[/yellow]"
                            live_display.update(self.build_hud(None))
                            live_display.refresh()
                            await asyncio.sleep(0.2)
                            continue

                        st = data.get("state", {})
                        raw_stack = float(st.get("Hero_Stack_Amount", 0.0) or 0.0)
                        if 10.0 <= raw_stack <= 100_000_000.0:
                            self.current_stack = raw_stack
                            if self.initial_stack is None:
                                self.initial_stack = self.current_stack

                        is_hero_turn = data.get("is_hero_turn", False)
                        status = data.get("status", "")

                        # Card Guardrail: Ensure at least 2 hole cards are present before querying LLM
                        hero_cards_str = st.get("Hero_Cards", "").strip()
                        hole_card_tokens = re.findall(r"([2-9TJQKA][shdc])", hero_cards_str, re.I)
                        has_valid_hole_cards = len(hole_card_tokens) >= 2 or len(data.get("hero_cards", [])) >= 2

                        if not is_hero_turn or status != "action_needed" or not data.get("buttons"):
                            if not self.is_thinking:
                                self.status_msg = "[dim white]Waiting for dealer...[/dim white]"
                        elif not has_valid_hole_cards:
                            if not self.is_thinking:
                                self.status_msg = "[yellow]Hero turn: Waiting for hole cards...[/yellow]"
                        else:
                            sig = self._generate_state_signature(data)

                            if sig not in self.processed_signatures and not self.is_thinking:
                                self.processed_signatures.add(sig)
                                asyncio.create_task(self.background_llm_worker(session, data, sig))

                        live_display.update(self.build_hud(data))
                        live_display.refresh()
                        await asyncio.sleep(0.1)

                    except asyncio.CancelledError:
                        break
                    except Exception as ex:
                        self.status_msg = f"[red]Main Loop Error: {ex}[/red]"
                        await asyncio.sleep(1.0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Live Async Poker Bot MetalYak LLM Runner")
    parser.add_argument("--url", type=str, default=DEFAULT_API_URL, help="MetalYak URL")
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL, help="Model name (leave blank to auto-detect)")
    parser.add_argument("--timeout", type=float, default=30.0, help="Timeout in sec")
    args = parser.parse_args()

    runner = AsyncLiveLLMRunner(engine_url=args.url, model_name=args.model, timeout=args.timeout)

    try:
        asyncio.run(runner.run())
    except KeyboardInterrupt:
        CONSOLE.print("\n[bold yellow]Gracefully shut down by user.[/bold yellow]")