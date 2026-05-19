from pydantic import Field

from src.api.web.tariffication.common_schemas import ParentSchema
from src.api.web.tariffication.v1.geographic_rules.schemas import GeographicRuleListItemSchema
from src.shared_kernel.adapters.schemas.base import OutputSchema


class GetGeographicRuleSchema(GeographicRuleListItemSchema, OutputSchema):
    """Детальная информация по географическому правилу."""

    parent: ParentSchema = Field(description='Родитель')
    polygon: list[list[str]] = Field(
        description='Полигон: список координат точек',
        json_schema_extra={'example': [['32.125', '54.123'], ['32.166', '54.332']]},
    )
