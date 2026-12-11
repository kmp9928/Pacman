from enum import Enum
from typing import Tuple


type Coordinate = Tuple[int, int]


class Mode(Enum):
    NORMAL = 0  # ghosts chase player
    POWER = 1  # player can eat ghosts
