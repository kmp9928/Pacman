from config_parser import ConfigParser
from errors import (
    LaunchError,
    ArgumentCountError,
    FileTypeError,
    ConfigFileError,
    MazeError
)
from game import Game
from models import Parameters
from typing import List
from ui.window import run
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
        run(Game(parameters))


if __name__ == "__main__":
    try:
        pacman = Pacman.run()
    except (LaunchError, ConfigFileError, MazeError) as e:
        sys.exit(f"Error: {e}")
