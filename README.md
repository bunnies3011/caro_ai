# Caro AI

Caro 4-in-a-row on a configurable board, with pluggable AI agents.

- Core 15×15 board / rules / game manager.
- Heuristic evaluation for 4-in-a-row patterns (open-3, blocked-3, gap patterns).
- Minimax and Alpha-Beta agents with metrics.
- Critical-move detection — win/block moves are never pruned by the candidate cap.
- Pygame UI with human-vs-AI, AI-vs-AI, depth control, undo, and sidebar stats.
- Console modes: human-vs-AI, AI-vs-AI single game, and multi-game tournament.
- Benchmark CLI across fixed board states and search depths.

## Setup

Python 3.12 or 3.13:

```bash
python3 -m pip install -r requirements.txt
```

## Modes

### GUI (default)

```bash
python3 main.py                                  # Human (X) vs AI (O)
python3 main.py --ai-first                       # AI (X) vs Human (O)
python3 main.py --agent minimax --depth 3        # choose agent and depth
```

Sidebar buttons:
- **Mode: Human vs AI ✓ / AI vs AI ✓** — toggle AI-vs-AI mode (auto-resets game)
- **Human First ✓ / AI First ✓** — toggle who goes first (auto-resets game)
- **Agent** — cycle between minimax and alphabeta
- **- Depth / + Depth** — adjust search depth
- **New Game / Undo / Exit**

### Console — Human vs AI

```bash
python3 main.py --console                        # You are X (first)
python3 main.py --console --ai-first             # AI is X (first), you are O
python3 main.py --console --agent minimax --depth 3
```

Enter moves as `row col` (0-indexed). AI prints move, score, states, time after each turn.

### Auto-play — AI vs AI

Single game:

```bash
python3 main.py --auto-play                                          # Minimax(X) vs Alpha-Beta(O)
python3 main.py --auto-play --agent1 alphabeta --agent2 minimax     # swap roles
python3 main.py --auto-play --depth 3 --board-size 9
python3 main.py --auto-play --depth1 2 --depth2 4                   # different depths
```

Tournament (roles swap every game):

```bash
python3 main.py --auto-play --num-games 4                           # 4-game tournament
python3 main.py --auto-play --num-games 10 --depth 2 --board-size 9
```

Output includes per-move log (for ≤3 games) and a summary table:

```
═══════════════════════════════════════════════════════════════════
TOURNAMENT SUMMARY
═══════════════════════════════════════════════════════════════════
  Minimax              wins:   2  |  avg states:    1,165  |  avg time: 0.098s
  Alpha-Beta           wins:   2  |  avg states:      344  |  avg time: 0.038s
  Draws                       0
═══════════════════════════════════════════════════════════════════
```

### Benchmark — fixed board states

```bash
python3 main.py --benchmark                      # depths 1..4 (default)
python3 main.py --benchmark --depth 3            # depths 1..3
python3 main.py --benchmark --depth 4 --csv benchmark_results/phase_a.csv
```

Runs both agents on 6 predefined board states (early game, mid game, must-win, must-block, dual threats, dense cluster) and prints a comparison table of move, score, states explored, and time.

## Agents

| Agent | Description |
|---|---|
| `minimax` | Full minimax search over candidate moves |
| `alphabeta` | Same evaluation + depth, with alpha-beta pruning |

Both return `move`, `score`, `states_explored`, `elapsed_time`, and `agent_name` from `get_move()`.

Key settings in `source_code/config/settings.py`:

| Setting | Default | Description |
|---|---|---|
| `ADJACENT_RADIUS` | 1 | Spatial radius for candidate generation |
| `MAX_CANDIDATES` | 12 | Max candidates per node (0 = no limit) |
| `DEFAULT_DEPTH` | 4 | Search depth |
| `WIN_LENGTH` | 4 | Pieces in a row to win |

## Project Layout

```text
source_code/
  agents/       BaseAgent, Minimax, Alpha-Beta, registry
  benchmark/    predefined states, runner, table/CSV report
  config/       board and UI settings
  core/         board, rules (including get_critical_moves), GameManager
  evaluation/   pattern constants and heuristic
  ui/           Pygame app, renderer, controls
tests/          pytest suite (58 tests)
```

## Tests

```bash
uv run pytest tests/ -v
```
