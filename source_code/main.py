from __future__ import annotations

import argparse

from source_code.agents.registry import AgentRegistry
from source_code.benchmark.runner import run_benchmark
from source_code.config.settings import DEFAULT_DEPTH, MIN_BOARD_SIZE, PLAYER_O, PLAYER_X
from source_code.core.game import GameManager


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Caro 4-in-a-row with pluggable AI agents.")
    parser.add_argument("--console", action="store_true", help="Run a terminal human-vs-AI game.")
    parser.add_argument("--benchmark", action="store_true", help="Run benchmark states for Phase A agents.")
    parser.add_argument("--agent", default="alphabeta", choices=AgentRegistry.available())
    parser.add_argument("--depth", type=int, default=DEFAULT_DEPTH)
    parser.add_argument("--board-size", type=int, default=15)
    parser.add_argument("--csv", help="Export benchmark results to CSV.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.board_size < MIN_BOARD_SIZE:
        raise SystemExit(f"--board-size must be at least {MIN_BOARD_SIZE}")
    if args.depth < 1:
        raise SystemExit("--depth must be at least 1")

    if args.benchmark:
        run_benchmark(board_size=args.board_size, depths=list(range(1, args.depth + 1)), csv_path=args.csv)
        return
    if args.console:
        run_console(args.agent, args.depth, args.board_size)
        return

    from source_code.ui.app import run_app

    run_app(agent_key=args.agent, depth=args.depth, board_size=args.board_size)


def run_console(agent_key: str, depth: int, board_size: int) -> None:
    game = GameManager(board_size, board_size)
    ai = AgentRegistry.create(agent_key, PLAYER_O, depth)
    print("Caro console mode. You are X. Enter moves as: row col")

    while not game.game_over:
        print()
        print(game.board)
        if game.current_piece == PLAYER_X:
            raw = input("Your move> ").strip()
            try:
                row_text, col_text = raw.split()
                row, col = int(row_text), int(col_text)
            except ValueError:
                print("Invalid input. Use: row col")
                continue
            if not game.make_move(row, col):
                print("Invalid move.")
        else:
            info = ai.get_move(game.board)
            move = info["move"]
            if move is None:
                break
            game.make_move(move[0], move[1])
            print(
                f"{ai.display_name} plays {move}, score={info['score']}, "
                f"states={info['states_explored']}, time={info['elapsed_time']:.3f}s"
            )

    print()
    print(game.board)
    if game.winner:
        print(f"Winner: {game.winner}")
    else:
        print("Draw.")


if __name__ == "__main__":
    main()

