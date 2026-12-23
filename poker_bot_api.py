
# #!/usr/bin/env python3
# # ==============================================================================
# # POKER BOT ROBUST THREADED HTTP ACTUATOR SERVER (PORT 8594)
# # Calibrated Slider Bounds, 1.0s - 1.5s Smooth Drag & Atomic Lock Defense
# # ==============================================================================

# import json
# import os
# import random
# import time
# from http.server import HTTPServer, BaseHTTPRequestHandler
# from socketserver import ThreadingMixIn
# from typing import Any, Dict, Optional

# import pyautogui
# from rich.console import Console

# STATE_FILE = "game_state.json"
# PORT = 8594
# CONSOLE = Console()

# pyautogui.PAUSE = 0.02
# pyautogui.FAILSAFE = True


# class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
#     allow_reuse_address = True
#     daemon_threads = True


# def read_game_state() -> Dict[str, Any]:
#     """Resilient reader with micro-backoff defense against atomic write collisions."""
#     if not os.path.exists(STATE_FILE):
#         return {"status": "waiting", "is_hero_turn": False, "buttons": [], "actions": {}, "slider_meta": {}}

#     for attempt in range(5):
#         try:
#             with open(STATE_FILE, "r") as f:
#                 data = json.load(f)
#                 if isinstance(data, dict):
#                     return data
#         except (json.JSONDecodeError, FileNotFoundError, PermissionError):
#             time.sleep(0.01 * (attempt + 1))
#         except Exception:
#             break
#     return {"status": "waiting", "is_hero_turn": False, "buttons": [], "actions": {}, "slider_meta": {}}


# def signal_action_executed():
#     """Atomic signal writer with retry defense."""
#     for attempt in range(5):
#         try:
#             if not os.path.exists(STATE_FILE):
#                 return
#             with open(STATE_FILE, "r") as f:
#                 data = json.load(f)
#             data["status"] = "action_executed"
#             temp_path = f"{STATE_FILE}.tmp"
#             with open(temp_path, "w") as f:
#                 json.dump(data, f, indent=4)
#             os.replace(temp_path, STATE_FILE)
#             return
#         except Exception:
#             time.sleep(0.01 * (attempt + 1))


# def resolve_button(target: str, game_data: Dict[str, Any]) -> Dict[str, Any]:
#     """
#     Robust button and control resolver:
#     - Resolves action buttons (Fold, Call, Check, Bet/Raise).
#     - Resolves preset buttons ('preset_33', 'preset_50', 'preset_75', 'preset_100').
#     - Resolves slider limits ('all_in' / 'slider_right', 'min_bet' / 'slider_left').
#     - Dynamically falls back to Call/Check if Raise is unavailable (facing all-in).
#     """
#     t = target.strip().lower()
#     actions = game_data.get("actions", {})
#     buttons = game_data.get("buttons", [])
#     slider = game_data.get("slider_meta", {})
#     state = game_data.get("state", {})
#     to_call = float(state.get("To_Call", 0.0) or 0.0)

#     # 1. Preset buttons (e.g. preset_33, preset_50, 50%, etc.)
#     cleaned_preset = t.replace("preset_", "").replace("btn_", "").strip()
#     presets = slider.get("presets", {})
#     for p_key, p_val in presets.items():
#         if cleaned_preset in [p_key.lower(), p_key.lower().replace("%", "")]:
#             return {"center_x": p_val["center_x"], "center_y": p_val["center_y"], "text": p_key}

#     # 2. Slider Limit Direct Actions
#     if t in ["slider_left", "slider_min", "track_left"] and slider.get("exists"):
#         return {"center_x": slider["x_start"], "center_y": slider["y_center"], "text": "Slider Left (Min)"}

#     if t in ["slider_right", "slider_max", "track_right"] and slider.get("exists"):
#         return {"center_x": slider["x_end"], "center_y": slider["y_center"], "text": "Slider Right (Max)"}

