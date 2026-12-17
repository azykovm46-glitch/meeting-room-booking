from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Equipment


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