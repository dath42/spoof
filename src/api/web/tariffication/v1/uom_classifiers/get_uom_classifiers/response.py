from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_uom_classifiers.result import GetUomClassifiersResult


class UomClassifierSchema(BaseSchema):
    """Схема классификатора единиц измерения"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(
        description='Наименование единицы измерения',
        json_schema_extra={'example': 'Кубический метр'},
    )
    short_name: str = Field(
        description='Сокращённое название единицы измерения',
        json_schema_extra={'example': 'м3'},
    )


class GetUomClassifiersResponse(OutputSchema):
    """Список классификаторов единиц измерения"""

    uom_classifiers: list[UomClassifierSchema] = Field(description='Классификаторы единиц измерения')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetUomClassifiersResult) -> Self:
        return cls(
            uom_classifiers=[
                UomClassifierSchema(
                    id=item.id,
                    name=item.name,
                    short_name=item.short_name,
                )
                for item in dto.uom_classifiers
            ],
            total_count=dto.total_count,
        )
