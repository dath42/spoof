from dataclasses import dataclass
from uuid import UUID

from src.shared_kernel.application.command import Command


@dataclass(frozen=True)
class CreateAdditionalTransportExpenseParentCommand(Command):
    name: str
    guid: UUID | None
    parent_id: int | None
