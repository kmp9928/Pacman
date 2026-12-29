"""Menu, pause, end-of-game, highscore and instruction screens.

Screens only draw and translate key presses into an `Action`. Deciding
what an action does (start a level, save a score...) is up to the window.
Every screen creates its labels once and places them in `layout`, so a
window resize only moves them (the typed name or menu choice is kept).
"""

from enum import Enum, auto
from typing import List, Literal, NamedTuple, Optional, Sequence, Tuple

from pyglet import shapes
from pyglet.graphics import Batch, Group
from pyglet.text import Label
from pyglet.window import key

from logic.models import Parameters
from ui import theme
from ui.controls import cheat_help

NAME_MAX_LENGTH: int = 10

LAYER_BACK: Group = Group(order=20)
LAYER_TEXT: Group = Group(order=21)

CONFIRM_KEYS = (key.ENTER, key.RETURN, key.SPACE)
UP_KEYS = (key.UP, key.W)
DOWN_KEYS = (key.DOWN, key.S)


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


class Screen:
    """A full-window (or overlay) view with its own batch."""

    batch: Batch
    width: int
    height: int

    def __init__(self, width: int, height: int) -> None:
        """Create an empty screen of the given size."""
        self.batch = Batch()
        self.width = width
        self.height = height

    def text(
        self, content: str, size: float, color: theme.Color = theme.TEXT,
        anchor: Literal["left", "center", "right"] = "center",
    ) -> Label:
        """Create a label; its position is set later by `layout`."""
        return Label(
            content, anchor_x=anchor,
            anchor_y="center", font_name=theme.FONT_NAME, font_size=size,
            color=color, batch=self.batch, group=LAYER_TEXT,
        )

    def place(self, label: Label, y: float, x: Optional[float] = None) -> None:
        """Move a label; x defaults to the horizontal center."""
        label.position = (self.width / 2 if x is None else x, y, 0)

    def layout(self) -> None:
        """Position every element for the current size."""

    def resize(self, width: int, height: int) -> None:
        """Adapt to a new window size."""
        self.width, self.height = width, height
        self.layout()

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
    title: Label
    item_labels: List[Label]
    hint: Label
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
        self.title = self.text(title, 32, theme.TEXT_ACCENT)
        self.item_labels = [self.text(name, 16) for name, _ in items]
        self.hint = self.text("ARROWS/WS: MOVE   ENTER: CHOOSE", 9,
                              theme.TEXT_DIM)
        self.highlight()
        self.layout()

    def layout(self) -> None:
        """Title on top, items in the middle, hint at the bottom."""
        if self.shade is not None:
            self.shade.width, self.shade.height = self.width, self.height
        self.place(self.title, self.height * 0.72)
        for i, label in enumerate(self.item_labels):
            self.place(label, self.height * 0.5 - i * 44)
        self.place(self.hint, self.height * 0.1)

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
        ("START GAME", Action.START),
        ("HIGHSCORES", Action.HIGHSCORES),
        ("INSTRUCTIONS", Action.INSTRUCTIONS),
        ("EXIT", Action.EXIT),
    ])


def pause_menu(width: int, height: int) -> MenuScreen:
    """Return the pause menu, drawn over the frozen game."""
    return MenuScreen(width, height, "PAUSED", [
        ("RESUME", Action.RESUME),
        ("MAIN MENU", Action.MAIN_MENU),
    ], overlay=True)


class NameEntryScreen(Screen):
    """Game over / victory: show the score and type a name."""

    name: str
    labels: List[Tuple[Label, float]]  # label, height ratio
    name_label: Label

    def __init__(
        self, width: int, height: int, victory: bool, score: int
    ) -> None:
        """Build the screen for a won or lost game."""
        super().__init__(width, height)
        self.name = ""
        title = "YOU WIN!" if victory else "GAME OVER"
        color = theme.TEXT_ACCENT if victory else theme.GHOST_COLORS[0]
        self.labels = [(self.text(title, 32, color), 0.75)]
        if victory:
            self.labels.append(
                (self.text("EVERY LEVEL CLEARED!", 12), 0.66)
            )
        self.name_label = self.text("", 22, theme.TEXT_ACCENT)
        self.labels += [
            (self.text(f"FINAL SCORE {score}", 18), 0.56),
            (self.text("ENTER YOUR NAME", 12), 0.42),
            (self.name_label, 0.34),
            (self.text(f"LETTERS, DIGITS, SPACES - MAX {NAME_MAX_LENGTH}",
                       9, theme.TEXT_DIM), 0.14),
            (self.text("ENTER: SAVE", 9, theme.TEXT_DIM), 0.09),
        ]
        self.refresh()
        self.layout()

    def layout(self) -> None:
        """Stack the labels at fixed fractions of the height."""
        for label, ratio in self.labels:
            self.place(label, self.height * ratio)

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


