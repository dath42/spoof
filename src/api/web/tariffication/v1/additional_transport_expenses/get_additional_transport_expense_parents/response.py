from __future__ import annotations

from pydantic import Field

from src.api.web.tariffication.common_schemas import ReadParentSchema
from src.shared_kernel.adapters.schemas.base import OutputSchema


class GetAdditionalTransportExpenseParentsResponse(OutputSchema):
    parents: list[ReadParentSchema] = Field(description='Список родителей')
