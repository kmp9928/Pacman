from enum import Enum
from dataclasses import dataclass
from typing import Tuple


type Coordinate = Tuple[int, int]


@dataclass
class Pacgum:
    coordinate: Coordinate
    superpacgum: bool
    points: int


class Mode(Enum):
    NORMAL = 0  # ghosts chase/eat player
    POWER = 1  # player can eat ghosts


class Status(Enum):
    LIFE_LOST = -1
    PLAYING = 0
    WON = 1
    TIME_UP = 2


class Direction(Enum):
    NORTH = (0, -1)
    EAST = (1, 0)
    SOUTH = (0, 1)
    WEST = (-1, 0)


class PlayerMove(Enum):
    W = Direction.NORTH
    A = Direction.WEST
    S = Direction.SOUTH
    D = Direction.EAST


class Visibility(Enum):
    VISIBLE = 0
    INVISIBLE = 1