#     # 3. Exact action in actions dictionary
#     if t in actions and actions[t]:
#         act_entry = actions[t]
#         if "center_x" in act_entry and "center_y" in act_entry:
#             return act_entry
#         elif "slider_x" in act_entry and "slider_y" in act_entry:
#             return {"center_x": act_entry["slider_x"], "center_y": act_entry["slider_y"], "text": act_entry.get("text", t)}

#     # 4. Raise / Bet / All-In
#     if t in ["raise", "bet", "all_in", "all-in", "all", "allin", "shove"]:
#         for act_key in ["raise", "bet"]:
#             if actions.get(act_key) and "center_x" in actions[act_key]:
#                 return actions[act_key]

#         for b in buttons:
#             txt = b.get("text", "").lower()
#             if any(k in txt for k in ["raise", "bet", "all"]):
#                 return b

#         if len(buttons) >= 3:
#             return buttons[2]

#         # Facing all-in where raise button is absent: fall back to Call/Check
#         CONSOLE.print(f"[bold yellow]Requested '{target}' but no raise button active. Falling back to CALL.[/bold yellow]")
#         if actions.get("call"):
#             return actions["call"]
#         if actions.get("check"):
#             return actions["check"]
#         if len(buttons) >= 2:
#             return buttons[1]

#     # 5. Call resolution
#     if t == "call":
#         if actions.get("call"):
#             return actions["call"]
#         if to_call == 0 and actions.get("check"):
#             return actions["check"]
#         for b in buttons:
#             txt = b.get("text", "").lower()
#             if "call" in txt or (to_call == 0 and "check" in txt):
#                 return b
#         if len(buttons) >= 2:
#             return buttons[1]

#     # 6. Check resolution
#     if t == "check":
#         if actions.get("check"):
#             return actions["check"]
#         if to_call == 0 and actions.get("call"):
#             return actions["call"]
#         for b in buttons:
#             if "check" in b.get("text", "").lower():
#                 return b
#         if len(buttons) >= 2:
#             return buttons[1]

#     # 7. Fold resolution
#     if t == "fold":
#         if actions.get("fold"):
#             return actions["fold"]
#         for b in buttons:
#             if "fold" in b.get("text", "").lower():
#                 return b
#         if len(buttons) >= 1:
#             return buttons[0]

#     # 8. Slot numbers: 1=Fold, 2=Check/Call, 3=Bet/Raise
#     if t in ["1", "btn_1", "slot_1"] and len(buttons) >= 1:
#         return buttons[0]
#     if t in ["2", "btn_2", "slot_2"] and len(buttons) >= 2:
#         return buttons[1]
#     if t in ["3", "btn_3", "slot_3"] and len(buttons) >= 3:
#         return buttons[2]

#     raise ValueError(f"No active button matching action: '{target}' found in parser state.")


# def human_click(target_x: int, target_y: int, jitter_range: int = 2):
#     actual_x = target_x + random.randint(-jitter_range, jitter_range)
#     actual_y = target_y + random.randint(-jitter_range, jitter_range)
#     move_duration = random.uniform(0.08, 0.14)
#     pyautogui.moveTo(actual_x, actual_y, duration=move_duration, tween=pyautogui.easeOutQuad)
#     pyautogui.sleep(random.uniform(0.03, 0.05))
#     pyautogui.click()
#     return actual_x, actual_y


# def human_slide_and_set(start_x: int, click_x: int, y_center: int, fraction: float):
#     """
#     Physical Drag & Slide Actuator with 1.0s - 1.5s randomized duration:
#     - Moves smoothly to the chip handle.
#     - Locks mouse down with a settle pause.
#     - Smoothly drags across the track for 1.0s to 1.5s to prevent event dropping.
#     - Settles at the target coordinate before releasing mouse button.
#     """
#     y_act = y_center + random.randint(-1, 1)

