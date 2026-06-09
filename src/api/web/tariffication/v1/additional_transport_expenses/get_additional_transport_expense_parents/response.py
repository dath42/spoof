from __future__ import annotations

from pydantic import Field

from src.api.web.tariffication.application.actions.get_additional_transport_expenses_parents.result import (
    AdditionalTransportExpensesParentResultDTO,
    GetAdditionalTransportExpensesParentsResult,
)
from src.api.web.tariffication.common_schemas import ReadParentSchema
from src.shared_kernel.adapters.schemas.base import OutputSchema


class GetAdditionalTransportExpenseParentsResponse(OutputSchema):
    parents: list[ReadParentSchema] = Field(description='Список родителей')

    @classmethod
    def from_result(
        cls,
        dto: GetAdditionalTransportExpensesParentsResult,
    ) -> GetAdditionalTransportExpenseParentsResponse:
        return GetAdditionalTransportExpenseParentsResponse(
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
    def _get_children(cls, parent_result: AdditionalTransportExpensesParentResultDTO) -> list[ReadParentSchema]:
        return [
            ReadParentSchema(
                id=child.id,
                name=child.name,
                children=cls._get_children(child),
            )
            for child in parent_result.children
        ]
