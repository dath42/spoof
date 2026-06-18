from pydantic import Field

from src.api.web.tariffication.application.actions.get_strategic_business_units.query import (
    GetStrategicBusinessUnitsQuery,
)
from src.api.web.tariffication.application.actions.get_strategic_business_units.sorting_enum import (
    StrategicBusinessUnitsSortingEnum,
)
from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetStrategicBusinessUnitsInputQuery(PaginationSchema, ParentIDSchema, InputQuery):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска по наименованию',
        json_schema_extra={'example': 'Цемент'},
        min_length=3,
    )
    code: str | None = Field(
        default=None,
        description='Фильтр по коду портала',
        json_schema_extra={'example': 'SBU001'},
    )
    sort_fields: list[StrategicBusinessUnitsSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={
            'example': [
                StrategicBusinessUnitsSortingEnum.NAME,
                StrategicBusinessUnitsSortingEnum.CODE,
            ],
        },
    )

    def to_query(self) -> GetStrategicBusinessUnitsQuery:
        return GetStrategicBusinessUnitsQuery(
            parent_id=self.parent_id,
            search_str=self.search_str,
            code=self.code,
            pagination=PageSizePagination(page=self.page, size=self.size),
            sort_fields=tuple(self.sort_fields) if self.sort_fields is not None else None,
        )
