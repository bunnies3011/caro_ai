from __future__ import annotations

from typing import Any

from source_code.config.settings import BOARD_MARGIN, CELL_SIZE, EMPTY, SIDEBAR_WIDTH
from source_code.core.game import GameManager
from source_code.ui.controls import Button


class Renderer:
    def __init__(self, pygame_module: Any, screen: Any, board_size: int) -> None:
        self.pg = pygame_module
        self.screen = screen
        self.board_size = board_size
        self.board_px = CELL_SIZE * board_size
        self.sidebar_x = BOARD_MARGIN * 2 + self.board_px
        self.font = self.pg.font.SysFont("arial", 18)
        self.title_font = self.pg.font.SysFont("arial", 24, bold=True)
        self.small_font = self.pg.font.SysFont("arial", 15)

        self.colors = {
            "bg": (242, 244, 247),
            "board": (229, 188, 114),
            "grid": (67, 52, 35),
            "x": (28, 47, 78),
            "o": (160, 36, 47),
            "last": (37, 99, 235),
            "win": (22, 163, 74),
            "sidebar": (255, 255, 255),
            "button": (229, 231, 235),
            "button_hover": (209, 213, 219),
            "button_disabled": (243, 244, 246),
            "text": (17, 24, 39),
            "muted": (107, 114, 128),
        }

    def draw(
        self,
        game: GameManager,
        buttons: list[Button],
        agent_key: str,
        depth: int,
        last_ai_info: dict[str, object] | None,
        ai_thinking: bool,
        ai_piece: str = "O",
        ai_vs_ai: bool = False,
        agent_key_x: str = "",
        agent_key_o: str = "",
        depth2: int = 3,
        games_played: int = 0,
        num_games: int = 1,
        wins: dict[str, int] | None = None,
        tournament_started: bool = False,
        human_vs_human: bool = False,
        difficulty_label: str = "Normal",
    ) -> None:
        self.screen.fill(self.colors["bg"])
        self._draw_board(game)
        self._draw_sidebar(
            game, buttons, agent_key, depth, last_ai_info, ai_thinking,
            ai_piece, ai_vs_ai, agent_key_x, agent_key_o, depth2,
            games_played, num_games, wins, tournament_started,
            human_vs_human,
            difficulty_label,
        )

    def board_cell_at(self, pos: tuple[int, int]) -> tuple[int, int] | None:
        x, y = pos
        left = BOARD_MARGIN
        top = BOARD_MARGIN
        if not (left <= x < left + self.board_px and top <= y < top + self.board_px):
            return None
        return (y - top) // CELL_SIZE, (x - left) // CELL_SIZE

    def _draw_board(self, game: GameManager) -> None:
        pg = self.pg
        board_rect = pg.Rect(BOARD_MARGIN, BOARD_MARGIN, self.board_px, self.board_px)
        pg.draw.rect(self.screen, self.colors["board"], board_rect, border_radius=6)

        for idx in range(game.rows + 1):
            x = BOARD_MARGIN + idx * CELL_SIZE
            y = BOARD_MARGIN + idx * CELL_SIZE
            pg.draw.line(self.screen, self.colors["grid"], (x, BOARD_MARGIN), (x, BOARD_MARGIN + self.board_px), 1)
            pg.draw.line(self.screen, self.colors["grid"], (BOARD_MARGIN, y), (BOARD_MARGIN + self.board_px, y), 1)

        winning = set(game.winning_line)
        last_move = game.move_history[-1][:2] if game.move_history else None
        for row in range(game.rows):
            for col in range(game.cols):
                piece = game.board.grid[row][col]
                if piece == EMPTY:
                    continue
                center = (
                    BOARD_MARGIN + col * CELL_SIZE + CELL_SIZE // 2,
                    BOARD_MARGIN + row * CELL_SIZE + CELL_SIZE // 2,
                )
                if (row, col) in winning:
                    pg.draw.circle(self.screen, self.colors["win"], center, CELL_SIZE // 2 - 4, width=4)
                if piece == "X":
                    offset = CELL_SIZE // 3
                    pg.draw.line(
                        self.screen,
                        self.colors["x"],
                        (center[0] - offset, center[1] - offset),
                        (center[0] + offset, center[1] + offset),
                        4,
                    )
                    pg.draw.line(
                        self.screen,
                        self.colors["x"],
                        (center[0] + offset, center[1] - offset),
                        (center[0] - offset, center[1] + offset),
                        4,
                    )
                else:
                    pg.draw.circle(self.screen, self.colors["o"], center, CELL_SIZE // 3, width=4)

                if last_move == (row, col):
                    pg.draw.circle(self.screen, self.colors["last"], center, 5)

    def _draw_sidebar(
        self,
        game: GameManager,
        buttons: list[Button],
        agent_key: str,
        depth: int,
        last_ai_info: dict[str, object] | None,
        ai_thinking: bool,
        ai_piece: str = "O",
        ai_vs_ai: bool = False,
        agent_key_x: str = "",
        agent_key_o: str = "",
        depth2: int = 3,
        games_played: int = 0,
        num_games: int = 1,
        wins: dict[str, int] | None = None,
        tournament_started: bool = False,
        human_vs_human: bool = False,
        difficulty_label: str = "Normal",
    ) -> None:
        pg = self.pg
        sidebar_rect = pg.Rect(self.sidebar_x, BOARD_MARGIN, SIDEBAR_WIDTH, self.board_px)
        pg.draw.rect(self.screen, self.colors["sidebar"], sidebar_rect, border_radius=6)

        self._text("Caro AI", self.sidebar_x + 20, BOARD_MARGIN + 18, self.title_font)
        status = "AI thinking..." if ai_thinking else self._status_text(game)
        self._text(status, self.sidebar_x + 20, BOARD_MARGIN + 56, self.font)

        if ai_vs_ai:
            ax = agent_key_x or agent_key
            ao = agent_key_o or agent_key
            # Show current round's actual assignment (may be swapped from config)
            swapped = tournament_started and (games_played % 2 == 1)
            swap_tag = " ↔" if swapped else ""
            self._text(
                f"X: {ax} (d={depth}){swap_tag}",
                self.sidebar_x + 20, BOARD_MARGIN + 84, self.small_font, self.colors["muted"],
            )
            self._text(
                f"O: {ao} (d={depth2}){swap_tag}",
                self.sidebar_x + 20, BOARD_MARGIN + 102, self.small_font, self.colors["muted"],
            )
            if tournament_started:
                self._text(
                    f"Game {min(games_played + 1, num_games)} / {num_games}",
                    self.sidebar_x + 20, BOARD_MARGIN + 122, self.font,
                )
            else:
                self._text(
                    f"Games: {num_games}  (press Start)",
                    self.sidebar_x + 20, BOARD_MARGIN + 122, self.font, self.colors["muted"],
                )
            self._text(
                f"Difficulty: {difficulty_label}  d={depth}",
                self.sidebar_x + 20, BOARD_MARGIN + 148, self.small_font, self.colors["muted"],
            )
            self._text(f"Moves: {len(game.move_history)}", self.sidebar_x + 20, BOARD_MARGIN + 172, self.font)
            if wins and tournament_started:
                w1 = wins.get(ax, 0)
                w2 = wins.get(ao, 0)
                draws = wins.get("draw", 0)
                self._text(
                    f"{ax}: {w1}W  {ao}: {w2}W  D:{draws}",
                    self.sidebar_x + 20, BOARD_MARGIN + 196, self.small_font, self.colors["muted"],
                )
        elif human_vs_human:
            self._text(
                "X: Human  |  O: Human",
                self.sidebar_x + 20, BOARD_MARGIN + 84, self.small_font, self.colors["muted"],
            )
            self._text(f"Turn: {game.current_piece}", self.sidebar_x + 20, BOARD_MARGIN + 112, self.font)
            self._text(f"Moves: {len(game.move_history)}", self.sidebar_x + 20, BOARD_MARGIN + 140, self.font)
        else:
            human_piece = "O" if ai_piece == "X" else "X"
            self._text(
                f"You: {human_piece}  |  AI: {ai_piece}",
                self.sidebar_x + 20, BOARD_MARGIN + 84, self.small_font, self.colors["muted"],
            )
            self._text(f"Agent: {agent_key}", self.sidebar_x + 20, BOARD_MARGIN + 106, self.font)
            self._text(
                f"Difficulty: {difficulty_label}  d={depth}",
                self.sidebar_x + 20, BOARD_MARGIN + 134, self.font,
            )
            self._text(f"Moves: {len(game.move_history)}", self.sidebar_x + 20, BOARD_MARGIN + 162, self.font)

        if last_ai_info:
            y = BOARD_MARGIN + (222 if ai_vs_ai else 190)
            self._text("Last AI move", self.sidebar_x + 20, y, self.font)
            self._text(f"Move: {last_ai_info.get('move')}", self.sidebar_x + 20, y + 26, self.small_font)
            self._text(f"Score: {last_ai_info.get('score')}", self.sidebar_x + 20, y + 48, self.small_font)
            self._text(f"States: {last_ai_info.get('states_explored')}", self.sidebar_x + 20, y + 70, self.small_font)
            elapsed = float(last_ai_info.get("elapsed_time", 0.0))
            self._text(f"Time: {elapsed:.3f}s", self.sidebar_x + 20, y + 92, self.small_font)

        mouse = pg.mouse.get_pos()
        for button in buttons:
            color = self.colors["button_disabled"]
            if button.enabled:
                color = self.colors["button_hover"] if button.rect.collidepoint(mouse) else self.colors["button"]
            pg.draw.rect(self.screen, color, button.rect, border_radius=6)
            label = self.font.render(button.label, True, self.colors["text"] if button.enabled else self.colors["muted"])
            label_rect = label.get_rect(center=button.rect.center)
            self.screen.blit(label, label_rect)

    def _status_text(self, game: GameManager) -> str:
        if game.winner:
            return f"Winner: {game.winner}"
        if game.is_draw:
            return "Draw"
        return f"Turn: {game.current_piece}"

    def _text(self, text: str, x: int, y: int, font: Any, color: tuple[int, int, int] | None = None) -> None:
        surface = font.render(text, True, color or self.colors["text"])
        self.screen.blit(surface, (x, y))