#     # 1. Approach handle smoothly
#     approach_duration = random.uniform(0.12, 0.20)
#     pyautogui.moveTo(start_x, y_act, duration=approach_duration, tween=pyautogui.easeOutQuad)
#     pyautogui.sleep(random.uniform(0.04, 0.08))

#     # 2. Press down and latch onto handle
#     pyautogui.mouseDown()
#     pyautogui.sleep(random.uniform(0.05, 0.08))

#     # 3. Controlled drag for 1.0s to 1.5s randomized
#     drag_duration = random.uniform(1.0, 1.5)
#     pyautogui.moveTo(click_x, y_act, duration=drag_duration, tween=pyautogui.easeInOutQuad)

#     # 4. Hold position to let client register the exact amount, then release
#     pyautogui.sleep(random.uniform(0.08, 0.14))
#     pyautogui.mouseUp()
#     pyautogui.sleep(random.uniform(0.04, 0.08))

#     return click_x, y_act


# class PokerActuatorHandler(BaseHTTPRequestHandler):
#     def log_message(self, format, *args):
#         pass

#     def _send_json(self, data: dict, status: int = 200):
#         payload = json.dumps(data).encode("utf-8")
#         self.send_response(status)
#         self.send_header("Content-Type", "application/json")
#         self.send_header("Content-Length", str(len(payload)))
#         self.end_headers()
#         self.wfile.write(payload)

#     def _send_error(self, message: str, status: int = 400):
#         self._send_json({"detail": message}, status=status)

#     def do_GET(self):
#         if self.path == "/state":
#             state = read_game_state()
#             self._send_json(state)
#         else:
#             self._send_error("Not found", 404)

#     def do_POST(self):
#         content_length = int(self.headers.get("Content-Length", 0))
#         body = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"
#         try:
#             data = json.loads(body)
#         except Exception:
#             data = {}

#         state_data = read_game_state()

#         if self.path == "/action/click":
#             if not state_data.get("is_hero_turn", False):
#                 self._send_error("Action not allowed: Not Hero's turn.")
#                 return

#             action_name = data.get("action", "")
#             try:
#                 btn = resolve_button(action_name, state_data)
#                 delay = float(data.get("delay", random.uniform(0.18, 0.30)))
#                 if delay > 0:
#                     time.sleep(delay)

#                 orig_x, orig_y = pyautogui.position()
#                 actual_x, actual_y = human_click(btn["center_x"], btn["center_y"], 2)
#                 pyautogui.moveTo(orig_x, orig_y, random.uniform(0.08, 0.14), pyautogui.easeOutQuad)

#                 signal_action_executed()
#                 CONSOLE.print(f"[bold green]Clicked {btn.get('text', action_name)} at ({actual_x}, {actual_y})[/bold green]")
#                 self._send_json({"status": "success", "action": action_name, "coords": [actual_x, actual_y]})
#             except ValueError as e:
#                 self._send_error(str(e))
#             except Exception as e:
#                 self._send_error(str(e), 500)

#         elif self.path == "/action/bet":
#             if not state_data.get("is_hero_turn", False):
#                 self._send_error("Action not allowed: Not Hero's turn.")
#                 return

#             slider = state_data.get("slider_meta", {})
#             actions = state_data.get("actions", {})
#             buttons = state_data.get("buttons", [])
#             has_raise_btn = bool(actions.get("raise") or actions.get("bet") or actions.get("all_in")) or len(buttons) >= 3

#             # Fall back to call if raise is absent (facing opponent shove)
#             if not has_raise_btn:
#                 try:
#                     btn = resolve_button("call", state_data)
#                     human_click(btn["center_x"], btn["center_y"], 2)
#                     signal_action_executed()
#                     self._send_json({"status": "success", "action": "call_fallback"})
#                 except Exception as e:
#                     self._send_error(str(e), 500)
#                 return

