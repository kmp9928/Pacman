"""Heads-up display: score, lives, level and time left, always on top."""

from typing import List, Literal

from pyglet import shapes
from pyglet.graphics import Batch, Group
from pyglet.text import Label

from ui import theme

LAYER_HUD: Group = Group(order=10)


class Hud:
    """A strip at the top of the window with the four game counters."""

    batch: Batch
    score: Label
    level: Label
    time: Label
    lives_label: Label
    lives: List[shapes.Sector]
    width: int
    top: int

    def __init__(self, width: int, height: int, batch: Batch) -> None:
        """Lay out the labels for a window of the given size."""
        self.batch = batch
        self.lives = []
        self.score = self.label("SCORE 0", 0, "left")
        self.level = self.label("LEVEL 1", 0, "center")
        self.time = self.label("TIME 0", 0, "right")
        self.lives_label = self.label("LIVES", 0, "left")
        self.resize(width, height)

    def label(
        self, text: str, x: float,
        anchor: Literal["left", "center", "right"],
    ) -> Label:
        """Create a HUD label (position is set by `resize`)."""
        return Label(
            text, x=x, y=0, anchor_x=anchor,
            anchor_y="center", font_name=theme.FONT_NAME, font_size=16,
            weight="bold", color=theme.TEXT,
            batch=self.batch, group=LAYER_HUD,
        )

    def resize(self, width: int, height: int) -> None:
        """Place the labels along the top edge of the window."""
        self.width = width
        self.top = height
        y = height - theme.HUD_HEIGHT / 2
        self.score.position = (theme.MARGIN, y, 0)
        self.lives_label.position = (width * 0.25, y, 0)
        self.level.position = (width * 0.6, y, 0)
        self.time.position = (width - theme.MARGIN, y, 0)
        self.draw_lives(len(self.lives))

    def update(
        self, score: int, lives: int, level: int, time_left: float
    ) -> None:
        """Show the current values; `level` is 0-based."""
        self.score.text = f"SCORE {score}"
        self.level.text = f"LEVEL {level + 1}"
        seconds = max(0, int(time_left))
        self.time.text = f"TIME {seconds // 60}:{seconds % 60:02d}"
        self.time.color = (
            theme.TEXT_ACCENT if seconds <= 10 else theme.TEXT
        )
        if len(self.lives) != lives:
            self.draw_lives(lives)

    def draw_lives(self, lives: int) -> None:
        """Show one small pac-man icon per remaining life."""
        for icon in self.lives:
            icon.delete()
        start = self.lives_label.x + self.lives_label.content_width + 14
        y = self.top - theme.HUD_HEIGHT / 2
        self.lives = [
            shapes.Sector(
                start + i * 22, y, 8, angle=300, start_angle=30,
                color=theme.PLAYER, batch=self.batch, group=LAYER_HUD,
            )
            for i in range(max(0, lives))
        ]
