import asyncio
import random

from datetime import date

import httpx


class CalendarClient:
    def __init__(self, base_url: str):
        self.client = httpx.AsyncClient(
            base_url=base_url,
            timeout=httpx.Timeout(
                connect=1.0,
                read=2.0,
                write=2.0,
                pool=1.0
            )
        )

        self.cache: dict[date, bool] = {}
        self.locks: dict[date, asyncio.Lock] = {}

    async def close(self):
        await self.client.aclose()

    async def is_working_day(
        self,
        day: date
    ) -> tuple[bool, bool]:
        if day in self.cache:
            return self.cache[day], False

        lock = self.locks.setdefault(day, asyncio.Lock())

        async with lock:
            if day in self.cache:
                return self.cache[day], False

            for attempt in range(3):
                try:
                    response = await self.client.get(
                        day.strftime("%Y%m%d")
                    )

                    if response.status_code == 200:
                        value = response.text.strip()

                        if value in ("0", "1"):
                            working = value == "0"

                            self.cache[day] = working

                            return working, False

                        break

                    if response.status_code < 500:
                        break

                except (
                    httpx.TimeoutException,
                    httpx.NetworkError,
                    httpx.RemoteProtocolError
                ):
                    pass

                except httpx.RequestError:
                    break

                if attempt < 2:
                    delay = 0.2 * (2 ** attempt)
                    delay += random.uniform(0, 0.1)

                    await asyncio.sleep(delay)

            return day.weekday() < 5, True