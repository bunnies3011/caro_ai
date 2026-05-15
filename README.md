# Caro AI

Caro 4-in-a-row on a configurable board, with pluggable AI agents. Phase A includes:

- Core 15x15 board/rules/game manager.
- Heuristic evaluation for 4-in-a-row patterns.
- Minimax and Alpha-Beta agents with metrics.
- Pygame UI with human-vs-AI play, depth control, undo, and sidebar stats.
- Benchmark CLI across fixed board states and search depths.

## Run

Use Python 3.12 or 3.13, then install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Start the Pygame UI:

```bash
python3 main.py
```

Play in the terminal:

```bash
python3 main.py --console --agent alphabeta --depth 3
```

Run benchmarks for depths 1 through 3:

```bash
python3 main.py --benchmark --depth 3
```

Export benchmark results:

```bash
python3 main.py --benchmark --depth 3 --csv benchmark_results/phase_a.csv
```

## Agents

Available agents:

- `minimax`: full minimax search over adjacent candidate moves.
- `alphabeta`: same evaluation and depth, with alpha-beta pruning and move ordering.

Both agents return `move`, `score`, `states_explored`, `elapsed_time`, and agent metadata from `get_move()`.

## Project Layout

```text
source_code/
  agents/       BaseAgent, Minimax, Alpha-Beta, registry
  benchmark/    predefined states, runner, table/CSV report
  config/       board and UI settings
  core/         board, rules, GameManager
  evaluation/   pattern constants and heuristic
  ui/           Pygame app, renderer, controls
```

Phase B is intentionally not implemented yet; the architecture leaves room for an MCTS + neural-network agent without changing core game logic.
