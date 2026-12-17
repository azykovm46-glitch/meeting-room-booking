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

from app.core.exceptions import NotFoundError

from app.services.resource import get_resource

from app.repositories.equipment import (
    get_equipment_by_id,
    add_equipment_to_resource,
    get_resource_equipment,
    remove_equipment_from_resource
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

async def attach_equipment(
    session: AsyncSession,
    resource_id: int,
    equipment_id: int
) -> Equipment:
    try:
        await get_resource(session, resource_id)

        equipment = await get_equipment_by_id(
            session,
            equipment_id
        )

        if equipment is None:
            raise NotFoundError("Оборудование не найдено")

        await add_equipment_to_resource(
            session,
            resource_id,
            equipment_id
        )

        await session.commit()

        return equipment

    except IntegrityError as exc:
        await session.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise ConflictError(
                "EQUIPMENT_ALREADY_ASSIGNED",
                "Оборудование уже добавлено в переговорку"
            ) from exc

        raise

    except Exception:
        await session.rollback()
        raise


async def list_resource_equipment(
    session: AsyncSession,
    resource_id: int
) -> EquipmentList:
    await get_resource(session, resource_id)

    equipment = await get_resource_equipment(
        session,
        resource_id
    )

    return EquipmentList(data=equipment)


async def detach_equipment(
    session: AsyncSession,
    resource_id: int,
    equipment_id: int
) -> None:
    try:
        await get_resource(session, resource_id)

        removed = await remove_equipment_from_resource(
            session,
            resource_id,
            equipment_id
        )

        if not removed:
            raise NotFoundError(
                "Оборудование отсутствует в переговорке"
            )

        await session.commit()

    except Exception:
        await session.rollback()
        raise