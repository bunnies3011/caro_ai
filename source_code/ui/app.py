from __future__ import annotations

from queue import Queue
from threading import Thread
from typing import Any

from source_code.agents.registry import AgentRegistry
from source_code.config.difficulty import DEFAULT_DIFFICULTY, get_difficulty, next_difficulty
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


def run_app(
    agent_key: str = "alphabeta",
    depth: int = 3,
    board_size: int = 15,
    ai_first: bool = False,
    time_budget: float | None = None,
    human_vs_human: bool = False,
    difficulty: str = DEFAULT_DIFFICULTY,
) -> None:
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

    app = CaroApp(
        pygame,
        screen,
        agent_key,
        depth,
        board_size,
        ai_first=ai_first,
        time_budget=time_budget,
        human_vs_human=human_vs_human,
        difficulty=difficulty,
    )
    app.run(clock)
    pygame.quit()


class CaroApp:
    def __init__(
        self,
        pygame_module: Any,
        screen: Any,
        agent_key: str,
        depth: int,
        board_size: int,
        ai_first: bool = False,
        time_budget: float | None = None,
        human_vs_human: bool = False,
        difficulty: str = DEFAULT_DIFFICULTY,
    ) -> None:
        self.pg = pygame_module
        self.screen = screen
        self.board_size = board_size
        self.agent_keys = AgentRegistry.available()

        # Human vs AI settings
        self.agent_key = agent_key
        self.depth = depth
        self.ai_first = ai_first
        self.time_budget = time_budget
        self.difficulty = get_difficulty(difficulty).name

        # AI vs AI settings — default to different agents
        self.agent_key_x = "minimax"
        self.agent_key_o = "alphabeta"
        self.depth2 = depth

        # Mode flags
        self.human_vs_human = human_vs_human
        self.ai_vs_ai = False
        self.tournament_started = False   # True only after user clicks "Start Tournament"

        # Tournament state
        self.num_games = 1
        self.games_played = 0
        self.wins: dict[str, int] = {}
        self._next_game_timer: int = 0

        self.game = GameManager(board_size, board_size)
        self.renderer = Renderer(pygame_module, screen, board_size)
        self.controls = SidebarControls()
        self.ai_queue: Queue[dict[str, object]] = Queue()
        self.ai_thread: Thread | None = None
        self.ai_move_count: int | None = None
        self.last_ai_info: dict[str, object] | None = None
        self.running = True
        self._rebuild_buttons()

    # ------------------------------------------------------------------
    # Piece assignment (human vs AI)
    # ------------------------------------------------------------------

    @property
    def ai_piece(self) -> str:
        return PLAYER_X if self.ai_first else PLAYER_O

    @property
    def human_piece(self) -> str:
        return PLAYER_O if self.ai_first else PLAYER_X

    # ------------------------------------------------------------------
    # Tournament helpers
    # ------------------------------------------------------------------

    def _current_agent_x_key(self) -> str:
        """Even games → agent_key_x plays X; odd games → agent_key_o plays X."""
        return self.agent_key_x if self.games_played % 2 == 0 else self.agent_key_o

    def _current_agent_o_key(self) -> str:
        return self.agent_key_o if self.games_played % 2 == 0 else self.agent_key_x

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------

    def run(self, clock: Any) -> None:
        while self.running:
            self._handle_events()
            self._maybe_auto_next_game()
            self._maybe_start_ai()
            self._consume_ai_result()
            # In AI vs AI mode, pass the CURRENT round's actual X/O assignment
            # (roles swap every game, so this may differ from agent_key_x/o config)
            if self.ai_vs_ai and self.tournament_started:
                current_x = self._current_agent_x_key()
                current_o = self._current_agent_o_key()
            else:
                current_x = self.agent_key_x
                current_o = self.agent_key_o

            self.renderer.draw(
                self.game,
                self.controls.buttons,
                self.agent_key,
                self.depth,
                self.last_ai_info,
                self.ai_thread is not None,
                self.ai_piece,
                self.ai_vs_ai,
                current_x,
                current_o,
                self.depth2,
                self.games_played,
                self.num_games,
                self.wins,
                self.tournament_started,
                self.human_vs_human,
                get_difficulty(self.difficulty).label,
            )
            self.pg.display.flip()
            clock.tick(FPS)

    # ------------------------------------------------------------------
    # Event handling
    # ------------------------------------------------------------------

    def _handle_events(self) -> None:
        for event in self.pg.event.get():
            if event.type == self.pg.QUIT:
                self.running = False
            elif event.type == self.pg.MOUSEBUTTONDOWN and event.button == 1:
                if self.controls.handle_click(event.pos):
                    continue
                self._handle_board_click(event.pos)

    def _handle_board_click(self, pos: tuple[int, int]) -> None:
        if self.ai_vs_ai:
            return
        if self.game.game_over:
            return
        if not self.human_vs_human and self.game.current_piece != self.human_piece:
            return
        cell = self.renderer.board_cell_at(pos)
        if cell is None:
            return
        if self.game.make_move(cell[0], cell[1]):
            self._rebuild_buttons()

    # ------------------------------------------------------------------
    # AI vs AI: auto-advance to next game
    # ------------------------------------------------------------------

    def _maybe_auto_next_game(self) -> None:
        if not self.ai_vs_ai or not self.tournament_started:
            return
        if not self.game.game_over:
            return
        if self.games_played >= self.num_games:
            return
        if self.ai_thread is not None:
            return

        if self._next_game_timer == 0:
            # Record result
            winner = self.game.winner
            ax = self._current_agent_x_key()
            ao = self._current_agent_o_key()
            if winner == PLAYER_X:
                self.wins[ax] = self.wins.get(ax, 0) + 1
            elif winner == PLAYER_O:
                self.wins[ao] = self.wins.get(ao, 0) + 1
            else:
                self.wins["draw"] = self.wins.get("draw", 0) + 1
            self.games_played += 1
            self._next_game_timer = FPS * 2
            self._rebuild_buttons()
            return

        self._next_game_timer -= 1
        if self._next_game_timer <= 0:
            self._next_game_timer = 0
            if self.games_played < self.num_games:
                self.game.reset()
                self.last_ai_info = None
                self._rebuild_buttons()

    # ------------------------------------------------------------------
    # AI move
    # ------------------------------------------------------------------

    def _maybe_start_ai(self) -> None:
        if self.game.game_over:
            return
        if self.ai_thread is not None:
            return
        if self.human_vs_human:
            return

        current = self.game.current_piece

        if self.ai_vs_ai:
            if not self.tournament_started:
                return
            agent_key = self._current_agent_x_key() if current == PLAYER_X else self._current_agent_o_key()
            depth = self.depth if current == PLAYER_X else self.depth2
        else:
            if current != self.ai_piece:
                return
            agent_key = self.agent_key
            depth = self.depth

        board_snapshot = self.game.board.copy()
        move_count = len(self.game.move_history)
        agent = AgentRegistry.create(
            agent_key,
            current,
            depth,
            time_budget=self.time_budget,
            difficulty=self.difficulty,
        )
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
        if self.game.game_over:
            return
        if self.ai_move_count != len(self.game.move_history):
            return
        move = info.get("move")
        if move is not None:
            row, col = move
            self.game.make_move(int(row), int(col))
            self.last_ai_info = info
            self._rebuild_buttons()

    # ------------------------------------------------------------------
    # Sidebar buttons
    # ------------------------------------------------------------------

    def _rebuild_buttons(self) -> None:
        rect = self.pg.Rect
        x = self.renderer.sidebar_x + 20
        y = BOARD_MARGIN + 335
        w = SIDEBAR_WIDTH - 40
        h = 32
        gap = 5
        busy = self.ai_thread is not None

        if self.ai_vs_ai:
            mode_label = "Mode: AI vs AI ✓"
        elif self.human_vs_human:
            mode_label = "Mode: Human vs Human ✓"
        else:
            mode_label = "Mode: Human vs AI ✓"
        buttons: list[Button] = [
            Button(rect(x, y, w, h), mode_label, self._cycle_mode, not busy),
        ]

        if self.ai_vs_ai:
            # Separate agent buttons for X and O
            buttons += [
                Button(rect(x, y + (h + gap), w, h),
                       f"X: {self.agent_key_x}", self._cycle_agent_x, not busy and not self.tournament_started),
                Button(rect(x, y + 2 * (h + gap), w, h),
                       f"O: {self.agent_key_o}", self._cycle_agent_o, not busy and not self.tournament_started),
                Button(rect(x, y + 3 * (h + gap), w, h), self._difficulty_label(), self._cycle_difficulty, not busy and not self.tournament_started),
                Button(rect(x, y + 4 * (h + gap), w // 2 - 5, h), "- Games", self._decrease_games, not busy and not self.tournament_started),
                Button(rect(x + w // 2 + 5, y + 4 * (h + gap), w // 2 - 5, h), "+ Games", self._increase_games, not busy and not self.tournament_started),
                Button(rect(x, y + 5 * (h + gap), w, h),
                       "New Tournament" if self.tournament_started else "▶ Start Tournament",
                       self._start_or_reset_tournament, not busy),
                Button(rect(x, y + 6 * (h + gap), w, h), "Exit", self._exit, True),
            ]
        elif self.human_vs_human:
            buttons += [
                Button(rect(x, y + (h + gap), w, h), "New Game", self._new_game, not busy),
                Button(rect(x, y + 2 * (h + gap), w, h), "Undo", self._undo, not busy and bool(self.game.move_history)),
                Button(rect(x, y + 3 * (h + gap), w, h), "Exit", self._exit, True),
            ]
        else:
            first_label = "AI First ✓" if self.ai_first else "Human First ✓"
            buttons += [
                Button(rect(x, y + (h + gap), w, h), first_label, self._toggle_ai_first, not busy),
                Button(rect(x, y + 2 * (h + gap), w, h), "Agent", self._cycle_agent, not busy),
                Button(rect(x, y + 3 * (h + gap), w, h), self._difficulty_label(), self._cycle_difficulty, not busy),
                Button(rect(x, y + 4 * (h + gap), w, h), "New Game", self._new_game, not busy),
                Button(rect(x, y + 5 * (h + gap), w, h), "Undo", self._undo, not busy and bool(self.game.move_history)),
                Button(rect(x, y + 6 * (h + gap), w, h), "Exit", self._exit, True),
            ]

        self.controls.set_buttons(buttons)

    # ------------------------------------------------------------------
    # Button actions
    # ------------------------------------------------------------------

    def _cycle_mode(self) -> None:
        if self.ai_vs_ai:
            self.ai_vs_ai = False
            self.human_vs_human = False
        elif self.human_vs_human:
            self.ai_vs_ai = True
            self.human_vs_human = False
        else:
            self.ai_vs_ai = False
            self.human_vs_human = True
        self.tournament_started = False
        self.games_played = 0
        self.wins = {}
        self._next_game_timer = 0
        self.game.reset()
        self.last_ai_info = None
        self._rebuild_buttons()

    def _toggle_ai_first(self) -> None:
        self.ai_first = not self.ai_first
        self._new_game()

    def _cycle_agent(self) -> None:
        """Human vs AI mode: cycle the single AI agent."""
        idx = self.agent_keys.index(self.agent_key)
        self.agent_key = self.agent_keys[(idx + 1) % len(self.agent_keys)]
        self._rebuild_buttons()

    def _cycle_agent_x(self) -> None:
        idx = self.agent_keys.index(self.agent_key_x)
        self.agent_key_x = self.agent_keys[(idx + 1) % len(self.agent_keys)]
        self._rebuild_buttons()

    def _cycle_agent_o(self) -> None:
        idx = self.agent_keys.index(self.agent_key_o)
        self.agent_key_o = self.agent_keys[(idx + 1) % len(self.agent_keys)]
        self._rebuild_buttons()

    def _difficulty_label(self) -> str:
        config = get_difficulty(self.difficulty)
        return f"Difficulty: {config.label}"

    def _cycle_difficulty(self) -> None:
        config = next_difficulty(self.difficulty)
        self.difficulty = config.name
        self.depth = config.max_depth
        self.depth2 = config.max_depth
        self.last_ai_info = None
        self._rebuild_buttons()

    def _increase_games(self) -> None:
        self.num_games += 1
        self._rebuild_buttons()

    def _decrease_games(self) -> None:
        self.num_games = max(1, self.num_games - 1)
        self._rebuild_buttons()

    def _start_or_reset_tournament(self) -> None:
        """Start tournament if not started; reset and start fresh if already started."""
        self.tournament_started = True
        self.games_played = 0
        self.wins = {}
        self._next_game_timer = 0
        self.game.reset()
        self.last_ai_info = None
        self._rebuild_buttons()

    def _new_game(self) -> None:
        self.game.reset()
        self.last_ai_info = None
        self._rebuild_buttons()

    def _undo(self) -> None:
        if self.human_vs_human:
            self.game.undo()
        elif self.game.current_piece == self.human_piece and len(self.game.move_history) >= 2:
            self.game.undo()
            self.game.undo()
        else:
            self.game.undo()
        self.last_ai_info = None
        self._rebuild_buttons()

    def _exit(self) -> None:
        self.running = False
