from typing import List
from errors import (
    LaunchError,
    ArgumentCountError,
    FileTypeError,
    ConfigFileError,
    MazeError
)
from config_parser import ConfigParser
from data_types import Status
from element import Player
from models import Parameters
from level import GameLevel
import os
import random
import sys


class Pacman:
    @staticmethod
    def get_file() -> str:
        args: List[str] = sys.argv
        if len(args) != 2:
            raise ArgumentCountError(len(args))
        if args[1].endswith(".json") is False:
            raise FileTypeError(args[1])

        return args[1]

    @staticmethod
    def run() -> None:
        config_file: str = Pacman.get_file()
        parameters: Parameters = ConfigParser.load(config_file)
        player: Player = Player((0, 0), parameters.lives)
        for level in range(len(parameters.level)):
            if level != 0:
                parameters.seed = random.randint(1, 100)  # First level with fixed seed, then randomly generated mazes

            status = GameLevel(level, parameters, player).run()
            if status is not Status.WON:
                break

        # ScoreTracker.enter_name()


if __name__ == "__main__":
    try:
        pacman = Pacman.run()
    except (LaunchError, ConfigFileError, MazeError) as e:
        sys.exit(f"Error: {e}")
