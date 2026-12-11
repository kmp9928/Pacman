from data_types import Coordinate


class Pacgum:
    coordinate: Coordinate
    superpacgum: bool

    def __init__(
            self, coordinate: Coordinate, superpacgum: bool
    ) -> None:
        self.coordinate = coordinate
        self.superpacgum = superpacgum
