from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Booking


async def add_booking(
    session: AsyncSession,
    booking: Booking
) -> Booking:
    session.add(booking)
    await session.flush()

    return booking


async def get_booking_by_id(
    session: AsyncSession,
    booking_id: int
) -> Booking | None:
    return await session.get(Booking, booking_id)


async def has_overlap(
    session: AsyncSession,
    resource_id: int,
    starts_at: datetime,
    ends_at: datetime
) -> bool:
    query = select(Booking.id).where(
        Booking.resource_id == resource_id,
        Booking.status.in_(["pending", "confirmed"]),
        Booking.starts_at < ends_at,
        Booking.ends_at > starts_at
    ).limit(1)

    result = await session.scalar(query)

    return result is not None


async def count_active_bookings(
    session: AsyncSession,
    user_id: int,
    now: datetime
) -> int:
    query = select(func.count()).select_from(Booking).where(
        Booking.user_id == user_id,
        Booking.status.in_(["pending", "confirmed"]),
        Booking.ends_at > now
    )

    return await session.scalar(query)

async def get_booking_for_update(
    session: AsyncSession,
    booking_id: int
) -> Booking | None:
    query = (
        select(Booking)
        .where(Booking.id == booking_id)
        .with_for_update()
    )

    return await session.scalar(query)