#             # If no slider exists, click the raise button directly
#             if not slider.get("exists"):
#                 try:
#                     btn = resolve_button("raise", state_data)
#                     human_click(btn["center_x"], btn["center_y"], 2)
#                     signal_action_executed()
#                     self._send_json({"status": "success", "action": "raise_fallback"})
#                 except Exception as e:
#                     self._send_error(str(e), 500)
#                 return

#             min_b = float(data.get("min_bet") or slider.get("min_bet") or 20.0)
#             raw_max = float(data.get("max_stack") or slider.get("max_bet") or 10000.0)
#             max_b = raw_max if (min_b < raw_max <= 100_000_000.0) else (min_b + 5000.0)
#             target_bet = float(data.get("target_bet", min_b))

#             x_start = slider["x_start"]
#             x_end = slider["x_end"]
#             y_center = slider["y_center"]
#             chip_pos = slider.get("chip_pos", (x_start, y_center))

#             if max_b <= min_b or target_bet <= min_b:
#                 fraction = 0.0
#                 click_x = x_start
#             elif target_bet >= max_b:
#                 fraction = 1.0
#                 click_x = x_end
#             else:
#                 fraction = (target_bet - min_b) / (max_b - min_b)
#                 click_x = int(round(x_start + fraction * (x_end - x_start)))

#             delay = float(data.get("delay", random.uniform(0.18, 0.30)))
#             if delay > 0:
#                 time.sleep(delay)

#             orig_x, orig_y = pyautogui.position()

#             # Start dragging from where the handle currently rests
#             drag_start_x = chip_pos[0] if (x_start - 10 <= chip_pos[0] <= x_end + 10) else x_start
#             actual_slider_x, actual_slider_y = human_slide_and_set(drag_start_x, click_x, y_center, fraction)

#             # Confirm bet by clicking the Bet / Raise button (button 3)
#             if data.get("confirm", True):
#                 time.sleep(random.uniform(0.20, 0.30))
#                 btn = resolve_button("raise", state_data)
#                 actual_btn_x, actual_btn_y = human_click(btn["center_x"], btn["center_y"], 2)
#                 CONSOLE.print(f"[bold green]Confirmed Bet: Clicked {btn.get('text')} at ({actual_btn_x}, {actual_btn_y})[/bold green]")

#             pyautogui.moveTo(orig_x, orig_y, random.uniform(0.08, 0.14), pyautogui.easeOutQuad)
#             signal_action_executed()
#             CONSOLE.print(f"[bold yellow]Slid Bet Track to ({actual_slider_x}, {actual_slider_y}) (${target_bet:,.0f} | {fraction:.1%})[/bold yellow]")
#             self._send_json({"status": "success", "target_bet": target_bet, "coords": [click_x, y_center]})
#         else:
#             self._send_error("Not found", 404)


# if __name__ == "__main__":
#     CONSOLE.print(f"[bold cyan]Launching Native Threaded Actuator Server on port {PORT}...[/bold cyan]")
#     server = ThreadedHTTPServer(("127.0.0.1", PORT), PokerActuatorHandler)
#     try:
#         server.serve_forever()
#     except KeyboardInterrupt:
#         CONSOLE.print("\n[bold yellow]Actuator server shut down cleanly.[/bold yellow]")
#         server.server_close()

#!/usr/bin/env python3
# ==============================================================================
# POKER BOT ROBUST THREADED HTTP ACTUATOR SERVER (PORT 8594)
# Calibrated Slider Bounds, 0.5s - 0.75s Smooth Drag & Atomic Lock Defense
# ==============================================================================

import json
import os
import random
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn
from typing import Any, Dict, Optional

import pyautogui
from rich.console import Console

STATE_FILE = "game_state.json"
PORT = 8594
CONSOLE = Console()

# 10x Faster: Reduced PyAutoGUI global pause
pyautogui.PAUSE = 0.002
pyautogui.FAILSAFE = True


