from dataclasses import dataclass
from uuid import UUID

from src.shared_kernel.domain.argument import Argument


@dataclass(frozen=True)
class CreateAdditionalTransportExpenseParentArgument(Argument):
    name: str
    guid: UUID | None
    parent_id: int | None
    max_nested_depth: int
