from __future__ import annotations

from source_code.agents.base_agent import BaseAgent
from source_code.config.settings import EMPTY, MAX_CANDIDATES
from source_code.core.board import Board
from source_code.core.rules import check_winner, get_adjacent_moves, get_critical_moves
from source_code.evaluation.heuristic import evaluate
from source_code.evaluation.patterns import WIN_SCORE


def _candidates(board: Board, ai_piece: str, opp_piece: str) -> list[tuple[int, int]]:
    """Build candidate move list.

    Critical moves (immediate win/block, dangerous open-2→open-3) are always
    included regardless of MAX_CANDIDATES. The remaining adjacent moves are
    appended up to the MAX_CANDIDATES cap.
    """
    critical = get_critical_moves(board, ai_piece, opp_piece)
    adjacent = get_adjacent_moves(board)

    # Start with critical moves (always kept), then fill up to MAX_CANDIDATES
    # with the closest-to-center adjacent moves not already in critical.
    result = list(critical)
    remaining_slots = (MAX_CANDIDATES - len(result)) if MAX_CANDIDATES else len(adjacent)
    for move in adjacent:
        if move not in critical:
            if remaining_slots <= 0:
                break
            result.append(move)
            remaining_slots -= 1
    return result


class MinimaxAgent(BaseAgent):
    name = "minimax"
    display_name = "Minimax"

    def _search(self, board: Board, depth: int, **kwargs: object) -> tuple[int, tuple[int, int] | None]:
        best_score = -float("inf")
        best_move = None
        moves = _candidates(board, self.piece, self.opponent)

        for move in moves:
            row, col = move
            board.set(row, col, self.piece)
            score = self._minimax(board, depth - 1, is_maximizing=False)
            board.set(row, col, EMPTY)
            if score > best_score:
                best_score = score
                best_move = move

        if best_move is None:
            return evaluate(board, self.piece, self.opponent), None
        return int(best_score), best_move

    def _minimax(self, board: Board, depth: int, is_maximizing: bool) -> int:
        self.states_explored += 1
        terminal = self._terminal_score(board, depth)
        if terminal is not None:
            return terminal
        if depth == 0:
            return evaluate(board, self.piece, self.opponent)

        moves = _candidates(board, self.piece, self.opponent)
        if is_maximizing:
            best_score = -float("inf")
            for row, col in moves:
                board.set(row, col, self.piece)
                best_score = max(best_score, self._minimax(board, depth - 1, False))
                board.set(row, col, EMPTY)
            return int(best_score)

        best_score = float("inf")
        for row, col in moves:
            board.set(row, col, self.opponent)
            best_score = min(best_score, self._minimax(board, depth - 1, True))
            board.set(row, col, EMPTY)
        return int(best_score)

    def _terminal_score(self, board: Board, depth: int) -> int | None:
        winner = check_winner(board)
        if winner == self.piece:
            return WIN_SCORE + depth
        if winner == self.opponent:
            return -WIN_SCORE - depth
        if board.is_full():
            return 0
        return None

