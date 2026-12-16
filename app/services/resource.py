from sqlalchemy.ext.asyncio import AsyncSession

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
    is_active: bool | None
) -> ResourceList:
    limit = min(limit, 100)

    resources, total = await get_resources(
        session,
        limit,
        offset,
        is_active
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