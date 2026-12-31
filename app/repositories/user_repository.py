
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.user import User


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_user_by_username(self, username: str) -> User | None:
        statement = select(User).where(
            User.username == username,
        )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def create_user(
        self,
        full_name: str,
        username: str,
        password_hash: str,
    ) -> User:

        new_user = User(
            username=username,
            full_name=full_name,
            password_hash=password_hash,
        )

        self.session.add(new_user)

        await self.session.flush()

        return new_user
