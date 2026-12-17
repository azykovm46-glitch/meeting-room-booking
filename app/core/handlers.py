from uuid import uuid4

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    AuthenticationError,
    ForbiddenError,
    NotFoundError,
    ConflictError,
    BookingValidationError
)

from app.core.exceptions import InvalidRequestError

def error_response(status_code, code, message, details=None):
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details or [],
                "request_id": str(uuid4())
            }
        }
    )


async def authentication_error_handler(
    request: Request,
    exc: AuthenticationError
):
    return error_response(
        401,
        "UNAUTHORIZED",
        "Ошибка аутентификации"
    )


async def validation_error_handler(
    request: Request,
    exc: RequestValidationError
):
    details = []

    for error in exc.errors():
        details.append({
            "field": ".".join(
                str(item) for item in error["loc"][1:]
            ),
            "issue": error["type"],
            "message": error["msg"]
        })

    return error_response(
        422,
        "VALIDATION_ERROR",
        "Ошибка проверки данных",
        details
    )


async def forbidden_error_handler(
    request: Request,
    exc: ForbiddenError
):
    return error_response(
        403,
        "FORBIDDEN",
        "Недостаточно прав для выполнения операции"
    )


async def not_found_error_handler(
    request: Request,
    exc: NotFoundError
):
    return error_response(
        404,
        "NOT_FOUND",
        str(exc)
    )


async def conflict_error_handler(
    request: Request,
    exc: ConflictError
):
    return error_response(
        409,
        exc.code,
        str(exc)
    )


async def booking_validation_error_handler(
    request: Request,
    exc: BookingValidationError
):
    return error_response(
        422,
        "VALIDATION_ERROR",
        "Ошибка проверки данных",
        [
            {
                "field": exc.field,
                "issue": "business_rule",
                "message": str(exc)
            }
        ]
    )

async def invalid_request_error_handler(
    request: Request,
    exc: InvalidRequestError
):
    return error_response(
        400,
        "INVALID_REQUEST",
        str(exc)
    )