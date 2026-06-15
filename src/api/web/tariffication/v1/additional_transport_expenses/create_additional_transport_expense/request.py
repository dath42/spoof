from src.api.web.tariffication.common_enums import VEHICLE_TYPE_SCHEMA_ENUM_TO_DOMAIN_ENUM
from src.api.web.tariffication.v1.additional_transport_expenses.schemas import (
    AdditionalTransportExpensePayloadSchema,
)
from src.shared_kernel.adapters.schemas.base import InputSchema
from src.tariffication.application.additional_transport_expenses.actions.create.command import (
    CreateAdditionalTransportExpenseCommand,
)


class CreateAdditionalTransportExpenseRequest(AdditionalTransportExpensePayloadSchema, InputSchema):
    """Запрос создания дополнительных расходов на транспорт."""

    def to_command(self) -> CreateAdditionalTransportExpenseCommand:
        return CreateAdditionalTransportExpenseCommand(
            name=self.name,
            parent_id=self.parent_id,
            nomenclature_id=self.nomenclature_id,
            is_delivery_rate=self.is_delivery_rate,
            vehicle_type=VEHICLE_TYPE_SCHEMA_ENUM_TO_DOMAIN_ENUM[self.vehicle_type],
            is_external=False,
            is_archived=None,
            guid=None,
        )
