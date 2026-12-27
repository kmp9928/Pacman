"""Colors, fonts and sizes shared by every view."""

from typing import Optional, Tuple

type Color = Tuple[int, int, int, int]

WINDOW_WIDTH: int = 960
WINDOW_HEIGHT: int = 760
MIN_WIDTH: int = 640
MIN_HEIGHT: int = 520
HUD_HEIGHT: int = 56
MARGIN: int = 16
FONT_NAME: Optional[str] = "Press Start 2P"  # None = system default

BACKGROUND: Color = (0, 0, 0, 255)
WALL: Color = (33, 66, 255, 255)
LOGO: Color = (20, 36, 140, 255)
PACGUM: Color = (255, 184, 151, 255)
SUPER_PACGUM: Color = (255, 220, 190, 255)
PLAYER: Color = (255, 230, 0, 255)
GHOST_COLORS: Tuple[Color, ...] = (
    (255, 0, 0, 255),      # red
    (255, 184, 255, 255),  # pink
    (0, 255, 255, 255),    # cyan
    (255, 184, 82, 255),   # orange
)
GHOST_EDIBLE: Color = (40, 40, 255, 255)
GHOST_EYE: Color = (255, 255, 255, 255)
GHOST_PUPIL: Color = (20, 20, 120, 255)
TEXT: Color = (255, 255, 255, 255)
TEXT_DIM: Color = (150, 150, 150, 255)
TEXT_ACCENT: Color = (255, 230, 0, 255)
OVERLAY: Color = (0, 0, 0, 190)

# How fast sprites glide between cells, in cells per second.
GLIDE_SPEED: float = 8.0
