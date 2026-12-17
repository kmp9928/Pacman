from bfs import BFS
from data_types import Coordinate, Pacgum, Mode, Status
from element import Player, Ghost
from maze import Maze
from models import Parameters
from typing import Dict, List, Optional
import keyboard
import time
import random


class GameLevel:
    params: Parameters
    maze: Maze
    corners: List[Coordinate]
    player: Player
    ghosts: List[Ghost]
    pacgums: Dict[Coordinate, Pacgum]
    mode: Mode
    status: Status
    power_start: float

    def __init__(self, level: int, params: Parameters, player: Player):
        self.params = params
        self.maze = Maze(
            (
                self.params.width_height[level][0],
                self.params.width_height[level][1]
            ),
            params.seed)
        self.corners = self.maze.get_corners()
        self.player = player
        self.init_player()
        self.ghosts = self.init_ghosts()
        self.pacgums = self.init_pacgums()
        self.mode = Mode.NORMAL
        self.status = Status.PLAYING

    def run(self) -> Status:
        level_start: float = time.monotonic()
        level_end: float = level_start + self.params.level_max_time

        while time.monotonic() < level_end:
            while (
                self.status is Status.PLAYING and time.monotonic() < level_end
            ):
                self.player.move(keyboard.read_key().upper(), self.maze)
                self.resolve_collisions()
                if self.status is not Status.PLAYING:
                    break
                if self.mode is Mode.POWER:
                    if time.monotonic() >= self.power_start + 10:
                        self.mode = Mode.NORMAL
                self.move_ghosts()
                self.resolve_collisions()

            if self.status is Status.LIFE_LOST and self.player.lives > 0:
                self.respawn()
            else:
                break

        if self.status is Status.PLAYING:
            return Status.TIME_UP
        return self.status

    def init_player(self) -> None:
        self.player.change_coordinate(self.maze.get_middle())

    def init_ghosts(self) -> List[Ghost]:  # mazegen min size for logo 14x14, corner can never be logo
        return [
            Ghost(corner, self.params.points_per_ghost)
            for corner in self.corners
        ]

    def init_pacgums(self) -> Dict[Coordinate, Pacgum]:  # mazegen min size for logo 14x14, corner can never be logo
        result: Dict[Coordinate, Pacgum] = {
            corner: Pacgum(corner, True, self.params.points_per_super_pacgum)
            for corner in self.corners
        }
        available_coord: List[Coordinate] = self.get_empty_cells()  # Tell player if pacgum > available_coord?!?!

        for n, coord in enumerate(available_coord):
            result[coord] = Pacgum(coord, False, self.params.points_per_pacgum)
            if n == self.params.pacgum - 1:
                break

        return result

    def get_empty_cells(self) -> List[Coordinate]:  # randomly sorted list of available cells for pacgum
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

        random.shuffle(result)  # same from seed!
        return result

    def resolve_collisions(self) -> None:
        ghost_i = GameLevel.find_index(
            self.player.coordinate, [g.coordinate for g in self.ghosts]
        )

        if ghost_i is not None:
            if self.mode is Mode.POWER:
                self.eat_pacgum()
                self.player.add_points(self.ghosts[ghost_i].points)
                self.ghosts[ghost_i].respawn()  # After 5-10 secs making sure that player/other ghost is not there!!!!
            else:
                self.player.lives -= 1
                self.status = Status.LIFE_LOST
        else:
            self.eat_pacgum()

    @staticmethod
    def find_index(
        target: Coordinate, coordinates: List[Coordinate]
    ) -> Optional[int]:
        return next((i for i, c in enumerate(coordinates) if c == target), None)

    def eat_pacgum(self) -> None:
        if self.player.coordinate in self.pacgums:
            self.player.add_points(self.pacgums[self.player.coordinate].points)

            if self.pacgums[self.player.coordinate].superpacgum:
                self.mode = Mode.POWER
                self.power_start = time.monotonic()

            del self.pacgums[self.player.coordinate]

            if all(p.superpacgum for p in self.pacgums.values()):  # only if all pacgums are eaten, superpacgums can still be there
                self.status = Status.WON

    def move_ghosts(self) -> None:
        dist_map: Dict[Coordinate, int] = BFS(
            self.maze, self.player.coordinate
        ).get_map()

        for ghost in self.ghosts:
            neighbors = self.maze.get_open_neighbors(ghost.coordinate)
            g_coordinates = [g.coordinate for g in self.ghosts]
            ghost.move(
                {n: dist_map[n] for n in neighbors if n not in g_coordinates},
                self.mode
            )

    def respawn(self) -> None:
        self.init_player()
        for ghost in self.ghosts:
            ghost.respawn()
        self.mode = Mode.NORMAL
        self.status = Status.PLAYING
