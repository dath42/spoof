from typing import Self

from pydantic import Field

from src.api.web.tariffication.application.actions.get_geographic_rule.result import GetGeographicRuleResult
from src.api.web.tariffication.common_schemas import ParentSchema
from src.api.web.tariffication.v1.geographic_rules.schemas import DeliveryPlaceSchema, GeographicRuleListItemSchema
from src.shared_kernel.adapters.schemas.base import OutputSchema


class GetGeographicRuleSchema(GeographicRuleListItemSchema, OutputSchema):
    """Детальная информация по географическому правилу."""

    parent: ParentSchema | None = Field(description='Родитель')
    polygon: list[list[str]] = Field(
        description='Полигон: список координат точек',
        json_schema_extra={'example': [['32.125', '54.123'], ['32.166', '54.332']]},
    )

    @classmethod
    def from_result(cls: type[Self], dto: GetGeographicRuleResult) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            priority=dto.priority,
            is_archived=dto.is_archived,
            delivery_place=DeliveryPlaceSchema(
                id=dto.delivery_place.id,
                name=dto.delivery_place.name,
            ),
            polygon=dto.polygon,
            parent=ParentSchema(
                id=dto.parent.id,
                name=dto.parent.name,
            )
            if dto.parent
            else None,
        )
