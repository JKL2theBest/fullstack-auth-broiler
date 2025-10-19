from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models import User
from app.schemas.user import UserCreateInternal

class UserRepository:
    """Слой для прямого взаимодействия с таблицей users в БД."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_login(self, login: str) -> User | None:
        """Находит пользователя по логину."""
        query = select(User).where(User.login == login)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def create(self, user_data: UserCreateInternal) -> User:
        """Создает новую запись пользователя в БД."""
        new_user = User(
            login=user_data.login,
            password_hash=user_data.password_hash
        )
        self.session.add(new_user)
        await self.session.commit()
        await self.session.refresh(new_user)
        return new_user
