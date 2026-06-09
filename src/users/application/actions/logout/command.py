from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.users.domain.services.logout.argument import LogoutArgument


@dataclass(frozen=True)
class LogoutCommand(Command):
    user_id: int
    session_id: int

    def to_argument(self) -> LogoutArgument:
        return LogoutArgument(user_id=self.user_id, session_id=self.session_id)
