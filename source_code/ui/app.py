from __future__ import annotations

from queue import Queue
from threading import Thread
from typing import Any

from source_code.agents.registry import AgentRegistry
from source_code.config.settings import (
    BOARD_MARGIN,
    CELL_SIZE,
    FPS,
    PLAYER_O,
    PLAYER_X,
    SIDEBAR_WIDTH,
)
from source_code.core.game import GameManager
from source_code.ui.controls import Button, SidebarControls
from source_code.ui.renderer import Renderer


def run_app(agent_key: str = "alphabeta", depth: int = 3, board_size: int = 15) -> None:
    try:
        import pygame
    except ImportError as exc:
        raise SystemExit("Pygame is not installed. Run: pip install -r requirements.txt") from exc

    pygame.init()
    width = BOARD_MARGIN * 3 + CELL_SIZE * board_size + SIDEBAR_WIDTH
    height = BOARD_MARGIN * 2 + CELL_SIZE * board_size
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Caro AI")
    clock = pygame.time.Clock()

    app = CaroApp(pygame, screen, agent_key, depth, board_size)
    app.run(clock)
    pygame.quit()


class CaroApp:
    def __init__(self, pygame_module: Any, screen: Any, agent_key: str, depth: int, board_size: int) -> None:
        self.pg = pygame_module
        self.screen = screen
        self.agent_key = agent_key
        self.depth = depth
        self.board_size = board_size
        self.agent_keys = AgentRegistry.available()
        self.game = GameManager(board_size, board_size)
        self.renderer = Renderer(pygame_module, screen, board_size)
        self.controls = SidebarControls()
        self.ai_queue: Queue[dict[str, object]] = Queue()
        self.ai_thread: Thread | None = None
        self.ai_move_count: int | None = None
        self.last_ai_info: dict[str, object] | None = None
        self.running = True
        self.state = "PLAYING"
        self._rebuild_buttons()

    def run(self, clock: Any) -> None:
        while self.running:
            self._handle_events()
            self._maybe_start_ai()
            self._consume_ai_result()
            self.renderer.draw(
                self.game,
                self.controls.buttons,
                self.agent_key,
                self.depth,
                self.last_ai_info,
                self.ai_thread is not None,
            )
            self.pg.display.flip()
            clock.tick(FPS)

    def _handle_events(self) -> None:
        for event in self.pg.event.get():
            if event.type == self.pg.QUIT:
                self.running = False
            elif event.type == self.pg.MOUSEBUTTONDOWN and event.button == 1:
                if self.controls.handle_click(event.pos):
                    continue
                self._handle_board_click(event.pos)

    def _handle_board_click(self, pos: tuple[int, int]) -> None:
        if self.state != "PLAYING" or self.game.game_over or self.game.current_piece != PLAYER_X:
            return
        cell = self.renderer.board_cell_at(pos)
        if cell is None:
            return
        if self.game.make_move(cell[0], cell[1]):
            self._rebuild_buttons()

    def _maybe_start_ai(self) -> None:
        if self.state != "PLAYING" or self.game.game_over or self.game.current_piece != PLAYER_O:
            return
        if self.ai_thread is not None:
            return
        board_snapshot = self.game.board.copy()
        move_count = len(self.game.move_history)
        agent = AgentRegistry.create(self.agent_key, PLAYER_O, self.depth)
        self.ai_move_count = move_count
        self.ai_thread = Thread(target=self._run_ai, args=(agent, board_snapshot), daemon=True)
        self.ai_thread.start()
        self._rebuild_buttons()

    def _run_ai(self, agent: Any, board: Any) -> None:
        self.ai_queue.put(agent.get_move(board))

    def _consume_ai_result(self) -> None:
        if self.ai_thread is None or self.ai_queue.empty():
            return
        info = self.ai_queue.get()
        self.ai_thread.join(timeout=0.01)
        self.ai_thread = None
        if self.game.game_over or self.game.current_piece != PLAYER_O:
            return
        if self.ai_move_count != len(self.game.move_history):
            return
        move = info.get("move")
        if move is not None:
            row, col = move
            self.game.make_move(int(row), int(col))
            self.last_ai_info = info
            self._rebuild_buttons()

    def _rebuild_buttons(self) -> None:
        rect = self.pg.Rect
        x = self.renderer.sidebar_x + 20
        y = BOARD_MARGIN + 350
        w = SIDEBAR_WIDTH - 40
        h = 38
        gap = 10
        busy = self.ai_thread is not None
        self.controls.set_buttons(
            [
                Button(rect(x, y, w, h), "Agent", self._cycle_agent, not busy),
                Button(rect(x, y + (h + gap), w // 2 - 5, h), "- Depth", self._decrease_depth, not busy),
                Button(rect(x + w // 2 + 5, y + (h + gap), w // 2 - 5, h), "+ Depth", self._increase_depth, not busy),
                Button(rect(x, y + 2 * (h + gap), w, h), "New Game", self._new_game, not busy),
                Button(rect(x, y + 3 * (h + gap), w, h), "Undo", self._undo, not busy and bool(self.game.move_history)),
                Button(rect(x, y + 4 * (h + gap), w, h), "Exit", self._exit, True),
            ]
        )

    def _cycle_agent(self) -> None:
        idx = self.agent_keys.index(self.agent_key)
        self.agent_key = self.agent_keys[(idx + 1) % len(self.agent_keys)]

    def _increase_depth(self) -> None:
        self.depth += 1

    def _decrease_depth(self) -> None:
        self.depth = max(1, self.depth - 1)

    def _new_game(self) -> None:
        self.game.reset()
        self.last_ai_info = None
        self.state = "PLAYING"
        self._rebuild_buttons()

    def _undo(self) -> None:
        if self.game.current_piece == PLAYER_X and len(self.game.move_history) >= 2:
            self.game.undo()
            self.game.undo()
        else:
            self.game.undo()
        self.last_ai_info = None
        self._rebuild_buttons()

    def _exit(self) -> None:
        self.running = False
