"""Draw a GameLevel (maze, pacgums, player, ghosts) with pyglet shapes.

The view only reads the level: it never moves an element or removes a
pacgum. Game logic changes the level, then calls `MazeView.sync`.
"""

import math
from typing import Dict, List, Optional, Tuple

from pyglet import shapes
from pyglet.graphics import Batch, Group

from logic.data_types import Coordinate, Mode, Visibility
from logic.level import GameLevel
from logic.maze import Grid
from ui import theme

type Point = Tuple[float, float]
type Area = Tuple[float, float, float, float]  # x, y, width, height

LAYER_MAZE: Group = Group(order=0)
LAYER_PACGUM: Group = Group(order=1)
LAYER_GHOST: Group = Group(order=2)
LAYER_PLAYER: Group = Group(order=3)


class Layout:
    """Map grid coordinates (col, row) to pixel positions.

    The grid has row 0 at the top, pyglet has y = 0 at the bottom, so
    rows are flipped here and nowhere else.
    """

    cell: float
    origin_x: float
    origin_y: float
    cols: int
    rows: int

    def __init__(self, area: Area, cols: int, rows: int) -> None:
        """Fit a cols x rows grid, centered, inside the given area."""
        x, y, width, height = area
        self.cols = cols
        self.rows = rows
        self.cell = min(width / cols, height / rows)
        self.origin_x = x + (width - self.cell * cols) / 2
        self.origin_y = y + (height - self.cell * rows) / 2

    def corner(self, col: float, row: float) -> Point:
        """Return the pixel of the top-left corner of a cell."""
        return (
            self.origin_x + col * self.cell,
            self.origin_y + (self.rows - row) * self.cell,
        )

    def center(self, col: float, row: float) -> Point:
        """Return the pixel at the center of a cell."""
        return (
            self.origin_x + (col + 0.5) * self.cell,
            self.origin_y + (self.rows - row - 0.5) * self.cell,
        )


class Glide:
    """Smoothly follow a grid coordinate that jumps one cell at a time."""

    col: float
    row: float
    target: Coordinate
    facing: float  # degrees, 0 = right, 90 = up
    moving: bool

    def __init__(self, start: Coordinate) -> None:
        """Start already standing on `start`."""
        self.col, self.row = float(start[0]), float(start[1])
        self.target = start
        self.facing = 0.0
        self.moving = False

    def update(self, target: Coordinate, dt: float) -> None:
        """Move toward `target`; teleport if it is more than a cell away."""
        if target != self.target:
            d_col = target[0] - self.target[0]
            d_row = target[1] - self.target[1]
            if (d_col, d_row) != (0, 0):
                self.facing = math.degrees(math.atan2(-d_row, d_col))
            self.target = target
        dx = self.target[0] - self.col
        dy = self.target[1] - self.row
        distance = math.hypot(dx, dy)
        step = theme.GLIDE_SPEED * dt
        if distance > 1.5 or distance <= step:
            self.col, self.row = float(self.target[0]), float(self.target[1])
            self.moving = distance > 0 and distance <= 1.5
        else:
            self.col += dx / distance * step
            self.row += dy / distance * step
            self.moving = True


class PlayerSprite:
    """Pac-man: a yellow sector whose mouth opens while moving."""

    body: shapes.Sector
    glide: Glide
    clock: float

    def __init__(
        self, layout: Layout, start: Coordinate, batch: Batch
    ) -> None:
        """Create the sprite on its start cell."""
        x, y = layout.center(*start)
        self.body = shapes.Sector(
            x, y, layout.cell * 0.42, angle=300, start_angle=30,
            color=theme.PLAYER, batch=batch, group=LAYER_PLAYER,
        )
        self.glide = Glide(start)
        self.clock = 0.0

    def update(self, layout: Layout, target: Coordinate, dt: float) -> None:
        """Glide toward the player's cell and animate the mouth."""
        self.glide.update(target, dt)
        if self.glide.moving:
            self.clock += dt
        mouth = 35 * (1 + math.sin(self.clock * 18))  # 0..70 degrees
        self.body.angle = 360 - mouth
        self.body.start_angle = self.glide.facing + mouth / 2
        self.body.x, self.body.y = layout.center(
            self.glide.col, self.glide.row
        )

    def delete(self) -> None:
        """Remove the shapes from the batch."""
        self.body.delete()


