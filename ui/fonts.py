"""Load the bundled font so the game looks the same on every machine."""

import sys
from pathlib import Path

import pyglet

from ui import theme

FONT_FILE: str = "assets/fonts/PressStart2P-Regular.ttf"


def resource_path(relative: str) -> Path:
    """Return the absolute path of a bundled file.

    Works from the source tree and from a PyInstaller build, which
    unpacks the data files into `sys._MEIPASS`.
    """
    base = getattr(sys, "_MEIPASS", None)
    root = Path(base) if base else Path(__file__).resolve().parent.parent
    return root / relative


def load_fonts() -> None:
    """Register the game font; fall back to the system font if missing."""
    path = resource_path(FONT_FILE)
    try:
        pyglet.font.add_file(str(path))
    except Exception as error:  # missing or unreadable file
        print(f"Warning: cannot load font {path} ({error}), "
              "using the default font.", file=sys.stderr)
        theme.FONT_NAME = None
