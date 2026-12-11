from data_types import Coordinate, Mode
from maze import Maze


class MovingElement:
    coordinate: Coordinate

    def __init__(self, coordinate: Coordinate) -> None:
        self.coordinate = coordinate

    def change_coordinate(self, new_coordinate: Coordinate) -> None:
        self.coordinate = new_coordinate


class Player(MovingElement):
    lives: int
    points: int

    def __init__(self, coordinate: Coordinate, lives: int) -> None:
        super().__init__(coordinate)
        self.lives = lives
        self.points = 0

    def add_points(self, points: int) -> None:
        self.points += points


class Ghost(MovingElement):

    def move(self, maze: Maze, player_at: Coordinate, mode: Mode) -> None:
        pass  # Move ghost to player or away from it depending on the mode, using the maze, player coord
