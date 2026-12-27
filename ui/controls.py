"""Every key binding in one place, shared by the window and the help."""

from enum import Enum
from typing import Dict, List, Tuple

from pyglet.window import key

from data_types import Direction


class Cheat(Enum):
    """Cheats for the peer review; the value is shown in the help."""

    INVINCIBLE = "Invincible (on/off)"
    SKIP_LEVEL = "Skip level"
    FREEZE_GHOSTS = "Freeze ghosts (on/off)"
    EXTRA_LIFE = "Extra life"
    SPEED = "Fast pac-man (on/off)"


DIRECTIONS: Dict[int, Direction] = {
    key.UP: Direction.NORTH, key.W: Direction.NORTH,
    key.DOWN: Direction.SOUTH, key.S: Direction.SOUTH,
    key.LEFT: Direction.WEST, key.A: Direction.WEST,
    key.RIGHT: Direction.EAST, key.D: Direction.EAST,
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
