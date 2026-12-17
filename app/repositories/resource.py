from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Resource, ResourceEquipment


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
    is_active: bool | None,
    equipment_id: int | None = None
):
    filters = []

    if is_active is not None:
        filters.append(
            Resource.is_active == is_active
        )

    if equipment_id is not None:
        equipment_query = select(
            ResourceEquipment.resource_id
        ).where(
            ResourceEquipment.equipment_id == equipment_id
        )

        filters.append(
            Resource.id.in_(equipment_query)
        )

    query = (
        select(Resource)
        .where(*filters)
        .order_by(Resource.id)
        .limit(limit)
        .offset(offset)
    )

    count_query = (
        select(func.count())
        .select_from(Resource)
        .where(*filters)
    )

    result = await session.execute(query)
    total = await session.scalar(count_query)

    return result.scalars().all(), total


async def get_resource_by_id(
    session: AsyncSession,
    resource_id: int
) -> Resource | None:
    return await session.get(Resource, resource_id)