from __future__ import annotations

from source_code.agents.candidate_policy import candidate_moves
from source_code.agents.base_agent import BaseAgent
from source_code.config.settings import EMPTY
from source_code.core.board import Board
from source_code.core.rules import check_winner
from source_code.evaluation.heuristic import evaluate
from source_code.evaluation.patterns import WIN_SCORE


class MinimaxAgent(BaseAgent):
    name = "minimax"
    display_name = "Minimax"

    def _search(self, board: Board, depth: int, **kwargs: object) -> tuple[int, tuple[int, int] | None]:
        best_score = -float("inf")
        best_move = None
        moves = self._candidates(board)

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

        moves = self._candidates(board)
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

    def _candidates(self, board: Board) -> list[tuple[int, int]]:
        return candidate_moves(
            board,
            self.piece,
            self.opponent,
            max_candidates=self.candidate_limit(board),
            move_ordering=self.move_ordering,
        )
