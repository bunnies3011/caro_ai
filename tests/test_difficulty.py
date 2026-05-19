from __future__ import annotations

from source_code.agents.alphabeta_agent import AlphaBetaAgent
from source_code.agents.candidate_policy import board_phase
from source_code.config.difficulty import get_difficulty
from source_code.config.settings import PLAYER_O, PLAYER_X
from source_code.core.board import Board


def test_difficulty_presets_match_expected_search_budget() -> None:
    easy = get_difficulty("easy")
    normal = get_difficulty("normal")
    hard = get_difficulty("hard")

    assert (easy.max_depth, easy.time_limit, easy.use_tt, easy.move_ordering) == (2, 0.3, False, False)
    assert (normal.max_depth, normal.time_limit, normal.use_tt, normal.move_ordering) == (4, 1.5, True, True)
    assert (hard.max_depth, hard.time_limit, hard.use_tt, hard.move_ordering) == (6, 4.0, True, True)

    assert easy.beam["opening"] < normal.beam["opening"] < hard.beam["opening"]
    assert easy.beam["midgame"] < normal.beam["midgame"] < hard.beam["midgame"]
    assert easy.beam["endgame"] < normal.beam["endgame"] < hard.beam["endgame"]


def test_agent_applies_difficulty_config() -> None:
    agent = AlphaBetaAgent(PLAYER_X, depth=None, difficulty="easy")

    assert agent.depth == 2
    assert agent.time_budget == 0.3
    assert agent.use_tt is False
    assert agent.move_ordering is False


def test_explicit_depth_overrides_difficulty_depth_only() -> None:
    agent = AlphaBetaAgent(PLAYER_X, depth=5, difficulty="easy")

    assert agent.depth == 5
    assert agent.time_budget == 0.3
    assert agent.use_tt is False


def test_candidate_limit_uses_phase_beam() -> None:
    board = Board(9, 9)
    hard_agent = AlphaBetaAgent(PLAYER_X, depth=None, difficulty="hard")

    assert board_phase(board) == "opening"
    assert hard_agent.candidate_limit(board) == 14

    for index, (row, col) in enumerate(board.available_moves()[:25]):
        board.set(row, col, PLAYER_X if index % 2 == 0 else PLAYER_O)

    assert board_phase(board) == "midgame"
    assert hard_agent.candidate_limit(board) == 30
