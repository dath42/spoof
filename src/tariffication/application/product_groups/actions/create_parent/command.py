from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.tariffication.application.product_groups.actions.create_parent.config import CreateProductGroupParentConfig
from src.tariffication.domain.product_groups.services.create_parent.argument import CreateProductGroupParentArgument


@dataclass(frozen=True)
class CreateProductGroupParentCommand(Command):
    name: str
    parent_id: int | None

    def to_argument(self, config: CreateProductGroupParentConfig) -> CreateProductGroupParentArgument:
        return CreateProductGroupParentArgument(
            name=self.name,
            parent_id=self.parent_id,
            max_nesting_depth=config.max_nesting_depth,
        )
