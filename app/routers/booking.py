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
    session: AsyncSession = Depends(get_session)
):
    booking = await create_booking(
        session,
        data,
        user.id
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