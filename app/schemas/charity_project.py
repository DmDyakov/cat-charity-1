from datetime import datetime
from typing import Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    PositiveInt,
    field_validator,
)

from app.core.constants import (
    DESCRIPTION_MIN_LENGTH,
    NAME_MAX_LENGTH,
    NAME_MIN_LENGTH,
)


class CharityProjectBase(BaseModel):
    name: str = Field(
        ..., min_length=NAME_MIN_LENGTH, max_length=NAME_MAX_LENGTH
    )
    description: str = Field(..., min_length=DESCRIPTION_MIN_LENGTH)
    full_amount: PositiveInt


class CharityProjectCreate(CharityProjectBase):
    model_config = ConfigDict(extra='forbid')


class CharityProjectUpdate(BaseModel):
    name: Optional[str] = Field(
        default=None,
        min_length=NAME_MIN_LENGTH,
        max_length=NAME_MAX_LENGTH,
    )
    description: Optional[str] = Field(
        default=None, min_length=DESCRIPTION_MIN_LENGTH
    )
    full_amount: Optional[PositiveInt] = None

    model_config = ConfigDict(extra='forbid')

    @field_validator('name', 'description', 'full_amount')
    @classmethod
    def check_not_none(cls, value):
        if value is None:
            raise ValueError('Поле не может быть пустым!')
        return value


class CharityProjectDB(CharityProjectBase):
    id: int
    invested_amount: int
    fully_invested: bool
    create_date: datetime
    close_date: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True, extra='forbid')
