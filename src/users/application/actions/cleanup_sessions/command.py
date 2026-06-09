from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.users.domain.services.cleanup_sessions.argument import CleanupSessionsArgument


@dataclass(frozen=True)
class CleanupSessionsCommand(Command):
    def to_argument(self) -> CleanupSessionsArgument:
        return CleanupSessionsArgument()
