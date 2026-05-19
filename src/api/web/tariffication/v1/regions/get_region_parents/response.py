from __future__ import annotations

from pydantic import ConfigDict, Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


class RegionSchema(BaseSchema):
    """Схема региона"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Название', json_schema_extra={'example': 'Россия'})
    regions: list[RegionSchema] = Field(description='Регионы')
    is_allowed_for_query: bool = Field(description='Разрешен для фильтрации списка регионов')


class GetRegionParentsResponse(OutputSchema):
    """Схема ответа получения папочной структуры регионов"""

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

    regions: list[RegionSchema] = Field(description='Регионы')


RegionSchema.model_rebuild()
