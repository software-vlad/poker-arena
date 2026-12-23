
# ==============================================================================
# INTERACTIVE POKER WEB ARENA (--play SERVER & EMBEDDED GUI)
# ==============================================================================

import json
import random
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Optional, Dict, Any, List

from constants import (
    CONFIG_STARTING_STACK, CONFIG_SB_AMOUNT, CONFIG_BB_AMOUNT,
    ACTION_CHECK, STREET_PREFLOP, STREET_FLOP, STREET_TURN, STREET_RIVER,
    STREET_NAMES, POT_TYPE_SRP, ROLE_RFI_AGGR, ROLE_CALLER_IP,
    STATE_CHECKED_TO, STATE_FACING_BET, LINE_NONE,
    ContinuousSizing, GameContext, HAND_TO_IDX_169, hand_to_canonical
)
from poker_logic import (
    card_to_str, evaluate_7card_direct, analyze_board_texture,
    analyze_blockers, categorize_hand_bucket, compute_geometric_size,
    get_position_name, refund_uncalled_bets, calculate_side_pots,
    resolve_pots_and_payouts
)
from strategies import ALL_STRATEGIES

HTML_INDEX: str = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Pro NLHE Championship Arena</title>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
body { background: #080c10; color: #ecf0f1; min-height: 100vh; display: flex; flex-direction: column; overflow-x: hidden; }
header { background: #11171f; padding: 10px 24px; border-bottom: 2px solid #1c2733; display: flex; justify-content: space-between; align-items: center; z-index: 100; }
header h1 { font-size: 1.25rem; color: #f39c12; font-weight: 800; letter-spacing: 0.5px; }
.header-controls { display: flex; gap: 15px; align-items: center; font-size: 0.85rem; }
.table-btn-group { display: flex; gap: 4px; background: #18222d; padding: 3px; border-radius: 6px; }
.tbl-btn { background: transparent; border: none; color: #8899a6; padding: 4px 10px; font-weight: 700; border-radius: 4px; cursor: pointer; font-size: 0.8rem; transition: all 0.2s; }
.tbl-btn.active { background: #e67e22; color: #fff; }
.tbl-btn:hover:not(.active) { color: #fff; }
.badge { background: #1c2733; padding: 4px 10px; border-radius: 4px; font-weight: 600; }
.badge.gold { background: #f39c12; color: #111; }
.badge.green { background: #27ae60; color: #fff; }

.arena-container { flex: 1; display: flex; flex-direction: column; padding: 12px; max-width: 1400px; margin: 0 auto; width: 100%; gap: 12px; }
.poker-table-wrapper { position: relative; width: 100%; height: 580px; background: radial-gradient(circle, #153c23 0%, #0c2315 70%, #06110a 100%); border: 18px solid #2b180d; border-radius: 300px; box-shadow: inset 0 0 100px rgba(0,0,0,0.9), 0 12px 40px rgba(0,0,0,0.95); display: flex; justify-content: center; align-items: center; overflow: hidden; }

.felt-center { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; z-index: 5; pointer-events: none; }
.pot-display { background: rgba(0,0,0,0.75); padding: 5px 16px; border-radius: 20px; border: 1px solid rgba(243,156,18,0.5); font-size: 1.1rem; font-weight: 800; color: #f1c40f; text-shadow: 0 2px 4px rgba(0,0,0,0.8); }
.board-cards { display: flex; gap: 8px; min-height: 75px; }

.seat-pos { position: absolute; transform: translate(-50%, -50%); display: flex; flex-direction: column; align-items: center; z-index: 20; width: 150px; }
.player-cards { display: flex; gap: 4px; z-index: 30; margin-bottom: -10px; transition: transform 0.2s ease; }
.seat-pos.acting .player-cards { transform: translateY(-4px) scale(1.05); }

.poker-card { width: 44px; height: 62px; background: #fff; border-radius: 6px; box-shadow: 0 4px 10px rgba(0,0,0,0.7); display: flex; flex-direction: column; justify-content: space-between; padding: 3px; font-weight: 800; font-size: 0.85rem; user-select: none; position: relative; border: 1px solid #ddd; }
.poker-card.red { color: #d63031; }
.poker-card.black { color: #2d3436; }
.poker-card.back { background: linear-gradient(135deg, #1e3799 25%, #0c2461 100%); border: 2px solid #dfe6e9; }
.poker-card.placeholder { width: 44px; height: 62px; border: 2px dashed rgba(255,255,255,0.2); border-radius: 6px; }
.card-corner { display: flex; flex-direction: column; line-height: 0.85; align-items: center; }
.card-suit-big { position: absolute; right: 3px; bottom: 2px; font-size: 1.15rem; line-height: 1; opacity: 0.9; }

.player-box { width: 100%; background: rgba(13, 19, 26, 0.92); border: 1.5px solid #233140; border-radius: 8px; padding: 12px 8px 6px 8px; display: flex; flex-direction: column; gap: 2px; box-shadow: 0 4px 12px rgba(0,0,0,0.7); position: relative; z-index: 15; backdrop-filter: blur(4px); transition: all 0.25s ease; text-align: center; }
.seat-pos.acting .player-box { border-color: #f1c40f; box-shadow: 0 0 16px rgba(241,196,15,0.6); }
.seat-pos.folded .player-box { opacity: 0.4; filter: grayscale(70%); }
.seat-pos.winner .player-box { border-color: #2ecc71; box-shadow: 0 0 20px rgba(46,204,113,0.8); }

.player-name { font-size: 0.76rem; font-weight: 700; color: #cbd5e1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; display: flex; justify-content: center; align-items: center; gap: 4px; }
.hero-tag { background: #e67e22; color: #fff; font-size: 0.6rem; padding: 1px 4px; border-radius: 3px; font-weight: 800; }
.player-chips { font-size: 0.84rem; font-weight: 800; color: #2ecc71; }
.player-action-tag { font-size: 0.68rem; color: #f39c12; min-height: 13px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

.btn-puck { position: absolute; top: -8px; right: 4px; width: 18px; height: 18px; background: #ecf0f1; color: #111; font-weight: 900; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 0.65rem; border: 1.5px solid #7f8c8d; box-shadow: 0 2px 4px rgba(0,0,0,0.5); z-index: 40; }
.bet-chips { position: absolute; bottom: -22px; background: rgba(0,0,0,0.85); border: 1px solid #f39c12; color: #f1c40f; border-radius: 10px; padding: 1px 7px; font-size: 0.72rem; font-weight: 800; z-index: 40; }

.bottom-panel { display: flex; gap: 14px; min-height: 175px; }
.action-box { flex: 2; background: #11171f; border: 2px solid #1c2733; border-radius: 10px; padding: 12px; display: flex; flex-direction: column; justify-content: space-between; }
.action-hud { display: flex; justify-content: space-between; align-items: center; background: #090d12; padding: 8px 12px; border-radius: 6px; font-size: 0.82rem; border: 1px solid #1a2530; }
.action-buttons-row { display: flex; gap: 10px; margin-top: 8px; }
.act-btn { flex: 1; padding: 13px 8px; border-radius: 7px; border: none; font-weight: 800; font-size: 0.95rem; cursor: pointer; transition: 0.15s all; text-transform: uppercase; }
.act-btn:disabled { opacity: 0.3; cursor: not-allowed; }
.btn-fold { background: #b03a2e; color: white; }
.btn-fold:hover:not(:disabled) { background: #c0392b; }
.btn-check { background: #2471a3; color: white; }
.btn-check:hover:not(:disabled) { background: #2980b9; }
.btn-call { background: #229954; color: white; }
.btn-call:hover:not(:disabled) { background: #27ae60; }
.btn-raise { background: #ba4a00; color: white; }
.btn-raise:hover:not(:disabled) { background: #d35400; }

.raise-controls { display: flex; flex-direction: column; gap: 6px; margin-top: 8px; background: #0c1218; padding: 8px 12px; border-radius: 6px; }
.preset-btns { display: flex; gap: 5px; }
.preset-btn { flex: 1; padding: 5px; background: #1c2733; border: 1px solid #2a3a4c; color: #cbd5e1; border-radius: 4px; font-size: 0.74rem; cursor: pointer; font-weight: 700; }
.preset-btn:hover { background: #2a3a4c; }
.slider-row { display: flex; align-items: center; gap: 10px; }
.slider-row input[type=range] { flex: 1; accent-color: #e67e22; height: 5px; cursor: pointer; }
.raise-val-display { min-width: 75px; text-align: right; font-weight: 800; color: #f39c12; font-size: 1rem; }

.log-box { flex: 1; background: #11171f; border: 2px solid #1c2733; border-radius: 10px; padding: 10px 12px; display: flex; flex-direction: column; }
.log-title { font-size: 0.8rem; font-weight: 800; color: #94a3b8; margin-bottom: 6px; text-transform: uppercase; border-bottom: 1px solid #1c2733; padding-bottom: 4px; }
.log-content { flex: 1; overflow-y: auto; max-height: 140px; font-size: 0.76rem; line-height: 1.35; color: #8899a6; display: flex; flex-direction: column; gap: 3px; }
.log-item.highlight { color: #f1c40f; font-weight: 700; }
.log-item.win { color: #2ecc71; font-weight: 800; }
</style>
</head>
<body>
<header>
  <h1>♠ PRO NLHE CHAMPIONSHIP ARENA</h1>
  <div class="header-controls">
    <div class="table-btn-group">
      <button class="tbl-btn" id="tbl-2" onclick="switchTable(2)">2-Max</button>
      <button class="tbl-btn" id="tbl-3" onclick="switchTable(3)">3-Max</button>
      <button class="tbl-btn" id="tbl-6" onclick="switchTable(6)">6-Max</button>
      <button class="tbl-btn" id="tbl-9" onclick="switchTable(9)">9-Max</button>
    </div>
    <div>Hand: <span class="badge" id="hdr-hand">#1</span></div>
    <div>Session: <span class="badge green" id="hdr-profit">+0 chips</span></div>
  </div>
</header>

<div class="arena-container">
  <div class="poker-table-wrapper" id="poker-table">
    <div class="felt-center">
      <div class="pot-display" id="pot-display">POT: 150 chips</div>
      <div class="board-cards" id="board-cards"></div>
    </div>
    <div id="seats-container"></div>
  </div>

  <div class="bottom-panel">
    <div class="action-box">
      <div class="action-hud">
        <div>Hand: <b id="hero-hand-desc" style="color:#f1c40f">--</b></div>
        <div>Rank Score: <b id="hero-equity" style="color:#2ecc71">--</b></div>
        <div>Pot Odds: <b id="hero-pot-odds" style="color:#3498db">--%</b></div>
        <div>SPR: <b id="hero-spr" style="color:#e67e22">--</b></div>
      </div>

      <div class="raise-controls" id="raise-controls">
        <div class="preset-btns">
          <button class="preset-btn" onclick="setRaisePreset('min')">Min</button>
          <button class="preset-btn" onclick="setRaisePreset('33')">1/3 Pot</button>
          <button class="preset-btn" onclick="setRaisePreset('50')">1/2 Pot</button>
          <button class="preset-btn" onclick="setRaisePreset('67')">2/3 Pot</button>
          <button class="preset-btn" onclick="setRaisePreset('100')">Pot</button>
          <button class="preset-btn" onclick="setRaisePreset('allin')">All-in</button>
        </div>
        <div class="slider-row">
          <input type="range" id="raise-slider" min="200" max="10000" step="25" oninput="onSliderMove(this.value)">
          <div class="raise-val-display" id="raise-val-display">200</div>
        </div>
      </div>

      <div class="action-buttons-row">
        <button class="act-btn btn-fold" id="btn-fold" onclick="sendAction(0, 0)">Fold</button>
        <button class="act-btn btn-check" id="btn-check" onclick="sendAction(1, 0)">Check</button>
        <button class="act-btn btn-call" id="btn-call" onclick="sendAction(2, 0)">Call</button>
        <button class="act-btn btn-raise" id="btn-raise" onclick="sendAction(3)">Raise</button>
        <button class="act-btn" id="btn-next" style="background:#27ae60; color:#fff; display:none;" onclick="nextHand()">Next Hand ➔</button>
      </div>
    </div>

    <div class="log-box">
      <div class="log-title">Dealer & Action Log</div>
      <div class="log-content" id="log-content"></div>
    </div>
  </div>
</div>

<script>
let curState = null;

function renderCard(cardStr) {
  if (!cardStr || cardStr === '??') return `<div class="poker-card back"></div>`;
  const rank = cardStr.slice(0, -1);
  const suitChar = cardStr.slice(-1).toLowerCase();
  const sym = { 's': '♠', 'h': '♥', 'd': '♦', 'c': '♣' }[suitChar] || suitChar;
  const isRed = (suitChar === 'h' || suitChar === 'd');
  return `
    <div class="poker-card ${isRed ? 'red' : 'black'}">
      <div class="card-corner"><span>${rank}</span><span style="font-size:0.75rem">${sym}</span></div>
      <div class="card-suit-big">${sym}</div>
    </div>
  `;
}

function computeSeatCoordinates(seatIndex, numPlayers) {
  const angle = Math.PI / 2 + (seatIndex / numPlayers) * 2 * Math.PI;
  const rx = 39.0;
  const ry = 36.0;
  return { left: (50.0 + rx * Math.cos(angle)).toFixed(1), top: (50.0 + ry * Math.sin(angle)).toFixed(1) };
}

function updateUI(state) {
  curState = state;
  const n = state.num_players;
  [2, 3, 6, 9].forEach(size => {
    const el = document.getElementById('tbl-' + size);
    if (el) el.className = (size === n) ? 'tbl-btn active' : 'tbl-btn';
  });

  document.getElementById('hdr-hand').innerText = '#' + state.hand_number;
  document.getElementById('pot-display').innerText = 'POT: ' + state.pot.toLocaleString() + ' chips';

  const bCont = document.getElementById('board-cards');
  bCont.innerHTML = '';
  for (let i = 0; i < 5; i++) {
    bCont.innerHTML += (i < state.board.length) ? renderCard(state.board[i]) : `<div class="poker-card placeholder"></div>`;
  }

  const sCont = document.getElementById('seats-container');
  sCont.innerHTML = '';
  state.players.forEach(p => {
    const isHero = (p.seat === 0);
    const pos = computeSeatCoordinates(p.seat, n);

    let cls = ['seat-pos'];
    if (p.is_actor) cls.push('acting');
    if (p.folded) cls.push('folded');
    if (state.winners && state.winners.some(w => w.seat === p.seat)) cls.push('winner');

    let cardsHtml = (p.cards && p.cards.length === 2 && p.cards[0] !== '') ?
      `<div class="player-cards">${renderCard(p.cards[0])}${renderCard(p.cards[1])}</div>` : '';
    let btnHtml = p.is_button ? `<div class="btn-puck">D</div>` : '';
    let betHtml = p.street_bet > 0 ? `<div class="bet-chips">${p.street_bet.toLocaleString()}</div>` : '';

    sCont.innerHTML += `
      <div class="${cls.join(' ')}" style="left: ${pos.left}%; top: ${pos.top}%;">
        ${cardsHtml}
        <div class="player-box">
          ${btnHtml}
          <div class="player-name" title="${p.name}">
            <span>${p.name}</span>
            ${isHero ? '<span class="hero-tag">YOU</span>' : ''}
          </div>
          <div class="player-chips">${p.stack.toLocaleString()}</div>
          <div class="player-action-tag">${p.last_action || ''}</div>
        </div>
        ${betHtml}
      </div>
    `;
  });

  document.getElementById('hero-hand-desc').innerText = state.hero.hand_desc || '--';
  document.getElementById('hero-equity').innerText = state.hero.rank_score || '--';
  document.getElementById('hero-pot-odds').innerText = (state.hero.pot_odds || 0) + '%';
  document.getElementById('hero-spr').innerText = state.hero.spr || '--';

  const net = state.players[0].stack - 10000;
  const netEl = document.getElementById('hdr-profit');
  netEl.innerText = (net >= 0 ? '+' : '') + net.toLocaleString() + ' chips';
  netEl.className = 'badge ' + (net >= 0 ? 'green' : 'gold');

  const isTurn = state.is_hero_turn;
  const isEnded = state.hand_ended;

  document.getElementById('btn-next').style.display = isEnded ? 'inline-block' : 'none';
  document.getElementById('btn-fold').style.display = isEnded ? 'none' : 'inline-block';
  document.getElementById('btn-check').style.display = isEnded ? 'none' : 'inline-block';
  document.getElementById('btn-call').style.display = isEnded ? 'none' : 'inline-block';
  document.getElementById('btn-raise').style.display = isEnded ? 'none' : 'inline-block';
  document.getElementById('raise-controls').style.display = (isEnded || !state.hero.can_raise) ? 'none' : 'flex';

  document.getElementById('btn-fold').disabled = !isTurn;
  document.getElementById('btn-check').disabled = (!isTurn || !state.hero.can_check);
  document.getElementById('btn-check').style.display = state.hero.can_check ? 'inline-block' : 'none';
  document.getElementById('btn-call').style.display = state.hero.can_check ? 'none' : 'inline-block';
  document.getElementById('btn-call').disabled = !isTurn;

  const callCost = Math.min(state.hero.to_call, state.hero.stack);
  const callLabel = (callCost >= state.hero.stack && state.hero.stack > 0) ? `Call All-in (${callCost.toLocaleString()})` : `Call ${callCost.toLocaleString()}`;
  document.getElementById('btn-call').innerText = callLabel;
  document.getElementById('btn-raise').disabled = (!isTurn || !state.hero.can_raise);

  if (state.hero.can_raise) {
    const slider = document.getElementById('raise-slider');
    slider.min = state.hero.min_raise;
    slider.max = state.hero.max_raise;
    if (parseInt(slider.value) < state.hero.min_raise || parseInt(slider.value) > state.hero.max_raise) {
      slider.value = state.hero.min_raise;
    }
    onSliderMove(slider.value);
  }

  const logCont = document.getElementById('log-content');
  logCont.innerHTML = state.logs.map(l => {
    let cls = 'log-item';
    if (l.includes('wins')) cls += ' win';
    else if (l.includes('***') || l.includes('===') || l.includes('All-in')) cls += ' highlight';
    return `<div class="${cls}">${l}</div>`;
  }).join('');
  logCont.scrollTop = logCont.scrollHeight;
}

function onSliderMove(val) {
  val = parseInt(val);
  document.getElementById('raise-val-display').innerText = val.toLocaleString();
  const isAllIn = (curState && val >= curState.hero.max_raise);
  const verb = (curState && curState.hero.to_call === 0) ? 'Bet ' : 'Raise to ';
  document.getElementById('btn-raise').innerText = isAllIn ? `All-in (${val.toLocaleString()})` : (verb + val.toLocaleString());
}

function setRaisePreset(type) {
  if (!curState || !curState.hero.can_raise) return;
  const pot = curState.pot;
  const curHigh = curState.current_high_bet;
  const minR = curState.hero.min_raise;
  const maxR = curState.hero.max_raise;
  let target = minR;

  if (type === 'min') target = minR;
  else if (type === '33') target = curHigh + Math.round(pot * 0.33);
  else if (type === '50') target = curHigh + Math.round(pot * 0.50);
  else if (type === '67') target = curHigh + Math.round(pot * 0.67);
  else if (type === '100') target = curHigh + pot;
  else if (type === 'allin') target = maxR;

  target = Math.max(minR, Math.min(maxR, target));
  document.getElementById('raise-slider').value = target;
  onSliderMove(target);
}

function sendAction(actType, amt) {
  if (actType === 3) amt = parseInt(document.getElementById('raise-slider').value);
  fetch('/api/action', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ action: actType, amount: amt })
  }).then(res => res.json()).then(updateUI).catch(console.error);
}

function nextHand() {
  fetch('/api/next_hand', { method: 'POST' }).then(res => res.json()).then(updateUI).catch(console.error);
}

function switchTable(size) {
  fetch('/api/set_table_size', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ size: size })
  }).then(res => res.json()).then(updateUI).catch(console.error);
}

fetch('/api/state').then(res => res.json()).then(updateUI).catch(console.error);
</script>
</body>
</html>'''

class InteractiveSession:
    def __init__(self, num_players: int = 6):
        self.num_players: int = num_players
        self.human_seat: int = 0
        self.button: int = 0
        self.hand_number: int = 0
        self.stacks: List[int] = [CONFIG_STARTING_STACK] * self.num_players
        self.init_bots()
        self.logs: List[str] = []
        self.hand: Optional[Dict[str, Any]] = None
        self.start_new_hand()

    def set_table_size(self, new_size: int):
        new_size = max(2, min(9, new_size))
        if new_size == self.num_players: return
        self.num_players = new_size
        self.stacks = [CONFIG_STARTING_STACK] * self.num_players
        self.button = 0
        self.init_bots()
        self.logs.append(f"Table resized to {self.num_players}-Max.")
        self.start_new_hand()

    def init_bots(self):
        needed = self.num_players - 1
        pool = ALL_STRATEGIES[:]
        selected_classes = random.sample(pool, min(needed, len(pool)))
        while len(selected_classes) < needed:
            selected_classes.append(random.choice(pool))
        self.bots = [cls() for cls in selected_classes]
        self.player_names = ["Hero (You)"] + [b.name for b in self.bots]

    def start_new_hand(self):
        self.hand_number += 1
        n = self.num_players
        self.button = (self.button + 1) % n

        for i in range(n):
            if self.stacks[i] < 200:
                self.stacks[i] = CONFIG_STARTING_STACK
                self.logs.append(f"{self.player_names[i]} reloads stack to 10,000 chips.")

        deck = list(range(52))
        random.shuffle(deck)

        actor = self.button if n == 2 else (self.button + 3) % n
        sb_seat = self.button if n == 2 else (self.button + 1) % n
        bb_seat = (self.button + 1) % 2 if n == 2 else (self.button + 2) % n

        sb_amt = min(CONFIG_SB_AMOUNT, self.stacks[sb_seat])
        self.stacks[sb_seat] -= sb_amt
        bb_amt = min(CONFIG_BB_AMOUNT, self.stacks[bb_seat])
        self.stacks[bb_seat] -= bb_amt

        street_bets = [0] * n; street_bets[sb_seat] = sb_amt; street_bets[bb_seat] = bb_amt
        total_bets = [0] * n; total_bets[sb_seat] = sb_amt; total_bets[bb_seat] = bb_amt

        all_in = [False] * n
        if self.stacks[sb_seat] == 0: all_in[sb_seat] = True
        if self.stacks[bb_seat] == 0: all_in[bb_seat] = True

        hole_cards = [[deck[i*2], deck[i*2+1]] for i in range(n)]

        self.hand = {
            'deck': deck,
            'deck_idx': n * 2,
            'hole_cards': hole_cards,
            'board': [],
            'street': STREET_PREFLOP,
            'street_name': STREET_NAMES[STREET_PREFLOP],
            'street_bets': street_bets,
            'total_bets': total_bets,
            'folded': [False] * n,
            'all_in': all_in,
            'acted_this_round': [False] * n,
            'current_high_bet': max(sb_amt, bb_amt),
            'min_raise_diff': CONFIG_BB_AMOUNT,
            'last_aggressor': bb_seat,
            'current_actor': actor,
            'raise_count': 0,
            'hand_ended': False,
            'winners': [],
            'player_last_action': [''] * n,
            'street_action_history': {}
        }

        self.hand['player_last_action'][sb_seat] = f"Posts SB {sb_amt}"
        self.hand['player_last_action'][bb_seat] = f"Posts BB {bb_amt}"
        self.logs.append(f"=== Hand #{self.hand_number} Dealt ({n}-Max) ===")
        self.run_engine()

    def run_engine(self):
        h = self.hand
        if not h or h['hand_ended']: return
        n = self.num_players

        while True:
            live = [i for i in range(n) if not h['folded'][i]]
            if len(live) <= 1:
                self.resolve_fold_win(live[0] if live else 0)
                return

            uncommitted = [i for i in range(n) if not h['folded'][i] and not h['all_in'][i]]
            if len(uncommitted) == 0:
                self.advance_street_or_showdown()
                if h['hand_ended']: return
                continue

            if len(uncommitted) == 1:
                lone = uncommitted[0]
                if h['street_bets'][lone] == h['current_high_bet'] and (h['acted_this_round'][lone] or h['street'] > 0 or h['current_high_bet'] > CONFIG_BB_AMOUNT):
                    self.advance_street_or_showdown()
                    if h['hand_ended']: return
                    continue

            settled = True
            for i in range(n):
                if not h['folded'][i] and not h['all_in'][i]:
                    if not h['acted_this_round'][i] or h['street_bets'][i] < h['current_high_bet']:
                        settled = False
                        break
            if settled:
                self.advance_street_or_showdown()
                if h['hand_ended']: return
                continue

            cur = h['current_actor']
            if h['folded'][cur] or h['all_in'][cur]:
                h['current_actor'] = (cur + 1) % n
                continue

            if cur == self.human_seat: return

            self.bot_step(cur)
            h['current_actor'] = (cur + 1) % n

    def bot_step(self, seat: int):
        h = self.hand
        bot = self.bots[seat - 1]
        n = self.num_players

        cur_pot = sum(h['total_bets'])
        to_call = max(0, h['current_high_bet'] - h['street_bets'][seat])
        min_raise = h['current_high_bet'] + max(h['min_raise_diff'], CONFIG_BB_AMOUNT)
        pos_name = get_position_name(seat, self.button, n)
        live_indices = [i for i in range(n) if not h['folded'][i]]
        is_ip = (seat == max(live_indices, key=lambda x: (x - (self.button + 1)) % n))

        texture = analyze_board_texture(h['board'])
        blockers = analyze_blockers(h['hole_cards'][seat], h['board'])
        bucket = categorize_hand_bucket(h['hole_cards'][seat], h['board'])

        eff_stack = self.stacks[seat]
        streets_left = max(1, 4 - h['street'])
        geom_size = compute_geometric_size(cur_pot, eff_stack, streets_left) + h['street_bets'][seat]

        sizes = ContinuousSizing(
            pot=cur_pot,
            effective_stack=eff_stack,
            current_high_bet=h['current_high_bet'],
            player_street_bet=h['street_bets'][seat],
            min_raise_amount=min_raise,
            geometric_stack_off=geom_size
        )

        can = hand_to_canonical(h['hole_cards'][seat][0], h['hole_cards'][seat][1])
        can_idx = HAND_TO_IDX_169.get(can, 0)
        facing_bet_fraction = float(to_call) / max(1.0, float(cur_pot))

        ctx = GameContext(
            seat=seat, position_name=pos_name, is_in_position=is_ip,
            hole_cards=h['hole_cards'][seat], board=h['board'],
            street=h['street'], street_name=h['street_name'],
            pot=cur_pot, to_call=to_call,
            pot_odds=to_call / (cur_pot + to_call) if (cur_pot + to_call) > 0 else 0.0,
            alpha=to_call / (cur_pot + 2 * to_call) if (cur_pot + 2 * to_call) > 0 else 0.33,
            mdf=cur_pot / (cur_pot + to_call) if (cur_pot + to_call) > 0 else 1.0,
            spr=self.stacks[seat] / float(cur_pot) if cur_pot > 0 else 99.0,
            num_active_players=len(live_indices), preflop_pot_type=POT_TYPE_SRP,
            hero_role=ROLE_RFI_AGGR if h['last_aggressor'] == seat else ROLE_CALLER_IP,
            facing_action=STATE_CHECKED_TO if to_call == 0 else STATE_FACING_BET,
            texture=texture, blockers=blockers, bucket=bucket, sizes=sizes,
            canonical_hand=can, canonical_idx=can_idx,
            previous_street_action=LINE_NONE,
            facing_bet_fraction=facing_bet_fraction,
            street_action_history=h.get('street_action_history', {})
        )

        action = bot.act(ctx)
        self.apply_action(seat, action.action_type, action.amount)

    def apply_action(self, seat: int, act_type: int, target_amount: int = 0):
        h = self.hand
        name = self.player_names[seat]
        to_call = max(0, h['current_high_bet'] - h['street_bets'][seat])
        min_raise = h['current_high_bet'] + max(h['min_raise_diff'], CONFIG_BB_AMOUNT)
        h['acted_this_round'][seat] = True

        if act_type == ACTION_CHECK or (act_type == 0 and to_call == 0):
            h['player_last_action'][seat] = "Checks"
            self.logs.append(f"{name} checks.")
        elif act_type == 0:
            h['folded'][seat] = True
            h['player_last_action'][seat] = "Folds"
            self.logs.append(f"{name} folds.")
        elif act_type == 2:
            cost = min(to_call, self.stacks[seat])
            self.stacks[seat] -= cost; h['street_bets'][seat] += cost; h['total_bets'][seat] += cost
            if self.stacks[seat] == 0: h['all_in'][seat] = True
            desc = "Checks" if cost == 0 else f"Calls {cost:,}"
            h['player_last_action'][seat] = desc
            self.logs.append(f"{name} {desc.lower()}.")
        elif act_type == 3:
            target = max(target_amount, min_raise)
            needed = target - h['street_bets'][seat]
            if needed >= self.stacks[seat]:
                amt = self.stacks[seat]; self.stacks[seat] = 0; h['all_in'][seat] = True
                new_bet = h['street_bets'][seat] + amt
                diff = new_bet - h['current_high_bet']
                if diff > h['min_raise_diff']: h['min_raise_diff'] = diff
                h['current_high_bet'] = new_bet; h['street_bets'][seat] = new_bet; h['total_bets'][seat] += amt
                h['last_aggressor'] = seat; h['raise_count'] += 1
                h['player_last_action'][seat] = f"All-in {new_bet:,}"
                self.logs.append(f"{name} goes All-in for {new_bet:,} chips!")
            else:
                self.stacks[seat] -= needed
                new_bet = h['street_bets'][seat] + needed
                diff = new_bet - h['current_high_bet']
                if diff > h['min_raise_diff']: h['min_raise_diff'] = diff
                h['current_high_bet'] = new_bet; h['street_bets'][seat] = new_bet; h['total_bets'][seat] += needed
                h['last_aggressor'] = seat; h['raise_count'] += 1
                verb = "Bets" if to_call == 0 else "Raises to"
                h['player_last_action'][seat] = f"{verb} {new_bet:,}"
                self.logs.append(f"{name} {verb.lower()} {new_bet:,}.")

    def advance_street_or_showdown(self):
        h = self.hand
        if h['street'] == STREET_RIVER:
            self.resolve_showdown()
            return

        h['street'] += 1
        h['street_name'] = STREET_NAMES[h['street']]
        n = self.num_players

        if h['street'] == STREET_FLOP:
            h['board'].extend(h['deck'][h['deck_idx']:h['deck_idx']+3]); h['deck_idx'] += 3
            self.logs.append(f"*** FLOP: [{' '.join([card_to_str(c) for c in h['board']])}] ***")
        elif h['street'] in [STREET_TURN, STREET_RIVER]:
            c = h['deck'][h['deck_idx']]; h['deck_idx'] += 1
            h['board'].append(c)
            st_name = "TURN" if h['street'] == STREET_TURN else "RIVER"
            self.logs.append(f"*** {st_name}: [{card_to_str(c)}] (Board: {' '.join([card_to_str(x) for x in h['board']])}) ***")

        h['street_bets'] = [0] * n; h['current_high_bet'] = 0; h['min_raise_diff'] = CONFIG_BB_AMOUNT
        h['acted_this_round'] = [False] * n; h['raise_count'] = 0

        start = (self.button + 1) % n
        while h['folded'][start] or h['all_in'][start]:
            start = (start + 1) % n
            if start == (self.button + 1) % n: break
        h['current_actor'] = start

    def resolve_fold_win(self, winner_seat: int):
        h = self.hand; h['hand_ended'] = True
        refunds, adj_bets = refund_uncalled_bets(h['total_bets'], h['folded'])
        for i in range(self.num_players): self.stacks[i] += refunds[i]
        pot = sum(adj_bets); self.stacks[winner_seat] += pot
        winner_name = self.player_names[winner_seat]
        self.logs.append(f"--- {winner_name} wins pot of {pot:,} chips (Everyone folded) ---")
        h['winners'] = [{'seat': winner_seat, 'name': winner_name, 'amount': pot, 'desc': 'Uncontested'}]

    def resolve_showdown(self):
        h = self.hand; h['hand_ended'] = True
        n = self.num_players
        while len(h['board']) < 5:
            h['board'].append(h['deck'][h['deck_idx']]); h['deck_idx'] += 1

        refunds, adj_bets = refund_uncalled_bets(h['total_bets'], h['folded'])
        for i in range(n): self.stacks[i] += refunds[i]

        pots = calculate_side_pots(adj_bets, h['folded'])
        scores = [evaluate_7card_direct(h['hole_cards'][i] + h['board']) if not h['folded'][i] else -1 for i in range(n)]
        payouts = resolve_pots_and_payouts(pots, scores, self.button, n)

        h['winners'] = []
        for i in range(n):
            self.stacks[i] += payouts[i]
            if payouts[i] > 0 and not h['folded'][i]:
                cat = scores[i] // (10**10)
                names = ["High Card", "Pair", "Two Pair", "Three of a Kind", "Straight", "Flush", "Full House", "Four of a Kind", "Straight Flush"]
                desc = names[cat] if 0 <= cat < len(names) else "Showdown Winner"
                h['winners'].append({'seat': i, 'name': self.player_names[i], 'amount': payouts[i], 'desc': desc})
                self.logs.append(f"--- {self.player_names[i]} wins {payouts[i]:,} chips with {desc}! ---")

GLOBAL_SESSION: Optional[InteractiveSession] = None

def get_session_state_dict(sess: InteractiveSession) -> Dict[str, Any]:
    h = sess.hand
    n = sess.num_players
    players_data = []

    for i in range(n):
        show = (i == sess.human_seat) or (h['hand_ended'] and not h['folded'][i])
        hole = h['hole_cards'][i] if show else [-1, -1]
        players_data.append({
            'seat': i, 'name': sess.player_names[i], 'stack': sess.stacks[i],
            'street_bet': h['street_bets'][i], 'total_bet': h['total_bets'][i],
            'folded': h['folded'][i], 'all_in': h['all_in'][i],
            'is_button': (i == sess.button),
            'is_actor': (i == h['current_actor'] and not h['hand_ended']),
            'last_action': h['player_last_action'][i],
            'cards': [card_to_str(c) for c in hole]
        })

    cur_pot = sum(h['total_bets'])
    to_call = max(0, h['current_high_bet'] - h['street_bets'][sess.human_seat])
    min_raise = h['current_high_bet'] + max(h['min_raise_diff'], CONFIG_BB_AMOUNT)
    max_raise = sess.stacks[sess.human_seat] + h['street_bets'][sess.human_seat]
    bucket = categorize_hand_bucket(h['hole_cards'][sess.human_seat], h['board'])

    return {
        'num_players': n, 'hand_number': sess.hand_number, 'pot': cur_pot,
        'current_high_bet': h['current_high_bet'], 'board': [card_to_str(c) for c in h['board']],
        'is_hero_turn': (h['current_actor'] == sess.human_seat and not h['hand_ended'] and not h['folded'][sess.human_seat] and not h['all_in'][sess.human_seat]),
        'hand_ended': h['hand_ended'], 'winners': h['winners'], 'players': players_data,
        'hero': {
            'seat': sess.human_seat, 'stack': sess.stacks[sess.human_seat], 'to_call': to_call,
            'can_check': (to_call == 0), 'min_raise': min(min_raise, max_raise),
            'max_raise': max_raise, 'can_raise': (sess.stacks[sess.human_seat] > to_call and not h['all_in'][sess.human_seat]),
            'rank_score': round(bucket.rank_score, 2), 'hand_desc': bucket.category_name,
            'pot_odds': round((to_call / (cur_pot + to_call) * 100) if (cur_pot + to_call) > 0 else 0, 1),
            'spr': round((sess.stacks[sess.human_seat] / float(cur_pot)) if cur_pot > 0 else 99.9, 1)
        },
        'logs': sess.logs[-35:]
    }

class WebArenaHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args): pass

    def do_GET(self):
        global GLOBAL_SESSION
        if self.path in ["/", "/index.html"]:
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
            self.wfile.write(HTML_INDEX.encode('utf-8'))
        elif self.path == "/api/state":
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(json.dumps(get_session_state_dict(GLOBAL_SESSION)).encode('utf-8'))
        else:
            self.send_response(404); self.end_headers()

    def do_POST(self):
        global GLOBAL_SESSION
        length = int(self.headers.get('Content-Length', 0))
        data = json.loads(self.rfile.read(length).decode('utf-8')) if length > 0 else {}

        if self.path == "/api/action":
            GLOBAL_SESSION.apply_action(0, data.get('action', ACTION_CHECK), data.get('amount', 0))
            GLOBAL_SESSION.hand['current_actor'] = (GLOBAL_SESSION.hand['current_actor'] + 1) % GLOBAL_SESSION.num_players
            GLOBAL_SESSION.run_engine()
        elif self.path == "/api/next_hand":
            GLOBAL_SESSION.start_new_hand()
        elif self.path == "/api/set_table_size":
            GLOBAL_SESSION.set_table_size(data.get('size', 6))

        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(json.dumps(get_session_state_dict(GLOBAL_SESSION)).encode('utf-8'))

def start_web_server(port: int = 8080):
    global GLOBAL_SESSION
    GLOBAL_SESSION = InteractiveSession(num_players=6)

    class ReusableHTTPServer(HTTPServer): allow_reuse_address = True
    try:
        httpd = ReusableHTTPServer(("0.0.0.0", port), WebArenaHandler)
    except OSError:
        port = 8888
        httpd = ReusableHTTPServer(("0.0.0.0", port), WebArenaHandler)

    url = f"http://localhost:{port}"
    print(f"\nPro Arena Web UI online at: {url}\nPress Ctrl+C to stop.")
    try: webbrowser.open(url)
    except Exception: pass
    try: httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        httpd.server_close()
