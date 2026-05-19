from pydantic import Field

from src.shared_kernel.adapters.schemas.base import InputQuery


class GetLoadingPlacesFilterInputQuery(InputQuery):
    search_str: str = Field(
        description='Строка поиска по названию', json_schema_extra={'example': 'Ряза'}, min_length=3
    )
