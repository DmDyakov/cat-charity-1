from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.validators import (
    check_full_amount_not_less_invested,
    check_name_duplicate,
    check_project_can_be_deleted,
    check_project_can_be_edited,
    check_project_exists,
)
from app.core.db import get_async_session
from app.crud.charity_project import charity_project_crud
from app.models.charity_project import CharityProject
from app.schemas.charity_project import (
    CharityProjectCreate,
    CharityProjectDB,
    CharityProjectUpdate,
)
from app.services.investment import invest

router = APIRouter()

SessionDep = Annotated[AsyncSession, Depends(get_async_session)]


@router.get(
    '/',
    response_model=list[CharityProjectDB],
    response_model_exclude_none=True,
)
async def get_all_charity_projects(
    session: SessionDep,
):
    """Получить список всех целевых проектов."""
    return await charity_project_crud.get_multi(session)


@router.post(
    '/',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
)
async def create_charity_project(
    project_in: CharityProjectCreate,
    session: SessionDep,
):
    """Создать целевой проект.

    Свободные средства пожертвований автоматически инвестируются
    в новый проект.
    """
    await check_name_duplicate(project_in.name, session)
    new_project = CharityProject(**project_in.model_dump())
    session.add(new_project)
    await invest(session)
    await session.refresh(new_project)
    return new_project


@router.patch(
    '/{project_id}',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
)
async def update_charity_project(
    project_id: int,
    project_in: CharityProjectUpdate,
    session: SessionDep,
):
    """Изменить название, описание или требуемую сумму проекта."""
    project = await check_project_exists(project_id, session)
    check_project_can_be_edited(project)
    if project_in.name is not None:
        await check_name_duplicate(
            project_in.name, session, project_id=project.id
        )
    if project_in.full_amount is not None:
        check_full_amount_not_less_invested(
            project_in.full_amount, project.invested_amount
        )
    project = await charity_project_crud.update(project, project_in, session)
    return project


@router.delete(
    '/{project_id}',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
)
async def delete_charity_project(
    project_id: int,
    session: SessionDep,
):
    """Удалить целевой проект, в который не вносились средства."""
    project = await check_project_exists(project_id, session)
    check_project_can_be_deleted(project)
    project = await charity_project_crud.remove(project, session)
    return project
