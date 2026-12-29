"""The pyglet window: owns the frame loop and switches between screens.

The game itself is behind the `GameSource` protocol. The window asks it
to advance once per frame and then draws whatever state it exposes.
"""

from enum import Enum, auto
from typing import Optional, Protocol  # List, Tuple

import pyglet
from pyglet.graphics import Batch

from logic.data_types import Cheat, Direction, GameStatus
from logic.highscores import HighScores
from logic.level import GameLevel
from ui import theme
from ui.controls import CHEAT_KEYS, DIRECTIONS, PAUSE_KEYS
from ui.fonts import load_fonts
from ui.hud import Hud
from ui.maze_view import MazeView
from ui.screens import (
    Action,
    Screen,
    NameEntryScreen,
    highscores_screen,
    instructions_screen,
    main_menu,
    pause_menu,
)

FPS: float = 60.0


class GameSource(Protocol):
    """What the window needs from the game logic."""

    level: GameLevel
    level_index: int
    highscores: HighScores  # NEW - KIM!!!!!!!

    @property
    def time_left(self) -> float:
        """Time left in the current level."""
        ...

    @property
    def score(self) -> int:
        """Current score."""
        ...

    @property
    def lives(self) -> int:
        """Remaining lives."""
        ...

    def new_game(self) -> None:
        """Reset everything and build the first level."""

    def update(
        self, dt: float, direction: Optional[Direction]
    ) -> GameStatus:
        """Advance the game by `dt` seconds with the wanted direction."""
        ...

    def cheat(self, cheat: Cheat) -> None:
        """Toggle or trigger a cheat."""


class State(Enum):
    """Which screen is active."""

    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_END = auto()
    INFO = auto()


class GameWindow(pyglet.window.Window):  # type: ignore[misc, unused-ignore]
    """Main window: menus, game view and HUD."""

    game: GameSource
    state: State
    active: Optional[Screen]
    game_batch: Batch
    maze_view: Optional[MazeView]
    hud: Hud
    direction: Optional[Direction]
    # highscores: List[Tuple[str, int]]

    def __init__(self, game: GameSource) -> None:
        """Open the window on the main menu."""
        load_fonts()
        super().__init__(
            theme.WINDOW_WIDTH, theme.WINDOW_HEIGHT,
            caption="Pac-Man", resizable=True,
        )
        self.set_minimum_size(theme.MIN_WIDTH, theme.MIN_HEIGHT)
        self.game = game
        red, green, blue, alpha = theme.BACKGROUND
        pyglet.gl.glClearColor(red / 255, green / 255, blue / 255, alpha / 255)
        self.game_batch = Batch()
        self.maze_view = None
        self.hud = Hud(self.width, self.height, self.game_batch)
        self.direction = None
        # self.highscores = []  # in memory until the highscore module exists
        self.active = None
        self.show_menu()
        pyglet.clock.schedule_interval(self.tick, 1 / FPS)

    # --- screens -------------------------------------------------------

    def show_menu(self) -> None:
        """Go back to the main menu."""
        self.state = State.MENU
        self.active = main_menu(self.width, self.height)

    def start_game(self) -> None:
        """Start a new game from level 1."""
        self.game.new_game()
        self.direction = None
        self.build_view()
        self.state = State.PLAYING
        self.active = None

    def build_view(self) -> None:
        """(Re)build the maze drawing for the current level."""
        if self.maze_view is not None:
            self.maze_view.delete()
        area = (
            theme.MARGIN, theme.MARGIN,
            self.width - 2 * theme.MARGIN,
            self.height - theme.HUD_HEIGHT - 2 * theme.MARGIN,
        )
        self.maze_view = MazeView(self.game.level, area, self.game_batch)

    def end_game(self, victory: bool) -> None:
        """Show the victory or game over screen."""
        self.state = State.GAME_END
        self.active = NameEntryScreen(
            self.width, self.height, victory, self.game.score
        )

    def handle(self, action: Action) -> None:
        """Apply what the player chose on a screen."""
        if action is Action.START:
            self.start_game()
        elif action is Action.HIGHSCORES:
            self.state = State.INFO
            self.active = highscores_screen(
                self.width, self.height, self.game.highscores.scores
                # self.width, self.height, self.highscores
            )
        elif action is Action.INSTRUCTIONS:
            self.state = State.INFO
            self.active = instructions_screen(
                self.width, self.height, self.game.level.params
            )
        elif action is Action.EXIT:
            self.close()
        elif action is Action.RESUME:
            self.state = State.PLAYING
            self.active = None
        elif action is Action.SUBMIT_NAME:
            if isinstance(self.active, NameEntryScreen):
                self.game.highscores.add(
                    (self.active.name.strip(), self.game.score)
                )
                # self.highscores.append(
                #     (self.active.name.strip(), self.game.score)
                # )
                # self.highscores.sort(key=lambda entry: -entry[1])
                # del self.highscores[10:]
            self.show_menu()
        elif action in (Action.MAIN_MENU, Action.BACK):
            self.show_menu()

    # --- frame loop ----------------------------------------------------

    def tick(self, dt: float) -> None:
        """Advance the game (only while playing) and sync the drawing."""
        if self.state is not State.PLAYING or self.maze_view is None:
            return
        status = self.game.update(dt, self.direction)
        if self.game.level is not self.maze_view.level:
            self.build_view()
        assert self.maze_view is not None
        self.maze_view.sync(dt)
        self.hud.update(
            self.game.score, self.game.lives,
            self.game.level_index, self.game.time_left,
        )
        if status is GameStatus.WON:
            self.end_game(victory=True)
        elif status is GameStatus.LOST:
            self.end_game(victory=False)

    def on_draw(self) -> None:
        """Draw the game under the active screen."""
        self.clear()
        if self.state in (State.PLAYING, State.PAUSED):
            self.game_batch.draw()
        if self.active is not None:
            self.active.draw()

    # --- input ---------------------------------------------------------

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Steer pac-man, pause, or pass the key to the active screen."""
        if self.state is State.PLAYING:
            if symbol in DIRECTIONS:
                self.direction = DIRECTIONS[symbol]
            elif symbol in CHEAT_KEYS:
                self.game.cheat(CHEAT_KEYS[symbol])
            elif symbol in PAUSE_KEYS:
                self.state = State.PAUSED
                self.active = pause_menu(self.width, self.height)
            return
        if self.active is not None:
            action = self.active.on_key(symbol)
            if action is not None:
                self.handle(action)

    def on_text(self, text: str) -> None:
        """Forward typed characters to the active screen."""
        if self.active is not None and self.state is State.GAME_END:
            self.active.on_text(text)

    def on_resize(self, width: int, height: int) -> None:
        """Re-layout everything for the new window size."""
        super().on_resize(width, height)
        if not hasattr(self, "hud"):  # pyglet may resize during __init__
            return
        self.hud.resize(width, height)
        if self.maze_view is not None:
            self.build_view()
        if self.active is not None:
            self.active.resize(width, height)


def run(game: GameSource) -> None:
    """Open the window and run until it is closed."""
    GameWindow(game)
    pyglet.app.run()
