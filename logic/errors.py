from logic.data_types import Coordinate
from pydantic_core import ErrorDetails


class LaunchError(Exception):
    pass


class ArgumentCountError(LaunchError):
    def __init__(self, args: int):
        super().__init__(
            f"Wrong number of arguments: {args}. " +
            "The program must be launched with one file."
        )


class FileTypeError(LaunchError):
    def __init__(self, file: str):
        super().__init__(
            f"Wrong configuration file: {file}. " +
            "The file must be a .json file."
        )


class ConfigFileError(Exception):
    pass


class ConfigFileMissingError(ConfigFileError):
    def __init__(self, file: str):
        super().__init__(f"Configuration file '{file}' not found.")


class ConfigFileSyntaxError(ConfigFileError):
    def __init__(self, message: str):
        super().__init__(f"Invalid json syntax: {message}.")


class ModelValidationError(ConfigFileError):
    def __init__(self, details: ErrorDetails):
        message: str = details["msg"]
        if message.startswith("Value error, "):
            error = message.removeprefix("Value error, ")
        else:
            error = message
            if len(details["loc"]) > 0:
                error += f": '{details["loc"][0]}'."
        super().__init__(error)


class ConfigFileCommentError(ConfigFileError):
    def __init__(self, delimiter: str):
        super().__init__(f"Missing closing {delimiter}.")


class MazeError(Exception):
    pass


class InvalidCoordinateError(MazeError):
    def __init__(self, coordinate: Coordinate):
        super().__init__(f"Coordinate {coordinate} outside of maze limits.")
