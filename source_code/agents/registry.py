from __future__ import annotations

from source_code.agents.alphabeta_agent import AlphaBetaAgent
from source_code.agents.base_agent import BaseAgent
from source_code.agents.minimax_agent import MinimaxAgent


class AgentRegistry:
    _agents: dict[str, type[BaseAgent]] = {}

    @classmethod
    def register(cls, key: str, agent_cls: type[BaseAgent]) -> None:
        cls._agents[key] = agent_cls

    @classmethod
    def create(cls, key: str, piece: str, depth: int | None = 3, **kwargs: object) -> BaseAgent:
        if key not in cls._agents:
            available = ", ".join(cls.available())
            raise KeyError(f"Unknown agent '{key}'. Available: {available}")
        return cls._agents[key](piece=piece, depth=depth, **kwargs)

    @classmethod
    def available(cls) -> list[str]:
        return sorted(cls._agents)

    @classmethod
    def display_names(cls) -> dict[str, str]:
        return {key: agent_cls.display_name for key, agent_cls in cls._agents.items()}


AgentRegistry.register("minimax", MinimaxAgent)
AgentRegistry.register("alphabeta", AlphaBetaAgent)
