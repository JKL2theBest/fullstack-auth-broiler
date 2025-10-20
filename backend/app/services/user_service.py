import structlog
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreateRequest, UserCreateInternal
from app.core.security import hash_password, verify_password, create_access_token

log = structlog.get_logger()

class UserService:
    """Слой бизнес-логики для операций с пользователями."""

    def __init__(self, session: AsyncSession):
        self.repo = UserRepository(session)

    async def register_user(self, user_data: UserCreateRequest) -> dict:
        """Регистрирует нового пользователя с проверками и хешированием."""
        
        existing_user = await self.repo.get_by_login(user_data.login)
        if existing_user:
            log.warn(
                "registration_failed",
                reason="login_already_exists",
                login=user_data.login,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this login already exists",
            )
        
        hashed_pass = hash_password(user_data.password)
        
        user_internal_data = UserCreateInternal(
            login=user_data.login,
            password_hash=hashed_pass
        )

        new_user = await self.repo.create(user_internal_data)

        log.info(
            "user_registered",
            user_id=str(new_user.id),
            login=new_user.login,
        )
        
        return {"message": "user создан"}

    async def authenticate_user(self, login: str, password: str) -> dict:
        """Аутентифицирует пользователя по логину и паролю."""

        user = await self.repo.get_by_login(login)
        if not user:
            log.warn(
                "authentication_failed",
                reason="user_not_found",
                login=login,
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid login or password",
            )

        if not verify_password(password, user.password_hash):
            log.warn(
                "authentication_failed",
                reason="invalid_password",
                login=login,
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid login or password",
            )

        # После успешной проверки:
        log.info("user_authenticated", user_id=str(user.id), login=user.login)
        
        # Создаем и возвращаем токен
        access_token = create_access_token(data={"sub": user.login, "user_id": str(user.id)})
        return {"access_token": access_token, "token_type": "bearer"}