from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.invested_model import InvestedModel


class CharityProject(InvestedModel):
    """Целевой проект благотворительного фонда."""

    name: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)

    def __repr__(self):
        return f'Целевой проект {self.name}'
