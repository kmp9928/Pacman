"""Open the game window with the temporary demo logic.

Usage: python view_demo.py config.json
"""

import sys

from logic.config_parser import ConfigParser
from logic.errors import ConfigFileError
from logic.highscores import HighScores
from ui.demo_driver import DemoGame
from ui.window import run


def main() -> None:
    """Load the config and open the window."""
    if len(sys.argv) != 2:
        sys.exit("Usage: python view_demo.py config.json")
    try:
        params = ConfigParser.load(sys.argv[1])
        high_scores: HighScores = HighScores(params.highscore_filename)
    except ConfigFileError as error:
        sys.exit(f"Error: {error}")
    run(DemoGame(params, high_scores))


if __name__ == "__main__":
    main()
