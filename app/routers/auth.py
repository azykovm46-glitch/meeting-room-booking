from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.schemas.auth import TokenRequest, TokenResponse
from app.services.auth import authenticate_user


router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)


@router.post(
    "/token",
    response_model=TokenResponse,
    operation_id="issueToken"
)
async def login(
    data: TokenRequest,
    session: AsyncSession = Depends(get_session)
):
    token = await authenticate_user(
        session,
        data.username,
        data.password.get_secret_value()
    )

    return TokenResponse(access_token=token)