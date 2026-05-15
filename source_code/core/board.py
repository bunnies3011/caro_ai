from __future__ import annotations

from dataclasses import dataclass, field

from source_code.config.settings import BOARD_COLS, BOARD_ROWS, EMPTY, MIN_BOARD_SIZE


@dataclass
class Board:
    rows: int = BOARD_ROWS
    cols: int = BOARD_COLS
    grid: list[list[str]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.rows < MIN_BOARD_SIZE or self.cols < MIN_BOARD_SIZE:
            raise ValueError(f"Board must be at least {MIN_BOARD_SIZE}x{MIN_BOARD_SIZE}")
        if not self.grid:
            self.grid = [[EMPTY for _ in range(self.cols)] for _ in range(self.rows)]
        if len(self.grid) != self.rows or any(len(row) != self.cols for row in self.grid):
            raise ValueError("Grid dimensions do not match board size")

    def in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.rows and 0 <= col < self.cols

    def get(self, row: int, col: int) -> str:
        self._require_bounds(row, col)
        return self.grid[row][col]

    def set(self, row: int, col: int, piece: str) -> None:
        self._require_bounds(row, col)
        self.grid[row][col] = piece

    def is_empty(self, row: int, col: int) -> bool:
        return self.get(row, col) == EMPTY

    def is_full(self) -> bool:
        return all(cell != EMPTY for row in self.grid for cell in row)

    def has_pieces(self) -> bool:
        return any(cell != EMPTY for row in self.grid for cell in row)

    def available_moves(self) -> list[tuple[int, int]]:
        return [
            (row, col)
            for row in range(self.rows)
            for col in range(self.cols)
            if self.grid[row][col] == EMPTY
        ]

    def copy(self) -> Board:
        return Board(self.rows, self.cols, [row[:] for row in self.grid])

    def to_hash(self) -> str:
        return "".join("".join(row) for row in self.grid)

    def _require_bounds(self, row: int, col: int) -> None:
        if not self.in_bounds(row, col):
            raise IndexError(f"Cell ({row}, {col}) is outside the board")

    def __str__(self) -> str:
        header = "   " + " ".join(f"{col:2d}" for col in range(self.cols))
        lines = [header]
        for row_idx, row in enumerate(self.grid):
            lines.append(f"{row_idx:2d} " + " ".join(f" {cell}" for cell in row))
        return "\n".join(lines)

