from __future__ import annotations

import time
from abc import ABC, abstractmethod
from typing import Any

from source_code.agents.candidate_policy import candidate_limit_for_board
from source_code.config.difficulty import DifficultyConfig, GamePhase, get_difficulty
from source_code.config.settings import PLAYER_O, PLAYER_X
from source_code.core.board import Board


class BaseAgent(ABC):
    name = "base"
    display_name = "Base Agent"

    def __init__(
        self,
        piece: str,
        depth: int | None = 3,
        time_budget: float | None = None,
        difficulty: str | None = None,
        beam: dict[GamePhase, int] | None = None,
        use_tt: bool | None = None,
        move_ordering: bool | None = None,
        **kwargs: Any,
    ) -> None:
        if piece not in {PLAYER_X, PLAYER_O}:
            raise ValueError("Agent piece must be X or O")
        self.difficulty_config: DifficultyConfig | None = get_difficulty(difficulty) if difficulty else None
        self.piece = piece
        self.opponent = PLAYER_O if piece == PLAYER_X else PLAYER_X
        configured_depth = self.difficulty_config.max_depth if self.difficulty_config else 3
        self.depth = max(1, depth if depth is not None else configured_depth)
        self.time_budget = time_budget
        self.beam = beam if beam is not None else (self.difficulty_config.beam if self.difficulty_config else None)
        self.use_tt = use_tt if use_tt is not None else (self.difficulty_config.use_tt if self.difficulty_config else True)
        self.move_ordering = (
            move_ordering
            if move_ordering is not None
            else (self.difficulty_config.move_ordering if self.difficulty_config else True)
        )
        self.states_explored = 0
        self.elapsed_time = 0.0

    def candidate_limit(self, board: Board) -> int:
        return candidate_limit_for_board(board, self.beam)

    @abstractmethod
    def _search(self, board: Board, depth: int, **kwargs: Any) -> tuple[int, tuple[int, int] | None]:
        """Return (score, move) for the current board."""

    def get_move(self, board: Board) -> dict[str, Any]:
        self.states_explored = 0
        start = time.perf_counter()
        score, move = self._search(board.copy(), self.depth)
        self.elapsed_time = time.perf_counter() - start
        return {
            "move": move,
            "score": score,
            "states_explored": self.states_explored,
            "elapsed_time": self.elapsed_time,
            "agent_name": self.name,
            "display_name": self.display_name,
        }