class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def read_game_state() -> Dict[str, Any]:
    """Resilient reader with micro-backoff defense against atomic write collisions."""
    if not os.path.exists(STATE_FILE):
        return {"status": "waiting", "is_hero_turn": False, "buttons": [], "actions": {}, "slider_meta": {}}

    for attempt in range(5):
        try:
            with open(STATE_FILE, "r") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except (json.JSONDecodeError, FileNotFoundError, PermissionError):
            # 10x Faster: Reduced backoff
            time.sleep(0.001 * (attempt + 1))
        except Exception:
            break
    return {"status": "waiting", "is_hero_turn": False, "buttons": [], "actions": {}, "slider_meta": {}}


def signal_action_executed():
    """Atomic signal writer with retry defense."""
    for attempt in range(5):
        try:
            if not os.path.exists(STATE_FILE):
                return
            with open(STATE_FILE, "r") as f:
                data = json.load(f)
            data["status"] = "action_executed"
            temp_path = f"{STATE_FILE}.tmp"
            with open(temp_path, "w") as f:
                json.dump(data, f, indent=4)
            os.replace(temp_path, STATE_FILE)
            return
        except Exception:
            # 10x Faster: Reduced backoff
            time.sleep(0.001 * (attempt + 1))


def resolve_button(target: str, game_data: Dict[str, Any]) -> Dict[str, Any]:
    """Robust button and control resolver."""
    t = target.strip().lower()
    actions = game_data.get("actions", {})
    buttons = game_data.get("buttons", [])
    slider = game_data.get("slider_meta", {})
    state = game_data.get("state", {})
    to_call = float(state.get("To_Call", 0.0) or 0.0)

    cleaned_preset = t.replace("preset_", "").replace("btn_", "").strip()
    presets = slider.get("presets", {})
    for p_key, p_val in presets.items():
        if cleaned_preset in [p_key.lower(), p_key.lower().replace("%", "")]:
            return {"center_x": p_val["center_x"], "center_y": p_val["center_y"], "text": p_key}

    if t in ["slider_left", "slider_min", "track_left"] and slider.get("exists"):
        return {"center_x": slider["x_start"], "center_y": slider["y_center"], "text": "Slider Left (Min)"}

    if t in ["slider_right", "slider_max", "track_right"] and slider.get("exists"):
        return {"center_x": slider["x_end"], "center_y": slider["y_center"], "text": "Slider Right (Max)"}

    if t in actions and actions[t]:
        act_entry = actions[t]
        if "center_x" in act_entry and "center_y" in act_entry:
            return act_entry
        elif "slider_x" in act_entry and "slider_y" in act_entry:
            return {"center_x": act_entry["slider_x"], "center_y": act_entry["slider_y"], "text": act_entry.get("text", t)}

    if t in ["raise", "bet", "all_in", "all-in", "all", "allin", "shove"]:
        for act_key in ["raise", "bet"]:
            if actions.get(act_key) and "center_x" in actions[act_key]:
                return actions[act_key]

        for b in buttons:
            txt = b.get("text", "").lower()
            if any(k in txt for k in ["raise", "bet", "all"]):
                return b

        if len(buttons) >= 3:
            return buttons[2]

        CONSOLE.print(f"[bold yellow]Requested '{target}' but no raise button active. Falling back to CALL.[/bold yellow]")
        if actions.get("call"):
            return actions["call"]
        if actions.get("check"):
            return actions["check"]
        if len(buttons) >= 2:
            return buttons[1]

    if t == "call":
        if actions.get("call"):
            return actions["call"]
        if to_call == 0 and actions.get("check"):
            return actions["check"]
        for b in buttons:
            txt = b.get("text", "").lower()
            if "call" in txt or (to_call == 0 and "check" in txt):
                return b
        if len(buttons) >= 2:
            return buttons[1]

    if t == "check":
        if actions.get("check"):
            return actions["check"]
        if to_call == 0 and actions.get("call"):
            return actions["call"]
        for b in buttons:
            if "check" in b.get("text", "").lower():
                return b
        if len(buttons) >= 2:
            return buttons[1]

    if t == "fold":
        if actions.get("fold"):
            return actions["fold"]
        for b in buttons:
            if "fold" in b.get("text", "").lower():
                return b
        if len(buttons) >= 1:
            return buttons[0]

    if t in ["1", "btn_1", "slot_1"] and len(buttons) >= 1:
        return buttons[0]
    if t in ["2", "btn_2", "slot_2"] and len(buttons) >= 2:
        return buttons[1]
    if t in ["3", "btn_3", "slot_3"] and len(buttons) >= 3:
        return buttons[2]

    raise ValueError(f"No active button matching action: '{target}' found in parser state.")


