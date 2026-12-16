import asyncio

from sqlalchemy import select

from app.core.database import SessionLocal, engine
from app.core.security import hash_password
from app.models import User


USERS = [
    ("alice", "alice-secret", False),
    ("bob", "bob-secret", False),
    ("admin", "admin-secret", True),
]


async def create_users():
    async with SessionLocal() as session:
        async with session.begin():
            for username, password, is_admin in USERS:
                result = await session.execute(
                    select(User).where(User.username == username)
                )

                if result.scalar_one_or_none() is not None:
                    continue

                user = User(
                    username=username,
                    password_hash=await asyncio.to_thread(
                        hash_password, password
                    ),
                    is_admin=is_admin
                )

                session.add(user)


async def main():
    try:
        await create_users()
        print("Пользователи подготовлены")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())