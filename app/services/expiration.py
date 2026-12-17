import asyncio
import logging

from datetime import datetime, timedelta, timezone

from app.core.database import SessionLocal
from app.repositories.booking import cancel_expired_bookings


logger = logging.getLogger(__name__)

BOOKING_TIMEOUT = timedelta(minutes=15)
CHECK_INTERVAL = 10


async def expire_bookings():
    cutoff = datetime.now(timezone.utc) - BOOKING_TIMEOUT

    async with SessionLocal() as session:
        async with session.begin():
            count = await cancel_expired_bookings(
                session,
                cutoff
            )

    return count


async def expiration_worker():
    while True:
        try:
            count = await expire_bookings()

            if count:
                logger.info(
                    "Автоматически отменено броней: %s",
                    count
                )

        except Exception:
            logger.exception(
                "Ошибка при проверке просроченных броней"
            )

        await asyncio.sleep(CHECK_INTERVAL)