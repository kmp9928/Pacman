from logic.config_parser import ConfigParser
from logic.errors import (
    LaunchError,
    ArgumentCountError,
    FileTypeError,
    ConfigFileError,
    MazeError
)
from logic.game import Game
from logic.highscores import HighScores
from logic.models import Parameters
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
        high_scores: HighScores = HighScores(parameters.highscore_filename)
        run(Game(parameters, high_scores))


if __name__ == "__main__":
    try:
        pacman = Pacman.run()
    except (LaunchError, ConfigFileError, MazeError) as e:
        sys.exit(f"Error: {e}")
