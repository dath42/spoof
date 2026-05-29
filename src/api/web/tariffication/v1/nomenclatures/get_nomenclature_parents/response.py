from __future__ import annotations

from pydantic import Field

from src.api.web.tariffication.application.actions.get_nomenclature_parents.result import (
    GetNomenclatureParentsResult,
    NomenclatureParentResultDTO,
)
from src.api.web.tariffication.common_schemas import ReadParentSchema
from src.shared_kernel.adapters.schemas.base import OutputSchema


class GetNomenclatureParentsResponse(OutputSchema):
    parents: list[ReadParentSchema] = Field(description='Список родителей')

    @classmethod
    def from_result(cls, dto: GetNomenclatureParentsResult) -> GetNomenclatureParentsResponse:
        return GetNomenclatureParentsResponse(
            parents=[
                ReadParentSchema(
                    id=parent_result.id,
                    name=parent_result.name,
                    children=cls._get_children(parent_result),
                )
                for parent_result in dto.parents
            ]
        )

    @classmethod
    def _get_children(cls, parent_result: NomenclatureParentResultDTO) -> list[ReadParentSchema]:
        return [
            ReadParentSchema(
                id=child.id,
                name=child.name,
                children=cls._get_children(child),
            )
            for child in parent_result.children
        ]
