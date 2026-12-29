from collections import deque
from logic.maze import Maze
from logic.data_types import Coordinate
from typing import Dict, Deque


class BFS:
    maze: Maze
    goal: Coordinate

    def __init__(self, maze: Maze, goal: Coordinate) -> None:
        self.maze = maze
        self.goal = goal

    def get_map(self) -> Dict[Coordinate, int]:
        result: Dict[Coordinate, int] = {self.goal: 0}
        queue: Deque[Coordinate] = deque([self.goal])

        while queue:
            current = queue.popleft()
            neighbors = self.maze.get_open_neighbors(current)
            for neighbor in neighbors:
                if neighbor not in result:
                    result[neighbor] = result[current] + 1
                    queue.append(neighbor)

        return result
