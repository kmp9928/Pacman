from enum import Enum, auto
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


class GameStatus(Enum):
    """Result of one game update."""

    RUNNING = auto()
    WON = auto()
    LOST = auto()


class Direction(Enum):
    NORTH = (0, -1)
    EAST = (1, 0)
    SOUTH = (0, 1)
    WEST = (-1, 0)


class Visibility(Enum):
    VISIBLE = 0
    INVISIBLE = 1


class Cheat(Enum):
    """Cheats for the peer review; the value is shown in the help."""

    INVINCIBLE = "Invincible (on/off)"
    SKIP_LEVEL = "Skip level"
    FREEZE_GHOSTS = "Freeze ghosts (on/off)"
    EXTRA_LIFE = "Extra life"
    SPEED = "Fast pac-man (on/off)"
