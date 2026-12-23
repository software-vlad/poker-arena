# Poker Arena

A complete poker bot engine: full Texas Hold'em logic, a genetic algorithm that optimizes bot strategies, an LLM-powered opponent, an OpenCV table parser, and a local web server to watch bots play. DISCLAIMER: not for anything, not responsible, no illegal use.

## Features

- **Texas Hold'em engine** — full hand evaluation, betting, position, pot odds (see `poker_logic.py`, `constants.py`)
- **Genetic optimizer** — evolves bot parameters against a fitness function (`optimizer.py`, `strategy_helpers.py`)
- **LLM poker engine** — an LLM-driven opponent (`llm_poker_engine.py`, `live_run_poker_bot_llm.py`)
- **OpenCV table parser** — reads poker tables from video/images (`poker_parser.py`)
- **Web server** — serves and runs bot matches locally (`web_server.py`, `poker_bot_api.py`)
- **Live runner** — headless batch runs (`live_run_poker_bot.py`, `poker_arena.py`)
- **Strategies** — pluggable strategy modules (`strategies/`)

## Quick start

```bash
pip install -r requirements.txt  # if present; otherwise stdlib + opencv-python
python poker_arena.py          # run the arena
python web_server.py           # local web UI (port 6236)
```

## Project layout

```
poker_logic.py       # hand evaluation / rules
constants.py         # game constants
strategy_helpers.py  # shared strategy utilities
strategies/          # strategy modules
optimizer.py         # genetic optimizer
llm_poker_engine.py  # LLM opponent
poker_parser.py      # OpenCV table parsing
web_server.py        # local web server
poker_bot_api.py     # bot API
```

## Testing / verification

Run `python poker_arena.py` for a live match, or `python web_server.py` and open the local dashboard on port 6236.

## Keywords

`poker`, `texas-holdem`, `game-engine`, `python`, `computer-vision`, `genetic-algorithms`, `llm`, `automation`

## License

MIT. See LICENSE. DISCLAIMER: not for anything, not responsible, no illegal use.
