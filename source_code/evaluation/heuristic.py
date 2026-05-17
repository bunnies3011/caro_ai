from __future__ import annotations

from source_code.config.settings import EMPTY, WIN_LENGTH
from source_code.core.board import Board
from source_code.core.rules import DIRECTIONS, check_winner
from source_code.evaluation.patterns import (
    CENTER_BONUS,
    DEFENSE_MULTIPLIER,
    FOUR,
    ONE_OPEN,
    THREE_BLOCKED,
    THREE_OPEN,
    TWO_BLOCKED,
    TWO_OPEN,
    WIN_SCORE,
)


def evaluate(board: Board, ai_piece: str, opp_piece: str) -> int:
    winner = check_winner(board)
    if winner == ai_piece:
        return WIN_SCORE
    if winner == opp_piece:
        return -WIN_SCORE

    ai_score = _score_piece(board, ai_piece)
    opp_score = _score_piece(board, opp_piece)
    # Weight opponent threats heavier than own threats so the AI blocks
    # before building its own attack. With WIN_LENGTH=4, an open-3 is
    # nearly a forced win, so defensive priority is critical.
    return ai_score - int(opp_score * DEFENSE_MULTIPLIER)


def _score_piece(board: Board, piece: str) -> int:
    score = 0
    center_row = (board.rows - 1) / 2
    center_col = (board.cols - 1) / 2

    for row in range(board.rows):
        for col in range(board.cols):
            if board.grid[row][col] != piece:
                continue
            distance = abs(row - center_row) + abs(col - center_col)
            score += max(0, int((board.rows + board.cols) / 2 - distance)) * CENTER_BONUS

            for d_row, d_col in DIRECTIONS:
                prev_row, prev_col = row - d_row, col - d_col
                if board.in_bounds(prev_row, prev_col) and board.grid[prev_row][prev_col] == piece:
                    continue
                count, open_ends = _run_info(board, row, col, d_row, d_col, piece)
                score += _score_run(count, open_ends)
    return score


def _run_info(
    board: Board, row: int, col: int, d_row: int, d_col: int, piece: str
) -> tuple[int, int]:
    count = 0
    cur_row, cur_col = row, col
    while board.in_bounds(cur_row, cur_col) and board.grid[cur_row][cur_col] == piece:
        count += 1
        cur_row += d_row
        cur_col += d_col

    open_ends = 0
    if board.in_bounds(cur_row, cur_col) and board.grid[cur_row][cur_col] == EMPTY:
        open_ends += 1
    before_row, before_col = row - d_row, col - d_col
    if board.in_bounds(before_row, before_col) and board.grid[before_row][before_col] == EMPTY:
        open_ends += 1
    return count, open_ends


def _score_run(count: int, open_ends: int) -> int:
    if count >= WIN_LENGTH:
        return FOUR
    if count == 3:
        return THREE_OPEN if open_ends == 2 else THREE_BLOCKED if open_ends == 1 else 0
    if count == 2:
        return TWO_OPEN if open_ends == 2 else TWO_BLOCKED if open_ends == 1 else 0
    if count == 1 and open_ends:
        return ONE_OPEN * open_ends
    return 0

