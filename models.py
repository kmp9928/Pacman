from pydantic import BaseModel, Field, model_validator
from typing import List, Tuple, Self


class Width(BaseModel):
    width: int = Field(ge=9, le=100, strict=True)  # CHECK FOR MAX


class Height(BaseModel):
    height: int = Field(ge=7, le=100, strict=True)  # CHECK FOR MAX


class Parameters(BaseModel):
    highscore_filename: str = Field(min_length=6, strict=True)
    level: List[int] = Field(min_length=10, max_length=256, strict=True)
    width_height: List[Tuple[Width, Height]] = Field(min_length=10, strict=True)
    lives: int = Field(default=3, init=False)
    pacgum: int = Field(ge=1, strict=True)
    points_per_pacgum: int = Field(ge=1, strict=True)  # 10
    points_per_super_pacgum: int = Field(ge=1, strict=True)  # 50
    points_per_ghost: int = Field(ge=1, strict=True)  # 200
    seed: int = Field(ge=0, default=42)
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
    def check_pacgum_qty(self) -> Self:
        for val in self.width_height:
            if self.pacgum > (val[0].width * val[1].height) - 24:  # 20 from 42 + 4 super-pacgums in the corner
                raise ValueError('Too many pacgum for maze size.')
        return self

    @model_validator(mode='after')
    def check_points_1(self) -> Self:
        if (self.points_per_pacgum > self.points_per_super_pacgum or
            self.points_per_pacgum > self.points_per_ghost):
            raise ValueError('points_per_pacgum should be the lowest.')
        return self

    @model_validator(mode='after')
    def check_points_2(self) -> Self:
        if self.points_per_super_pacgum > self.points_per_ghost:
            raise ValueError('points_per_ghost should be the highest.')
        return self