def human_click(target_x: int, target_y: int, jitter_range: int = 2):
    actual_x = target_x + random.randint(-jitter_range, jitter_range)
    actual_y = target_y + random.randint(-jitter_range, jitter_range)
    # 10x Faster: Standard button clicks
    move_duration = random.uniform(0.008, 0.014)
    pyautogui.moveTo(actual_x, actual_y, duration=move_duration, tween=pyautogui.easeOutQuad)
    pyautogui.sleep(random.uniform(0.003, 0.005))
    pyautogui.click()
    return actual_x, actual_y


def human_slide_and_set(start_x: int, click_x: int, y_center: int, fraction: float):
    """
    Physical Drag & Slide Actuator - 2X FASTER AS REQUESTED:
    """
    y_act = y_center + random.randint(-1, 1)

    # 1. Approach handle smoothly (2x Faster)
    approach_duration = random.uniform(0.06, 0.10)
    pyautogui.moveTo(start_x, y_act, duration=approach_duration, tween=pyautogui.easeOutQuad)
    pyautogui.sleep(random.uniform(0.02, 0.04))

    # 2. Press down and latch onto handle (2x Faster)
    pyautogui.mouseDown()
    pyautogui.sleep(random.uniform(0.025, 0.04))

    # 3. Controlled drag (2x Faster: now 0.5s to 0.75s)
    drag_duration = random.uniform(0.5, 0.75)
    pyautogui.moveTo(click_x, y_act, duration=drag_duration, tween=pyautogui.easeInOutQuad)

    # 4. Hold position to let client register the exact amount, then release (2x Faster)
    pyautogui.sleep(random.uniform(0.04, 0.07))
    pyautogui.mouseUp()
    pyautogui.sleep(random.uniform(0.02, 0.04))

    return click_x, y_act


class PokerActuatorHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, data: dict, status: int = 200):
        payload = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _send_error(self, message: str, status: int = 400):
        self._send_json({"detail": message}, status=status)

    def do_GET(self):
        if self.path == "/state":
            state = read_game_state()
            self._send_json(state)
        else:
            self._send_error("Not found", 404)

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"
        try:
            data = json.loads(body)
        except Exception:
            data = {}

        state_data = read_game_state()

        if self.path == "/action/click":
            if not state_data.get("is_hero_turn", False):
                self._send_error("Action not allowed: Not Hero's turn.")
                return

            action_name = data.get("action", "")
            try:
                btn = resolve_button(action_name, state_data)
                # 10x Faster: Action execution delay
                delay = float(data.get("delay", random.uniform(0.018, 0.030)))
                if delay > 0:
                    time.sleep(delay)

                orig_x, orig_y = pyautogui.position()
                actual_x, actual_y = human_click(btn["center_x"], btn["center_y"], 2)
                
                # 10x Faster: Return to original position
                pyautogui.moveTo(orig_x, orig_y, random.uniform(0.008, 0.014), pyautogui.easeOutQuad)

                signal_action_executed()
                CONSOLE.print(f"[bold green]Clicked {btn.get('text', action_name)} at ({actual_x}, {actual_y})[/bold green]")
                self._send_json({"status": "success", "action": action_name, "coords": [actual_x, actual_y]})
            except ValueError as e:
                self._send_error(str(e))
            except Exception as e:
                self._send_error(str(e), 500)

        elif self.path == "/action/bet":
            if not state_data.get("is_hero_turn", False):
                self._send_error("Action not allowed: Not Hero's turn.")
                return

            slider = state_data.get("slider_meta", {})
            actions = state_data.get("actions", {})
            buttons = state_data.get("buttons", [])
            has_raise_btn = bool(actions.get("raise") or actions.get("bet") or actions.get("all_in")) or len(buttons) >= 3

            if not has_raise_btn:
                try:
                    btn = resolve_button("call", state_data)
                    human_click(btn["center_x"], btn["center_y"], 2)
                    signal_action_executed()
                    self._send_json({"status": "success", "action": "call_fallback"})
                except Exception as e:
                    self._send_error(str(e), 500)
                return

            if not slider.get("exists"):
                try:
                    btn = resolve_button("raise", state_data)
                    human_click(btn["center_x"], btn["center_y"], 2)
                    signal_action_executed()
                    self._send_json({"status": "success", "action": "raise_fallback"})
                except Exception as e:
                    self._send_error(str(e), 500)
                return

            min_b = float(data.get("min_bet") or slider.get("min_bet") or 20.0)
            raw_max = float(data.get("max_stack") or slider.get("max_bet") or 10000.0)
            max_b = raw_max if (min_b < raw_max <= 100_000_000.0) else (min_b + 5000.0)
            target_bet = float(data.get("target_bet", min_b))

            x_start = slider["x_start"]
            x_end = slider["x_end"]
            y_center = slider["y_center"]
            chip_pos = slider.get("chip_pos", (x_start, y_center))

            if max_b <= min_b or target_bet <= min_b:
                fraction = 0.0
                click_x = x_start
            elif target_bet >= max_b:
                fraction = 1.0
                click_x = x_end
            else:
                fraction = (target_bet - min_b) / (max_b - min_b)
                click_x = int(round(x_start + fraction * (x_end - x_start)))

            # 10x Faster: Slider execution start delay
            delay = float(data.get("delay", random.uniform(0.018, 0.030)))
            if delay > 0:
                time.sleep(delay)

            orig_x, orig_y = pyautogui.position()

            drag_start_x = chip_pos[0] if (x_start - 10 <= chip_pos[0] <= x_end + 10) else x_start
            actual_slider_x, actual_slider_y = human_slide_and_set(drag_start_x, click_x, y_center, fraction)

            if data.get("confirm", True):
                # 10x Faster: Bet confirmation sleep
                time.sleep(random.uniform(0.020, 0.030))
                btn = resolve_button("raise", state_data)
                actual_btn_x, actual_btn_y = human_click(btn["center_x"], btn["center_y"], 2)
                CONSOLE.print(f"[bold green]Confirmed Bet: Clicked {btn.get('text')} at ({actual_btn_x}, {actual_btn_y})[/bold green]")

            # 10x Faster: Return to original position
            pyautogui.moveTo(orig_x, orig_y, random.uniform(0.008, 0.014), pyautogui.easeOutQuad)
            signal_action_executed()
            CONSOLE.print(f"[bold yellow]Slid Bet Track to ({actual_slider_x}, {actual_slider_y}) (${target_bet:,.0f} | {fraction:.1%})[/bold yellow]")
            self._send_json({"status": "success", "target_bet": target_bet, "coords": [click_x, y_center]})
        else:
            self._send_error("Not found", 404)


if __name__ == "__main__":
    CONSOLE.print(f"[bold cyan]Launching Native Threaded Actuator Server on port {PORT}...[/bold cyan]")
    server = ThreadedHTTPServer(("127.0.0.1", PORT), PokerActuatorHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        CONSOLE.print("\n[bold yellow]Actuator server shut down cleanly.[/bold yellow]")
        server.server_close()