# Caro AI

Caro 4-in-a-row on a configurable board, with pluggable AI agents, Pygame UI,
console modes, AI-vs-AI tournaments, and benchmark tooling.

- Core board, rules, game manager, undo/reset, and win-line detection.
- Heuristic evaluation for 4-in-a-row patterns such as open-3, blocked-3,
  open-2, blocked-2, and defensive threat weighting.
- Minimax and Alpha-Beta agents with move, score, explored-state, and timing metrics.
- Candidate move policy that keeps tactical win/block moves before beam trimming.
- Difficulty presets (`easy`, `normal`, `hard`) controlling depth, beam size,
  move ordering, transposition table use, and Alpha-Beta time limits.
- Alpha-Beta support for pruning, iterative deepening, transposition table,
  and Zobrist hashing.
- Pygame UI with human-vs-AI, human-vs-human, AI-vs-AI, difficulty control,
  undo, tournament controls, and sidebar stats.
- Console modes for human-vs-AI, human-vs-human, AI-vs-AI single games,
  and multi-game tournaments.
- Benchmark CLI across fixed board states and search depths.

## Setup

Python 3.12 or 3.13 is required.

With pip:

```bash
python3 -m pip install -r requirements.txt
```

With uv:

```bash
uv sync
```

## Modes

### GUI (default)

```bash
python3 main.py
python3 main.py --ai-first
python3 main.py --human-vs-human
python3 main.py --agent minimax --difficulty easy
python3 main.py --agent alphabeta --difficulty hard --board-size 15
python3 main.py --agent alphabeta --depth 5 --time-budget 0
```

Notes:

- Default GUI mode is Human (X) vs AI (O).
- `--ai-first` makes the AI play X and move first.
- `--human-vs-human` starts the GUI without an AI player.
- `--difficulty` chooses `easy`, `normal`, or `hard`.
- `--depth` overrides the preset maximum depth.
- `--time-budget 0` disables Alpha-Beta iterative deepening and uses fixed-depth search.

Sidebar controls:

- **Mode** cycles through Human vs AI, Human vs Human, and AI vs AI.
- **Human First / AI First** toggles who moves first in Human vs AI.
- **Agent** cycles between `minimax` and `alphabeta`.
- **Difficulty** cycles between `easy`, `normal`, and `hard`.
- **New Game**, **Undo**, and **Exit** control the current game.
- In AI vs AI mode, the sidebar also selects X/O agents, number of games,
  and starts a tournament.

### Console - Human vs AI

```bash
python3 main.py --console
python3 main.py --console --ai-first
python3 main.py --console --agent minimax --difficulty normal
python3 main.py --console --agent alphabeta --depth 4 --time-budget 0
```

Enter moves as `row col` with zero-based coordinates. After each AI move,
the console prints the selected move, score, explored states, and elapsed time.

### Console - Human vs Human

```bash
python3 main.py --console --human-vs-human
python3 main.py --console --human-vs-human --board-size 9
```

X always moves first.

### Auto-play - AI vs AI

Single game:

```bash
python3 main.py --auto-play
python3 main.py --auto-play --agent1 alphabeta --agent2 minimax
python3 main.py --auto-play --depth 3 --board-size 9 --time-budget 0
python3 main.py --auto-play --depth1 2 --depth2 4
```

Tournament:

```bash
python3 main.py --auto-play --num-games 4
python3 main.py --auto-play --num-games 10 --difficulty easy --board-size 9
```

For multi-game tournaments, agents alternate X/O roles by game. For 3 or fewer
games, the console prints each move. Larger tournaments print a compact summary.

Example summary:

```text
Auto-play: Minimax(depth=4) vs Alpha-Beta(depth=4)
Difficulty: Normal
Board: 15x15  |  Win: 4-in-a-row  |  Games: 4

═════════════════════════════════════════════════════════════════
TOURNAMENT SUMMARY
═════════════════════════════════════════════════════════════════
  Minimax              wins:   2  |  avg states:    1,165  |  avg time: 0.098s
  Alpha-Beta           wins:   2  |  avg states:      344  |  avg time: 0.038s
  Draws                       0
═════════════════════════════════════════════════════════════════
```

### Benchmark - Fixed Board States

```bash
python3 main.py --benchmark
python3 main.py --benchmark --depth 3
python3 main.py --benchmark --depth 3 --board-size 9 --time-budget 0
python3 main.py --benchmark --depth 4 --csv benchmark_results/results.csv
```

Benchmark mode runs both agents on predefined board states:

- `early_center`
- `mid_board`
- `ai_wins_now`
- `must_block`
- `both_attack`
- `dense_local`

For each state/depth/agent combination it prints:

- selected move
- evaluation score
- explored states
- elapsed time in milliseconds
- a short observation about the test state

By default, `alphabeta` uses the selected difficulty preset's time limit.
Use `--time-budget 0` when you want a fixed-depth comparison against Minimax.

## Agents

| Agent | Description |
|---|---|
| `minimax` | Minimax over candidate moves, using the shared heuristic and difficulty beam limits. |
| `alphabeta` | Alpha-Beta pruning with candidate moves, optional iterative deepening, transposition table, Zobrist hashing, and TT-assisted move ordering. |

Both agents return this dictionary from `get_move()`:

```python
{
    "move": (row, col),
    "score": score,
    "states_explored": count,
    "elapsed_time": seconds,
    "agent_name": "minimax" | "alphabeta",
    "display_name": "...",
}
```

## Difficulty Presets

Defined in `source_code/config/difficulty.py`:

| Difficulty | Max depth | Time limit | Beam by phase | TT | Move ordering |
|---|---:|---:|---|---|---|
| `easy` | 2 | 0.3s | opening 6, midgame 10, endgame 8 | off | off |
| `normal` | 4 | 1.5s | opening 10, midgame 18, endgame 14 | on | on |
| `hard` | 6 | 4.0s | opening 14, midgame 30, endgame 22 | on | on |

`--depth` overrides the preset depth. `--time-budget` overrides the preset
Alpha-Beta time limit. A value of `0` disables iterative deepening.

## Key Settings

Defined in `source_code/config/settings.py`:

| Setting | Default | Description |
|---|---:|---|
| `BOARD_ROWS` / `BOARD_COLS` | 15 / 15 | Default board size. |
| `WIN_LENGTH` | 4 | Number of consecutive pieces needed to win. |
| `MIN_BOARD_SIZE` | 9 | Minimum accepted board size. |
| `ADJACENT_RADIUS` | 1 | Radius around existing pieces used for candidate generation. |
| `MAX_CANDIDATES` | 12 | Fallback candidate cap when no difficulty beam is supplied. |
| `TIME_BUDGET` | 5.0 | Default Alpha-Beta time budget when no difficulty preset is passed. |
| `CELL_SIZE` | 42 | Pygame board cell size in pixels. |

## Project Layout

```text
source_code/
  agents/       BaseAgent, Minimax, Alpha-Beta, registry, candidate policy
  benchmark/    predefined states, runner, table/CSV report
  config/       board/UI settings and difficulty presets
  core/         board, rules, GameManager
  evaluation/   heuristic, pattern constants, transposition table, Zobrist hash
  ui/           Pygame app, renderer, controls
tests/          pytest suite for rules, game flow, agents, difficulty, transposition
```

## Tests

With uv:

```bash
uv run pytest tests/ -v
```

With pytest installed directly:

```bash
python3 -m pytest tests/ -v
```
