from fastapi import Depends
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.exceptions import (
    AuthenticationError,
    ForbiddenError
)
from app.models import User
from app.services.auth import get_current_user

from fastapi import Request
from app.clients.calendar import CalendarClient

bearer = HTTPBearer(
    auto_error=False,
    scheme_name="bearerAuth"
)


async def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    session: AsyncSession = Depends(get_session)
) -> User:
    if credentials is None:
        raise AuthenticationError()

    return await get_current_user(
        session,
        credentials.credentials
    )


async def current_admin(
    user: User = Depends(current_user)
) -> User:
    if not user.is_admin:
        raise ForbiddenError()

    return user

async def get_calendar(request: Request) -> CalendarClient:
    return request.app.state.calendar