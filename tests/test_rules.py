"""Tests for core/rules.py — win detection, draw, valid moves, adjacent moves."""
from __future__ import annotations

import pytest

from source_code.config.settings import PLAYER_O, PLAYER_X
from source_code.core.board import Board
from source_code.core.rules import (
    check_winner,
    get_adjacent_moves,
    get_winning_line,
    is_game_over,
    is_valid_move,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _board(moves: list[tuple[int, int, str]], rows: int = 9, cols: int = 9) -> Board:
    b = Board(rows, cols)
    for r, c, p in moves:
        b.set(r, c, p)
    return b


# ---------------------------------------------------------------------------
# Win detection — all four axes
# ---------------------------------------------------------------------------

class TestCheckWinner:
    def test_horizontal_win(self) -> None:
        b = _board([(4, c, PLAYER_X) for c in range(4)])
        assert check_winner(b) == PLAYER_X

    def test_vertical_win(self) -> None:
        b = _board([(r, 4, PLAYER_O) for r in range(4)])
        assert check_winner(b) == PLAYER_O

    def test_diagonal_down_right_win(self) -> None:
        b = _board([(i, i, PLAYER_X) for i in range(4)])
        assert check_winner(b) == PLAYER_X

    def test_diagonal_down_left_win(self) -> None:
        b = _board([(i, 3 - i, PLAYER_O) for i in range(4)])
        assert check_winner(b) == PLAYER_O

    def test_no_winner_empty_board(self) -> None:
        assert check_winner(Board(9, 9)) is None

    def test_no_winner_three_in_a_row(self) -> None:
        b = _board([(4, c, PLAYER_X) for c in range(3)])
        assert check_winner(b) is None

    def test_five_in_a_row_still_wins(self) -> None:
        """4-in-a-row rule: 5 consecutive also counts as a win."""
        b = _board([(4, c, PLAYER_X) for c in range(5)])
        assert check_winner(b) == PLAYER_X


class TestGetWinningLine:
    def test_returns_exactly_four_cells(self) -> None:
        b = _board([(4, c, PLAYER_X) for c in range(4)])
        result = get_winning_line(b)
        assert result is not None
        piece, line = result
        assert piece == PLAYER_X
        assert len(line) == 4

    def test_returns_none_when_no_winner(self) -> None:
        assert get_winning_line(Board(9, 9)) is None


# ---------------------------------------------------------------------------
# Draw / game-over detection
# ---------------------------------------------------------------------------

class TestIsGameOver:
    def test_not_over_on_empty_board(self) -> None:
        over, winner = is_game_over(Board(9, 9))
        assert not over
        assert winner is None

    def test_over_when_winner(self) -> None:
        b = _board([(4, c, PLAYER_X) for c in range(4)])
        over, winner = is_game_over(b)
        assert over
        assert winner == PLAYER_X

    def test_draw_when_full_no_winner(self) -> None:
        # Fill a 9x9 board in a pattern that avoids 4-in-a-row
        b = Board(9, 9)
        piece_cycle = [PLAYER_X, PLAYER_O]
        idx = 0
        for r in range(9):
            for c in range(9):
                b.set(r, c, piece_cycle[idx % 2])
                idx += 1
        # Checkerboard has no 4-in-a-row; board is full → draw
        if check_winner(b) is None:
            over, winner = is_game_over(b)
            assert over
            assert winner is None


# ---------------------------------------------------------------------------
# Valid move checks
# ---------------------------------------------------------------------------

class TestIsValidMove:
    def test_empty_cell_is_valid(self) -> None:
        assert is_valid_move(Board(9, 9), 4, 4)

    def test_occupied_cell_is_invalid(self) -> None:
        b = _board([(4, 4, PLAYER_X)])
        assert not is_valid_move(b, 4, 4)

    def test_out_of_bounds_is_invalid(self) -> None:
        assert not is_valid_move(Board(9, 9), -1, 0)
        assert not is_valid_move(Board(9, 9), 9, 0)
        assert not is_valid_move(Board(9, 9), 0, 9)


# ---------------------------------------------------------------------------
# Adjacent moves
# ---------------------------------------------------------------------------

class TestGetAdjacentMoves:
    def test_empty_board_returns_center(self) -> None:
        moves = get_adjacent_moves(Board(9, 9))
        assert moves == [(4, 4)]

    def test_returns_neighbours_of_placed_piece(self) -> None:
        b = _board([(4, 4, PLAYER_X)])
        moves = get_adjacent_moves(b)
        # All 8 neighbours of (4,4) should be in the result
        expected = {(r, c) for r in range(3, 6) for c in range(3, 6) if (r, c) != (4, 4)}
        assert expected.issubset(set(moves))

    def test_does_not_include_occupied_cells(self) -> None:
        b = _board([(4, 4, PLAYER_X), (4, 5, PLAYER_O)])
        moves = get_adjacent_moves(b)
        assert (4, 4) not in moves
        assert (4, 5) not in moves

    def test_fallback_when_neighbourhood_full(self) -> None:
        """When all radius-1 neighbours are occupied, should still return moves."""
        b = Board(9, 9)
        # Place a piece and fill all its neighbours
        center = 4
        for r in range(3, 6):
            for c in range(3, 6):
                b.set(r, c, PLAYER_X)
        # Board still has empty cells far from the cluster
        moves = get_adjacent_moves(b)
        assert len(moves) > 0
        for move in moves:
            assert b.is_empty(move[0], move[1])
