from pydantic import Field

from src.api.web.tariffication.common_enums import StatusEnum
from src.shared_kernel.adapters.schemas.base import IDSchema, InputSchema


class ChangeStatusDeliveryRateRequest(IDSchema, InputSchema):
    """Запрос смены статуса Тарифа доставки"""

    status: StatusEnum = Field(description='Статус', json_schema_extra={'example': StatusEnum.ACTIVE})
