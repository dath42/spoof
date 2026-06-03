from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.api.web.tariffication.common_schemas import ReadParentSchema
from src.shared_kernel.adapters.schemas.base import OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_geographic_rule_parents.result import (
        GetGeographicRuleParentsResult,
    )


class GetGeographicRuleParentsResponse(OutputSchema):
    parents: list[ReadParentSchema] = Field(description='Список родителей')

    @classmethod
    def from_result(cls: type[Self], dto: GetGeographicRuleParentsResult) -> Self:
        return cls(parents=[ReadParentSchema.from_result(parent) for parent in dto.parents])
