from pydantic import Field

from src.api.web.tariffication.application.actions.get_organizations.query import GetOrganizationsQuery
from src.api.web.tariffication.application.actions.get_organizations.sorting_enum import OrganizationsSortingEnum
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetOrganizationsInputQuery(InputQuery, PaginationSchema):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска по наименованию, полному наименованию и производственному подразделению',
        json_schema_extra={'example': 'ООО Ромашка'},
        min_length=3,
    )
    inn: str | None = Field(
        default=None,
        description='Фильтр по ИНН',
        json_schema_extra={'example': '7707083893'},
        pattern=r'^\d+$',
    )
    kpp: str | None = Field(
        default=None,
        description='Фильтр по КПП',
        json_schema_extra={'example': '770701001'},
        pattern=r'^\d+$',
    )
    sort_fields: list[OrganizationsSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={
            'example': [OrganizationsSortingEnum.NAME, OrganizationsSortingEnum.FULL_NAME],
        },
    )

    def to_query(self) -> GetOrganizationsQuery:
        return GetOrganizationsQuery(
            search_str=self.search_str,
            inn=self.inn,
            kpp=self.kpp,
            pagination=PageSizePagination(page=self.page, size=self.size),
            sort_fields=tuple(self.sort_fields) if self.sort_fields is not None else None,
        )
