from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.users.application.actions.create_superuser.config import CreateSuperuserConfig
from src.users.domain.services.create_superuser.argument import CreateSuperuserArgument


@dataclass(frozen=True)
class CreateSuperuserCommand(Command):
    def to_argument(self, config: CreateSuperuserConfig) -> CreateSuperuserArgument:
        return CreateSuperuserArgument(
            email=config.admin_default_email,
            password=config.admin_default_pass,
        )
