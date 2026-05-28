from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.users.domain.services.actualize_permissions.argument import ActualizePermissionsArgument


@dataclass(frozen=True)
class ActualizePermissionsCommand(Command):
    def to_argument(self) -> ActualizePermissionsArgument:
        return ActualizePermissionsArgument()
