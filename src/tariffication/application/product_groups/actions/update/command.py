from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.tariffication.domain.product_groups.services.update.argument import UpdateProductGroupArgument


@dataclass(frozen=True)
class UpdateProductGroupCommand(Command):
    id: int
    name: str | None
    is_all_products_in_group_required: bool | None
    nomenclature_ids: tuple[int, ...] | None
    parent_id: int | None
    is_archived: bool | None

    def to_argument(self) -> UpdateProductGroupArgument:
        return UpdateProductGroupArgument(
            id=self.id,
            name=self.name,
            is_all_products_in_group_required=self.is_all_products_in_group_required,
            nomenclature_ids=self.nomenclature_ids,
            parent_id=self.parent_id,
            is_archived=self.is_archived,
        )
