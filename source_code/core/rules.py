from __future__ import annotations

from source_code.config.settings import ADJACENT_RADIUS, EMPTY, WIN_LENGTH, PLAYER_X, PLAYER_O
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


def get_adjacent_moves(board: Board, radius: int = ADJACENT_RADIUS) -> list[tuple[int, int]]:
    """Return empty cells within `radius` of any placed piece, sorted by distance
    to board center (closest first). Default radius comes from settings.ADJACENT_RADIUS.

    Falls back to radius+1 then all available moves if the local neighbourhood
    is fully occupied — prevents agents from returning move=None mid-game.
    """
    if not board.has_pieces():
        return [(board.rows // 2, board.cols // 2)]

    center = (board.rows - 1) / 2, (board.cols - 1) / 2

    def _collect(r: int) -> list[tuple[int, int]]:
        moves: set[tuple[int, int]] = set()
        for row in range(board.rows):
            for col in range(board.cols):
                if board.grid[row][col] == EMPTY:
                    continue
                for d_row in range(-r, r + 1):
                    for d_col in range(-r, r + 1):
                        if d_row == 0 and d_col == 0:
                            continue
                        next_row, next_col = row + d_row, col + d_col
                        if is_valid_move(board, next_row, next_col):
                            moves.add((next_row, next_col))
        return sorted(moves, key=lambda m: abs(m[0] - center[0]) + abs(m[1] - center[1]))

    result = _collect(radius)
    
    if result:
        return result

    # Neighbourhood fully occupied — expand radius then fall back to all empty cells
    result = _collect(radius + 1)
    if result:
        return result

    return sorted(
        board.available_moves(),
        key=lambda m: abs(m[0] - center[0]) + abs(m[1] - center[1]),
    )


def get_critical_moves(
    board: Board, ai_piece: str, opp_piece: str, win_length: int = WIN_LENGTH
) -> set[tuple[int, int]]:
    """Return the set of empty cells that are immediate threats or blocks.

    A cell is "critical" if placing either piece there would:
    - Complete a run of win_length-1 (immediate win / must-block), OR
    - Create a run of win_length-2 with at least one open end (open-2 → open-3)

    Counts forward and backward separately so open-end detection is correct
    regardless of how the pieces are distributed around the empty cell.

    Examples for WIN_LENGTH=4:
      . X X X .   → count_fwd=3, count_bwd=0 → win_length-1 → critical (win/block)
      X X . X X   → count_fwd=2, count_bwd=2 → win_length-1 → critical (win/block)
      X . X X .   → count_fwd=2, count_bwd=1 → win_length-1 → critical (win/block)
      . X . X .   → count_fwd=1, count_bwd=1 → win_length-2, fwd_open → critical
      . X X . .   → count_fwd=2, count_bwd=0 → win_length-2, fwd_open → critical
    """
    critical: set[tuple[int, int]] = set()

    for row in range(board.rows):
        for col in range(board.cols):
            if board.grid[row][col] != EMPTY:
                continue
            for piece in (ai_piece, opp_piece):
                for d_row, d_col in DIRECTIONS:
                    # --- Forward run ---
                    count_fwd = 0
                    r, c = row + d_row, col + d_col
                    while board.in_bounds(r, c) and board.grid[r][c] == piece:
                        count_fwd += 1
                        r += d_row
                        c += d_col
                    # r, c is now the cell just beyond the forward run
                    fwd_end_r, fwd_end_c = r, c

                    # --- Backward run ---
                    count_bwd = 0
                    r, c = row - d_row, col - d_col
                    while board.in_bounds(r, c) and board.grid[r][c] == piece:
                        count_bwd += 1
                        r -= d_row
                        c -= d_col
                    # r, c is now the cell just beyond the backward run
                    bwd_end_r, bwd_end_c = r, c

                    count = count_fwd + count_bwd

                    # Rule 1: placing here completes win_length-1 consecutive → win/block
                    if count >= win_length - 1:
                        critical.add((row, col))
                        break

                    # Rule 2: placing here creates win_length-2 consecutive with ≥1 open end
                    # (with WIN_LENGTH=4: creates a 2-in-a-row that can grow to open-3)
                    if count >= win_length - 2:
                        fwd_open = (
                            board.in_bounds(fwd_end_r, fwd_end_c)
                            and board.grid[fwd_end_r][fwd_end_c] == EMPTY
                        )
                        bwd_open = (
                            board.in_bounds(bwd_end_r, bwd_end_c)
                            and board.grid[bwd_end_r][bwd_end_c] == EMPTY
                        )
                        if fwd_open or bwd_open:
                            critical.add((row, col))
                            break

    return critical

