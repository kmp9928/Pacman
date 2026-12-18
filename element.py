from data_types import Coordinate, Mode, PlayerMove, Visibility
from maze import Maze
from typing import Dict, Optional


class MovingElement:
    coordinate: Coordinate

    def __init__(self, coordinate: Coordinate) -> None:
        self.coordinate = coordinate

    def change_coordinate(self, new_coordinate: Coordinate) -> None:
        self.coordinate = new_coordinate


class Player(MovingElement):
    lives: int
    score: int

    def __init__(self, coordinate: Coordinate, lives: int) -> None:
        super().__init__(coordinate)
        self.lives = lives
        self.score = 0

    def move(self, key: str, maze: Maze) -> None:
        next_move: Optional[PlayerMove] = PlayerMove.__members__.get(key)

        if (
            next_move is not None and
            maze.is_wall_open(self.coordinate, next_move.value.name)
        ):
            new_coordinate = maze.get_neighbor(
                self.coordinate, next_move.value.value
            )
            self.change_coordinate(new_coordinate)

    def add_points(self, points: int) -> None:
        self.score += points


class Ghost(MovingElement):
    start: Coordinate
    points: int
    visibility: Visibility

    def __init__(self, coordinate: Coordinate, points: int) -> None:
        super().__init__(coordinate)
        self.start = coordinate
        self.points = points
        self.visibility = Visibility.VISIBLE

    def move(self, distances: Dict[Coordinate, int], mode: Mode) -> None:
        if distances:
            if mode is Mode.POWER:
                new_coordinate = max(distances, key=lambda n: distances[n])
            else:
                new_coordinate = min(distances, key=lambda n: distances[n])

            self.change_coordinate(new_coordinate)

    def respawn(self) -> None:
        self.change_coordinate(self.start)
