from typing import Optional

from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.invested_model import InvestedModel


class Donation(InvestedModel):
    """Пожертвование в благотворительный фонд."""

    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    def __repr__(self):
        return f'Пожертвование {self.full_amount}'
