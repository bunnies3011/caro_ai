"""Zobrist hashing and transposition table for game tree search optimization."""
from __future__ import annotations

import random
from typing import Literal

from source_code.config.settings import BOARD_COLS, BOARD_ROWS, EMPTY, PLAYER_O, PLAYER_X

# Transposition table entry types
EXACT = "exact"
LOWER_BOUND = "lower"
UPPER_BOUND = "upper"

TTEntryType = Literal["exact", "lower", "upper"]


class ZobristHash:
    """Zobrist hashing for board positions.

    Generates random 64-bit integers for each (row, col, piece) combination.
    The hash of a board is the XOR of all occupied cell hashes.
    """

    def __init__(self, rows: int = BOARD_ROWS, cols: int = BOARD_COLS, seed: int = 42) -> None:
        """Initialize Zobrist hash tables.

        Args:
            rows: Number of board rows
            cols: Number of board columns
            seed: Random seed for reproducibility
        """
        self.rng = random.Random(seed)
        self.rows = rows
        self.cols = cols

        # table[row][col][piece] -> random 64-bit int
        # piece: 0=X, 1=O
        self.table: list[list[list[int]]] = [
            [[self.rng.getrandbits(64) for _ in range(2)] for _ in range(cols)]
            for _ in range(rows)
        ]

    def ensure_size(self, rows: int, cols: int) -> None:
        """Grow the hash table if a larger board is used."""
        if rows <= self.rows and cols <= self.cols:
            return

        if cols > self.cols:
            for row in self.table:
                row.extend([[self.rng.getrandbits(64) for _ in range(2)] for _ in range(cols - self.cols)])
            self.cols = cols

        if rows > self.rows:
            self.table.extend(
                [
                    [[self.rng.getrandbits(64) for _ in range(2)] for _ in range(self.cols)]
                    for _ in range(rows - self.rows)
                ]
            )
            self.rows = rows

    def hash_board(self, board: object) -> int:
        """Compute Zobrist hash for entire board.

        Args:
            board: Board object with get(row, col) method

        Returns:
            64-bit hash value
        """
        h = 0
        # Use actual board dimensions, not self.rows/cols
        board_rows = getattr(board, 'rows', self.rows)
        board_cols = getattr(board, 'cols', self.cols)
        self.ensure_size(board_rows, board_cols)
        for r in range(board_rows):
            for c in range(board_cols):
                piece = board.get(r, c)  # type: ignore
                if piece == PLAYER_X:
                    h ^= self.table[r][c][0]
                elif piece == PLAYER_O:
                    h ^= self.table[r][c][1]
        return h

    def update_hash(self, current_hash: int, row: int, col: int, piece: str) -> int:
        """Incrementally update hash after a move.

        Args:
            current_hash: Current board hash
            row: Move row
            col: Move column
            piece: Piece placed (PLAYER_X or PLAYER_O)

        Returns:
            Updated hash value
        """
        self.ensure_size(row + 1, col + 1)
        piece_idx = 0 if piece == PLAYER_X else 1
        return current_hash ^ self.table[row][col][piece_idx]


class TranspositionTable:
    """Transposition table for caching search results.

    Stores (hash, depth, score, flag, best_move) tuples.
    Uses replacement strategy: always replace if new entry has greater depth.
    """

    def __init__(self, size_mb: int = 64) -> None:
        """Initialize transposition table.

        Args:
            size_mb: Approximate memory size in megabytes
        """
        # Each entry: ~40 bytes (hash=8, depth=4, score=4, flag=1, move=16, padding)
        # size_mb * 1024 * 1024 / 40 ≈ entries
        self.size = (size_mb * 1024 * 1024) // 40
        self.table: dict[int, tuple[int, int, TTEntryType, tuple[int, int] | None]] = {}
        self.hits = 0
        self.misses = 0

    def store(
        self,
        zobrist_hash: int,
        depth: int,
        score: int,
        flag: TTEntryType,
        best_move: tuple[int, int] | None = None,
    ) -> None:
        """Store a search result.

        Args:
            zobrist_hash: Board position hash
            depth: Search depth
            score: Evaluated score
            flag: Entry type (exact, lower_bound, upper_bound)
            best_move: Best move found at this position
        """
        # Replacement strategy: replace if new depth >= old depth
        if zobrist_hash in self.table:
            old_depth = self.table[zobrist_hash][0]
            if depth < old_depth:
                return  # Keep deeper entry

        self.table[zobrist_hash] = (depth, score, flag, best_move)

        # Simple eviction: if table grows too large, clear oldest half
        if len(self.table) > self.size:
            # Clear half the entries (simple strategy)
            keys_to_remove = list(self.table.keys())[: len(self.table) // 2]
            for key in keys_to_remove:
                del self.table[key]

    def probe(
        self,
        zobrist_hash: int,
        depth: int,
        alpha: float,
        beta: float,
    ) -> tuple[int, tuple[int, int] | None] | None:
        """Probe transposition table for cached result.

        Args:
            zobrist_hash: Board position hash
            depth: Current search depth
            alpha: Alpha bound
            beta: Beta bound

        Returns:
            (score, best_move) if usable entry found, None otherwise
        """
        if zobrist_hash not in self.table:
            self.misses += 1
            return None

        stored_depth, score, flag, best_move = self.table[zobrist_hash]

        # Only use if stored depth >= current depth
        if stored_depth < depth:
            self.misses += 1
            return None

        self.hits += 1

        # Check if we can use this score
        if flag == EXACT:
            return (score, best_move)
        elif flag == LOWER_BOUND and score >= beta:
            return (score, best_move)
        elif flag == UPPER_BOUND and score <= alpha:
            return (score, best_move)

        # Can't use score, but return best_move for move ordering
        return None

    def get_best_move(self, zobrist_hash: int) -> tuple[int, int] | None:
        """Get best move from table without score validation.

        Useful for move ordering even when score can't be used.

        Args:
            zobrist_hash: Board position hash

        Returns:
            Best move if found, None otherwise
        """
        if zobrist_hash in self.table:
            return self.table[zobrist_hash][3]
        return None

    def clear(self) -> None:
        """Clear all entries."""
        self.table.clear()
        self.hits = 0
        self.misses = 0

    def stats(self) -> dict[str, int | float]:
        """Get statistics.

        Returns:
            Dictionary with hits, misses, size, hit_rate
        """
        total = self.hits + self.misses
        hit_rate = self.hits / total if total > 0 else 0.0
        return {
            "hits": self.hits,
            "misses": self.misses,
            "size": len(self.table),
            "hit_rate": hit_rate,
        }
