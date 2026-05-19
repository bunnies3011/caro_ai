from __future__ import annotations

from source_code.config.difficulty import GamePhase
from source_code.config.settings import EMPTY, MAX_CANDIDATES
from source_code.core.board import Board
from source_code.core.rules import get_adjacent_moves, get_critical_moves


def board_phase(board: Board) -> GamePhase:
    occupied = sum(1 for row in board.grid for cell in row if cell != EMPTY)
    total = board.rows * board.cols
    if occupied <= max(6, total // 12):
        return "opening"
    if occupied >= total * 2 // 3:
        return "endgame"
    return "midgame"


def candidate_limit_for_board(board: Board, beam: dict[GamePhase, int] | None) -> int:
    if not beam:
        return MAX_CANDIDATES
    return beam[board_phase(board)]


def candidate_moves(
    board: Board,
    ai_piece: str,
    opp_piece: str,
    max_candidates: int | None = None,
    move_ordering: bool = True,
) -> list[tuple[int, int]]:
    """Build candidate moves with tactical moves kept before beam trimming."""
    critical = get_critical_moves(board, ai_piece, opp_piece)
    adjacent = get_adjacent_moves(board)

    ordered_adjacent = adjacent if move_ordering else list(reversed(adjacent))
    limit = max_candidates if max_candidates is not None else MAX_CANDIDATES

    result = list(critical)
    remaining_slots = (limit - len(result)) if limit else len(ordered_adjacent)
    for move in ordered_adjacent:
        if move in critical:
            continue
        if remaining_slots <= 0:
            break
        result.append(move)
        remaining_slots -= 1
    return result
