from pydantic import Field

from src.api.web.tariffication.application.actions.get_customs_codes_intrastat.query import (
    GetCustomsCodesIntrastatQuery,
)
from src.api.web.tariffication.application.actions.get_customs_codes_intrastat.sorting_enum import (
    CustomsCodesIntrastatSortingEnum,
)
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetCustomsCodesIntrastatInputQuery(InputQuery, PaginationSchema):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска по наименованию',
        json_schema_extra={'example': '7208'},
        min_length=3,
    )
    sort_fields: list[CustomsCodesIntrastatSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={'example': [CustomsCodesIntrastatSortingEnum.NAME]},
    )

    def to_query(self) -> GetCustomsCodesIntrastatQuery:
        return GetCustomsCodesIntrastatQuery(
            search_str=self.search_str,
            pagination=PageSizePagination(page=self.page, size=self.size),
            sort_fields=tuple(self.sort_fields) if self.sort_fields is not None else None,
        )
