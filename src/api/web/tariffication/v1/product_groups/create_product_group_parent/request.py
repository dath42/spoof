from src.api.web.tariffication.common_schemas import WriteParentSchema
from src.shared_kernel.adapters.schemas.base import InputSchema
from src.tariffication.application.product_groups.actions.create_parent.command import CreateProductGroupParentCommand


class CreateProductGroupParentSchema(WriteParentSchema, InputSchema):
    def to_command(self) -> CreateProductGroupParentCommand:
        return CreateProductGroupParentCommand(name=self.name, parent_id=self.parent_id)
