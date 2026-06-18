from dataclasses import dataclass

from src.shared_kernel.application.command import Command


@dataclass(frozen=True)
class CreateAdditionalTransportExpenseParentCommand(Command):
    name: str
    parent_id: int | None
