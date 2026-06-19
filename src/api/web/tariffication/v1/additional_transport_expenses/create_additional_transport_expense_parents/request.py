from src.api.web.tariffication.common_schemas import WriteParentSchema
from src.shared_kernel.adapters.schemas.base import InputSchema
from src.tariffication.application.additional_transport_expenses.actions.create_parent.command import (
    CreateAdditionalTransportExpenseParentCommand,
)


class CreateAdditionalTransportExpenseParentSchema(WriteParentSchema, InputSchema):
    """Тело запроса на создание папки для Доп расходов по транспорту"""

    def to_command(self) -> CreateAdditionalTransportExpenseParentCommand:
        return CreateAdditionalTransportExpenseParentCommand(
            name=self.name,
            guid=None,
            parent_id=self.parent_id,
        )
