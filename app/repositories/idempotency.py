from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import IdempotencyRecord


async def get_record(
    session: AsyncSession,
    user_id: int,
    key: UUID
) -> IdempotencyRecord | None:
    return await session.get(
        IdempotencyRecord,
        (user_id, key)
    )


async def save_record(
    session: AsyncSession,
    user_id: int,
    key: UUID,
    request_hash: str,
    response_data: dict
) -> None:
    record = IdempotencyRecord(
        user_id=user_id,
        key=key,
        request_hash=request_hash,
        response_data=response_data
    )

    session.add(record)

    await session.flush()