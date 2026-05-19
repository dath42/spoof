from pydantic import Field

from src.api.web.tariffication.v1.geographic_rules.schemas import GeographicRuleCreatePayloadSchema
from src.shared_kernel.adapters.schemas.base import IDSchema, InputSchema


class UpdateGeographicRuleRequest(IDSchema, GeographicRuleCreatePayloadSchema, InputSchema):
    """Запрос обновления географического правила."""

    is_archived: bool = Field(description='Признак архивности')
