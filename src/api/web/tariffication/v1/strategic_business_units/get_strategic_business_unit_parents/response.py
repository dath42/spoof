from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import ConfigDict, Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_strategic_business_unit_parents.result import (
        GetStrategicBusinessUnitParentsResult,
        StrategicBusinessUnitParentResultDTO,
    )


class StrategicBusinessUnitSchema(BaseSchema):
    """Схема папки стратегических бизнес-единиц в иерархии фильтра"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Название', json_schema_extra={'example': 'Стройматериалы'})
    children: list[StrategicBusinessUnitSchema] = Field(
        description='Вложенные папки стратегических бизнес-единиц',
    )
    is_allowed_for_query: bool = Field(description='Разрешен для фильтрации списка стратегических бизнес-единиц')

    @classmethod
    def from_result(cls: type[Self], dto: StrategicBusinessUnitParentResultDTO) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            is_allowed_for_query=dto.is_allowed_for_query,
            children=[cls.from_result(child) for child in dto.children],
        )


class GetStrategicBusinessUnitParentsResponse(OutputSchema):
    """Схема ответа получения папочной структуры стратегических бизнес-единиц"""

    parents: list[StrategicBusinessUnitSchema] = Field(
        description='Папки стратегических бизнес-единиц',
    )

    @classmethod
    def from_result(cls: type[Self], dto: GetStrategicBusinessUnitParentsResult) -> Self:
        return cls(
            parents=[StrategicBusinessUnitSchema.from_result(parent) for parent in dto.parents],
        )

    model_config = ConfigDict(
        json_schema_extra={
            'example': {
                'parents': [
                    {
                        'ID': 12333,
                        'name': 'Стройматериалы',
                        'children': [
                            {
                                'ID': 77,
                                'name': 'Цемент',
                                'children': [],
                                'isAllowedForQuery': True,
                            },
                        ],
                        'isAllowedForQuery': False,
                    },
                ],
            },
        },
    )


StrategicBusinessUnitSchema.model_rebuild()
