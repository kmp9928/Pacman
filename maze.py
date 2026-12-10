from dataclasses import dataclass
from itertools import product
from mazegen import generate
from typing import List, Tuple


type Grid = List[List[Cell]]
type Coordinate = Tuple[int, int]


@dataclass
class Cell:
    NORTH: bool
    EAST: bool
    SOUTH: bool
    WEST: bool


class Maze:
    width: int
    height: int
    maze_grid: Grid

    def __init__(
            self, size: Tuple[int, int], seed: int) -> None:
        self.width, self.height = size
        self.maze_grid = self.generate_maze(
            generate(size, seed, False, None, [(0, 0), (1, 1)])  # Preset start/end since they're not relevant
        )

    def generate_maze(self, generator: generate) -> Grid:
        result: Grid = []
        generator.generate_maze(0)
        for line in generator.grid:
            result.append([Maze.translate_cell(cell) for cell in line])

        return result

    @staticmethod
    def translate_cell(cell: int) -> Cell:
        binary: str = Maze.calculate_binary(cell)
        result: List[bool] = [False, False, False, False]

        for i in range(3, -1, -1):
            if binary[i] == "0":
                result[3 - i] = True

        return Cell(*result)

    @staticmethod
    def calculate_binary(value: int) -> str:
        result: str = bin(value).replace("0b", "")
        zeroes: str = "0" * (4 - len(result))

        return zeroes + result

    def get_maze_grid(self) -> Grid:
        return self.maze_grid

    def get_middle(self) -> Coordinate:
        return (((self.width - 1) // 2, (self.height - 1) // 2))

    def get_corners(self) -> List[Coordinate]:
        return list(product((0, self.width - 1), (0, self.height - 1)))

    def get_cell_at(self, position: Tuple[int, int]) -> Cell:
        row, col = Maze.get_coordinate(position)

        return self.maze_grid[row][col]

    @staticmethod
    def get_coordinate(position: Tuple[int, int]) -> Coordinate:
        return (position[1], position[0])

    def is_logo(self, coordinate: Coordinate) -> bool:
        if (self.get_cell_at(coordinate).NORTH is False and
            self.get_cell_at(coordinate).EAST is False and
            self.get_cell_at(coordinate).SOUTH is False and
            self.get_cell_at(coordinate).WEST is False):
            return True

        return False
