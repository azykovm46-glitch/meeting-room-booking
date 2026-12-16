import asyncio

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationError
from app.core.security import (
    verify_password,
    create_access_token
)
from app.repositories.user import get_user_by_username


async def authenticate_user(
    session: AsyncSession,
    username: str,
    password: str
) -> str:
    user = await get_user_by_username(session, username)

    if user is None:
        raise AuthenticationError()

    is_valid = await asyncio.to_thread(
        verify_password,
        password,
        user.password_hash
    )

    if not is_valid:
        raise AuthenticationError()

    return create_access_token(user.id)