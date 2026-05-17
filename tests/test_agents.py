"""Tests for agents — Minimax vs Alpha-Beta score equality, basic sanity checks."""
from __future__ import annotations

import pytest

from source_code.agents.alphabeta_agent import AlphaBetaAgent
from source_code.agents.minimax_agent import MinimaxAgent
from source_code.agents.registry import AgentRegistry
from source_code.config.settings import PLAYER_O, PLAYER_X
from source_code.core.board import Board


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _board(moves: list[tuple[int, int, str]], rows: int = 9, cols: int = 9) -> Board:
    b = Board(rows, cols)
    for r, c, p in moves:
        b.set(r, c, p)
    return b


def _mid_board(rows: int = 9) -> Board:
    mid = rows // 2
    return _board(
        [
            (mid, mid, PLAYER_X),
            (mid, mid + 1, PLAYER_O),
            (mid - 1, mid, PLAYER_X),
            (mid + 1, mid, PLAYER_O),
            (mid - 1, mid - 1, PLAYER_X),
            (mid + 1, mid + 1, PLAYER_O),
        ],
        rows,
        rows,
    )


# ---------------------------------------------------------------------------
# BaseAgent contract
# ---------------------------------------------------------------------------

class TestBaseAgentContract:
    def test_get_move_returns_required_keys(self) -> None:
        agent = MinimaxAgent(PLAYER_X, depth=1)
        info = agent.get_move(Board(9, 9))
        for key in ("move", "score", "states_explored", "elapsed_time", "agent_name"):
            assert key in info, f"Missing key: {key}"

    def test_move_is_valid_position(self) -> None:
        agent = AlphaBetaAgent(PLAYER_X, depth=1)
        info = agent.get_move(Board(9, 9))
        move = info["move"]
        assert move is not None
        row, col = move
        assert 0 <= row < 9
        assert 0 <= col < 9

    def test_states_explored_positive(self) -> None:
        agent = MinimaxAgent(PLAYER_X, depth=2)
        info = agent.get_move(_mid_board())
        assert info["states_explored"] > 0

    def test_elapsed_time_positive(self) -> None:
        agent = AlphaBetaAgent(PLAYER_X, depth=2)
        info = agent.get_move(_mid_board())
        assert info["elapsed_time"] > 0


# ---------------------------------------------------------------------------
# Minimax vs Alpha-Beta score equality (key Level 3 requirement)
# ---------------------------------------------------------------------------

class TestMinimaxVsAlphaBeta:
    """Alpha-Beta must return the same score as Minimax at the same depth.
    Both agents now use get_adjacent_moves() for move ordering, so scores
    and chosen moves should be identical when there is a unique best move.
    """

    @pytest.mark.parametrize("depth", [1, 2, 3])
    def test_same_score_on_mid_board(self, depth: int) -> None:
        board = _mid_board()
        mm = MinimaxAgent(PLAYER_X, depth=depth)
        ab = AlphaBetaAgent(PLAYER_X, depth=depth)
        mm_info = mm.get_move(board)
        ab_info = ab.get_move(board)
        assert mm_info["score"] == ab_info["score"], (
            f"Score mismatch at depth {depth}: "
            f"Minimax={mm_info['score']}, AlphaBeta={ab_info['score']}"
        )

    @pytest.mark.parametrize("depth", [1, 2])
    def test_same_move_on_mid_board(self, depth: int) -> None:
        board = _mid_board()
        mm = MinimaxAgent(PLAYER_X, depth=depth)
        ab = AlphaBetaAgent(PLAYER_X, depth=depth)
        mm_info = mm.get_move(board)
        ab_info = ab.get_move(board)
        assert mm_info["move"] == ab_info["move"], (
            f"Move mismatch at depth {depth}: "
            f"Minimax={mm_info['move']}, AlphaBeta={ab_info['move']}"
        )

    @pytest.mark.parametrize("depth", [1, 2, 3])
    def test_alphabeta_visits_fewer_or_equal_states(self, depth: int) -> None:
        board = _mid_board()
        mm = MinimaxAgent(PLAYER_X, depth=depth)
        ab = AlphaBetaAgent(PLAYER_X, depth=depth)
        mm_info = mm.get_move(board)
        ab_info = ab.get_move(board)
        assert ab_info["states_explored"] <= mm_info["states_explored"], (
            f"AB visited more states than Minimax at depth {depth}: "
            f"AB={ab_info['states_explored']}, MM={mm_info['states_explored']}"
        )


