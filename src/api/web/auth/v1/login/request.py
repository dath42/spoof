from pydantic import Field

from src.shared_kernel.adapters.schemas.base import InputSchema


class LoginRequest(InputSchema):
    code: str = Field(description='Код Цифрового профиля')

    def to_command(self): ...
