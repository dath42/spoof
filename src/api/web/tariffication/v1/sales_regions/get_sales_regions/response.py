from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_sales_regions.result import (
        GetSalesRegionsResult,
        SalesRegionResultDTO,
    )


class SalesRegionSchema(BaseSchema):
    """Схема региона продаж"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(
        description='Наименование региона продаж',
        json_schema_extra={'example': 'Москва и Московская область'},
    )
    sales_region_parent: int = Field(
        alias='salesRegionParent',
        description='ID родительской папки',
        json_schema_extra={'example': 1123},
    )


class GetSalesRegionsResponse(OutputSchema):
    """Список регионов продаж"""

    sales_regions: list[SalesRegionSchema] = Field(description='Регионы продаж')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetSalesRegionsResult) -> Self:
        return cls(
            sales_regions=[cls._map_sales_region(item) for item in dto.sales_regions],
            total_count=dto.total_count,
        )

    @classmethod
    def _map_sales_region(cls, item: SalesRegionResultDTO) -> SalesRegionSchema:
        return SalesRegionSchema(
            id=item.id,
            name=item.name,
            sales_region_parent=item.sales_region_parent,
        )
