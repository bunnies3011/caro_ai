from __future__ import annotations

from source_code.agents.registry import AgentRegistry
from source_code.benchmark.report import export_csv, print_table
from source_code.benchmark.test_states import get_test_states


def run_benchmark(
    agents: list[str] | None = None,
    depths: list[int] | None = None,
    board_size: int = 15,
    csv_path: str | None = None,
    difficulty: str | None = None,
    time_budget: float | None = None,
) -> list[dict[str, object]]:
    agents = agents or ["minimax", "alphabeta"]
    depths = depths or [1, 2, 3]
    results: list[dict[str, object]] = []

    for state in get_test_states(board_size, board_size):
        for depth in depths:
            for agent_key in agents:
                agent = AgentRegistry.create(
                    agent_key,
                    state.ai_piece,
                    depth,
                    difficulty=difficulty,
                    time_budget=time_budget,
                )
                move_info = agent.get_move(state.board)
                results.append(
                    {
                        "state": state.name,
                        "depth": depth,
                        "agent": agent_key,
                        "move": move_info["move"],
                        "score": move_info["score"],
                        "states": move_info["states_explored"],
                        "time_ms": f"{move_info['elapsed_time'] * 1000:.2f}",
                    }
                )

    print_table(results)
    if csv_path:
        export_csv(results, csv_path)
        print(f"\nCSV exported to {csv_path}")
    return results
