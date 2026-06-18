from pydantic import Field

from src.api.web.tariffication.application.actions.get_country_classifiers.query import GetCountryClassifiersQuery
from src.api.web.tariffication.application.actions.get_country_classifiers.sorting_enum import (
    CountryClassifiersSortingEnum,
)
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetCountryClassifiersInputQuery(InputQuery, PaginationSchema):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска по наименованию',
        json_schema_extra={'example': 'Росс'},
        min_length=3,
    )
    sort_fields: list[CountryClassifiersSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={'example': [CountryClassifiersSortingEnum.NAME]},
    )

    def to_query(self) -> GetCountryClassifiersQuery:
        return GetCountryClassifiersQuery(
            search_str=self.search_str,
            pagination=PageSizePagination(page=self.page, size=self.size),
            sort_fields=tuple(self.sort_fields) if self.sort_fields is not None else None,
        )
