from src.api.web.tariffication.common_schemas import UpdateParentSchema
from src.shared_kernel.adapters.schemas.base import InputSchema
from src.tariffication.application.product_groups.actions.update_parent.command import UpdateProductGroupParentCommand


class UpdateProductGroupParentRequest(UpdateParentSchema, InputSchema):
    def to_command(self) -> UpdateProductGroupParentCommand:
        return UpdateProductGroupParentCommand(
            id=self.id,
            name=self.name,
            parent_id=self.parent_id,
        )
