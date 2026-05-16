"""Tests for core/game.py — GameManager: make_move, undo, reset, game-over."""
from __future__ import annotations

from source_code.config.settings import PLAYER_O, PLAYER_X
from source_code.core.game import GameManager


class TestMakeMove:
    def test_valid_move_returns_true(self) -> None:
        gm = GameManager(9, 9)
        assert gm.make_move(4, 4) is True

    def test_invalid_move_occupied_returns_false(self) -> None:
        gm = GameManager(9, 9)
        gm.make_move(4, 4)
        gm.make_move(4, 5)  # O's turn
        # Try to play on occupied cell
        assert gm.make_move(4, 4) is False

    def test_invalid_move_out_of_bounds_returns_false(self) -> None:
        gm = GameManager(9, 9)
        assert gm.make_move(-1, 0) is False
        assert gm.make_move(9, 0) is False

    def test_turn_alternates(self) -> None:
        gm = GameManager(9, 9)
        assert gm.current_piece == PLAYER_X
        gm.make_move(4, 4)
        assert gm.current_piece == PLAYER_O
        gm.make_move(4, 5)
        assert gm.current_piece == PLAYER_X

    def test_move_recorded_in_history(self) -> None:
        gm = GameManager(9, 9)
        gm.make_move(4, 4)
        assert (4, 4, PLAYER_X) in gm.move_history

    def test_winner_detected_after_four_in_a_row(self) -> None:
        gm = GameManager(9, 9)
        # X plays 4 in a row; O plays elsewhere
        for col in range(3):
            gm.make_move(4, col)   # X
            gm.make_move(0, col)   # O
        gm.make_move(4, 3)         # X wins
        assert gm.winner == PLAYER_X
        assert gm.game_over

    def test_no_moves_after_game_over(self) -> None:
        gm = GameManager(9, 9)
        for col in range(3):
            gm.make_move(4, col)
            gm.make_move(0, col)
        gm.make_move(4, 3)  # X wins
        assert gm.make_move(5, 5) is False


class TestUndo:
    def test_undo_restores_board(self) -> None:
        gm = GameManager(9, 9)
        gm.make_move(4, 4)
        gm.undo()
        assert gm.board.is_empty(4, 4)

    def test_undo_restores_turn(self) -> None:
        gm = GameManager(9, 9)
        gm.make_move(4, 4)
        assert gm.current_piece == PLAYER_O
        gm.undo()
        assert gm.current_piece == PLAYER_X

    def test_undo_clears_winner(self) -> None:
        gm = GameManager(9, 9)
        for col in range(3):
            gm.make_move(4, col)
            gm.make_move(0, col)
        gm.make_move(4, 3)  # X wins
        assert gm.winner == PLAYER_X
        gm.undo()
        assert gm.winner is None
        assert not gm.game_over

    def test_undo_on_empty_history_returns_none(self) -> None:
        gm = GameManager(9, 9)
        assert gm.undo() is None


class TestReset:
    def test_reset_clears_board(self) -> None:
        gm = GameManager(9, 9)
        gm.make_move(4, 4)
        gm.reset()
        assert gm.board.is_empty(4, 4)
        assert gm.current_piece == PLAYER_X
        assert gm.winner is None
        assert not gm.move_history
        assert not gm.game_over