class GhostSprite:
    """A ghost: round head, square skirt and two eyes."""

    color: theme.Color
    head: shapes.Circle
    skirt: shapes.Rectangle
    eyes: List[shapes.Circle]
    pupils: List[shapes.Circle]
    glide: Glide

    def __init__(
        self, layout: Layout, start: Coordinate,
        color: theme.Color, batch: Batch,
    ) -> None:
        """Create the sprite on its start cell with its own color."""
        size = layout.cell
        self.color = color
        self.head = shapes.Circle(
            0, 0, size * 0.38, color=color, batch=batch, group=LAYER_GHOST
        )
        self.skirt = shapes.Rectangle(
            0, 0, size * 0.76, size * 0.4, color=color,
            batch=batch, group=LAYER_GHOST,
        )
        eye_layer = Group(order=1, parent=LAYER_GHOST)
        self.eyes = [
            shapes.Circle(0, 0, size * 0.11, color=theme.GHOST_EYE,
                          batch=batch, group=eye_layer)
            for _ in range(2)
        ]
        pupil_layer = Group(order=2, parent=LAYER_GHOST)
        self.pupils = [
            shapes.Circle(0, 0, size * 0.055, color=theme.GHOST_PUPIL,
                          batch=batch, group=pupil_layer)
            for _ in range(2)
        ]
        self.glide = Glide(start)
        self.update(layout, start, Mode.NORMAL, 0.0)

    def update(
        self, layout: Layout, target: Coordinate, mode: Mode, dt: float
    ) -> None:
        """Glide toward the ghost's cell; turn blue when edible."""
        self.glide.update(target, dt)
        x, y = layout.center(self.glide.col, self.glide.row)
        size = layout.cell
        edible = mode is Mode.POWER
        color = theme.GHOST_EDIBLE if edible else self.color
        self.head.color = color
        self.skirt.color = color
        self.head.x, self.head.y = x, y + size * 0.02
        self.skirt.x = x - size * 0.38
        self.skirt.y = y - size * 0.38
        look = math.radians(self.glide.facing)
        for side, (eye, pupil) in enumerate(zip(self.eyes, self.pupils)):
            ex = x + (side * 2 - 1) * size * 0.15
            ey = y + size * 0.08
            eye.x, eye.y = ex, ey
            pupil.x = ex + math.cos(look) * size * 0.05
            pupil.y = ey + math.sin(look) * size * 0.05
            pupil.visible = not edible

    def set_visible(self, visible: bool) -> None:
        """Hide an eaten ghost until it respawns."""
        for shape in [self.head, self.skirt, *self.eyes]:
            shape.visible = visible
        for pupil in self.pupils:
            pupil.visible = visible and pupil.visible

    def delete(self) -> None:
        """Remove the shapes from the batch."""
        for shape in [self.head, self.skirt, *self.eyes, *self.pupils]:
            shape.delete()


