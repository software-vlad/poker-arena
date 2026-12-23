
# #!/usr/bin/env python3
# # ==============================================================================
# # ASYNC DEEP-THINKING LLM POKER ENGINE
# # Sandwich-constrained: Max 300 tokens, Max 200 chars total, Zero flowery English.
# # ==============================================================================

# import json
# import os
# import re
# import asyncio
# import aiohttp
# from typing import Any, Dict, List, Optional, Tuple
# from dataclasses import dataclass

# from constants import str_to_card, card_to_str, CONFIG_BB_AMOUNT
# from poker_logic import evaluate_hand, categorize_hand_bucket, analyze_board_texture

# DEFAULT_API_URL = os.getenv("METALYAK_API_URL", "http://localhost:7392/v1/chat/completions")
# DEFAULT_MODEL = os.getenv("METALYAK_MODEL", None)
# DEFAULT_TIMEOUT = float(os.getenv("METALYAK_TIMEOUT", "30.0"))


# @dataclass
# class LLMDecision:
#     action_verb: str           # "fold", "check", "call", "raise", "all_in"
#     target_amount: float       # Exact dollar amount for bet/raise
#     calculation_thoughts: str  # Card echo, Win odds, Nut status, SPR
#     fold_thoughts: str         # Villain bet classification & folding case
#     raise_thoughts: str        # Value/bluff raise analysis
#     reasoning: str             # Final executive conclusion
#     confidence: float


# class AsyncLLMPokerEngine:
#     def __init__(self, api_url: str = DEFAULT_API_URL, model_name: Optional[str] = DEFAULT_MODEL, timeout: float = DEFAULT_TIMEOUT):
#         self.api_url = api_url
#         self.timeout = timeout
#         self.model_name = model_name or "auto"
    
#     async def resolve_model(self, session: aiohttp.ClientSession) -> str:
#         if self.model_name != "auto" and self.model_name is not None:
#             return self.model_name

#         base_url = re.sub(r"/v1/.*$", "", self.api_url).rstrip("/")
#         try:
#             async with session.get(f"{base_url}/v1/models", timeout=3.0) as resp:
#                 if resp.status == 200:
#                     data = await resp.json()
#                     models_data = data.get("data", [])
#                     if models_data:
#                         active_id = models_data[0].get("id")
#                         self.model_name = active_id
#                         return active_id
#         except Exception:
#             pass
#         self.model_name = "default_model"
#         return self.model_name

#     def _parse_cards(self, cards_raw: Any) -> List[int]:
#         if not cards_raw:
#             return []
#         s = " ".join(str(c) for c in cards_raw) if isinstance(cards_raw, list) else str(cards_raw)
#         s = s.replace("♠", "s").replace("♥", "h").replace("♦", "d").replace("♣", "c")
#         s = re.sub(r"(?i)\b10", "T", s)
        
#         cards = []
#         for token in re.findall(r"([2-9TJQKA][shdc])", s, re.I):
#             try:
#                 cards.append(str_to_card(token.upper()))
#             except Exception:
#                 pass
#         return cards

#     def _get_hand_rank_name(self, hole: List[int], board: List[int]) -> str:
#         """Calculates the exact made poker hand to feed to the LLM."""
#         cards = hole + board
#         if len(cards) < 5:
#             if not hole or len(hole) < 2: return "Unknown Preflop Hand"
#             r1, r2 = hole[0] >> 2, hole[1] >> 2
#             if r1 == r2: return "Pocket Pair"
#             if r1 >= 8 and r2 >= 8: return "High Broadways"
#             if hole[0] & 3 == hole[1] & 3: return "Suited Connectors/Cards"
#             return "Unpaired/Offsuit Hand"
#         else:
#             try:
#                 score = evaluate_hand(cards)
#                 cat = score // (10**10)
#                 names = ["High Card", "Pair", "Two Pair", "Three of a Kind", "Straight", "Flush", "Full House", "Four of a Kind", "Straight Flush"]
#                 return names[cat] if 0 <= cat < len(names) else "Unknown"
#             except Exception:
#                 return "Unknown"

#     def build_telemetry_prompt(self, state_payload: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
#         st = state_payload.get("state", {})
#         slider_meta = state_payload.get("slider_meta", {})

#         hero_card_ids = self._parse_cards(state_payload.get("hero_cards") or st.get("Hero_Cards"))
#         board_card_ids = self._parse_cards(state_payload.get("community_cards") or st.get("Community_Cards"))

