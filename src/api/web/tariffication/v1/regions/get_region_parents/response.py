from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import ConfigDict, Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_region_parents.result import (
        GetRegionParentsResult,
        RegionResultDTO,
    )


class RegionSchema(BaseSchema):
    """Схема региона"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Название', json_schema_extra={'example': 'Россия'})
    regions: list[RegionSchema] = Field(description='Регионы')
    is_allowed_for_query: bool = Field(description='Разрешен для фильтрации списка регионов')

    @classmethod
    def from_result(cls: type[Self], dto: RegionResultDTO) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            is_allowed_for_query=dto.is_allowed_for_query,
            regions=[cls.from_result(region) for region in dto.regions],
        )


class GetRegionParentsResponse(OutputSchema):
    """Схема ответа получения папочной структуры регионов"""

    regions: list[RegionSchema] = Field(description='Регионы')

    @classmethod
    def from_result(cls: type[Self], dto: GetRegionParentsResult) -> Self:
        return cls(
            regions=[RegionSchema.from_result(region) for region in dto.regions],
        )

    model_config = ConfigDict(
        json_schema_extra={
            'example': {
                'regions': [
                    {
                        'ID': 12333,
                        'name': 'Россия',
                        'regions': [
                            {
                                'ID': 77,
                                'name': 'Москва',
                                'regions': [],
                                'isAllowedForQuery': True,
                            },
                        ],
                        'isAllowedForQuery': False,
                    },
                ],
            },
        },
    )


RegionSchema.model_rebuild()
