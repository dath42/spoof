from dataclasses import dataclass

from src.shared_kernel.domain.argument import Argument


@dataclass(frozen=True)
class CreateProductGroupArgument(Argument):
    name: str
    is_all_products_in_group_required: bool
    nomenclature_ids: tuple[int, ...]
    parent_id: int | None
    is_external: bool
