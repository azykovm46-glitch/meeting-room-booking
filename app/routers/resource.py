from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.dependencies import current_user, current_admin
from app.models import User
from app.schemas.resource import (
    CreateResourceRequest,
    ResourceResponse,
    ResourceList
)
from app.services.resource import (
    create_resource,
    list_resources
)

from fastapi import Path
from app.services.resource import get_resource

from datetime import date

from app.schemas.availability import AvailabilityResponse
from app.services.availability import get_availability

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
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_session)
):
    return await list_resources(
        session,
        limit,
        offset,
        is_active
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