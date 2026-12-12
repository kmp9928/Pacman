"""TEMPORARY stand-in for the game logic, only to see the view move.

Delete this file once GameLevel exposes a real per-frame update: the
window only depends on the `GameSource` protocol, not on this class.
"""

import random
from typing import Dict, List, Optional, Set

from data_types import Coordinate, Mode
from element import Ghost, Player
from level import GameLevel
from maze import Maze
from models import Parameters
from ui.controls import Cheat
from ui.window import GameStatus

PLAYER_STEP: float = 0.14  # seconds per cell
GHOST_STEP: float = 0.22
POWER_TIME: float = 6.0

OPEN_SIDE: Dict[Coordinate, str] = {
    (0, -1): "NORTH", (1, 0): "EAST", (0, 1): "SOUTH", (-1, 0): "WEST",
}


def can_move(maze: Maze, at: Coordinate, direction: Coordinate) -> bool:
    """Return True if there is no wall on that side of the cell."""
    return bool(getattr(maze.get_cell_at(at), OPEN_SIDE[direction]))


def step(at: Coordinate, direction: Coordinate) -> Coordinate:
    """Return the neighbouring cell in `direction`."""
    return (at[0] + direction[0], at[1] + direction[1])


class DemoGame:
    """Very small fake game: random ghosts, pacgums, lives, timer."""

    params: Parameters
    first_seed: int
    level: GameLevel
    level_index: int
    score: int
    lives: int
    time_left: float
    player: Player
    player_timer: float
    ghost_timer: float
    power_timer: float
    ghost_dirs: List[Coordinate]
    cheats: Set[Cheat]

    def __init__(self, params: Parameters) -> None:
        """Keep the config; the game starts with `new_game`."""
        self.params = params
        self.first_seed = params.seed
        self.cheats = set()
        self.new_game()

    def new_game(self) -> None:
        """Back to level 1 with full lives and no score."""
        self.params.seed = self.first_seed
        self.player = Player((0, 0), self.params.lives)
        self.score = 0
        self.lives = self.params.lives
        self.cheats = set()
        self.load_level(0)

    def load_level(self, index: int) -> None:
        """Build level `index` (fixed seed for the first one)."""
        if index > 0:
            self.params.seed = random.randint(1, 100)
        self.level_index = index
        self.level = GameLevel(index, self.params, self.player)
        self.time_left = float(self.params.level_max_time)
        self.player_timer = self.ghost_timer = self.power_timer = 0.0
        self.ghost_dirs = [(0, 0) for _ in self.level.ghosts]

    def update(
        self, dt: float, direction: Optional[Coordinate]
    ) -> GameStatus:
        """Move things on fixed timers and resolve collisions."""
        self.time_left -= dt
        if self.time_left <= 0:
            return GameStatus.LOST
        self.power_timer = max(0.0, self.power_timer - dt)
        self.level.mode = Mode.POWER if self.power_timer else Mode.NORMAL
        self.player_timer += dt
        speed = 2 if Cheat.SPEED in self.cheats else 1
        if self.player_timer >= PLAYER_STEP / speed:
            self.player_timer = 0.0
            self.move_player(direction)
        self.ghost_timer += dt
        frozen = Cheat.FREEZE_GHOSTS in self.cheats
        if self.ghost_timer >= GHOST_STEP and not frozen:
            self.ghost_timer = 0.0
            for i, ghost in enumerate(self.level.ghosts):
                self.move_ghost(i, ghost)
        self.collide()
        if self.lives <= 0:
            return GameStatus.LOST
        if not self.level.pacgums:
            if self.level_index + 1 >= len(self.params.level):
                return GameStatus.WON
            self.load_level(self.level_index + 1)
        return GameStatus.RUNNING

    def move_player(self, direction: Optional[Coordinate]) -> None:
        """Step pac-man and eat what is on the new cell."""
        at = self.player.coordinate
        if direction is None or not can_move(self.level.maze, at, direction):
            return
        self.player.change_coordinate(step(at, direction))
        for pacgum in list(self.level.pacgums):
            if pacgum.coordinate == self.player.coordinate:
                self.level.pacgums.remove(pacgum)
                if pacgum.superpacgum:
                    self.score += self.params.points_per_super_pacgum
                    self.power_timer = POWER_TIME
                else:
                    self.score += self.params.points_per_pacgum

    def move_ghost(self, index: int, ghost: Ghost) -> None:
        """Wander randomly, never turning back unless stuck."""
        at = ghost.coordinate
        back = (-self.ghost_dirs[index][0], -self.ghost_dirs[index][1])
        options = [
            d for d in OPEN_SIDE if can_move(self.level.maze, at, d)
        ]
        forward = [d for d in options if d != back] or options
        if forward:
            self.ghost_dirs[index] = random.choice(forward)
            ghost.change_coordinate(step(at, self.ghost_dirs[index]))

    def collide(self) -> None:
        """Eat edible ghosts, or lose a life and respawn in the middle."""
        for i, ghost in enumerate(self.level.ghosts):
            if ghost.coordinate != self.player.coordinate:
                continue
            if self.level.mode is Mode.POWER:
                self.score += self.params.points_per_ghost
                ghost.change_coordinate(self.level.corners[i])
            elif Cheat.INVINCIBLE not in self.cheats:
                self.lives -= 1
                self.player.change_coordinate(self.level.maze.get_middle())
                return

    def cheat(self, cheat: Cheat) -> None:
        """Toggle on/off cheats, or apply one-shot ones."""
        if cheat is Cheat.SKIP_LEVEL:
            self.level.pacgums.clear()
        elif cheat is Cheat.EXTRA_LIFE:
            self.lives += 1
        elif cheat in self.cheats:
            self.cheats.remove(cheat)
        else:
            self.cheats.add(cheat)
