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

from app.core.exceptions import InvalidRequestError
from app.repositories.booking import (
    get_bookings,
    get_booking_by_id
)
from app.schemas.booking import BookingList
from app.schemas.resource import Pagination

from uuid import UUID

from app.schemas.booking import BookingResponse
from app.services.idempotency import calculate_request_hash
from app.repositories.idempotency import (
    get_record,
    save_record
)

from datetime import timedelta
from app.clients.calendar import CalendarClient

from app.services.expiration import BOOKING_TIMEOUT


async def create_booking(
    session: AsyncSession,
    data: CreateBookingRequest,
    user_id: int,
    idempotency_key: UUID,
    calendar: CalendarClient
) -> BookingResponse:
    try:
        await lock_user(session, user_id)

        request_hash = calculate_request_hash(data)

        record = await get_record(
            session,
            user_id,
            idempotency_key
        )

        if record is not None:
            if record.request_hash != request_hash:
                raise ConflictError(
                    "IDEMPOTENCY_MISMATCH",
                    "Ключ уже использован для другого запроса"
                )

            response = BookingResponse.model_validate(
                record.response_data
            )

            await session.commit()

            return response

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

        moscow_timezone = timezone(timedelta(hours=3))

        booking_date = data.starts_at.astimezone(
            moscow_timezone
        ).date()

        is_working, is_stale = await calendar.is_working_day(
            booking_date
        )

        if not is_working:
            raise BookingValidationError(
                "starts_at",
                "Бронирование в нерабочий день запрещено",
                "NON_WORKING_DAY"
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
            calendar_data_stale=is_stale
        )

        await add_booking(session, booking)

        response = BookingResponse.model_validate(booking)

        await save_record(
            session,
            user_id,
            idempotency_key,
            request_hash,
            response.model_dump(mode="json")
        )

        await session.commit()

        return response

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

        if (
            booking.status == "pending"
            and new_status == "confirmed"
            and datetime.now(timezone.utc)
            >= booking.created_at + BOOKING_TIMEOUT
        ):
            booking.status = "cancelled"

            await session.commit()

            raise ConflictError(
                "INVALID_STATE",
                "Время подтверждения бронирования истекло"
            )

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

async def list_bookings(
    session: AsyncSession,
    user_id: int,
    limit: int,
    offset: int,
    resource_id: int | None,
    status: str | None,
    date_from: datetime | None,
    date_to: datetime | None,
    sort: str
) -> BookingList:
    allowed_sort = {
        "starts_at",
        "-starts_at",
        "created_at",
        "-created_at"
    }

    if sort not in allowed_sort:
        raise InvalidRequestError(
            "Недопустимое поле сортировки"
        )

    limit = min(limit, 100)

    bookings, total = await get_bookings(
        session,
        user_id,
        limit,
        offset,
        resource_id,
        status,
        date_from,
        date_to,
        sort
    )

    pagination = Pagination(
        total=total,
        limit=limit,
        offset=offset,
        has_more=offset + len(bookings) < total
    )

    return BookingList(
        data=bookings,
        pagination=pagination
    )


async def get_booking(
    session: AsyncSession,
    booking_id: int,
    user_id: int
) -> Booking:
    booking = await get_booking_by_id(
        session,
        booking_id
    )

    if booking is None:
        raise NotFoundError("Бронь не найдена")

    if booking.user_id != user_id:
        raise ForbiddenError()

    return booking