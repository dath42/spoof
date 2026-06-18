from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.api.web.tariffication.common_schemas import ReadParentSchema
from src.shared_kernel.adapters.schemas.base import OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_sales_region_parents.result import (
        GetSalesRegionParentsResult,
        SalesRegionParentResultDTO,
    )


class GetSalesRegionParentsResponse(OutputSchema):
    """Схема ответа получения папочной структуры регионов продаж"""

    parents: list[ReadParentSchema] = Field(description='Список родителей')

    @classmethod
    def from_result(cls: type[Self], dto: GetSalesRegionParentsResult) -> Self:
        return cls(parents=[cls._build_children_structure(parent) for parent in dto.parents])

    @classmethod
    def _build_children_structure(cls: type[Self], dto: SalesRegionParentResultDTO) -> ReadParentSchema:
        return ReadParentSchema(
            id=dto.id,
            name=dto.name,
            children=[cls._build_children_structure(child) for child in dto.children],
        )
