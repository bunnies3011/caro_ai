from __future__ import annotations

import time
from abc import ABC, abstractmethod
from typing import Any

from source_code.config.settings import PLAYER_O, PLAYER_X
from source_code.core.board import Board


class BaseAgent(ABC):
    name = "base"
    display_name = "Base Agent"

    def __init__(self, piece: str, depth: int = 3, time_budget: float | None = None, **kwargs: Any) -> None:
        if piece not in {PLAYER_X, PLAYER_O}:
            raise ValueError("Agent piece must be X or O")
        self.piece = piece
        self.opponent = PLAYER_O if piece == PLAYER_X else PLAYER_X
        self.depth = max(1, depth)
        self.time_budget = time_budget
        self.states_explored = 0
        self.elapsed_time = 0.0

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

