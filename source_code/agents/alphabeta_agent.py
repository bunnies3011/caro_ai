from __future__ import annotations

import time

from source_code.agents.base_agent import BaseAgent
from source_code.config.settings import EMPTY, MAX_CANDIDATES, TIME_BUDGET
from source_code.core.board import Board
from source_code.core.rules import check_winner, get_adjacent_moves, get_critical_moves
from source_code.evaluation.heuristic import evaluate
from source_code.evaluation.patterns import WIN_SCORE
from source_code.evaluation.transposition import (
    EXACT,
    LOWER_BOUND,
    UPPER_BOUND,
    TranspositionTable,
    ZobristHash,
)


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

    def __init__(self, piece: str, depth: int = 3, time_budget: float | None = None, **kwargs: object) -> None:
        """Initialize AlphaBeta agent with transposition table and iterative deepening.

        Args:
            piece: Player piece (X or O)
            depth: Maximum search depth
            time_budget: Time limit in seconds for iterative deepening (None = use fixed depth)
            **kwargs: Additional arguments
        """
        super().__init__(piece, depth, **kwargs)
        self.time_budget = time_budget if time_budget is not None else TIME_BUDGET
        self.tt = TranspositionTable(size_mb=64)
        self.zobrist = ZobristHash()
        self.search_start_time = 0.0
        self.time_cutoff = False

    def _search(self, board: Board, depth: int, **kwargs: object) -> tuple[int, tuple[int, int] | None]:
        """Main search entry point with iterative deepening.

        If time_budget > 0, performs iterative deepening up to max depth or time limit.
        Otherwise, performs single fixed-depth search.
        """
        self.search_start_time = time.perf_counter()
        self.time_cutoff = False
        self.tt.clear()  # Clear TT for each new search

        # If no time budget, do fixed-depth search
        if self.time_budget <= 0:
            return self._search_depth(board, depth)

        # Iterative deepening with time budget
        best_score = -float("inf")
        best_move = None

        for current_depth in range(1, depth + 1):
            if self._time_up():
                self.time_cutoff = True
                break

            score, move = self._search_depth(board, current_depth)

            if self.time_cutoff:
                # Time ran out during this depth, use previous result
                break

            # Update best result from completed depth
            best_score = score
            best_move = move

            # If we found a winning move, no need to search deeper
            if best_score >= WIN_SCORE - depth:
                break

        if best_move is None:
            # Extremely small time budgets can expire before depth 1 starts.
            # Still return a legal move so callers do not stall mid-game.
            fallback_moves = _candidates(board, self.piece, self.opponent)
            fallback_move = fallback_moves[0] if fallback_moves else None
            return evaluate(board, self.piece, self.opponent), fallback_move

        return int(best_score), best_move

    def _search_depth(self, board: Board, depth: int) -> tuple[int, tuple[int, int] | None]:
        """Search at a specific depth with alpha-beta pruning and TT."""
        best_score = -float("inf")
        best_move = None
        alpha = -float("inf")
        beta = float("inf")

        # Compute initial hash
        zobrist_hash = self.zobrist.hash_board(board)

        # Try TT move first for better move ordering
        tt_move = self.tt.get_best_move(zobrist_hash)
        moves = self._ordered_moves(board, tt_move)

        for move in moves:
            if self._time_up():
                self.time_cutoff = True
                break

            row, col = move
            board.set(row, col, self.piece)
            new_hash = self.zobrist.update_hash(zobrist_hash, row, col, self.piece)

            score = self._alphabeta(board, new_hash, depth - 1, alpha, beta, is_maximizing=False)

            board.set(row, col, EMPTY)

            if score > best_score:
                best_score = score
                best_move = move
            alpha = max(alpha, best_score)

        if best_move is None:
            fallback_moves = _candidates(board, self.piece, self.opponent)
            fallback_move = fallback_moves[0] if fallback_moves else None
            return evaluate(board, self.piece, self.opponent), fallback_move

        # Store in TT
        self.tt.store(zobrist_hash, depth, int(best_score), EXACT, best_move)

        return int(best_score), best_move

    def _alphabeta(
        self,
        board: Board,
        zobrist_hash: int,
        depth: int,
        alpha: float,
        beta: float,
        is_maximizing: bool,
    ) -> int:
        """Alpha-beta search with transposition table."""
        self.states_explored += 1

        # Check time limit
        if self._time_up():
            self.time_cutoff = True
            return 0  # Return neutral score on timeout

        # Check TT
        tt_result = self.tt.probe(zobrist_hash, depth, alpha, beta)
        if tt_result is not None:
            return tt_result[0]

        # Terminal check
        terminal = self._terminal_score(board, depth)
        if terminal is not None:
            return terminal

        if depth == 0:
            score = evaluate(board, self.piece, self.opponent)
            self.tt.store(zobrist_hash, depth, score, EXACT)
            return score

        # Get move ordering hint from TT
        tt_move = self.tt.get_best_move(zobrist_hash)
        moves = self._ordered_moves(board, tt_move)

        if is_maximizing:
            value = -float("inf")
            best_move = None
            original_alpha = alpha

            for row, col in moves:
                board.set(row, col, self.piece)
                new_hash = self.zobrist.update_hash(zobrist_hash, row, col, self.piece)

                score = self._alphabeta(board, new_hash, depth - 1, alpha, beta, False)

                board.set(row, col, EMPTY)

                if score > value:
                    value = score
                    best_move = (row, col)

                alpha = max(alpha, value)
                if alpha >= beta:
                    break  # Beta cutoff

            # Store in TT with appropriate flag
            if value <= original_alpha:
                flag = UPPER_BOUND
            elif value >= beta:
                flag = LOWER_BOUND
            else:
                flag = EXACT
            self.tt.store(zobrist_hash, depth, int(value), flag, best_move)

            return int(value)

        # Minimizing player
        value = float("inf")
        best_move = None
        original_alpha = alpha
        original_beta = beta

        for row, col in moves:
            board.set(row, col, self.opponent)
            new_hash = self.zobrist.update_hash(zobrist_hash, row, col, self.opponent)

            score = self._alphabeta(board, new_hash, depth - 1, alpha, beta, True)

            board.set(row, col, EMPTY)

            if score < value:
                value = score
                best_move = (row, col)

            beta = min(beta, value)
            if alpha >= beta:
                break  # Alpha cutoff

        # Store in TT with appropriate flag
        if value <= original_alpha:
            flag = UPPER_BOUND
        elif value >= original_beta:
            flag = LOWER_BOUND
        else:
            flag = EXACT
        self.tt.store(zobrist_hash, depth, int(value), flag, best_move)

        return int(value)

    def _ordered_moves(self, board: Board, tt_move: tuple[int, int] | None = None) -> list[tuple[int, int]]:
        """
        Move ordering: TT move first, then candidates.
        Cheap move ordering: prefer moves closer to the board center.
        No evaluate() calls here — keeps states_explored count fair vs Minimax.
        """
        candidates = _candidates(board, self.piece, self.opponent)

        # If TT suggests a move, try it first
        if tt_move and tt_move in candidates:
            # Move TT suggestion to front
            candidates.remove(tt_move)
            return [tt_move] + candidates

        return candidates

    def _terminal_score(self, board: Board, depth: int) -> int | None:
        """Check for terminal states."""
        winner = check_winner(board)
        if winner == self.piece:
            return WIN_SCORE + depth
        if winner == self.opponent:
            return -WIN_SCORE - depth
        if board.is_full():
            return 0
        return None

    def _time_up(self) -> bool:
        """Check if time budget is exceeded."""
        if self.time_budget <= 0:
            return False
        elapsed = time.perf_counter() - self.search_start_time
        return elapsed >= self.time_budget
