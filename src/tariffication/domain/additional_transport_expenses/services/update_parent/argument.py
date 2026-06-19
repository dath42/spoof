from dataclasses import dataclass

from src.shared_kernel.domain.argument import Argument


@dataclass(frozen=True)
class UpdateAdditionalTransportExpenseParentArgument(Argument):
    id: int
    name: str
    parent_id: int | None
    max_nested_depth: int
