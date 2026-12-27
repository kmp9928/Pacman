from pydantic import BaseModel, Field, model_validator, StrictInt
from typing import List, Tuple, Self


class Parameters(BaseModel):
    highscore_filename: str = Field(min_length=6, strict=True)
    level: List[StrictInt] = Field(min_length=10, max_length=256, strict=True)
    width_height: List[Tuple[StrictInt, StrictInt]] = Field(
        min_length=10, strict=True
    )
    lives: int = Field(ge=1, default=3, strict=True)
    pacgum: int = Field(ge=1, strict=True)
    points_per_pacgum: int = Field(ge=1, strict=True)  # 10
    points_per_super_pacgum: int = Field(ge=1, strict=True)  # 50
    points_per_ghost: int = Field(ge=1, strict=True)  # 200
    seed: int = Field(ge=0, default=42, strict=True)
    level_max_time: int = Field(ge=90, le=120, strict=True)

    @model_validator(mode='after')
    def check_highscore_filename(self) -> Self:
        if self.highscore_filename.endswith(".json") is False:
            raise ValueError('highscore_filename must be a json file.')
        return self

    @model_validator(mode='after')
    def check_width_height_vs_level(self) -> Self:
        if len(self.width_height) != len(self.level):
            raise ValueError('Each level must have width_height.')
        return self

    @model_validator(mode='after')
    def check_width_height(self) -> Self:
        for width_height in self.width_height:
            width, height = width_height
            if width < 1 or width > 100 or height < 1 or height > 100:
                # min as per mazegen, CHECK MAX
                raise ValueError('width_height must be >= 1 and <= 100.')
        return self

    @model_validator(mode='after')
    def check_points_1(self) -> Self:
        if (
            self.points_per_pacgum > self.points_per_super_pacgum or
            self.points_per_pacgum > self.points_per_ghost
        ):
            raise ValueError('points_per_pacgum should be the lowest.')
        return self

    @model_validator(mode='after')
    def check_points_2(self) -> Self:
        if self.points_per_super_pacgum > self.points_per_ghost:
            raise ValueError('points_per_ghost should be the highest.')
        return self
