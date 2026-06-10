from pydantic import Field

from src.api.web.tariffication.common_enums import MAP_API_TO_DOMAIN_STATUS, StatusEnum
from src.shared_kernel.adapters.schemas.base import IDSchema, InputSchema
from src.tariffication.application.delivery_rate.actions.change_delivery_rate_status.command import (
    ChangeDeliveryRateStatusCommand,
)


class ChangeStatusDeliveryRateRequest(IDSchema, InputSchema):
    """Запрос смены статуса Тарифа доставки"""

    status: StatusEnum = Field(description='Статус', json_schema_extra={'example': StatusEnum.ACTIVE})

    def to_command(self) -> ChangeDeliveryRateStatusCommand:
        return ChangeDeliveryRateStatusCommand(
            id=self.id,
            status=MAP_API_TO_DOMAIN_STATUS[self.status],
        )
