from pydantic import Field

from src.api.web.tariffication.application.actions.get_additional_transport_expenses.query import (
    AdditionalTransportExpensesSortingEnum,
    GetAdditionalTransportExpensesQuery,
)
from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetAdditionalTransportExpensesInputQuery(PaginationSchema, ParentIDSchema, InputQuery):
    search_str: str | None = Field(
        default=None,
        min_length=3,
        description='Строка поиска',
        json_schema_extra={'example': 'Поиск'},
    )
    is_archived: bool | None = Field(default=None, description='Признак архивности')
    sort_fields: list[AdditionalTransportExpensesSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
    )

    def to_query(self) -> GetAdditionalTransportExpensesQuery:
        return GetAdditionalTransportExpensesQuery(
            search_str=self.search_str,
            parent_id=self.parent_id,
            is_archived=self.is_archived,
            pagination=PageSizePagination(page=self.page, size=self.size),
            sort_fields=self.sort_fields,
        )
