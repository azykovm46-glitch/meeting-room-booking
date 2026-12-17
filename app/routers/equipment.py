from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.dependencies import current_user, current_admin
from app.models import User

from app.schemas.equipment import (
    CreateEquipmentRequest,
    EquipmentResponse,
    EquipmentList
)

from app.services.equipment import (
    create_equipment,
    list_equipment
)


router = APIRouter(
    prefix="/equipment",
    tags=["equipment"]
)


@router.post(
    "",
    response_model=EquipmentResponse,
    status_code=201,
    operation_id="createEquipment"
)
async def create_equipment_endpoint(
    data: CreateEquipmentRequest,
    admin: User = Depends(current_admin),
    session: AsyncSession = Depends(get_session)
):
    return await create_equipment(session, data)


@router.get(
    "",
    response_model=EquipmentList,
    operation_id="listEquipment"
)
async def list_equipment_endpoint(
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_session)
):
    return await list_equipment(session)