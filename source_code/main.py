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
    parser.add_argument(
        "--ai-first",
        action="store_true",
        default=False,
        help="AI plays X and moves first; human plays O.",
    )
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
        run_console(args.agent, args.depth, args.board_size, ai_first=args.ai_first)
        return

    from source_code.ui.app import run_app

    run_app(agent_key=args.agent, depth=args.depth, board_size=args.board_size, ai_first=args.ai_first)


def run_console(agent_key: str, depth: int, board_size: int, ai_first: bool = False) -> None:
    # Phương án B: quân đi trước luôn là X
    ai_piece = PLAYER_X if ai_first else PLAYER_O
    human_piece = PLAYER_O if ai_first else PLAYER_X

    game = GameManager(board_size, board_size)
    ai = AgentRegistry.create(agent_key, ai_piece, depth)

    if ai_first:
        print(f"Caro console mode. AI goes first (X). You are O. Enter moves as: row col")
    else:
        print(f"Caro console mode. You are X. Enter moves as: row col")

    while not game.game_over:
        print()
        print(game.board)
        if game.current_piece == human_piece:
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
                f"{ai.display_name} ({ai_piece}) plays {move}, score={info['score']}, "
                f"states={info['states_explored']}, time={info['elapsed_time']:.3f}s"
            )

    print()
    print(game.board)
    if game.winner:
        winner_label = "AI" if game.winner == ai_piece else "You"
        print(f"Winner: {game.winner} ({winner_label})")
    else:
        print("Draw.")


if __name__ == "__main__":
    main()

