from src.api.web.tariffication.v1.extra_service_use_conditions.schemas import (
    ExtraServicesUseConditionPayloadSchema,
)
from src.shared_kernel.adapters.schemas.base import InputSchema


class CreateExtraServicesUseConditionRequest(ExtraServicesUseConditionPayloadSchema, InputSchema):
    """Запрос создания условия применения дополнительных услуг"""
