"""TEMPORARY per-frame driver over Kim's game logic.

`GameLevel.run()` blocks on the keyboard, so the window cannot call it.
This class calls the same building blocks (player.move,
resolve_collisions, move_ghosts, respawn) once per tick instead.
Delete it once GameLevel exposes its own non-blocking update.
"""

import random
from typing import Dict, Optional, Set

from data_types import Direction, Mode
from element import Player
from level import GameLevel, LevelStatus
from models import Parameters
from ui.controls import Cheat
from ui.window import GameStatus

PLAYER_STEP: float = 0.14  # seconds per cell
GHOST_STEP: float = 0.25
POWER_TIME: float = 10.0  # same value as GameLevel.run()

# KEY_FOR: Dict[Direction, str] = {
#     move.value: move.name for move in PlayerMove
# }


class DemoGame:
    """Drive GameLevel on fixed timers; owns level order and the clock."""

    params: Parameters
    first_seed: int
    player: Player
    level: GameLevel
    level_index: int
    time_left: float
    player_timer: float
    ghost_timer: float
    power_left: float
    cheats: Set[Cheat]

    def __init__(self, params: Parameters) -> None:
        """Keep the config and prepare the first game."""
        self.params = params
        self.first_seed = params.seed
        self.new_game()

    @property
    def score(self) -> int:
        """Score kept by the player object."""
        return self.player.score

    @property
    def lives(self) -> int:
        """Lives kept by the player object."""
        return self.player.lives

    def new_game(self) -> None:
        """Back to level 1 with full lives and no score."""
        self.params.seed = self.first_seed
        self.player = Player((0, 0), self.params.lives)
        self.cheats = set()
        self.load_level(0)

    def load_level(self, index: int) -> None:
        """Build level `index` (fixed seed for the first one)."""
        if index > 0:
            self.params.seed = random.randint(1, 100)
        self.level_index = index
        self.level = GameLevel(index, self.params, self.player, self.cheats)
        self.time_left = float(self.params.level_max_time)
        self.player_timer = self.ghost_timer = self.power_left = 0.0

    def update(
        self, dt: float, direction: Optional[Direction]
    ) -> GameStatus:
        """Advance timers, move on schedule, then read the level status."""
        self.time_left -= dt
        if self.time_left <= 0:
            return GameStatus.LOST
        self.update_power(dt)
        speed = 2 if Cheat.SPEED in self.cheats else 1
        self.player_timer += dt
        if direction is not None and self.player_timer >= PLAYER_STEP / speed:
            self.player_timer = 0.0
            self.player.move(direction, self.level.maze)
            self.collide()
        self.ghost_timer += dt
        frozen = Cheat.FREEZE_GHOSTS in self.cheats
        if self.ghost_timer >= GHOST_STEP and not frozen:
            self.ghost_timer = 0.0
            if self.level.status is LevelStatus.PLAYING:
                self.level.move_ghosts()
                self.collide()
        return self.read_status()

    def update_power(self, dt: float) -> None:
        """Count power mode down here instead of with time.monotonic."""
        if self.level.mode is not Mode.POWER:
            return
        self.power_left = max(0.0, self.power_left - dt)
        if self.power_left == 0:
            self.level.mode = Mode.NORMAL

    def collide(self) -> None:
        """Resolve collisions; undo a lost life when invincible."""
        supers = self.count_supers()
        self.level.resolve_collisions()
        if self.count_supers() < supers:  # a new super-pacgum: full timer
            self.power_left = POWER_TIME
        if (self.level.status is LevelStatus.LIFE_LOST
                and Cheat.INVINCIBLE in self.cheats):
            self.player.lives += 1
            self.level.status = LevelStatus.PLAYING

    def count_supers(self) -> int:
        """Number of super-pacgums still in the level."""
        return sum(p.superpacgum for p in self.level.pacgums.values())

    def read_status(self) -> GameStatus:
        """Turn the level status into a game status."""
        status = self.level.status
        if status is LevelStatus.LIFE_LOST:
            if self.player.lives <= 0:
                return GameStatus.LOST
            self.level.respawn()
            self.power_left = 0.0
        elif status is LevelStatus.WON:
            if self.level_index + 1 >= len(self.params.level):
                return GameStatus.WON
            self.load_level(self.level_index + 1)
        return GameStatus.RUNNING

    def cheat(self, cheat: Cheat) -> None:
        """Toggle on/off cheats, or apply one-shot ones."""
        if cheat is Cheat.SKIP_LEVEL:
            self.level.status = LevelStatus.WON
        elif cheat is Cheat.EXTRA_LIFE:
            self.player.lives += 1
        elif cheat in self.cheats:
            self.cheats.remove(cheat)
        else:
            self.cheats.add(cheat)
