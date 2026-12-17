from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.booking import get_busy_intervals
from app.services.resource import get_resource
from app.schemas.availability import (
    AvailabilitySlot,
    AvailabilityResponse
)


async def get_availability(
    session: AsyncSession,
    resource_id: int,
    day: date
) -> AvailabilityResponse:
    await get_resource(session, resource_id)

    moscow_timezone = timezone(timedelta(hours=3))

    day_start = datetime.combine(
        day,
        time.min,
        tzinfo=moscow_timezone
    )

    day_end = day_start + timedelta(days=1)

    busy_intervals = await get_busy_intervals(
        session,
        resource_id,
        day_start,
        day_end
    )

    slots = []
    current = day_start

    for start, end in busy_intervals:
        start = start.astimezone(moscow_timezone)
        end = end.astimezone(moscow_timezone)

        if current < start:
            slots.append(
                AvailabilitySlot(
                    starts_at=current,
                    ends_at=start
                )
            )

        current = max(current, end)

    if current < day_end:
        slots.append(
            AvailabilitySlot(
                starts_at=current,
                ends_at=day_end
            )
        )

    return AvailabilityResponse(
        resource_id=resource_id,
        date=day,
        slots=slots
    )