from datetime import date

from fastapi import APIRouter, Depends, Query, Response, Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.dependencies import current_user, current_admin
from app.models import User

from app.schemas.resource import (
    CreateResourceRequest,
    ResourceResponse,
    ResourceList
)

from app.schemas.availability import AvailabilityResponse

from app.schemas.equipment import (
    AttachEquipmentRequest,
    EquipmentResponse,
    EquipmentList
)

from app.services.resource import (
    create_resource,
    list_resources,
    get_resource
)

from app.services.availability import get_availability

from app.services.equipment import (
    attach_equipment,
    list_resource_equipment,
    detach_equipment
)


router = APIRouter(
    prefix="/resources",
    tags=["resources"]
)


@router.post(
    "",
    response_model=ResourceResponse,
    status_code=201,
    operation_id="createResource"
)
async def create_room(
    data: CreateResourceRequest,
    response: Response,
    admin: User = Depends(current_admin),
    session: AsyncSession = Depends(get_session)
):
    resource = await create_resource(session, data)

    response.headers["Location"] = (
        f"/api/v1/resources/{resource.id}"
    )

    return resource


@router.get(
    "",
    response_model=ResourceList,
    operation_id="listResources"
)
async def get_rooms(
    limit: int = Query(default=20, ge=1),
    offset: int = Query(default=0, ge=0),
    is_active: bool | None = None,
    equipment_id: int | None = Query(
        default=None,
        ge=1,
        le=2**63 - 1
    ),
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_session)
):
    return await list_resources(
        session,
        limit,
        offset,
        is_active,
        equipment_id
    )


@router.get(
    "/{resource_id}",
    response_model=ResourceResponse,
    operation_id="getResource"
)
async def get_room(
    resource_id: int = Path(ge=1, le=2**63 - 1),
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_session)
):
    return await get_resource(session, resource_id)


@router.get(
    "/{resource_id}/availability",
    response_model=AvailabilityResponse,
    operation_id="getResourceAvailability"
)
async def room_availability(
    resource_id: int = Path(ge=1, le=2**63 - 1),
    day: date = Query(alias="date"),
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_session)
):
    return await get_availability(
        session,
        resource_id,
        day
    )


@router.post(
    "/{resource_id}/equipment",
    response_model=EquipmentResponse,
    status_code=201,
    operation_id="attachEquipment"
)
async def attach_room_equipment(
    data: AttachEquipmentRequest,
    resource_id: int = Path(ge=1, le=2**63 - 1),
    admin: User = Depends(current_admin),
    session: AsyncSession = Depends(get_session)
):
    return await attach_equipment(
        session,
        resource_id,
        data.equipment_id
    )


@router.get(
    "/{resource_id}/equipment",
    response_model=EquipmentList,
    operation_id="listResourceEquipment"
)
async def get_room_equipment(
    resource_id: int = Path(ge=1, le=2**63 - 1),
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_session)
):
    return await list_resource_equipment(
        session,
        resource_id
    )


@router.delete(
    "/{resource_id}/equipment/{equipment_id}",
    status_code=204,
    operation_id="detachEquipment"
)
async def delete_room_equipment(
    resource_id: int = Path(ge=1, le=2**63 - 1),
    equipment_id: int = Path(ge=1, le=2**63 - 1),
    admin: User = Depends(current_admin),
    session: AsyncSession = Depends(get_session)
):
    await detach_equipment(
        session,
        resource_id,
        equipment_id
    )

    return Response(status_code=204)