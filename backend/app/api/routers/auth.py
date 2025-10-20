from fastapi import APIRouter, status, HTTPException, Depends
from app.api.dependencies import DBSessionDep
from app.schemas.user import UserCreateRequest, UserLoginRequest, UserResponse
from app.services.user_service import UserService
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated

router = APIRouter()

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация нового пользователя",
    description="Создает нового пользователя с уникальным логином и паролем, соответствующим требованиям безопасности.",
)
async def register_user(
    user_data: UserCreateRequest,
    db_session: DBSessionDep,
):
    """
    Эндпоинт для регистрации пользователя.
    """
    service = UserService(db_session)
    return await service.register_user(user_data)


@router.post("/login")
async def login_user(
    user_data: UserLoginRequest,
    db_session: DBSessionDep,
):
    """
    Эндпоинт для входа пользователя в систему.
    """
    service = UserService(db_session)
    token_data = await service.authenticate_user(user_data.login, user_data.password)
    return token_data