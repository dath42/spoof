from pydantic import Field

from src.shared_kernel.adapters.schemas.base import InputQuery


class GetResponsiblePersonsInputQuery(InputQuery):
    search_str: str = Field(
        description='Строка поиска по ФИО', json_schema_extra={'example': 'Иванов Ива'}, min_length=3
    )
