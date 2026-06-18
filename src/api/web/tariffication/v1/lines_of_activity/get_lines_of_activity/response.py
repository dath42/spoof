from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_lines_of_activity.result import (
        GetLinesOfActivityResult,
        LineOfActivityResultDTO,
    )


class BusinessUnitSchema(BaseSchema):
    """Схема бизнес-единицы"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Наименование бизнес-единицы', json_schema_extra={'example': 'Стройматериалы'})


class LineOfActivitySchema(BaseSchema):
    """Схема направления деятельности"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(
        description='Наименование направления деятельности',
        json_schema_extra={'example': 'Продажа цемента'},
    )
    business_unit: BusinessUnitSchema | None = Field(description='Бизнес-единица', default=None)


class GetLinesOfActivityResponse(OutputSchema):
    """Список направлений деятельности"""

    lines_of_activity: list[LineOfActivitySchema] = Field(description='Направления деятельности')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetLinesOfActivityResult) -> Self:
        return cls(
            lines_of_activity=[cls._map_line_of_activity(item) for item in dto.lines_of_activity],
            total_count=dto.total_count,
        )

    @classmethod
    def _map_line_of_activity(cls, item: LineOfActivityResultDTO) -> LineOfActivitySchema:
        return LineOfActivitySchema(
            id=item.id,
            name=item.name,
            business_unit=BusinessUnitSchema(id=item.business_unit.id, name=item.business_unit.name)
            if item.business_unit
            else None,
        )