class MazeView:
    """Everything drawn inside the maze area for one GameLevel."""

    level: GameLevel
    layout: Layout
    batch: Batch
    walls: List[shapes.Line]
    logo: List[shapes.Rectangle]
    pacgums: Dict[Coordinate, shapes.Circle]
    supers: List[shapes.Circle]
    player: PlayerSprite
    ghosts: List[GhostSprite]
    clock: float

    def __init__(self, level: GameLevel, area: Area, batch: Batch) -> None:
        """Build every shape of the level inside `area`."""
        self.level = level
        self.layout = Layout(area, level.maze.width, level.maze.height)
        self.batch = batch
        self.clock = 0.0
        self.walls = self.build_walls(level.maze.maze_grid)
        self.logo = self.build_logo()
        self.pacgums = {}
        self.supers = []
        self.build_pacgums()
        self.player = PlayerSprite(
            self.layout, level.player.coordinate, batch
        )
        self.ghosts = [
            GhostSprite(
                self.layout, ghost.coordinate,
                theme.GHOST_COLORS[i % len(theme.GHOST_COLORS)], batch,
            )
            for i, ghost in enumerate(level.ghosts)
        ]

    def build_walls(self, grid: Grid) -> List[shapes.Line]:
        """Draw walls, merging touching segments into one long line.

        A cell flag (NORTH, EAST, ...) is True when that side is open.
        """
        rows, cols = len(grid), len(grid[0])
        thickness = max(2.0, self.layout.cell * 0.12)
        lines: List[shapes.Line] = []

        def wall_h(row: int, col: int) -> bool:
            above = row > 0 and not grid[row - 1][col].SOUTH
            below = row < rows and not grid[row][col].NORTH
            return above or below

        def wall_v(row: int, col: int) -> bool:
            left = col > 0 and not grid[row][col - 1].EAST
            right = col < cols and not grid[row][col].WEST
            return left or right

        for row in range(rows + 1):
            for start, end in self.runs([wall_h(row, c) for c in range(cols)]):
                lines.append(self.wall_line(
                    self.layout.corner(start, row),
                    self.layout.corner(end, row), thickness,
                ))
        for col in range(cols + 1):
            for start, end in self.runs([wall_v(r, col) for r in range(rows)]):
                lines.append(self.wall_line(
                    self.layout.corner(col, start),
                    self.layout.corner(col, end), thickness,
                ))
        return lines

    @staticmethod
    def runs(flags: List[bool]) -> List[Tuple[int, int]]:
        """Return (start, end) of each run of True values in `flags`."""
        result: List[Tuple[int, int]] = []
        start: Optional[int] = None
        for i, flag in enumerate(flags + [False]):
            if flag and start is None:
                start = i
            elif not flag and start is not None:
                result.append((start, i))
                start = None
        return result

    def wall_line(self, a: Point, b: Point, thickness: float) -> shapes.Line:
        """Return a line from a to b, stretched to close the corners."""
        half = thickness / 2
        if a[1] == b[1]:  # horizontal
            a, b = (a[0] - half, a[1]), (b[0] + half, b[1])
        else:  # vertical, a is above b
            a, b = (a[0], a[1] + half), (b[0], b[1] - half)
        return shapes.Line(
            a[0], a[1], b[0], b[1], thickness=thickness,
            color=theme.WALL, batch=self.batch, group=LAYER_MAZE,
        )

    def build_logo(self) -> List[shapes.Rectangle]:
        """Fill the closed cells of the "42" logo stamped by mazegen."""
        maze = self.level.maze
        result: List[shapes.Rectangle] = []
        for row in range(maze.height):
            for col in range(maze.width):
                if maze.is_logo((col, row)):
                    x, y = self.layout.corner(col, row + 1)
                    result.append(shapes.Rectangle(
                        x, y, self.layout.cell, self.layout.cell,
                        color=theme.LOGO, batch=self.batch, group=LAYER_MAZE,
                    ))
        return result

    def build_pacgums(self) -> None:
        """Create one dot per pacgum, bigger for super-pacgums."""
        cell = self.layout.cell
        for pacgum in self.level.pacgums.values():
            x, y = self.layout.center(*pacgum.coordinate)
            if pacgum.superpacgum:
                radius, color = cell * 0.28, theme.SUPER_PACGUM
            else:
                radius, color = max(1.5, cell * 0.1), theme.PACGUM
            dot = shapes.Circle(
                x, y, radius, color=color,
                batch=self.batch, group=LAYER_PACGUM,
            )
            self.pacgums[pacgum.coordinate] = dot
            if pacgum.superpacgum:
                self.supers.append(dot)

    def sync(self, dt: float) -> None:
        """Bring the drawing in line with the level state, then animate."""
        self.clock += dt
        remaining = self.level.pacgums.keys()
        for coordinate in list(self.pacgums):
            if coordinate not in remaining:
                dot = self.pacgums.pop(coordinate)
                if dot in self.supers:
                    self.supers.remove(dot)
                dot.delete()
        blink = int(self.clock * 4) % 2 == 0
        for dot in self.supers:
            dot.visible = blink
        self.player.update(self.layout, self.level.player.coordinate, dt)
        for sprite, ghost in zip(self.ghosts, self.level.ghosts):
            sprite.update(self.layout, ghost.coordinate, self.level.mode, dt)
            sprite.set_visible(ghost.visibility is Visibility.VISIBLE)

    def delete(self) -> None:
        """Remove every shape of this view from the batch."""
        for shape in [*self.walls, *self.logo, *self.pacgums.values()]:
            shape.delete()
        self.player.delete()
        for ghost in self.ghosts:
            ghost.delete()
        self.walls, self.logo, self.supers = [], [], []
        self.pacgums = {}
        self.ghosts = []
