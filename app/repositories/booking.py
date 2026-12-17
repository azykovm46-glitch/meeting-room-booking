from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Booking

from sqlalchemy import update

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

async def get_bookings(
    session: AsyncSession,
    user_id: int,
    limit: int,
    offset: int,
    resource_id: int | None,
    status: str | None,
    date_from: datetime | None,
    date_to: datetime | None,
    sort: str
):
    filters = [
        Booking.user_id == user_id
    ]

    if resource_id is not None:
        filters.append(Booking.resource_id == resource_id)

    if status is not None:
        filters.append(Booking.status == status)

    if date_from is not None:
        filters.append(Booking.starts_at >= date_from)

    if date_to is not None:
        filters.append(Booking.starts_at < date_to)

    sort_fields = {
        "starts_at": Booking.starts_at,
        "created_at": Booking.created_at
    }

    field = sort_fields[sort.removeprefix("-")]

    if sort.startswith("-"):
        order = field.desc()
    else:
        order = field.asc()

    query = (
        select(Booking)
        .where(*filters)
        .order_by(order, Booking.id)
        .limit(limit)
        .offset(offset)
    )

    count_query = (
        select(func.count())
        .select_from(Booking)
        .where(*filters)
    )

    result = await session.execute(query)
    total = await session.scalar(count_query)

    return result.scalars().all(), total

async def cancel_expired_bookings(
    session: AsyncSession,
    cutoff: datetime
) -> int:
    query = (
        update(Booking)
        .where(
            Booking.status == "pending",
            Booking.created_at <= cutoff
        )
        .values(status="cancelled")
        .returning(Booking.id)
    )

    result = await session.execute(query)

    return len(result.scalars().all())

async def get_busy_intervals(
    session: AsyncSession,
    resource_id: int,
    day_start: datetime,
    day_end: datetime
):
    query = (
        select(
            Booking.starts_at,
            Booking.ends_at
        )
        .where(
            Booking.resource_id == resource_id,
            Booking.status.in_(["pending", "confirmed"]),
            Booking.starts_at < day_end,
            Booking.ends_at > day_start
        )
        .order_by(Booking.starts_at)
    )

    result = await session.execute(query)

    return result.all()