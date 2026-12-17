from uuid import UUID

from fastapi import APIRouter, Depends, Header, Response, Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.dependencies import current_user
from app.models import User
from app.schemas.booking import (
    CreateBookingRequest,
    BookingResponse
)
from app.services.booking import (
    create_booking,
    change_booking_status
)

from typing import Literal

from fastapi import Query
from pydantic import AwareDatetime

from app.schemas.booking import BookingList
from app.services.booking import list_bookings, get_booking

from app.clients.calendar import CalendarClient
from app.dependencies import get_calendar

router = APIRouter(
    prefix="/bookings",
    tags=["bookings"]
)


@router.post(
    "",
    response_model=BookingResponse,
    status_code=201,
    operation_id="createBooking"
)
async def create_new_booking(
    data: CreateBookingRequest,
    response: Response,
    idempotency_key: UUID = Header(alias="Idempotency-Key"),
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_session),
    calendar: CalendarClient = Depends(get_calendar)
):
    booking = await create_booking(
        session,
        data,
        user.id,
        idempotency_key,
        calendar
    )

    response.headers["Location"] = (
        f"/api/v1/bookings/{booking.id}"
    )

    return booking


@router.post(
    "/{booking_id}/confirm",
    response_model=BookingResponse,
    operation_id="confirmBooking"
)
async def confirm_booking(
    booking_id: int = Path(ge=1, le=2**63 - 1),
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_session)
):
    return await change_booking_status(
        session,
        booking_id,
        user.id,
        "confirmed"
    )


@router.post(
    "/{booking_id}/cancel",
    response_model=BookingResponse,
    operation_id="cancelBooking"
)
async def cancel_booking(
    booking_id: int = Path(ge=1, le=2**63 - 1),
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_session)
):
    return await change_booking_status(
        session,
        booking_id,
        user.id,
        "cancelled"
    )

@router.get(
    "",
    response_model=BookingList,
    operation_id="listBookings"
)
async def get_all_bookings(
    limit: int = Query(default=20, ge=1),
    offset: int = Query(default=0, ge=0, le=2**63 - 1),
    resource_id: int | None = Query(
        default=None,
        ge=1,
        le=2**63 - 1
    ),
    status: Literal[
        "pending",
        "confirmed",
        "cancelled"
    ] | None = None,
    date_from: AwareDatetime | None = Query(
        default=None,
        alias="from"
    ),
    date_to: AwareDatetime | None = Query(
        default=None,
        alias="to"
    ),
    sort: str = "starts_at",
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_session)
):
    return await list_bookings(
        session,
        user.id,
        limit,
        offset,
        resource_id,
        status,
        date_from,
        date_to,
        sort
    )


@router.get(
    "/{booking_id}",
    response_model=BookingResponse,
    operation_id="getBooking"
)
async def get_one_booking(
    booking_id: int = Path(ge=1, le=2**63 - 1),
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_session)
):
    return await get_booking(
        session,
        booking_id,
        user.id
    )