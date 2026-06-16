from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.tariffication.domain.product_groups.services.create.argument import CreateProductGroupArgument


@dataclass(frozen=True)
class CreateProductGroupCommand(Command):
    name: str
    is_all_products_in_group_required: bool
    nomenclature_ids: tuple[int, ...]
    parent_id: int | None
    is_external: bool = False

    def to_argument(self) -> CreateProductGroupArgument:
        return CreateProductGroupArgument(
            name=self.name,
            is_all_products_in_group_required=self.is_all_products_in_group_required,
            nomenclature_ids=self.nomenclature_ids,
            parent_id=self.parent_id,
            is_external=self.is_external,
        )
