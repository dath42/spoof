from pydantic import Field

from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import InputQuery


class GetNomenclaturesInputQuery(ParentIDSchema, InputQuery):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска',
        json_schema_extra={'example': 'Цемент'},
    )
