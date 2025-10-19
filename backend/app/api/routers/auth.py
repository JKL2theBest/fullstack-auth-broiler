from fastapi import APIRouter, status
from app.api.dependencies import DBSessionDep
from app.schemas.user import UserCreateRequest, UserResponse
from app.services.user_service import UserService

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