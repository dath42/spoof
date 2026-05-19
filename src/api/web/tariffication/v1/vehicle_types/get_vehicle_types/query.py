from pydantic import Field

from src.shared_kernel.adapters.schemas.base import InputQuery


class GetVehicleTypesInputQuery(InputQuery):
    search_str: str = Field(description='Строка поиска', json_schema_extra={'example': '5т тент'}, min_length=3)