# ---------------------------------------------------------------------------
# Win / block detection
# ---------------------------------------------------------------------------

class TestAgentTactics:
    def test_minimax_wins_immediately(self) -> None:
        """AI has 3-in-a-row with open ends; should complete to 4."""
        mid = 4
        board = _board(
            [
                (mid, mid - 1, PLAYER_X),
                (mid, mid, PLAYER_X),
                (mid, mid + 1, PLAYER_X),
                (mid - 1, mid, PLAYER_O),
                (mid + 1, mid, PLAYER_O),
            ]
        )
        agent = MinimaxAgent(PLAYER_X, depth=1)
        info = agent.get_move(board)
        move = info["move"]
        assert move is not None
        # Winning move must be (mid, mid-2) or (mid, mid+2)
        assert move in {(mid, mid - 2), (mid, mid + 2)}

    def test_alphabeta_blocks_opponent(self) -> None:
        """Opponent has 3-in-a-row; AI (X) must block."""
        mid = 4
        board = _board(
            [
                (mid - 2, mid, PLAYER_O),
                (mid - 1, mid, PLAYER_O),
                (mid, mid, PLAYER_O),
                (mid, mid - 1, PLAYER_X),
                (mid + 1, mid - 1, PLAYER_X),
            ]
        )
        agent = AlphaBetaAgent(PLAYER_X, depth=2)
        info = agent.get_move(board)
        move = info["move"]
        assert move is not None
        # Block at (mid+1, mid) or (mid-3, mid)
        assert move in {(mid + 1, mid), (mid - 3, mid)}

    def test_blocks_diagonal_threat_near_edge(self) -> None:
        """Regression: AI must block a diagonal 3-in-a-row even when the
        blocking cell is far from center (was being cut by MAX_CANDIDATES).
        Requires depth=2 so the agent can see X winning on the next move."""
        # Diagonal from (1,1) to (3,3) — blocking cell (4,4) or (0,0)
        board = _board(
            [
                (1, 1, PLAYER_X),
                (2, 2, PLAYER_X),
                (3, 3, PLAYER_X),
                (4, 5, PLAYER_O),
                (5, 5, PLAYER_O),
            ]
        )
        agent = AlphaBetaAgent(PLAYER_O, depth=2)
        info = agent.get_move(board)
        move = info["move"]
        assert move is not None
        # Must block at (4,4) or (0,0) to prevent X from winning
        assert move in {(4, 4), (0, 0)}, f"Expected block at (4,4) or (0,0), got {move}"

    def test_blocks_horizontal_threat_at_edge(self) -> None:
        """Regression: AI must block a horizontal 3-in-a-row that has only ONE
        open end (the other end is at the board edge — col 0 is the wall).
        Requires depth=2 so the agent can see X winning on the next move."""
        # X has (0,0)(0,1)(0,2) — left end is board edge (blocked), right end (0,3) is open
        board = _board(
            [
                (0, 0, PLAYER_X),
                (0, 1, PLAYER_X),
                (0, 2, PLAYER_X),
                (4, 4, PLAYER_O),
                (5, 4, PLAYER_O),
            ]
        )
        agent = AlphaBetaAgent(PLAYER_O, depth=2)
        info = agent.get_move(board)
        move = info["move"]
        assert move is not None
        # Must block at (0,3) — the only open end
        assert move == (0, 3), f"Expected block at (0,3), got {move}"


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

class TestAgentRegistry:
    def test_available_contains_both_agents(self) -> None:
        available = AgentRegistry.available()
        assert "minimax" in available
        assert "alphabeta" in available

    def test_create_minimax(self) -> None:
        agent = AgentRegistry.create("minimax", PLAYER_X, depth=2)
        assert isinstance(agent, MinimaxAgent)
        assert agent.piece == PLAYER_X
        assert agent.depth == 2

    def test_create_alphabeta(self) -> None:
        agent = AgentRegistry.create("alphabeta", PLAYER_O, depth=3)
        assert isinstance(agent, AlphaBetaAgent)
        assert agent.piece == PLAYER_O

    def test_create_unknown_raises(self) -> None:
        with pytest.raises(KeyError):
            AgentRegistry.create("unknown_agent", PLAYER_X)