class Row(NamedTuple):
    """One line of an info screen: a heading, or a left/right pair."""

    left: str
    right: str = ""
    heading: bool = False


class InfoScreen(Screen):
    """A title and rows in two columns, split at the center."""

    title: Label
    rows: List[Tuple[Label, Optional[Label]]]
    hint: Label

    def __init__(
        self, width: int, height: int, title: str, rows: Sequence[Row]
    ) -> None:
        """Build a static screen."""
        super().__init__(width, height)
        self.title = self.text(title, 24, theme.TEXT_ACCENT)
        self.rows = []
        for row in rows:
            if row.heading:
                self.rows.append(
                    (self.text(row.left, 11, theme.GHOST_COLORS[2]), None)
                )
            else:
                self.rows.append((
                    self.text(row.left, 10, theme.TEXT_ACCENT, "right"),
                    self.text(row.right, 10, theme.TEXT, "left"),
                ))
        self.hint = self.text("ENTER/ESC: BACK", 9, theme.TEXT_DIM)
        self.layout()

    def layout(self) -> None:
        """Spread the rows between the title and the hint."""
        top = self.height - 60
        self.place(self.title, top)
        self.place(self.hint, 30)
        first = top - 60
        headings = sum(1 for _, right in self.rows if right is None)
        units = len(self.rows) + 0.5 * max(0, headings - 1)
        step = min(30.0, (first - 60) / max(1.0, units))
        split = self.width * 0.4
        y = first + step
        for i, (left, right) in enumerate(self.rows):
            gap = 1.5 if right is None and i > 0 else 1.0
            y -= step * gap
            if right is None:
                self.place(left, y)
            else:
                self.place(left, y, split - 12)
                self.place(right, y, split + 12)

    def on_key(self, symbol: int) -> Optional[Action]:
        """Any confirm key or escape goes back."""
        if symbol in CONFIRM_KEYS or symbol == key.ESCAPE:
            return Action.BACK
        return None


def highscores_screen(
    width: int, height: int, scores: Sequence[Tuple[str, int]]
) -> InfoScreen:
    """Return the top-10 table; `scores` must already be sorted."""
    rows = [
        Row(f"{rank}. {name.upper()}", str(points))
        for rank, (name, points) in enumerate(scores[:10], start=1)
    ] or [Row("NO HIGHSCORES YET", heading=True)]
    return InfoScreen(width, height, "HIGHSCORES", rows)


def instructions_screen(
    width: int, height: int, params: Parameters
) -> InfoScreen:
    """Return controls, rules (with the configured values) and cheats."""
    rows = [
        Row("CONTROLS", heading=True),
        Row("ARROWS / WASD", "Move"),
        Row("P / ESC", "Pause"),
        Row("RULES", heading=True),
        Row("PACGUM", f"+{params.points_per_pacgum} points"),
        Row("SUPER-PACGUM", f"+{params.points_per_super_pacgum}"
            ", ghosts turn blue"),
        Row("BLUE GHOST", f"+{params.points_per_ghost} points"),
        Row("GHOST", f"-1 life (you have {params.lives})"),
        Row("LEVEL", f"eat every pacgum in {params.level_max_time}s"),
        Row("GAME", f"clear all {len(params.level)} levels"),
        Row("CHEATS", heading=True),
        *(Row(name, text) for name, text in cheat_help()),
        Row("SETTINGS: EDIT THE JSON CONFIG FILE", heading=True),
    ]
    return InfoScreen(width, height, "INSTRUCTIONS", rows)
