from pydantic import Field, HttpUrl

from src.shared_kernel.adapters.schemas.base import InputSchema
from src.users.application.actions.login.command import LoginCommand


class LoginRequest(InputSchema):
    code: str = Field(description='Код Цифрового профиля')
    redirect_uri: HttpUrl = Field(description='URI для редиректа')

    def to_command(self) -> LoginCommand:
        return LoginCommand(code=self.code, redirect_uri=str(self.redirect_uri))
