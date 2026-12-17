from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.repositories.resource import get_resource_by_id

from app.models import Resource
from app.repositories.resource import (
    add_resource,
    get_resources
)
from app.schemas.resource import (
    CreateResourceRequest,
    ResourceList,
    Pagination
)


async def create_resource(
    session: AsyncSession,
    data: CreateResourceRequest
) -> Resource:
    resource = Resource(
        name=data.name,
        capacity=data.capacity,
        is_active=data.is_active
    )

    try:
        await add_resource(session, resource)
        await session.commit()
    except Exception:
        await session.rollback()
        raise

    return resource


async def list_resources(
    session: AsyncSession,
    limit: int,
    offset: int,
    is_active: bool | None,
    equipment_id: int | None = None
) -> ResourceList:
    limit = min(limit, 100)

    resources, total = await get_resources(
        session,
        limit,
        offset,
        is_active,
        equipment_id
    )

    pagination = Pagination(
        total=total,
        limit=limit,
        offset=offset,
        has_more=offset + len(resources) < total
    )

    return ResourceList(
        data=resources,
        pagination=pagination
    )

async def get_resource(
    session: AsyncSession,
    resource_id: int
) -> Resource:
    resource = await get_resource_by_id(
        session,
        resource_id
    )

    if resource is None:
        raise NotFoundError("Переговорка не найдена")

    return resource