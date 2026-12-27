from bfs import BFS
from data_types import Cheat, Coordinate, Direction, Mode, Pacgum, Visibility
from element import Player, Ghost
from enum import Enum
from maze import Maze
from models import Parameters
from typing import Dict, List, Optional, Set
import random

PLAYER_STEP: float = 0.14  # seconds per cell
GHOST_STEP: float = 0.25
POWER_TIME: float = 10.0


class LevelStatus(Enum):
    LIFE_LOST = -1
    PLAYING = 0
    WON = 1
    TIME_UP = 2


class GameLevel:
    level: int
    params: Parameters
    player: Player
    cheats: Set[Cheat]
    maze: Maze
    corners: List[Coordinate]
    ghosts: List[Ghost]
    pacgums: Dict[Coordinate, Pacgum]
    mode: Mode
    status: LevelStatus
    time_left: float
    player_timer: float
    ghost_timer: float
    power_left: float

    def __init__(
            self,
            level: int,
            params: Parameters,
            player: Player,
            cheats: Set[Cheat]
    ):
        self.params = params
        self.player = player
        self.cheats = cheats
        self.maze = Maze(
            (params.width_height[level][0], params.width_height[level][1]),
            params.seed
        )
        self.init_player()
        self.corners = self.maze.get_corners()
        self.ghosts = self.init_ghosts()
        self.pacgums = self.init_pacgums()
        self.mode = Mode.NORMAL
        self.status = LevelStatus.PLAYING
        self.time_left = float(self.params.level_max_time)
        self.player_timer = self.ghost_timer = self.power_left = 0.0

    def init_player(self) -> None:
        self.player.change_coordinate(self.maze.get_middle())

    # mazegen min size for logo 14x14, corner can never be logo
    def init_ghosts(self) -> List[Ghost]:
        return [
            Ghost(corner, self.params.points_per_ghost)
            for corner in self.corners
        ]

    # mazegen min size for logo 14x14, corner can never be logo
    def init_pacgums(self) -> Dict[Coordinate, Pacgum]:
        result: Dict[Coordinate, Pacgum] = {
            corner: Pacgum(corner, True, self.params.points_per_super_pacgum)
            for corner in self.corners
        }
        available_coord: List[Coordinate] = self.get_empty_cells()
        # Tell player if pacgum > available_coord?!?!

        for n, coord in enumerate(available_coord):
            result[coord] = Pacgum(coord, False, self.params.points_per_pacgum)
            if n == self.params.pacgum - 1:
                break

        return result

    def get_empty_cells(self) -> List[Coordinate]:
        # randomly sorted list of available cells for pacgum
        result: List[Coordinate] = []
        busy_coord: List[Coordinate] = self.corners + [self.maze.get_middle()]

        for row in range(self.maze.height):
            for col in range(self.maze.width):
                coord = (col, row)
                if (
                    coord not in busy_coord and
                    not self.maze.is_logo(coord)
                ):
                    result.append(coord)

        random_gen = random.Random(self.params.seed)
        random_gen.shuffle(result)  # same from seed!
        return result

    def step(self, dt: float, direction: Optional[Direction]) -> LevelStatus:
        """Advance timers, move on schedule, then read the level status."""
        self.time_left -= dt
        if self.time_left <= 0:
            self.status = LevelStatus.TIME_UP
            return self.status

        self.update_power(dt)
        self.update_respawns(dt)
        speed = 2 if Cheat.SPEED in self.cheats else 1
        self.player_timer += dt
        if direction is not None and self.player_timer >= PLAYER_STEP / speed:
            self.player_timer = 0.0
            self.player.move(direction, self.maze)
            self.resolve_collisions()

        self.ghost_timer += dt
        frozen = Cheat.FREEZE_GHOSTS in self.cheats
        if self.ghost_timer >= GHOST_STEP and not frozen:
            self.ghost_timer = 0.0
            if self.status is LevelStatus.PLAYING:
                self.move_ghosts()
                self.resolve_collisions()

        return self.status

    def update_power(self, dt: float) -> None:
        """Count power mode down."""
        if self.mode is not Mode.POWER:
            return
        self.power_left = max(0.0, self.power_left - dt)
        if self.power_left == 0:
            self.mode = Mode.NORMAL

    def update_respawns(self, dt: float) -> None:
        invisible_ghosts = self.get_ghosts(Visibility.INVISIBLE)

        for ghost in invisible_ghosts:
            ghost.respawn_time -= dt
            if (
                ghost.respawn_time <= 0 and
                self.player.coordinate != ghost.coordinate and
                next(
                    (g for g in self.get_ghosts(Visibility.VISIBLE)
                     if g.coordinate == ghost.coordinate),
                    None
                ) is None
            ):  # After 5 secs making sure that player/visible ghost not there
                ghost.set_visibility(Visibility.VISIBLE)

    def resolve_collisions(self) -> None:
        ghost = next(
            (g for g in self.get_ghosts(Visibility.VISIBLE)
             if g.coordinate == self.player.coordinate),
            None
        )

        if ghost is not None:
            if self.mode is Mode.POWER:
                self.eat_pacgum()
                self.player.add_points(ghost.points)
                ghost.set_visibility(Visibility.INVISIBLE)
                ghost.respawn()
            else:
                if Cheat.INVINCIBLE not in self.cheats:
                    self.player.lives -= 1
                    self.status = LevelStatus.LIFE_LOST
        else:
            self.eat_pacgum()

    def eat_pacgum(self) -> None:
        if self.player.coordinate in self.pacgums:
            self.player.add_points(self.pacgums[self.player.coordinate].points)

            if self.pacgums[self.player.coordinate].superpacgum:
                self.mode = Mode.POWER
                self.power_left = POWER_TIME

            del self.pacgums[self.player.coordinate]

            if all(p.superpacgum for p in self.pacgums.values()):
                # only if all pacgums are eaten, superpacgums can be there
                self.status = LevelStatus.WON

    def move_ghosts(self) -> None:
        dist_map: Dict[Coordinate, int] = BFS(
            self.maze, self.player.coordinate
        ).get_map()
        visible_ghosts = self.get_ghosts(Visibility.VISIBLE)

        for ghost in visible_ghosts:
            neighbors = self.maze.get_open_neighbors(ghost.coordinate)
            g_coordinates = [g.coordinate for g in visible_ghosts]
            ghost.move(
                {n: dist_map[n] for n in neighbors if n not in g_coordinates},
                self.mode
            )

    def get_ghosts(self, visibility: Visibility) -> List[Ghost]:
        return [g for g in self.ghosts if g.visibility is visibility]

    def respawn(self) -> None:
        self.init_player()
        for ghost in self.ghosts:
            ghost.set_visibility(Visibility.VISIBLE)
            ghost.respawn()
        self.mode = Mode.NORMAL
        self.status = LevelStatus.PLAYING
        self.power_left = 0.0
