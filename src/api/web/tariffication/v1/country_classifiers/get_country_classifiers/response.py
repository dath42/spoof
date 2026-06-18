from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_country_classifiers.result import (
        CountryClassifierResultDTO,
        GetCountryClassifiersResult,
    )


class CountryClassifierSchema(BaseSchema):
    """Схема классификатора страны"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(
        description='Наименование страны',
        json_schema_extra={'example': 'Россия'},
    )


class GetCountryClassifiersResponse(OutputSchema):
    """Список классификаторов стран мира"""

    country_classifiers: list[CountryClassifierSchema] = Field(description='Классификаторы стран мира')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetCountryClassifiersResult) -> Self:
        return cls(
            country_classifiers=[cls._map_country_classifier(item) for item in dto.country_classifiers],
            total_count=dto.total_count,
        )

    @classmethod
    def _map_country_classifier(cls, item: CountryClassifierResultDTO) -> CountryClassifierSchema:
        return CountryClassifierSchema(
            id=item.id,
            name=item.name,
        )
