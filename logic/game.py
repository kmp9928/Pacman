from logic.data_types import Cheat, Direction, GameStatus
from logic.element import Player
from logic.highscores import HighScores
from logic.level import GameLevel, LevelStatus
from logic.models import Parameters
from typing import Optional, Set
import random


class Game:
    """Drive GameLevel on fixed timers; owns level order and the clock."""

    params: Parameters
    first_seed: int
    highscores: HighScores
    player: Player
    cheats: Set[Cheat]
    level_index: int
    level: GameLevel

    def __init__(self, params: Parameters, high_scores: HighScores) -> None:
        """Keep the config and prepare the first game."""
        self.params = params
        self.first_seed = params.seed
        self.highscores = high_scores
        self.new_game()

    @property
    def score(self) -> int:
        """Score kept by the player object."""
        return self.player.score

    @property
    def lives(self) -> int:
        """Lives kept by the player object."""
        return self.player.lives

    @property
    def time_left(self) -> float:
        """Time left in the current level."""
        return self.level.time_left

    def new_game(self) -> None:
        """Back to level 1 with full lives and no score."""
        self.params.seed = self.first_seed
        self.player = Player((0, 0), self.params.lives)
        self.cheats = set()
        self.load_level(0)

    def load_level(self, index: int) -> None:
        """Build level `index` (fixed seed for the first one)."""
        if index > 0:
            self.params.seed = random.randint(1, 100)
        self.level_index = index
        self.level = GameLevel(index, self.params, self.player, self.cheats)

    def update(self, dt: float, direction: Optional[Direction]) -> GameStatus:
        """Advance the current level and decide what it means for the game."""
        self.level.step(dt, direction)
        return self.read_status()

    def read_status(self) -> GameStatus:
        """Turn the level status into a game status."""
        status = self.level.status
        if status is LevelStatus.LIFE_LOST:
            if self.player.lives <= 0:
                return GameStatus.LOST
            self.level.respawn()
        elif status is LevelStatus.TIME_UP:
            return GameStatus.LOST
        elif status is LevelStatus.WON:
            if self.level_index + 1 >= len(self.params.level):
                return GameStatus.WON
            self.load_level(self.level_index + 1)
        return GameStatus.RUNNING

    def cheat(self, cheat: Cheat) -> None:
        """Toggle on/off cheats, or apply one-shot ones."""
        if cheat is Cheat.SKIP_LEVEL:
            self.level.status = LevelStatus.WON
        elif cheat is Cheat.EXTRA_LIFE:
            self.player.lives += 1
        elif cheat in self.cheats:
            self.cheats.remove(cheat)
        else:
            self.cheats.add(cheat)
