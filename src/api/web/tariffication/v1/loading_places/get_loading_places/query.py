from pydantic import Field

from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema


class GetLoadingPlacesInputQuery(InputQuery, PaginationSchema):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска по названию',
        json_schema_extra={'example': 'Ряза'},
        min_length=3,
    )
