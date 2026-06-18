from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_strategic_business_units.result import (
        GetStrategicBusinessUnitsResult,
        StrategicBusinessUnitResultDTO,
    )


class StrategicBusinessUnitSchema(BaseSchema):
    """Схема стратегической бизнес-единицы"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(
        description='Наименование стратегической бизнес-единицы',
        json_schema_extra={'example': 'Цемент'},
    )
    code: str = Field(description='Код портала', json_schema_extra={'example': 'SBU001'})

    @classmethod
    def from_result(cls: type[Self], dto: StrategicBusinessUnitResultDTO) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            code=dto.code,
        )


class GetStrategicBusinessUnitsResponse(OutputSchema):
    """Список стратегических бизнес-единиц"""

    strategic_business_units: list[StrategicBusinessUnitSchema] = Field(
        description='Стратегические бизнес-единицы',
    )
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetStrategicBusinessUnitsResult) -> Self:
        return cls(
            strategic_business_units=[
                StrategicBusinessUnitSchema.from_result(strategic_business_unit)
                for strategic_business_unit in dto.strategic_business_units
            ],
            total_count=dto.total_count,
        )
