from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Booking
from app.schemas.booking import CreateBookingRequest
from app.core.exceptions import (
    ConflictError,
    BookingValidationError,
    NotFoundError
)
from app.repositories.resource import get_resource_by_id
from app.repositories.user import lock_user
from app.repositories.booking import (
    add_booking,
    has_overlap,
    count_active_bookings
)

from app.core.exceptions import ForbiddenError
from app.repositories.booking import get_booking_for_update

async def create_booking(
    session: AsyncSession,
    data: CreateBookingRequest,
    user_id: int
) -> Booking:
    try:
        await lock_user(session, user_id)

        now = datetime.now(timezone.utc)

        if data.starts_at <= now:
            raise BookingValidationError(
                "starts_at",
                "Бронировать можно только будущее время"
            )

        resource = await get_resource_by_id(
            session,
            data.resource_id
        )

        if resource is None:
            raise NotFoundError("Переговорка не найдена")

        if not resource.is_active:
            raise ConflictError(
                "RESOURCE_INACTIVE",
                "Переговорка недоступна"
            )

        overlap = await has_overlap(
            session,
            data.resource_id,
            data.starts_at,
            data.ends_at
        )

        if overlap:
            raise ConflictError(
                "SLOT_TAKEN",
                "Выбранное время уже занято"
            )

        active_count = await count_active_bookings(
            session,
            user_id,
            now
        )

        if active_count >= 5:
            raise ConflictError(
                "BOOKING_LIMIT_REACHED",
                "Достигнут лимит активных бронирований"
            )

        booking = Booking(
            resource_id=data.resource_id,
            user_id=user_id,
            starts_at=data.starts_at,
            ends_at=data.ends_at,
            comment=data.comment,
            status="pending",
            calendar_data_stale=False
        )

        await add_booking(session, booking)

        await session.commit()

        return booking

    except IntegrityError as exc:
        await session.rollback()

        if getattr(exc.orig, "sqlstate", None) == "23P01":
            raise ConflictError(
                "SLOT_TAKEN",
                "Выбранное время уже занято"
            ) from exc

        raise

    except Exception:
        await session.rollback()
        raise

async def change_booking_status(
    session: AsyncSession,
    booking_id: int,
    user_id: int,
    new_status: str
) -> Booking:
    try:
        booking = await get_booking_for_update(
            session,
            booking_id
        )

        if booking is None:
            raise NotFoundError("Бронь не найдена")

        if booking.user_id != user_id:
            raise ForbiddenError()

        allowed_transitions = {
            "pending": {"confirmed", "cancelled"},
            "confirmed": {"cancelled"},
            "cancelled": set()
        }

        if new_status not in allowed_transitions[booking.status]:
            raise ConflictError(
                "INVALID_STATE",
                "Недопустимое изменение статуса брони"
            )

        booking.status = new_status

        await session.commit()

        return booking

    except Exception:
        await session.rollback()
        raise