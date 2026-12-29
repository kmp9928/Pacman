from logic.models import HighScoresData
from pydantic import ValidationError
from typing import List, Tuple
import json
import os


class HighScores:

    file: str
    scores: List[Tuple[str, int]]

    def __init__(self, file_name: str):
        self.file = file_name
        self.scores = self.load()

    def load(self) -> List[Tuple[str, int]]:
        try:
            with open(self.file, "r") as file:
                text = file.read()

            return HighScoresData.model_validate(json.loads(text)).root
        except (FileNotFoundError, json.JSONDecodeError, ValidationError):
            return []

    def add(self, new_score: Tuple[str, int]) -> None:
        self.scores.append(new_score)
        self.scores.sort(key=lambda x: x[1], reverse=True)
        del self.scores[10:]
        self.save()

    def save(self) -> None:
        temp = self.file + ".temp"
        with open(temp, "w") as file:
            json.dump(self.scores, file)

        os.replace(temp, self.file)
