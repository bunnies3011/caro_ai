from __future__ import annotations

import argparse

from source_code.agents.registry import AgentRegistry
from source_code.benchmark.runner import run_benchmark
from source_code.config.difficulty import DEFAULT_DIFFICULTY, difficulty_choices, get_difficulty
from source_code.config.settings import MIN_BOARD_SIZE, PLAYER_O, PLAYER_X
from source_code.core.game import GameManager


def build_parser() -> argparse.ArgumentParser:
    available = AgentRegistry.available()
    parser = argparse.ArgumentParser(description="Caro 4-in-a-row with pluggable AI agents.")
    parser.add_argument("--console", action="store_true", help="Run a terminal human-vs-AI game.")
    parser.add_argument("--human-vs-human", action="store_true", help="Run a human-vs-human game.")
    parser.add_argument("--auto-play", action="store_true", help="AI vs AI: two agents play a full game (or tournament with --num-games).")
    parser.add_argument("--num-games", type=int, default=1, help="Number of games in auto-play tournament. Roles swap every 2 games.")
    parser.add_argument("--benchmark", action="store_true", help="Run benchmark states for Phase A agents.")
    parser.add_argument("--agent", default="alphabeta", choices=available, help="Agent for human-vs-AI mode.")
    parser.add_argument("--agent1", default="minimax", choices=available, help="Agent for X in auto-play mode.")
    parser.add_argument("--agent2", default="alphabeta", choices=available, help="Agent for O in auto-play mode.")
    parser.add_argument("--difficulty", default=DEFAULT_DIFFICULTY, choices=difficulty_choices(), help="AI difficulty preset.")
    parser.add_argument("--depth", type=int, default=None, help="Search depth override.")
    parser.add_argument("--depth1", type=int, default=None, help="Depth override for agent1 in auto-play.")
    parser.add_argument("--depth2", type=int, default=None, help="Depth override for agent2 in auto-play.")
    parser.add_argument("--time-budget", type=float, default=None, help="Time budget in seconds for iterative deepening (0 = disabled).")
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
    if args.depth is not None and args.depth < 1:
        raise SystemExit("--depth must be at least 1")

    difficulty = get_difficulty(args.difficulty)
    depth = args.depth if args.depth is not None else difficulty.max_depth

    if args.benchmark:
        run_benchmark(
            board_size=args.board_size,
            depths=list(range(1, depth + 1)),
            csv_path=args.csv,
            difficulty=difficulty.name,
            time_budget=args.time_budget,
        )
        return
    if args.auto_play:
        depth1 = args.depth1 if args.depth1 is not None else depth
        depth2 = args.depth2 if args.depth2 is not None else depth
        run_auto_play(
            args.agent1,
            args.agent2,
            depth1,
            depth2,
            args.board_size,
            num_games=args.num_games,
            time_budget=args.time_budget,
            difficulty=difficulty.name,
        )
        return
    if args.console:
        if args.human_vs_human:
            run_human_console(args.board_size)
            return
        run_console(
            args.agent,
            depth,
            args.board_size,
            ai_first=args.ai_first,
            time_budget=args.time_budget,
            difficulty=difficulty.name,
        )
        return

    from source_code.ui.app import run_app

    run_app(
        agent_key=args.agent,
        depth=depth,
        board_size=args.board_size,
        ai_first=args.ai_first,
        time_budget=args.time_budget,
        human_vs_human=args.human_vs_human,
        difficulty=difficulty.name,
    )


def run_console(
    agent_key: str,
    depth: int,
    board_size: int,
    ai_first: bool = False,
    time_budget: float | None = None,
    difficulty: str | None = None,
) -> None:
    # Phương án B: quân đi trước luôn là X
    ai_piece = PLAYER_X if ai_first else PLAYER_O
    human_piece = PLAYER_O if ai_first else PLAYER_X

    game = GameManager(board_size, board_size)
    ai = AgentRegistry.create(agent_key, ai_piece, depth, time_budget=time_budget, difficulty=difficulty)

    if ai_first:
        print(f"Caro console mode. AI goes first (X). You are O. Enter moves as: row col")
    else:
        print(f"Caro console mode. You are X. Enter moves as: row col")
    if difficulty:
        print(f"Difficulty: {get_difficulty(difficulty).label}")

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


def run_human_console(board_size: int) -> None:
    game = GameManager(board_size, board_size)
    print("Caro console mode. Human vs Human. X goes first. Enter moves as: row col")

    while not game.game_over:
        print()
        print(game.board)
        raw = input(f"{game.current_piece} move> ").strip()
        try:
            row_text, col_text = raw.split()
            row, col = int(row_text), int(col_text)
        except ValueError:
            print("Invalid input. Use: row col")
            continue
        if not game.make_move(row, col):
            print("Invalid move.")

    print()
    print(game.board)
    if game.winner:
        print(f"Winner: {game.winner}")
    else:
        print("Draw.")


