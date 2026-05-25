from pydantic import Field

from shared_kernel.adapters.schemas.base import Request


class LoginRequest(Request):
    code: str = Field(description='Код Цифрового профиля')

    def to_command(self): ...
