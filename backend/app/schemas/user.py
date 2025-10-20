import re
from pydantic import BaseModel, Field, field_validator, ConfigDict

# --- Схемы для API ---

class UserCreateRequest(BaseModel):
    """Схема для валидации данных при создании пользователя (входные данные)."""
    login: str = Field(
        ...,
        min_length=3,
        max_length=32,
        description="Уникальный логин пользователя",
    )
    password: str = Field(..., min_length=8, description="Пароль пользователя")

    @field_validator("login")
    @classmethod
    def validate_login(cls, value: str) -> str:
        if not re.match(r"^[a-zA-Z0-9_.-]+$", value):
            raise ValueError(
                "Login must contain only latin letters, numbers, and symbols: . _ -"
            )
        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not re.search(r"[A-Z]", value):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", value):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", value):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r"[!@#$%^&*(),.?:{}|<>]", value):
            raise ValueError("Password must contain at least one special character")
        return value

class UserLoginRequest(BaseModel):
    """Схема для валидации данных при входе пользователя."""
    login: str = Field(..., min_length=1, description="Логин пользователя")
    password: str = Field(..., min_length=1, description="Пароль пользователя")

class UserResponse(BaseModel):
    """Схема для ответа API после успешного создания пользователя."""
    message: str

# --- Схемы для внутреннего использования (между слоями) ---

class UserCreateInternal(BaseModel):
    """Схема для передачи данных в репозиторий."""
    login: str
    password_hash: str