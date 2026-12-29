from enum import Enum
from logic.errors import (
    ConfigFileMissingError,
    ConfigFileSyntaxError,
    ModelValidationError,
    ConfigFileCommentError
)
from logic.models import Parameters
from pydantic import ValidationError
from typing import Optional
import json


class CommentDelimiter(Enum):
    TRIPLE_QUOTE = ('"""', '"""')
    DOUBLE_SLASH = ("//", "\n")
    BLOCK = ("/*", "*/")
    HASH = ("#", "\n")

    @property
    def start(self) -> str:
        return self.value[0]

    @property
    def end(self) -> str:
        return self.value[1]


class ConfigParser:
    @staticmethod
    def load(file_name: str) -> Parameters:
        try:
            with open(file_name, "r") as file_r:
                lines: str = file_r.read()

            return Parameters.model_validate(
                json.loads(ConfigParser.strip_comments(lines))
            )
        except FileNotFoundError:
            raise ConfigFileMissingError(file_name)
        except json.JSONDecodeError as e:
            raise ConfigFileSyntaxError(str(e))
        except ValidationError as e:
            raise ModelValidationError(e.errors()[0])

    @staticmethod
    def strip_comments(text: str) -> str:
        result: str = ""
        in_string: bool = False
        i: int = 0

        while i < len(text):
            delimiter: Optional[CommentDelimiter] = None
            if not in_string:
                delimiter = (
                    ConfigParser.find_comment_delimiter(text, i)
                )
            if delimiter is not None:
                i = ConfigParser.find_eoc(text, i, delimiter)
            else:
                if text[i] == "\\":
                    result += text[i:i+2]
                    i += 2
                elif text[i] == '"':
                    in_string = not in_string
                    result += text[i]
                    i += 1
                else:
                    result += text[i]
                    i += 1

        return result

    @staticmethod
    def find_comment_delimiter(
        lines: str, index: int
    ) -> Optional[CommentDelimiter]:
        for delimiter in CommentDelimiter:
            if lines.startswith(delimiter.start, index):
                return delimiter

        return None

    @staticmethod
    def find_eoc(lines: str, index: int, delimiter: CommentDelimiter) -> int:
        comment_end: int = (
            lines.find(delimiter.end, index + len(delimiter.start))
        )

        if comment_end == -1:
            if delimiter.end != "\n":
                raise ConfigFileCommentError(delimiter.end)
            else:
                index = len(lines)
        else:
            index = comment_end + len(delimiter.end)

        return index
