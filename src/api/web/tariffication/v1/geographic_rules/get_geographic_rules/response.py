from pydantic import Field

from src.api.web.tariffication.v1.geographic_rules.schemas import GeographicRuleListItemSchema
from src.shared_kernel.adapters.schemas.base import OutputSchema


class GetGeographicRulesResponse(OutputSchema):
    """Схема ответа получения списка географических правил."""

    geographic_rules: list[GeographicRuleListItemSchema] = Field(description='Географические правила')
    total_count: int = Field(description='Общее количество')
