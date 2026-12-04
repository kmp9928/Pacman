from typing import List
from errors import (
    LaunchError,
    ArgumentCountError,
    FileTypeError,
    ConfigFileError
)
from config_parser import ConfigParser
from models import Parameters
import os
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
        ConfigParser.load(config_file)


if __name__ == "__main__":
    try:
        pacman = Pacman.run()
    except (LaunchError, ConfigFileError) as e:
        sys.exit(f"Error: {e}")
