from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


DifficultyName = Literal["easy", "normal", "hard"]
GamePhase = Literal["opening", "midgame", "endgame"]


@dataclass(frozen=True)
class DifficultyConfig:
    name: DifficultyName
    label: str
    max_depth: int
    time_limit: float
    beam: dict[GamePhase, int]
    use_tt: bool
    move_ordering: bool


DIFFICULTIES: dict[DifficultyName, DifficultyConfig] = {
    "easy": DifficultyConfig(
        name="easy",
        label="Easy",
        max_depth=2,
        time_limit=0.3,
        beam={"opening": 6, "midgame": 10, "endgame": 8},
        use_tt=False,
        move_ordering=False,
    ),
    "normal": DifficultyConfig(
        name="normal",
        label="Normal",
        max_depth=4,
        time_limit=1.5,
        beam={"opening": 10, "midgame": 18, "endgame": 14},
        use_tt=True,
        move_ordering=True,
    ),
    "hard": DifficultyConfig(
        name="hard",
        label="Hard",
        max_depth=6,
        time_limit=4.0,
        beam={"opening": 14, "midgame": 30, "endgame": 22},
        use_tt=True,
        move_ordering=True,
    ),
}

DEFAULT_DIFFICULTY: DifficultyName = "normal"


def difficulty_choices() -> tuple[str, ...]:
    return tuple(DIFFICULTIES)


def get_difficulty(name: str | None) -> DifficultyConfig:
    key = (name or DEFAULT_DIFFICULTY).lower()
    if key not in DIFFICULTIES:
        available = ", ".join(difficulty_choices())
        raise KeyError(f"Unknown difficulty '{name}'. Available: {available}")
    return DIFFICULTIES[key]  # type: ignore[index]


def next_difficulty(name: str) -> DifficultyConfig:
    choices = list(difficulty_choices())
    index = choices.index(get_difficulty(name).name)
    return get_difficulty(choices[(index + 1) % len(choices)])
