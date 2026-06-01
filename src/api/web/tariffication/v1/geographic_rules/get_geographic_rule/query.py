from pydantic import Field

from src.api.web.tariffication.application.actions.get_geographic_rule.query import GetGeographicRuleQuery
from src.shared_kernel.adapters.schemas.base import InputQuery


class GetGeographicRuleInputQuery(InputQuery):
    """Параметры получения географического правила по идентификатору."""

    id: int = Field(description='ID сущности', json_schema_extra={'example': 123}, gt=0)

    def to_query(self) -> GetGeographicRuleQuery:
        return GetGeographicRuleQuery(id=self.id)
