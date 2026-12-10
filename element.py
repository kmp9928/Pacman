from maze import Coordinate


class Element:
    coordinate: Coordinate

    def __init__(self, coordinate: Coordinate) -> None:
        self.coordinate = coordinate

    def change_coordinate(self, new_coordinate: Coordinate) -> None:
        self.coordinate = new_coordinate


class Player(Element):
    lives: int

    def __init__(self, coordinate: Coordinate, lives: int) -> None:
        super().__init__(coordinate)
        self.lives = lives


class Ghost(Element):
    def move_to_player(self) -> None:
        pass  # Add logic for finding player and moving to it


class Pacgum(Element):
    points: int
    superpacgum: bool

    def __init__(
            self, coordinate: Coordinate, points: int, superpacgum: bool
    ) -> None:
        super().__init__(coordinate)
        self.points = points
        self.superpacgum = superpacgum
