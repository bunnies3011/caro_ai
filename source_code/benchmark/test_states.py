from __future__ import annotations

from dataclasses import dataclass

from source_code.config.settings import PLAYER_O, PLAYER_X
from source_code.core.board import Board


@dataclass(frozen=True)
class TestState:
    name: str
    board: Board
    ai_piece: str = PLAYER_X


def _board(moves: list[tuple[int, int, str]], rows: int = 15, cols: int = 15) -> Board:
    board = Board(rows, cols)
    for row, col, piece in moves:
        board.set(row, col, piece)
    return board


def get_test_states(rows: int = 15, cols: int = 15) -> list[TestState]:
    mid = rows // 2
    return [
        TestState(
            "early_center",
            _board(
                [
                    (mid, mid, PLAYER_X),
                    (mid, mid + 1, PLAYER_O),
                    (mid - 1, mid, PLAYER_X),
                ],
                rows,
                cols,
            ),
        ),
        TestState(
            "mid_board",
            _board(
                [
                    (mid, mid, PLAYER_X),
                    (mid, mid + 1, PLAYER_O),
                    (mid - 1, mid, PLAYER_X),
                    (mid + 1, mid, PLAYER_O),
                    (mid - 1, mid - 1, PLAYER_X),
                    (mid + 1, mid + 1, PLAYER_O),
                    (mid - 2, mid - 1, PLAYER_X),
                    (mid + 2, mid + 1, PLAYER_O),
                ],
                rows,
                cols,
            ),
        ),
        TestState(
            "ai_wins_now",
            _board(
                [
                    (mid, mid - 1, PLAYER_X),
                    (mid, mid, PLAYER_X),
                    (mid, mid + 1, PLAYER_X),
                    (mid - 1, mid, PLAYER_O),
                    (mid + 1, mid, PLAYER_O),
                ],
                rows,
                cols,
            ),
        ),
        TestState(
            "must_block",
            _board(
                [
                    (mid - 2, mid, PLAYER_O),
                    (mid - 1, mid, PLAYER_O),
                    (mid, mid, PLAYER_O),
                    (mid, mid - 1, PLAYER_X),
                    (mid + 1, mid - 1, PLAYER_X),
                ],
                rows,
                cols,
            ),
        ),
        TestState(
            "both_attack",
            _board(
                [
                    (mid, mid - 2, PLAYER_X),
                    (mid, mid - 1, PLAYER_X),
                    (mid, mid, PLAYER_X),
                    (mid - 2, mid + 1, PLAYER_O),
                    (mid - 1, mid + 1, PLAYER_O),
                    (mid, mid + 1, PLAYER_O),
                    (mid + 1, mid - 1, PLAYER_X),
                    (mid + 1, mid, PLAYER_O),
                ],
                rows,
                cols,
            ),
        ),
        TestState(
            "dense_local",
            _board(
                [
                    (mid - 2, mid - 2, PLAYER_X),
                    (mid - 2, mid - 1, PLAYER_O),
                    (mid - 2, mid, PLAYER_X),
                    (mid - 1, mid - 2, PLAYER_O),
                    (mid - 1, mid - 1, PLAYER_X),
                    (mid - 1, mid, PLAYER_O),
                    (mid, mid - 2, PLAYER_X),
                    (mid, mid - 1, PLAYER_O),
                    (mid, mid, PLAYER_X),
                    (mid + 1, mid - 2, PLAYER_O),
                    (mid + 1, mid - 1, PLAYER_X),
                    (mid + 1, mid, PLAYER_O),
                    (mid + 2, mid - 1, PLAYER_X),
                    (mid + 2, mid, PLAYER_O),
                ],
                rows,
                cols,
            ),
        ),
    ]

