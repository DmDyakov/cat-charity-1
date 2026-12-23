"""Сервис инвестирования пожертвований в целевые проекты."""
from datetime import datetime

from app.models.invested_model import InvestedModel


def invest(
    target: InvestedModel,
    sources: list[InvestedModel],
) -> list[InvestedModel]:
    """Распределить свободные средства из sources в target.

    target — новый проект или пожертвование, sources — незавершённые
    объекты противоположного типа, извлечённые из БД в хронологическом
    порядке. Функция синхронная: изменяет переданные объекты и возвращает
    изменённые объекты из sources.
    """
    changed_sources = []
    for source in sources:
        amount = min(
            target.full_amount - target.invested_amount,
            source.full_amount - source.invested_amount,
        )
        now = datetime.now()
        for obj in (target, source):
            obj.invested_amount += amount
            if obj.invested_amount == obj.full_amount:
                obj.fully_invested = True
                obj.close_date = now
        changed_sources.append(source)
        if target.fully_invested:
            break
    return changed_sources
