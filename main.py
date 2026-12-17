import asyncio

from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.clients.calendar import CalendarClient
from app.core.config import settings
from app.core.database import engine
from app.services.expiration import expiration_worker

from app.routers import system, auth, resource, booking, equipment

from app.core.exceptions import (
    AuthenticationError,
    ForbiddenError,
    NotFoundError,
    ConflictError,
    BookingValidationError,
    InvalidRequestError
)

from app.core.handlers import (
    authentication_error_handler,
    validation_error_handler,
    forbidden_error_handler,
    not_found_error_handler,
    conflict_error_handler,
    booking_validation_error_handler,
    invalid_request_error_handler
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.calendar = CalendarClient(
        settings.CALENDAR_BASE_URL
    )

    expiration_task = asyncio.create_task(
        expiration_worker()
    )

    try:
        yield

    finally:
        expiration_task.cancel()

        with suppress(asyncio.CancelledError):
            await expiration_task

        await app.state.calendar.close()
        await engine.dispose()


app = FastAPI(
    title="Meeting Room Booking API",
    version="1.0.0",
    lifespan=lifespan
)


app.add_exception_handler(
    AuthenticationError,
    authentication_error_handler
)

app.add_exception_handler(
    RequestValidationError,
    validation_error_handler
)

app.add_exception_handler(
    ForbiddenError,
    forbidden_error_handler
)

app.add_exception_handler(
    NotFoundError,
    not_found_error_handler
)

app.add_exception_handler(
    ConflictError,
    conflict_error_handler
)

app.add_exception_handler(
    BookingValidationError,
    booking_validation_error_handler
)

app.add_exception_handler(
    InvalidRequestError,
    invalid_request_error_handler
)


app.include_router(system.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(resource.router, prefix="/api/v1")
app.include_router(booking.router, prefix="/api/v1")
app.include_router(equipment.router, prefix="/api/v1")