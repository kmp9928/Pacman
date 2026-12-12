"""Menu, pause, end-of-game, highscore and instruction screens.

Screens only draw and translate key presses into an `Action`. Deciding
what an action does (start a level, save a score...) is up to the window.
"""

from enum import Enum, auto
from typing import List, Optional, Sequence, Tuple

from pyglet import shapes
from pyglet.graphics import Batch, Group
from pyglet.text import Label
from pyglet.window import key

from ui import theme

NAME_MAX_LENGTH: int = 10

LAYER_BACK: Group = Group(order=20)
LAYER_TEXT: Group = Group(order=21)


class Action(Enum):
    """What the player asked for on a screen."""

    START = auto()
    HIGHSCORES = auto()
    INSTRUCTIONS = auto()
    EXIT = auto()
    RESUME = auto()
    MAIN_MENU = auto()
    SUBMIT_NAME = auto()
    BACK = auto()


CONFIRM_KEYS = (key.ENTER, key.RETURN, key.SPACE)
UP_KEYS = (key.UP, key.W)
DOWN_KEYS = (key.DOWN, key.S)


class Screen:
    """A full-window (or overlay) view with its own batch."""

    batch: Batch
    width: int
    height: int
    labels: List[Label]

    def __init__(self, width: int, height: int) -> None:
        """Create an empty screen of the given size."""
        self.batch = Batch()
        self.width = width
        self.height = height
        self.labels = []

    def text(
        self, text: str, y: float, size: float = 18,
        color: theme.Color = theme.TEXT, bold: bool = False,
    ) -> Label:
        """Add a horizontally centered label at height `y`."""
        label = Label(
            text, x=self.width / 2, y=y, anchor_x="center",
            anchor_y="center", font_name=theme.FONT_NAME, font_size=size,
            weight="bold" if bold else "normal", color=color,
            batch=self.batch, group=LAYER_TEXT,
        )
        self.labels.append(label)
        return label

    def draw(self) -> None:
        """Draw the screen."""
        self.batch.draw()

    def on_key(self, symbol: int) -> Optional[Action]:
        """Handle a key press; return an action when one is chosen."""
        return None

    def on_text(self, text: str) -> None:
        """Handle typed characters (used for name entry only)."""


class MenuScreen(Screen):
    """A title and a vertical list of choices moved with arrows/WS."""

    items: List[Tuple[str, Action]]
    item_labels: List[Label]
    shade: Optional[shapes.Rectangle]
    selected: int

    def __init__(
        self, width: int, height: int, title: str,
        items: List[Tuple[str, Action]], overlay: bool = False,
    ) -> None:
        """Build the menu; `overlay` dims the game drawn below it."""
        super().__init__(width, height)
        self.shade = None
        if overlay:
            self.shade = shapes.Rectangle(
                0, 0, width, height, color=theme.OVERLAY,
                batch=self.batch, group=LAYER_BACK,
            )
        self.items = items
        self.selected = 0
        self.text(title, height * 0.72, size=40, color=theme.TEXT_ACCENT,
                  bold=True)
        self.item_labels = [
            self.text(name, height * 0.5 - i * 48, size=22)
            for i, (name, _) in enumerate(items)
        ]
        self.text("arrows / WS to move, ENTER to choose",
                  height * 0.12, size=12, color=theme.TEXT_DIM)
        self.highlight()

    def highlight(self) -> None:
        """Mark the selected item."""
        for i, label in enumerate(self.item_labels):
            name = self.items[i][0]
            chosen = i == self.selected
            label.text = f"> {name} <" if chosen else name
            label.color = theme.TEXT_ACCENT if chosen else theme.TEXT

    def on_key(self, symbol: int) -> Optional[Action]:
        """Move the selection or confirm it."""
        if symbol in UP_KEYS:
            self.selected = (self.selected - 1) % len(self.items)
        elif symbol in DOWN_KEYS:
            self.selected = (self.selected + 1) % len(self.items)
        elif symbol in CONFIRM_KEYS:
            return self.items[self.selected][1]
        self.highlight()
        return None


