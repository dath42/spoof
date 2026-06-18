from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.tariffication.application.product_groups.actions.update_parent.config import UpdateProductGroupParentConfig
from src.tariffication.domain.product_groups.services.update_parent.argument import UpdateProductGroupParentArgument


@dataclass(frozen=True)
class UpdateProductGroupParentCommand(Command):
    id: int
    name: str | None
    parent_id: int | None

    def to_argument(self, config: UpdateProductGroupParentConfig) -> UpdateProductGroupParentArgument:
        return UpdateProductGroupParentArgument(
            id=self.id,
            name=self.name,
            parent_id=self.parent_id,
            max_nesting_depth=config.max_nesting_depth,
        )