#         hero_cards_str = " ".join([card_to_str(c) for c in hero_card_ids]) if hero_card_ids else "None"
#         board_cards_str = " ".join([card_to_str(c) for c in board_card_ids]) if board_cards_str else "Preflop"

#         n_board = len(board_card_ids)
#         street_idx = 0 if n_board < 3 else (1 if n_board == 3 else (2 if n_board == 4 else 3))
#         street = ["PREFLOP", "FLOP", "TURN", "RIVER"][street_idx]

#         pot = float(st.get("Pot_Amount", 0.0) or 0.0)
#         to_call = float(st.get("To_Call", 0.0) or 0.0)
#         stack = float(st.get("Hero_Stack_Amount", 0.0) or slider_meta.get("max_bet", 10000.0) or 10000.0)
        
#         min_bet = float(slider_meta.get("min_bet", 0.0) or st.get("Min_Raise", 0.0) or (to_call * 2 if to_call > 0 else 100.0))
#         max_bet = float(slider_meta.get("max_bet", stack) or stack)
#         can_check = (to_call == 0.0)

#         # --- POKER MATH & METRICS ---
#         pot_odds = (to_call / (pot + to_call) * 100) if (pot + to_call) > 0 else 0.0
#         spr = (stack / pot) if pot > 0 else 99.0
#         hand_rank = self._get_hand_rank_name(hero_card_ids, board_card_ids)
        
#         bucket = categorize_hand_bucket(hero_card_ids, board_card_ids)
#         estimated_equity = int(max(0.05, min(0.95, bucket.rank_score)) * 100)
        
#         if bucket.category_name == "SUPER_NUTS":
#             nut_status = "Nuts"
#         elif bucket.is_nut_flush_draw:
#             nut_status = "Nut Draw"
#         elif bucket.category_name in ["STRONG_VALUE", "STRONG_DRAW"]:
#             nut_status = "Strong"
#         else:
#             nut_status = "Weak/Marginal"

#         texture = analyze_board_texture(board_card_ids)
#         board_desc = f"Wet ({texture.wetness_score:.2f})" if texture.wetness_score > 0.45 else "Dry"

#         # ----------------------------------------------------------------------
#         # SANDWICH-CONSTRAINED PROMPT (MAX 200 CHARS TOTAL, ULTRA-CONCISE)
#         # ----------------------------------------------------------------------
#         prompt = f"""CRITICAL: MAX 200 CHARS TOTAL ACROSS ALL KEYS. ZERO FLOWERY ENGLISH. TELEGRAPHIC STYLE.

# ### STATE:
# - Street: {street} | Hero: {hero_cards_str} | Board: {board_cards_str}
# - Hand: {hand_rank} | Win Equity: ~{estimated_equity}% | Nut Status: {nut_status}
# - Pot: ${pot:,.0f} | Call: ${to_call:,.0f} | Pot Odds: {pot_odds:.1f}%

# ### KEYS (Max 50 chars each):
# 1. "calculation_thoughts": Echo cards, board, win odds & pot odds math.
# 2. "fold_thoughts": Classify villain bet (e.g. shove, open) & fold rationale.
# 3. "raise_thoughts": Value/bluff raise rationale.
# 4. "reasoning": Final conclusion summary.
# 5. "action": Integer (-1=Fold, 0=Check/Call, 1=Bet/Raise).
# 6. "bet_amount": Number if action is 1, else 0.

# REMEMBER: MAX 200 CHARS TOTAL. NO FLOWERY ENGLISH. PURE TELEGRAPHIC MATH.
# OUTPUT JSON ONLY:
# {{
#   "calculation_thoughts": "<max 50 chars>",
#   "fold_thoughts": "<max 50 chars>",
#   "raise_thoughts": "<max 50 chars>",
#   "reasoning": "<max 50 chars>",
#   "action": <integer>,
#   "bet_amount": <number>
# }}
# """
#         context_data = {
#             "can_check": can_check,
#             "to_call": to_call,
#             "min_bet": min_bet,
#             "max_bet": max_bet,
#             "stack": stack
#         }
#         return prompt.strip(), context_data

