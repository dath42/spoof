from pydantic import Field

from src.api.web.tariffication.v1.extra_service_use_conditions.schemas import (
    ExtraServicesUseConditionPayloadSchema,
)
from src.shared_kernel.adapters.schemas.base import IDSchema, InputSchema


class UpdateExtraServicesUseConditionRequest(IDSchema, ExtraServicesUseConditionPayloadSchema, InputSchema):
    """Запрос обновления условия применения дополнительных услуг"""

    is_archived: bool = Field(description='Признак архивности')
