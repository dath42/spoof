from pydantic import Field

from src.api.web.tariffication.application.actions.get_nomenclatures.query import (
    GetNomenclaturesQuery,
    NomenclatureSortingEnum,
)
from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetNomenclaturesInputQuery(InputQuery, PaginationSchema, ParentIDSchema):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска',
        json_schema_extra={'example': 'Цемент'},
        min_length=3,
    )
    sort_fields: list[NomenclatureSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
    )

    def to_query(self) -> GetNomenclaturesQuery:
        return GetNomenclaturesQuery(
            search_str=self.search_str,
            parent_id=self.parent_id,
            pagination=PageSizePagination(page=self.page, size=self.size),
            sort_fields=self.sort_fields,
        )