def _play_one_game(
    agent_x_key: str,
    agent_o_key: str,
    depth_x: int,
    depth_o: int,
    board_size: int,
    verbose: bool = True,
    game_num: int = 1,
    time_budget: float | None = None,
    difficulty: str | None = None,
) -> dict[str, object]:
    """Play one full game. Returns result dict with winner, states, time."""
    game = GameManager(board_size, board_size)
    agents = {
        PLAYER_X: AgentRegistry.create(agent_x_key, PLAYER_X, depth_x, time_budget=time_budget, difficulty=difficulty),
        PLAYER_O: AgentRegistry.create(agent_o_key, PLAYER_O, depth_o, time_budget=time_budget, difficulty=difficulty),
    }
    labels = {
        PLAYER_X: f"{agents[PLAYER_X].display_name}(X,d={depth_x})",
        PLAYER_O: f"{agents[PLAYER_O].display_name}(O,d={depth_o})",
    }
    totals: dict[str, dict[str, float]] = {
        PLAYER_X: {"states": 0.0, "time": 0.0, "moves": 0.0},
        PLAYER_O: {"states": 0.0, "time": 0.0, "moves": 0.0},
    }

    if verbose:
        print(f"\nGame {game_num}: {labels[PLAYER_X]} vs {labels[PLAYER_O]}")
        print("─" * 65)

    move_num = 0
    while not game.game_over:
        piece = game.current_piece
        agent = agents[piece]
        info = agent.get_move(game.board)
        move = info["move"]
        if move is None:
            break
        game.make_move(move[0], move[1])
        move_num += 1
        totals[piece]["states"] += info["states_explored"]
        totals[piece]["time"] += info["elapsed_time"]
        totals[piece]["moves"] += 1
        if verbose:
            print(
                f"  {move_num:3d} | {labels[piece]:22s} → {str(move):8s} "
                f"score={info['score']:>10}  states={info['states_explored']:>5}  "
                f"t={info['elapsed_time']:.3f}s"
            )

    if verbose:
        print()
        print(game.board)
        print()
        winner_label = labels.get(game.winner, "Draw") if game.winner else "Draw"
        print(f"  Result: {winner_label}")

    return {
        "winner": game.winner,          # PLAYER_X, PLAYER_O, or None
        "agent_x_key": agent_x_key,
        "agent_o_key": agent_o_key,
        "totals": totals,
        "labels": labels,
        "moves": move_num,
    }


def run_auto_play(
    agent1_key: str,
    agent2_key: str,
    depth1: int,
    depth2: int,
    board_size: int,
    num_games: int = 1,
    time_budget: float | None = None,
    difficulty: str | None = None,
) -> None:
    """Console AI vs AI. With num_games > 1, runs a tournament with role swapping."""
    agent1_name = AgentRegistry.create(agent1_key, PLAYER_X, depth1, time_budget=time_budget, difficulty=difficulty).display_name
    agent2_name = AgentRegistry.create(agent2_key, PLAYER_O, depth2, time_budget=time_budget, difficulty=difficulty).display_name

    print(f"Auto-play: {agent1_name}(depth={depth1}) vs {agent2_name}(depth={depth2})")
    if difficulty:
        print(f"Difficulty: {get_difficulty(difficulty).label}")
    print(f"Board: {board_size}x{board_size}  |  Win: 4-in-a-row  |  Games: {num_games}")

    # Track wins per agent key (not per piece, since roles swap)
    wins: dict[str, int] = {agent1_key: 0, agent2_key: 0, "draw": 0}
    total_states: dict[str, float] = {agent1_key: 0.0, agent2_key: 0.0}
    total_time: dict[str, float] = {agent1_key: 0.0, agent2_key: 0.0}

    verbose = num_games <= 3  # only print move-by-move for small tournaments

    for g in range(num_games):
        # Swap roles every game: even games → agent1=X, odd games → agent1=O
        if g % 2 == 0:
            ax_key, ao_key, dx, do_ = agent1_key, agent2_key, depth1, depth2
        else:
            ax_key, ao_key, dx, do_ = agent2_key, agent1_key, depth2, depth1

        result = _play_one_game(
            ax_key,
            ao_key,
            dx,
            do_,
            board_size,
            verbose=verbose,
            game_num=g + 1,
            time_budget=time_budget,
            difficulty=difficulty,
        )

        # Tally winner by agent key
        winner_piece = result["winner"]
        if winner_piece is None:
            wins["draw"] += 1
        elif winner_piece == PLAYER_X:
            wins[ax_key] += 1
            total_states[ax_key] += result["totals"][PLAYER_X]["states"]
            total_time[ax_key] += result["totals"][PLAYER_X]["time"]
        else:
            wins[ao_key] += 1
            total_states[ao_key] += result["totals"][PLAYER_O]["states"]
            total_time[ao_key] += result["totals"][PLAYER_O]["time"]

        if not verbose:
            winner_label = result["labels"].get(winner_piece, "Draw") if winner_piece else "Draw"
            print(f"  Game {g + 1:3d}: {winner_label}")

    # Summary
    print()
    print("═" * 65)
    print("TOURNAMENT SUMMARY")
    print("═" * 65)
    print(f"  {agent1_name:<20} wins: {wins[agent1_key]:>3}  |  avg states: {total_states[agent1_key] / max(wins[agent1_key], 1):>8,.0f}  |  avg time: {total_time[agent1_key] / max(wins[agent1_key], 1):.3f}s")
    print(f"  {agent2_name:<20} wins: {wins[agent2_key]:>3}  |  avg states: {total_states[agent2_key] / max(wins[agent2_key], 1):>8,.0f}  |  avg time: {total_time[agent2_key] / max(wins[agent2_key], 1):.3f}s")
    print(f"  {'Draws':<20}      {wins['draw']:>3}")
    print("═" * 65)


if __name__ == "__main__":
    main()
