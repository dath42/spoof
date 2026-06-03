from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_regions.result import GetRegionsResult


class RegionSchema(BaseSchema):
    """Схема региона"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Название региона', json_schema_extra={'example': 'Ленинградская область'})


class GetRegionsResponse(OutputSchema):
    """Список регионов"""

    regions: list[RegionSchema] = Field(description='Регионы')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetRegionsResult) -> Self:
        return cls(
            regions=[RegionSchema(id=region.id, name=region.name) for region in dto.regions],
            total_count=dto.total_count,
        )
