from __future__ import annotations

from dataclasses import dataclass, field

from source_code.config.settings import BOARD_COLS, BOARD_ROWS, PLAYER_O, PLAYER_X
from source_code.core.board import Board
from source_code.core.rules import get_winning_line, is_valid_move


def other_piece(piece: str) -> str:
    return PLAYER_O if piece == PLAYER_X else PLAYER_X


@dataclass
class GameManager:
    rows: int = BOARD_ROWS
    cols: int = BOARD_COLS
    starting_piece: str = PLAYER_X
    board: Board = field(init=False)
    current_piece: str = field(init=False)
    move_history: list[tuple[int, int, str]] = field(default_factory=list)
    states_log: list[str] = field(default_factory=list)
    winner: str | None = None
    winning_line: list[tuple[int, int]] = field(default_factory=list)
    is_draw: bool = False

    def __post_init__(self) -> None:
        self.board = Board(self.rows, self.cols)
        self.current_piece = self.starting_piece
        self.states_log.append(self.board.to_hash())

    def make_move(self, row: int, col: int, piece: str | None = None) -> bool:
        piece = piece or self.current_piece
        if self.winner or self.is_draw or piece != self.current_piece:
            return False
        if not is_valid_move(self.board, row, col):
            return False

        self.board.set(row, col, piece)
        self.move_history.append((row, col, piece))
        self.states_log.append(self.board.to_hash())

        result = get_winning_line(self.board)
        if result:
            self.winner, self.winning_line = result
            return True
        if self.board.is_full():
            self.is_draw = True
            return True

        self.current_piece = other_piece(self.current_piece)
        return True

    def undo(self) -> tuple[int, int, str] | None:
        if not self.move_history:
            return None
        row, col, piece = self.move_history.pop()
        self.board.set(row, col, ".")
        self.current_piece = piece
        self.winner = None
        self.winning_line = []
        self.is_draw = False
        self.states_log.append(self.board.to_hash())
        return row, col, piece

    def reset(self) -> None:
        self.board = Board(self.rows, self.cols)
        self.current_piece = self.starting_piece
        self.move_history.clear()
        self.states_log = [self.board.to_hash()]
        self.winner = None
        self.winning_line = []
        self.is_draw = False

    @property
    def game_over(self) -> bool:
        return self.winner is not None or self.is_draw

