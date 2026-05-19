from src.api.web.tariffication.v1.geographic_rules.schemas import GeographicRuleCreatePayloadSchema
from src.shared_kernel.adapters.schemas.base import InputSchema


class CreateGeographicRuleRequest(GeographicRuleCreatePayloadSchema, InputSchema):
    """Запрос создания географического правила."""
