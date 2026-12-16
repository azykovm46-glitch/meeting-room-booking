from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Resource


async def add_resource(
    session: AsyncSession,
    resource: Resource
) -> Resource:
    session.add(resource)

    await session.flush()

    return resource


async def get_resources(
    session: AsyncSession,
    limit: int,
    offset: int,
    is_active: bool | None
):
    query = select(Resource)
    count_query = select(func.count()).select_from(Resource)

    if is_active is not None:
        query = query.where(Resource.is_active == is_active)
        count_query = count_query.where(
            Resource.is_active == is_active
        )

    query = (
        query
        .order_by(Resource.id)
        .limit(limit)
        .offset(offset)
    )

    result = await session.execute(query)
    total = await session.scalar(count_query)

    return result.scalars().all(), total

async def get_resource_by_id(
    session: AsyncSession,
    resource_id: int
) -> Resource | None:
    return await session.get(Resource, resource_id)