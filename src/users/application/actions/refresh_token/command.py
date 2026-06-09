from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.users.domain.services.refresh_token.argument import RefreshTokenArgument


@dataclass(frozen=True)
class RefreshTokenCommand(Command):
    user_id: int

    def to_argument(self) -> RefreshTokenArgument:
        return RefreshTokenArgument(user_id=self.user_id)
