from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_business_units.result import (
        BusinessUnitResultDTO,
        GetBusinessUnitsResult,
    )


class BusinessUnitSchema(BaseSchema):
    """Схема бизнес-единицы"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Наименование бизнес-единицы', json_schema_extra={'example': 'Стройматериалы'})

    @classmethod
    def from_result(cls: type[Self], dto: BusinessUnitResultDTO) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
        )


class GetBusinessUnitsResponse(OutputSchema):
    """Список бизнес-единиц"""

    business_units: list[BusinessUnitSchema] = Field(description='Бизнес-единицы')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetBusinessUnitsResult) -> Self:
        return cls(
            business_units=[BusinessUnitSchema.from_result(business_unit) for business_unit in dto.business_units],
            total_count=dto.total_count,
        )
