from pydantic import Field

from src.api.web.tariffication.common_enums import VEHICLE_TYPE_SCHEMA_ENUM_TO_DOMAIN_ENUM
from src.api.web.tariffication.v1.additional_transport_expenses.schemas import (
    AdditionalTransportExpensePayloadSchema,
)
from src.shared_kernel.adapters.schemas.base import IDSchema, InputSchema
from src.tariffication.application.additional_transport_expenses.actions.update.command import (
    UpdateAdditionalTransportExpenseCommand,
)


class UpdateAdditionalTransportExpenseRequest(IDSchema, AdditionalTransportExpensePayloadSchema, InputSchema):
    """Запрос обновления дополнительных расходов на транспорт."""

    is_archived: bool = Field(description='Признак архивности', json_schema_extra={'example': False})

    def to_command(self) -> UpdateAdditionalTransportExpenseCommand:
        return UpdateAdditionalTransportExpenseCommand(
            id=self.id,
            name=self.name,
            parent_id=self.parent_id,
            nomenclature_id=self.nomenclature_id,
            is_delivery_rate=self.is_delivery_rate,
            is_archived=self.is_archived,
            vehicle_type=VEHICLE_TYPE_SCHEMA_ENUM_TO_DOMAIN_ENUM[self.vehicle_type],
        )
