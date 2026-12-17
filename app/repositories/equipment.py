from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Equipment

from sqlalchemy import delete
from app.models import ResourceEquipment

async def add_equipment(
    session: AsyncSession,
    equipment: Equipment
) -> Equipment:
    session.add(equipment)

    await session.flush()

    return equipment


async def get_equipment_by_id(
    session: AsyncSession,
    equipment_id: int
) -> Equipment | None:
    return await session.get(Equipment, equipment_id)


async def get_equipment_by_name(
    session: AsyncSession,
    name: str
) -> Equipment | None:
    query = select(Equipment).where(
        Equipment.name == name
    )

    return await session.scalar(query)


async def get_all_equipment(
    session: AsyncSession
):
    query = select(Equipment).order_by(Equipment.id)

    result = await session.execute(query)

    return result.scalars().all()

async def add_equipment_to_resource(
    session: AsyncSession,
    resource_id: int,
    equipment_id: int
):
    link = ResourceEquipment(
        resource_id=resource_id,
        equipment_id=equipment_id
    )

    session.add(link)

    await session.flush()


async def get_resource_equipment(
    session: AsyncSession,
    resource_id: int
):
    query = (
        select(Equipment)
        .join(ResourceEquipment)
        .where(
            ResourceEquipment.resource_id == resource_id
        )
        .order_by(Equipment.id)
    )

    result = await session.execute(query)

    return result.scalars().all()


async def remove_equipment_from_resource(
    session: AsyncSession,
    resource_id: int,
    equipment_id: int
) -> bool:
    query = (
        delete(ResourceEquipment)
        .where(
            ResourceEquipment.resource_id == resource_id,
            ResourceEquipment.equipment_id == equipment_id
        )
        .returning(ResourceEquipment.equipment_id)
    )

    result = await session.execute(query)

    return result.scalar_one_or_none() is not None