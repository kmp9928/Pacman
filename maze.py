from dataclasses import dataclass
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
    generator: generate
    maze_grid: Grid

    def __init__(
            self, size: Tuple[int, int], seed: int, start: Coordinate
    ) -> None:
        self.generator = generate(size, seed, False, None, [start, (0, 0)])
        self.maze_grid = self.generate_maze()

    def generate_maze(self) -> Grid:
        result: Grid = []
        self.generator.generate_maze(0)
        for line in self.generator.grid:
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

    def get_cell_at(self, position: Tuple[int, int]) -> Cell:
        x, y = position
        return self.maze_grid[y][x]  # col, row
