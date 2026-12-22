"""Сервис инвестирования пожертвований в целевые проекты."""
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.charity_project import charity_project_crud
from app.crud.donation import donation_crud


async def invest(session: AsyncSession) -> None:
    """Распределить свободные средства пожертвований по открытым проектам.

    Средства распределяются в хронологическом порядке: сначала свободные
    суммы более ранних пожертвований, затем более ранние проекты.
    Все изменения фиксируются одним вызовом session.commit().
    """
    # Новый проект или пожертвование ещё не в БД: сбрасываем изменения,
    # чтобы они попали в выборку и участвовали в распределении.
    await session.flush()

    donations = await donation_crud.get_unallocated_donations(session)
    projects = await charity_project_crud.get_open_projects(session)

    donation_index = 0
    project_index = 0
    while donation_index < len(donations) and project_index < len(projects):
        donation = donations[donation_index]
        project = projects[project_index]
        donation_rest = donation.full_amount - donation.invested_amount
        project_rest = project.full_amount - project.invested_amount
        amount = min(donation_rest, project_rest)
        donation.invested_amount += amount
        project.invested_amount += amount
        now = datetime.now()
        if donation.invested_amount == donation.full_amount:
            donation.fully_invested = True
            donation.close_date = now
            donation_index += 1
        if project.invested_amount == project.full_amount:
            project.fully_invested = True
            project.close_date = now
            project_index += 1
    session.add_all(donations + projects)
    await session.commit()
