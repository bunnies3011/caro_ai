from __future__ import annotations

from source_code.agents.alphabeta_agent import AlphaBetaAgent
from source_code.config.settings import EMPTY, PLAYER_O, PLAYER_X
from source_code.core.board import Board
from source_code.evaluation.transposition import (
    EXACT,
    LOWER_BOUND,
    UPPER_BOUND,
    TranspositionTable,
    ZobristHash,
)


def _mid_board(rows: int = 9) -> Board:
    mid = rows // 2
    board = Board(rows, rows)
    for row, col, piece in [
        (mid, mid, PLAYER_X),
        (mid, mid + 1, PLAYER_O),
        (mid - 1, mid, PLAYER_X),
        (mid + 1, mid, PLAYER_O),
        (mid - 1, mid - 1, PLAYER_X),
        (mid + 1, mid + 1, PLAYER_O),
    ]:
        board.set(row, col, piece)
    return board


def test_zobrist_incremental_update_matches_full_hash() -> None:
    board = Board(9, 9)
    zobrist = ZobristHash(rows=9, cols=9, seed=7)

    empty_hash = zobrist.hash_board(board)
    board.set(4, 4, PLAYER_X)
    placed_hash = zobrist.update_hash(empty_hash, 4, 4, PLAYER_X)

    assert placed_hash == zobrist.hash_board(board)

    board.set(4, 4, EMPTY)
    removed_hash = zobrist.update_hash(placed_hash, 4, 4, PLAYER_X)

    assert removed_hash == zobrist.hash_board(board)
    assert removed_hash == empty_hash


def test_zobrist_grows_for_larger_boards() -> None:
    board = Board(15, 15)
    zobrist = ZobristHash(rows=9, cols=9, seed=7)

    empty_hash = zobrist.hash_board(board)
    board.set(14, 14, PLAYER_O)

    assert zobrist.update_hash(empty_hash, 14, 14, PLAYER_O) == zobrist.hash_board(board)


def test_transposition_table_respects_depth_and_bounds() -> None:
    table = TranspositionTable(size_mb=1)

    table.store(1, depth=3, score=42, flag=EXACT, best_move=(4, 4))
    assert table.probe(1, depth=2, alpha=-100, beta=100) == (42, (4, 4))
    assert table.probe(1, depth=4, alpha=-100, beta=100) is None

    table.store(2, depth=3, score=10, flag=LOWER_BOUND, best_move=(3, 3))
    assert table.probe(2, depth=3, alpha=-100, beta=10) == (10, (3, 3))
    assert table.probe(2, depth=3, alpha=-100, beta=11) is None

    table.store(3, depth=3, score=-10, flag=UPPER_BOUND, best_move=(5, 5))
    assert table.probe(3, depth=3, alpha=-10, beta=100) == (-10, (5, 5))
    assert table.probe(3, depth=3, alpha=-11, beta=100) is None


def test_iterative_deepening_matches_completed_fixed_depth() -> None:
    board = _mid_board()
    fixed = AlphaBetaAgent(PLAYER_X, depth=2, time_budget=0).get_move(board)
    iterative = AlphaBetaAgent(PLAYER_X, depth=2, time_budget=1).get_move(board)

    assert iterative["score"] == fixed["score"]
    assert iterative["move"] == fixed["move"]


def test_tiny_time_budget_still_returns_legal_move() -> None:
    board = _mid_board()
    agent = AlphaBetaAgent(PLAYER_X, depth=4, time_budget=1e-12)

    info = agent.get_move(board)
    move = info["move"]

    assert agent.time_cutoff is True
    assert move is not None
    row, col = move
    assert board.in_bounds(row, col)
    assert board.is_empty(row, col)
