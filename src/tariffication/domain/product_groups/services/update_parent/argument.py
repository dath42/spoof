from dataclasses import dataclass

from src.shared_kernel.domain.argument import Argument


@dataclass(frozen=True)
class UpdateProductGroupParentArgument(Argument):
    id: int
    name: str | None
    parent_id: int | None
    max_nesting_depth: int
