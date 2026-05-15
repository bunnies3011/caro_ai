from __future__ import annotations

from source_code.config.settings import EMPTY, WIN_LENGTH
from source_code.core.board import Board

DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))


def is_valid_move(board: Board, row: int, col: int) -> bool:
    return board.in_bounds(row, col) and board.is_empty(row, col)


def check_winner(board: Board, win_length: int = WIN_LENGTH) -> str | None:
    result = get_winning_line(board, win_length)
    return result[0] if result else None


def get_winning_line(
    board: Board, win_length: int = WIN_LENGTH
) -> tuple[str, list[tuple[int, int]]] | None:
    for row in range(board.rows):
        for col in range(board.cols):
            piece = board.grid[row][col]
            if piece == EMPTY:
                continue
            for d_row, d_col in DIRECTIONS:
                prev_row, prev_col = row - d_row, col - d_col
                if board.in_bounds(prev_row, prev_col) and board.grid[prev_row][prev_col] == piece:
                    continue
                line = []
                cur_row, cur_col = row, col
                while board.in_bounds(cur_row, cur_col) and board.grid[cur_row][cur_col] == piece:
                    line.append((cur_row, cur_col))
                    if len(line) >= win_length:
                        return piece, line[:win_length]
                    cur_row += d_row
                    cur_col += d_col
    return None


def is_game_over(board: Board) -> tuple[bool, str | None]:
    winner = check_winner(board)
    if winner:
        return True, winner
    if board.is_full():
        return True, None
    return False, None


def get_adjacent_moves(board: Board, radius: int = 1) -> list[tuple[int, int]]:
    if not board.has_pieces():
        return [(board.rows // 2, board.cols // 2)]

    moves: set[tuple[int, int]] = set()
    for row in range(board.rows):
        for col in range(board.cols):
            if board.grid[row][col] == EMPTY:
                continue
            for d_row in range(-radius, radius + 1):
                for d_col in range(-radius, radius + 1):
                    if d_row == 0 and d_col == 0:
                        continue
                    next_row, next_col = row + d_row, col + d_col
                    if is_valid_move(board, next_row, next_col):
                        moves.add((next_row, next_col))

    center = (board.rows - 1) / 2, (board.cols - 1) / 2
    return sorted(moves, key=lambda move: abs(move[0] - center[0]) + abs(move[1] - center[1]))

