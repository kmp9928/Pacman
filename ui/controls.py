"""Every key binding in one place, shared by the window and the help."""

from enum import Enum
from typing import Dict, List, Tuple

from pyglet.window import key

from data_types import Coordinate


class Cheat(Enum):
    """Cheats for the peer review; the value is shown in the help."""

    INVINCIBLE = "Invincible (on/off)"
    SKIP_LEVEL = "Skip level"
    FREEZE_GHOSTS = "Freeze ghosts (on/off)"
    EXTRA_LIFE = "Extra life"
    SPEED = "Fast pac-man (on/off)"


DIRECTIONS: Dict[int, Coordinate] = {
    key.UP: (0, -1), key.W: (0, -1),
    key.DOWN: (0, 1), key.S: (0, 1),
    key.LEFT: (-1, 0), key.A: (-1, 0),
    key.RIGHT: (1, 0), key.D: (1, 0),
}

PAUSE_KEYS: Tuple[int, ...] = (key.P, key.ESCAPE)

CHEAT_KEYS: Dict[int, Cheat] = {
    key._1: Cheat.INVINCIBLE,
    key._2: Cheat.SKIP_LEVEL,
    key._3: Cheat.FREEZE_GHOSTS,
    key._4: Cheat.EXTRA_LIFE,
    key._5: Cheat.SPEED,
}


def cheat_help() -> List[Tuple[str, str]]:
    """Return (key name, description) for each cheat key."""
    return [
        (key.symbol_string(symbol).lstrip("_"), cheat.value)
        for symbol, cheat in CHEAT_KEYS.items()
    ]
