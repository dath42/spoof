from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_transportation_loading_methods.result import (
        GetTransportationLoadingMethodsResult,
    )


class TransportationLoadingMethodSchema(BaseSchema):
    """Схема способа загрузки транспорта"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(
        description='Наименование способа загрузки',
        json_schema_extra={'example': 'Верхняя'},
    )


class GetTransportationLoadingMethodsResponse(OutputSchema):
    """Список способов загрузки транспорта"""

    transportation_loading_methods: list[TransportationLoadingMethodSchema] = Field(
        description='Способы загрузки транспорта',
    )
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetTransportationLoadingMethodsResult) -> Self:
        return cls(
            transportation_loading_methods=[
                TransportationLoadingMethodSchema(
                    id=item.id,
                    name=item.name,
                )
                for item in dto.transportation_loading_methods
            ],
            total_count=dto.total_count,
        )
