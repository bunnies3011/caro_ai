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

    result = list(critical)
    remaining_slots = (MAX_CANDIDATES - len(result)) if MAX_CANDIDATES else len(adjacent)
    for move in adjacent:
        if move not in critical:
            if remaining_slots <= 0:
                break
            result.append(move)
            remaining_slots -= 1
    return result


class AlphaBetaAgent(BaseAgent):
    name = "alphabeta"
    display_name = "Alpha-Beta"

    def _search(self, board: Board, depth: int, **kwargs: object) -> tuple[int, tuple[int, int] | None]:
        best_score = -float("inf")
        best_move = None
        alpha = -float("inf")
        beta = float("inf")

        for move in self._ordered_moves(board):
            row, col = move
            board.set(row, col, self.piece)
            score = self._alphabeta(board, depth - 1, alpha, beta, is_maximizing=False)
            board.set(row, col, EMPTY)
            if score > best_score:
                best_score = score
                best_move = move
            alpha = max(alpha, best_score)

        if best_move is None:
            return evaluate(board, self.piece, self.opponent), None
        return int(best_score), best_move

    def _alphabeta(
        self,
        board: Board,
        depth: int,
        alpha: float,
        beta: float,
        is_maximizing: bool,
    ) -> int:
        self.states_explored += 1
        terminal = self._terminal_score(board, depth)
        if terminal is not None:
            return terminal
        if depth == 0:
            return evaluate(board, self.piece, self.opponent)

        if is_maximizing:
            value = -float("inf")
            for row, col in self._ordered_moves(board):
                board.set(row, col, self.piece)
                value = max(value, self._alphabeta(board, depth - 1, alpha, beta, False))
                board.set(row, col, EMPTY)
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return int(value)

        value = float("inf")
        for row, col in self._ordered_moves(board):
            board.set(row, col, self.opponent)
            value = min(value, self._alphabeta(board, depth - 1, alpha, beta, True))
            board.set(row, col, EMPTY)
            beta = min(beta, value)
            if alpha >= beta:
                break
        return int(value)

    def _ordered_moves(self, board: Board) -> list[tuple[int, int]]:
        """
        Cheap move ordering: prefer moves closer to the board center.
        No evaluate() calls here — keeps states_explored count fair vs Minimax.
        Both agents use the same candidate set (get_adjacent_moves), so root
        iteration order is identical and tie-breaking is consistent.
        If benchmarks compares wall clock time, a more expensive ordering heuristic could be implemented here.
        scored_moves = []
        for row, col in get_adjacent_moves(board):
            board.set(row, col, piece)
            score = evaluate(board, self.piece, self.opponent)
            board.set(row, col, EMPTY)
            scored_moves.append((score, (row, col)))
        reverse = piece == self.piece
        return [move for _, move in sorted(scored_moves, reverse=reverse)]
        """
        return _candidates(board, self.piece, self.opponent)

    def _terminal_score(self, board: Board, depth: int) -> int | None:
        winner = check_winner(board)
        if winner == self.piece:
            return WIN_SCORE + depth
        if winner == self.opponent:
            return -WIN_SCORE - depth
        if board.is_full():
            return 0
        return None

