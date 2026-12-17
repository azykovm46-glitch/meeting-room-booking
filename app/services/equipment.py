from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Equipment
from app.core.exceptions import ConflictError
from app.repositories.equipment import (
    add_equipment,
    get_equipment_by_name,
    get_all_equipment
)
from app.schemas.equipment import (
    CreateEquipmentRequest,
    EquipmentList
)


async def create_equipment(
    session: AsyncSession,
    data: CreateEquipmentRequest
) -> Equipment:
    try:
        existing = await get_equipment_by_name(
            session,
            data.name
        )

        if existing is not None:
            raise ConflictError(
                "EQUIPMENT_ALREADY_EXISTS",
                "Такое оборудование уже существует"
            )

        equipment = Equipment(name=data.name)

        await add_equipment(session, equipment)

        await session.commit()

        return equipment

    except IntegrityError as exc:
        await session.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise ConflictError(
                "EQUIPMENT_ALREADY_EXISTS",
                "Такое оборудование уже существует"
            ) from exc

        raise

    except Exception:
        await session.rollback()
        raise


async def list_equipment(
    session: AsyncSession
) -> EquipmentList:
    equipment = await get_all_equipment(session)

    return EquipmentList(data=equipment)