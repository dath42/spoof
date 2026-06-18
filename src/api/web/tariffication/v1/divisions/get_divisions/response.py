from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_divisions.result import (
        DivisionResultDTO,
        GetDivisionsResult,
    )


class DivisionSchema(BaseSchema):
    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Наименование подразделения', json_schema_extra={'example': 'Склад Техно'})
    oks: str | None = Field(default=None, description='ОКС', json_schema_extra={'example': 'ОКС Северный'})
    sales_region: str | None = Field(default=None, description='Регион продаж', json_schema_extra={'example': 'Центр'})


class GetDivisionsResponse(OutputSchema):
    divisions: list[DivisionSchema] = Field(description='Список подразделений')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetDivisionsResult) -> Self:
        return cls(
            divisions=[cls._map_division(item) for item in dto.divisions],
            total_count=dto.total_count,
        )

    @classmethod
    def _map_division(cls, item: DivisionResultDTO) -> DivisionSchema:
        return DivisionSchema(
            id=item.id,
            name=item.name,
            oks=item.oks,
            sales_region=item.sales_region,
        )
