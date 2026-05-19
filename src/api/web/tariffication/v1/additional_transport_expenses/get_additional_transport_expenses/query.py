from pydantic import Field

from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema


class GetAdditionalTransportExpensesInputQuery(PaginationSchema, ParentIDSchema, InputQuery):
    search_str: str | None = Field(default=None, description='Строка поиска', json_schema_extra={'example': 'Поиск'})
    is_archived: bool | None = Field(default=None, description='Признак архивности')
