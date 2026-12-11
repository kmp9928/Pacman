from data_types import Mode, Coordinate
from element import Player, Ghost
from models import Parameters
from maze import Maze
from pacgum import Pacgum
from typing import List
import random


class GameLevel:
    params: Parameters
    maze: Maze
    corners: List[Coordinate]
    player: Player
    ghosts: List[Ghost]
    pacgums: List[Pacgum]
    mode: Mode

    def __init__(self, level: int, params: Parameters, player: Player):
        self.params = params
        self.maze = Maze(
            (
                self.params.width_height[level][0],
                self.params.width_height[level][1]
            ),
            params.seed)
        self.corners = self.maze.get_corners()
        self.player = self.init_player(player)
        self.ghosts = self.init_ghosts()
        self.pacgums = self.init_pacgums()
        self.mode = Mode.NORMAL

    def run(self) -> None:
        while True:  # Add respawn logic
            break  # Add logic for every step (move ghosts to player, read key pressed, if possible move player, check outcome of movement (lives, points), loop)

    def init_player(self, player: Player) -> Player:
        player.change_coordinate(self.maze.get_middle())

        return player

    def init_ghosts(self) -> List[Ghost]:  # mazegen min size for logo 14x14, corner can never be logo
        return [
            Ghost(corner, self.params.points_per_ghost)
            for corner in self.corners
        ]

    def init_pacgums(self) -> List[Pacgum]:
        result: List[Pacgum] = [
            Pacgum(corner, self.params.points_per_super_pacgum, True)
            for corner in self.corners  # mazegen min size for logo 14x14, corner can never be logo 
        ]
        available_cells: List[Coordinate] = self.get_empty_cells()  # Tell player if pacgum < available_cells?!?!

        for n, coord in enumerate(available_cells):
            result.append(Pacgum(coord, self.params.points_per_pacgum, False))
            if n == self.params.pacgum - 1:
                break

        return result

    def get_empty_cells(self) -> List[Coordinate]:  # randomly sorted list of available cells for pacgum
        result: List[Coordinate] = []
        busy_cells: List[Coordinate] = self.corners + [self.maze.get_middle()]

        for row in range(self.maze.height):
            for col in range(self.maze.width):
                coord = (col, row)
                if (
                    coord not in busy_cells and
                    not self.maze.is_logo(coord)
                ):
                    result.append(coord)

        random.shuffle(result)  # same from seed!
        return result
