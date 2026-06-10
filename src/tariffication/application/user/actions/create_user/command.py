from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.tariffication.domain.user.services.create_user.argument import CreateUserArgument


@dataclass(frozen=True)
class CreateUserCommand(Command):
    email: str
    id: int

    def to_argument(self) -> CreateUserArgument:
        return CreateUserArgument(email=self.email, id=self.id)
