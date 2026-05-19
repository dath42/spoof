from __future__ import annotations

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


class RegionSchema(BaseSchema):
    """Схема региона"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Название', json_schema_extra={'example': 'Россия'})


class GetRegionsResponse(OutputSchema):
    """Список регионов"""

    regions: list[RegionSchema] = Field(description='Регионы')
