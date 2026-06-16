from dataclasses import dataclass

from src.shared_kernel.domain.argument import Argument


@dataclass(frozen=True)
class UpdateProductGroupArgument(Argument):
    id: int
    name: str | None
    is_all_products_in_group_required: bool | None
    nomenclature_ids: tuple[int, ...] | None
    parent_id: int | None
    is_archived: bool | None
