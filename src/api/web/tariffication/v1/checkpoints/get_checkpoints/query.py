from pydantic import Field

from src.api.web.tariffication.application.actions.get_checkpoints.query import GetCheckpointsQuery
from src.api.web.tariffication.application.actions.get_checkpoints.sorting_enum import CheckpointsSortingEnum
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetCheckpointsInputQuery(InputQuery, PaginationSchema):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска по наименованию',
        json_schema_extra={'example': 'КПП'},
        min_length=3,
    )
    sort_fields: list[CheckpointsSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={'example': [CheckpointsSortingEnum.NAME, CheckpointsSortingEnum.ID]},
    )

    def to_query(self) -> GetCheckpointsQuery:
        return GetCheckpointsQuery(
            search_str=self.search_str,
            pagination=PageSizePagination(page=self.page, size=self.size),
            sort_fields=self.sort_fields,
        )
