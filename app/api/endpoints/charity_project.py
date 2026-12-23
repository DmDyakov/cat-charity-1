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
from app.crud.donation import donation_crud
from app.schemas.charity_project import (
    CharityProjectCreate,
    CharityProjectDB,
    CharityProjectUpdate,
)
from app.services.investment import invest

router = APIRouter()

SessionDep = Annotated[AsyncSession, Depends(get_async_session)]

ERROR_SCHEMA = {
    'type': 'object',
    'properties': {'detail': {'type': 'string'}},
}

PROJECT_NOT_FOUND_EXAMPLE = {'detail': 'Целевой проект не найден!'}


def error_response(description: str, examples: dict) -> dict:
    return {
        'description': description,
        'content': {
            'application/json': {
                'schema': ERROR_SCHEMA,
                'examples': examples,
            },
        },
    }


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
    responses={
        400: error_response(
            'Имя проекта должно быть уникальным',
            {
                'notUniqueName': {
                    'summary': 'Имя уже занято',
                    'value': {
                        'detail': (
                            'Проект с таким названием уже существует!'
                        )
                    },
                },
            },
        ),
    },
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
    new_project = await charity_project_crud.create(
        project_in, session, commit=False
    )
    unrealized_donations = await donation_crud.get_unallocated_donations(
        session
    )
    changed_donations = invest(new_project, unrealized_donations)
    session.add_all(changed_donations)
    await session.commit()
    await session.refresh(new_project)
    return new_project


@router.patch(
    '/{project_id}',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
    responses={
        400: error_response(
            'Недопустимая операция редактирования',
            {
                'projectClosed': {
                    'summary': 'Проект закрыт',
                    'value': {
                        'detail': 'Закрытый проект нельзя редактировать!'
                    },
                },
                'notUniqueName': {
                    'summary': 'Имя уже занято',
                    'value': {
                        'detail': (
                            'Проект с таким названием уже существует!'
                        )
                    },
                },
                'fullAmountTooLow': {
                    'summary': 'Сумма меньше внесённой',
                    'value': {
                        'detail': (
                            'Нельзя установить требуемую сумму '
                            'меньше внесённой!'
                        )
                    },
                },
            },
        ),
        404: error_response(
            'Целевой проект не найден',
            {
                'notFound': {
                    'summary': 'Проект не найден',
                    'value': PROJECT_NOT_FOUND_EXAMPLE,
                },
            },
        ),
    },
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
    responses={
        400: error_response(
            'Проект нельзя удалить',
            {
                'projectClosed': {
                    'summary': 'Проект закрыт',
                    'value': {'detail': 'Закрытый проект нельзя удалить!'},
                },
                'projectWithInvestments': {
                    'summary': 'В проект внесены средства',
                    'value': {
                        'detail': (
                            'Нельзя удалить проект, в который уже '
                            'внесены средства!'
                        )
                    },
                },
            },
        ),
        404: error_response(
            'Целевой проект не найден',
            {
                'notFound': {
                    'summary': 'Проект не найден',
                    'value': PROJECT_NOT_FOUND_EXAMPLE,
                },
            },
        ),
    },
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