#     def _sanitize_json(self, raw_text: str) -> dict:
#         """Aggressive multi-pass JSON sanitizer to prevent loads() crashes."""
#         text = re.sub(r"<think>[\s\S]*?</think>", "", raw_text).strip()
#         json_match = re.search(r"\{[\s\S]*\}", text)
#         if not json_match:
#             raise ValueError("No JSON payload found in LLM response.")
        
#         text = json_match.group(0)
        
#         text = re.sub(r"<\s*integer.*?>", "0", text)
#         text = re.sub(r"<\s*number.*?>", "0", text)
#         text = re.sub(r"<\s*string.*?>", '"Fast action computed."', text)

#         text = re.sub(r",\s*([\]}])", r"\1", text)
#         text = re.sub(r"//.*", "", text)

#         return json.loads(text)

#     async def decide(self, session: aiohttp.ClientSession, state_payload: Dict[str, Any]) -> LLMDecision:
#         prompt, context_data = self.build_telemetry_prompt(state_payload)
#         model_name = await self.resolve_model(session)

#         # SPEED UP & LENGTH LIMIT: Max tokens set to 300
#         payload = {
#             "model": model_name,
#             "messages": [{"role": "user", "content": prompt}],
#             "temperature": 0.0,
#             "max_tokens": 300,
#             "stream": False
#         }

#         to_call = context_data["to_call"]
#         can_check = context_data["can_check"]
#         min_b = context_data["min_bet"]
#         max_b = context_data["max_bet"]
        
#         fallback_decision = LLMDecision(
#             action_verb="check" if can_check else ("call" if to_call <= 200 else "fold"),
#             target_amount=0.0 if can_check else to_call,
#             calculation_thoughts="Timeout/Error",
#             fold_thoughts="Fallback fold",
#             raise_thoughts="Fallback raise",
#             reasoning="Fallback activated.",
#             confidence=0.0
#         )

#         try:
#             async with session.post(self.api_url, json=payload, timeout=self.timeout) as resp:
#                 if resp.status != 200:
#                     err_text = await resp.text()
#                     print(f"\n[bold red][LLM HTTP Error {resp.status}][/bold red]\n{err_text}")
#                     return fallback_decision

#                 resp_data = await resp.json()
#                 raw_text = resp_data["choices"][0]["message"]["content"]
                
#                 try:
#                     data = self._sanitize_json(raw_text)
#                 except Exception as parse_err:
#                     print(f"[bold red]JSON Parse Error:[/bold red] {parse_err}\nRaw output:\n{raw_text}")
#                     return fallback_decision

#                 # Strict 50-character slice per key to guarantee under 200 chars total
#                 calc_t = str(data.get("calculation_thoughts", ""))[:50]
#                 fold_t = str(data.get("fold_thoughts", ""))[:50]
#                 raise_t = str(data.get("raise_thoughts", ""))[:50]
#                 reasoning = str(data.get("reasoning", "Action computed."))[:50]
                
#                 # Compact summary for ledger display
#                 formatted_reasoning = f"{reasoning} | [C: {calc_t}] | [F: {fold_t}] | [R: {raise_t}]"

#                 action_int = int(data.get("action", 0))
#                 raw_bet_amt = float(data.get("bet_amount", 0.0) or 0.0)

#                 # Mathematical Integer Mapping
#                 if action_int == 1:
#                     target_amt = max(min_b, min(raw_bet_amt, max_b))
#                     is_all_in = (target_amt >= max_b or target_amt >= context_data["stack"])
#                     action_verb = "all_in" if is_all_in else ("raise" if to_call > 0 else "bet")
#                 elif action_int == -1:
#                     action_verb = "check" if can_check else "fold"
#                     target_amt = 0.0
#                 else:
#                     action_verb = "check" if can_check else "call"
#                     target_amt = 0.0 if can_check else to_call

#                 return LLMDecision(
#                     action_verb=action_verb,
#                     target_amount=target_amt,
#                     calculation_thoughts=calc_t,
#                     fold_thoughts=fold_t,
#                     raise_thoughts=raise_t,
#                     reasoning=formatted_reasoning,
#                     confidence=0.95,
#                 )

#         except aiohttp.ClientConnectorError:
#             print("[bold yellow]LLM API Offline (Connection Refused). Using Fallback Engine.[/bold yellow]")
#             return fallback_decision
#         except asyncio.TimeoutError:
#             print("[bold red]LLM Request Timed Out.[/bold red]")
#             return fallback_decision
#         except Exception as e:
#             print(f"[bold red]LLM Engine Exception:[/bold red] {e}")
#             return fallback_decision

