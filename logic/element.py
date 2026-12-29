from logic.data_types import Coordinate, Direction, Mode, Visibility
from logic.maze import Maze
from typing import Dict, Optional


RESPAWN_TIME: float = 5.0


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

    def move(self, direction: Optional[Direction], maze: Maze) -> None:
        if direction is not None:
            if maze.is_wall_open(self.coordinate, direction.name):
                self.change_coordinate(
                    maze.get_neighbor(self.coordinate, direction.value)
                )

    def add_points(self, points: int) -> None:
        self.score += points


class Ghost(MovingElement):
    start: Coordinate
    points: int
    visibility: Visibility
    respawn_time: float

    def __init__(self, coordinate: Coordinate, points: int) -> None:
        super().__init__(coordinate)
        self.start = coordinate
        self.points = points
        self.visibility = Visibility.VISIBLE
        self.respawn_time = RESPAWN_TIME

    def move(self, distances: Dict[Coordinate, int], mode: Mode) -> None:
        if distances:
            if mode is Mode.POWER:
                new_coordinate = max(distances, key=lambda n: distances[n])
            else:
                new_coordinate = min(distances, key=lambda n: distances[n])

            self.change_coordinate(new_coordinate)

    def set_visibility(self, new_visibility: Visibility) -> None:
        self.visibility = new_visibility
        self.respawn_time = RESPAWN_TIME

    def respawn(self) -> None:
        self.change_coordinate(self.start)
