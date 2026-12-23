"""Абстрактная модель с общими полями проектов и пожертвований."""
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, CheckConstraint, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, CommonMixin


class InvestedModel(CommonMixin, Base):
    """Общие поля инвестирования для CharityProject и Donation."""

    __abstract__ = True
    __table_args__ = (
        CheckConstraint(
            'full_amount > 0',
            name='ck_full_amount_positive',
        ),
        CheckConstraint(
            'invested_amount <= full_amount',
            name='ck_invested_amount_not_exceed_full',
        ),
    )

    full_amount: Mapped[int] = mapped_column(Integer)
    invested_amount: Mapped[int] = mapped_column(Integer, default=0)
    fully_invested: Mapped[bool] = mapped_column(Boolean, default=False)
    create_date: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now
    )
    close_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True
    )
