from pydantic import Field

from src.api.web.tariffication.common_schemas import UpdateParentSchema
from src.shared_kernel.adapters.schemas.base import InputSchema
from src.tariffication.application.additional_transport_expenses.actions.update_parent.command import (
    UpdateAdditionalTransportExpenseParentCommand,
)


class UpdateAdditionalTransportExpenseParentSchema(UpdateParentSchema, InputSchema):
    """Тело запроса на обновление папки для Доп расходов по транспорту"""

    name: str = Field(description='Название', json_schema_extra={'example': 'Папка в папке'}, max_length=150)

    def to_command(self) -> UpdateAdditionalTransportExpenseParentCommand:
        return UpdateAdditionalTransportExpenseParentCommand(
            id=self.id,
            name=self.name,
            parent_id=self.parent_id,
        )