def main_menu(width: int, height: int) -> MenuScreen:
    """Return the main menu."""
    return MenuScreen(width, height, "PAC-MAN", [
        ("Start Game", Action.START),
        ("View Highscores", Action.HIGHSCORES),
        ("Instructions", Action.INSTRUCTIONS),
        ("Exit", Action.EXIT),
    ])


def pause_menu(width: int, height: int) -> MenuScreen:
    """Return the pause menu, drawn over the frozen game."""
    return MenuScreen(width, height, "PAUSED", [
        ("Resume", Action.RESUME),
        ("Main Menu", Action.MAIN_MENU),
    ], overlay=True)


class NameEntryScreen(Screen):
    """Game over / victory: show the score and type a name."""

    name: str
    name_label: Label

    def __init__(
        self, width: int, height: int, victory: bool, score: int
    ) -> None:
        """Build the screen for a won or lost game."""
        super().__init__(width, height)
        self.name = ""
        title = "YOU WIN!" if victory else "GAME OVER"
        color = theme.TEXT_ACCENT if victory else theme.GHOST_COLORS[0]
        self.text(title, height * 0.75, size=40, color=color, bold=True)
        if victory:
            self.text("Congratulations, every level cleared!",
                      height * 0.66, size=16)
        self.text(f"FINAL SCORE  {score}", height * 0.56, size=24)
        self.text("Enter your name:", height * 0.42, size=16)
        self.name_label = self.text("", height * 0.34, size=26,
                                    color=theme.TEXT_ACCENT, bold=True)
        self.text(f"letters, digits, spaces - max {NAME_MAX_LENGTH}"
                  " - ENTER to save", height * 0.12, size=12,
                  color=theme.TEXT_DIM)
        self.refresh()

    def refresh(self) -> None:
        """Show the name with a cursor."""
        self.name_label.text = self.name + "_"

    def on_text(self, text: str) -> None:
        """Append allowed characters, up to the maximum length."""
        for char in text:
            allowed = char.isascii() and (char.isalnum() or char == " ")
            if allowed and len(self.name) < NAME_MAX_LENGTH:
                self.name += char
        self.refresh()

    def on_key(self, symbol: int) -> Optional[Action]:
        """Delete with backspace, submit with enter (name not empty)."""
        if symbol == key.BACKSPACE:
            self.name = self.name[:-1]
            self.refresh()
        elif symbol in (key.ENTER, key.RETURN) and self.name.strip():
            return Action.SUBMIT_NAME
        return None


class ListScreen(Screen):
    """A title, some lines of text and "press ENTER to go back"."""

    def __init__(
        self, width: int, height: int, title: str, lines: Sequence[str]
    ) -> None:
        """Build a static screen."""
        super().__init__(width, height)
        self.text(title, height * 0.85, size=32, color=theme.TEXT_ACCENT,
                  bold=True)
        step = min(40.0, height * 0.6 / max(1, len(lines)))
        for i, line in enumerate(lines):
            self.text(line, height * 0.72 - i * step, size=16)
        self.text("ENTER / ESC to go back", height * 0.08, size=12,
                  color=theme.TEXT_DIM)

    def on_key(self, symbol: int) -> Optional[Action]:
        """Any confirm key or escape goes back."""
        if symbol in CONFIRM_KEYS or symbol == key.ESCAPE:
            return Action.BACK
        return None


def highscores_screen(
    width: int, height: int, scores: Sequence[Tuple[str, int]]
) -> ListScreen:
    """Return the top-10 table; `scores` must already be sorted."""
    lines = [
        f"{rank:>2}. {name:<{NAME_MAX_LENGTH}}  {points:>8}"
        for rank, (name, points) in enumerate(scores[:10], start=1)
    ] or ["No highscores yet"]
    return ListScreen(width, height, "HIGHSCORES", lines)


def instructions_screen(width: int, height: int) -> ListScreen:
    """Return the controls and rules screen."""
    return ListScreen(width, height, "INSTRUCTIONS", [
        "Move: arrow keys or WASD",
        "Pause: P or ESC",
        "Eat every pacgum to clear the level",
        "Super-pacgums make ghosts edible for a while",
        "A ghost touching you costs a life",
        "Clear all levels before time runs out",
    ])
