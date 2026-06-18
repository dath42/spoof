from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_organizations.result import (
        GetOrganizationsResult,
        OrganizationResultDTO,
    )


class ProductionDivisionSchema(BaseSchema):
    """Схема производственного подразделения"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12334})
    name: str = Field(
        description='Наименование производственного подразделения',
        json_schema_extra={'example': 'Цементный завод'},
    )


class OrganizationSchema(BaseSchema):
    """Схема организации"""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Наименование', json_schema_extra={'example': 'ООО Ромашка'})
    full_name: str = Field(
        description='Полное наименование',
        json_schema_extra={'example': 'Общество с ограниченной ответственностью «Ромашка»'},
    )
    inn: str = Field(description='ИНН', json_schema_extra={'example': '7707083893'})
    kpp: str | None = Field(description='КПП', json_schema_extra={'example': '770701001'})
    production_division: ProductionDivisionSchema = Field(description='Производственное подразделение')


class GetOrganizationsResponse(OutputSchema):
    """Список организаций"""

    organizations: list[OrganizationSchema] = Field(description='Организации')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetOrganizationsResult) -> Self:
        return cls(
            organizations=[cls._map_organization(item) for item in dto.organizations],
            total_count=dto.total_count,
        )

    @classmethod
    def _map_organization(cls, item: OrganizationResultDTO) -> OrganizationSchema:
        return OrganizationSchema(
            id=item.id,
            name=item.name,
            full_name=item.full_name,
            inn=item.inn,
            kpp=item.kpp,
            production_division=ProductionDivisionSchema(
                id=item.production_division.id,
                name=item.production_division.name,
            ),
        )
