from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.users.domain.services.login.argument import LoginArgument


@dataclass(frozen=True)
class LoginCommand(Command):
    code: str
    redirect_uri: str

    def to_argument(self) -> LoginArgument:
        return LoginArgument(code=self.code, redirect_uri=self.redirect_uri)