# ==============================================================================
# ASYNC DEEP-THINKING LLM POKER ENGINE
# UnboundLocalError resolved, explicit discrete action tokens (Fold/Check/Call/Bet/Raise)
# ==============================================================================

import json
import os
import re
import asyncio
import aiohttp
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass

from constants import str_to_card, card_to_str, CONFIG_BB_AMOUNT
from poker_logic import evaluate_hand, categorize_hand_bucket, analyze_board_texture

DEFAULT_API_URL = os.getenv("METALYAK_API_URL", "http://localhost:7392/v1/chat/completions")
DEFAULT_MODEL = os.getenv("METALYAK_MODEL", None)
DEFAULT_TIMEOUT = float(os.getenv("METALYAK_TIMEOUT", "30.0"))

@dataclass
class LLMDecision:
    action_verb: str           # "fold", "check", "call", "bet", "raise", "all_in"
    target_amount: float
    calculation_thoughts: str
    fold_thoughts: str
    raise_thoughts: str
    reasoning: str
    confidence: float

class AsyncLLMPokerEngine:
    def __init__(self, api_url: str = DEFAULT_API_URL, model_name: Optional[str] = DEFAULT_MODEL, timeout: float = DEFAULT_TIMEOUT):
        self.api_url = api_url
        self.timeout = timeout
        self.model_name = model_name or "auto"

    async def resolve_model(self, session: aiohttp.ClientSession) -> str:
        if self.model_name != "auto" and self.model_name is not None:
            return self.model_name

        base_url = re.sub(r"/v1/.*$", "", self.api_url).rstrip("/")
        try:
            async with session.get(f"{base_url}/v1/models", timeout=3.0) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    models_data = data.get("data", [])
                    if models_data:
                        active_id = models_data[0].get("id")
                        self.model_name = active_id
                        return active_id
        except Exception:
            pass
        self.model_name = "default_model"
        return self.model_name

    def _parse_cards(self, cards_raw: Any) -> List[int]:
        if not cards_raw:
            return []
        s = " ".join(str(c) for c in cards_raw) if isinstance(cards_raw, list) else str(cards_raw)
        s = s.replace("♠", "s").replace("♥", "h").replace("♦", "d").replace("♣", "c")
        s = re.sub(r"(?i)\b10", "T", s)

        cards = []
        for token in re.findall(r"([2-9TJQKA][shdc])", s, re.I):
            try:
                cards.append(str_to_card(token.upper()))
            except Exception:
                pass
        return cards

    def _get_hand_rank_name(self, hole: List[int], board: List[int]) -> str:
        cards = hole + board
        if len(cards) < 5:
            if not hole or len(hole) < 2:
                return "Unknown Preflop Hand"
            r1, r2 = hole[0] >> 2, hole[1] >> 2
            if r1 == r2:
                return "Pocket Pair"
            if r1 >= 8 and r2 >= 8:
                return "High Broadways"
            if (hole[0] & 3) == (hole[1] & 3):
                return "Suited Connectors/Cards"
            return "Unpaired/Offsuit Hand"
        else:
            try:
                score = evaluate_hand(cards)
                cat = score // (10**10)
                names = ["High Card", "Pair", "Two Pair", "Three of a Kind", "Straight", "Flush", "Full House", "Four of a Kind", "Straight Flush"]
                return names[cat] if 0 <= cat < len(names) else "Unknown"
            except Exception:
                return "Unknown"

    def build_telemetry_prompt(self, state_payload: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
        st = state_payload.get("state", {})
        slider_meta = state_payload.get("slider_meta", {})

        hero_card_ids = self._parse_cards(state_payload.get("hero_cards") or st.get("Hero_Cards"))
        board_card_ids = self._parse_cards(state_payload.get("community_cards") or st.get("Community_Cards"))

        hero_cards_str = " ".join([card_to_str(c) for c in hero_card_ids]) if hero_card_ids else "None"
        # Bug Fix B-14: board_cards_str was previously evaluated before assignment
        board_cards_str = " ".join([card_to_str(c) for c in board_card_ids]) if board_card_ids else "Preflop"

        n_board = len(board_card_ids)
        street_idx = 0 if n_board < 3 else (1 if n_board == 3 else (2 if n_board == 4 else 3))
        street = ["PREFLOP", "FLOP", "TURN", "RIVER"][street_idx]

        pot = float(st.get("Pot_Amount", 0.0) or 0.0)
        to_call = float(st.get("To_Call", 0.0) or 0.0)
        stack = float(st.get("Hero_Stack_Amount", 0.0) or slider_meta.get("max_bet", 10000.0) or 10000.0)

        min_bet = float(slider_meta.get("min_bet", 0.0) or st.get("Min_Raise", 0.0) or (to_call * 2 if to_call > 0 else 100.0))
        max_bet = float(slider_meta.get("max_bet", stack) or stack)
        can_check = (to_call == 0.0)

        pot_odds = (to_call / (pot + to_call) * 100) if (pot + to_call) > 0 else 0.0
        hand_rank = self._get_hand_rank_name(hero_card_ids, board_card_ids)

        prompt = f"""CRITICAL: TELEGRAPHIC OUTPUT ONLY. JSON FORMAT.

### TABLE STATE:
- Street: {street} | Hero Cards: {hero_cards_str} | Board: {board_cards_str}
- Made Hand: {hand_rank} | Pot: ${pot:,.0f} | To Call: ${to_call:,.0f} | Pot Odds: {pot_odds:.1f}%

### DECISION TOKENS:
- "decision": Must be strictly one of: "FOLD", "CHECK", "CALL", "BET", "RAISE", "ALL_IN".
- "bet_amount": Exact number if BET or RAISE, else 0.

OUTPUT JSON ONLY:
{{
  "calculation": "<cards and odds summary>",
  "reasoning": "<executive rationale>",
  "decision": "<FOLD|CHECK|CALL|BET|RAISE|ALL_IN>",
  "bet_amount": <number>
}}
"""
        context_data = {
            "can_check": can_check,
            "to_call": to_call,
            "min_bet": min_bet,
            "max_bet": max_bet,
            "stack": stack
        }
        return prompt.strip(), context_data

    async def decide(self, session: aiohttp.ClientSession, state_payload: Dict[str, Any]) -> LLMDecision:
        prompt, context_data = self.build_telemetry_prompt(state_payload)
        model_name = await self.resolve_model(session)

        payload = {
            "model": model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0,
            "max_tokens": 250,
            "stream": False
        }

        to_call = context_data["to_call"]
        can_check = context_data["can_check"]
        min_b = context_data["min_bet"]
        max_b = context_data["max_bet"]

        fallback_decision = LLMDecision(
            action_verb="check" if can_check else "fold",
            target_amount=0.0,
            calculation_thoughts="Timeout/Fallback",
            fold_thoughts="Safe pass",
            raise_thoughts="None",
            reasoning="Fallback activated.",
            confidence=0.0
        )

        try:
            async with session.post(self.api_url, json=payload, timeout=self.timeout) as resp:
                if resp.status != 200:
                    return fallback_decision

                resp_data = await resp.json()
                raw_text = resp_data["choices"][0]["message"]["content"]
                text_clean = re.sub(r"<think>[\s\S]*?</think>", "", raw_text).strip()
                json_match = re.search(r"\{[\s\S]*\}", text_clean)
                if not json_match:
                    return fallback_decision

                data = json.loads(json_match.group(0))
                dec_str = str(data.get("decision", "")).strip().upper()
                raw_amt = float(data.get("bet_amount", 0.0) or 0.0)

                # Explicit disambiguation of action tokens
                if dec_str == "FOLD":
                    verb = "check" if can_check else "fold"
                    amt = 0.0
                elif dec_str == "CHECK":
                    verb = "check" if can_check else "fold"
                    amt = 0.0
                elif dec_str == "CALL":
                    verb = "check" if can_check else "call"
                    amt = 0.0 if can_check else to_call
                elif dec_str in ["BET", "RAISE"]:
                    verb = "raise" if to_call > 0 else "bet"
                    amt = max(min_b, min(raw_amt, max_b))
                elif dec_str == "ALL_IN":
                    verb = "all_in"
                    amt = max_b
                else:
                    verb = "check" if can_check else "fold"
                    amt = 0.0

                return LLMDecision(
                    action_verb=verb,
                    target_amount=amt,
                    calculation_thoughts=str(data.get("calculation", ""))[:60],
                    fold_thoughts="",
                    raise_thoughts="",
                    reasoning=str(data.get("reasoning", "Computed."))[:100],
                    confidence=0.95
                )

        except Exception:
            return fallback_decision
