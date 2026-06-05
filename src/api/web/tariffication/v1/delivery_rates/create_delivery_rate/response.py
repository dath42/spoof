from __future__ import annotations

from pydantic import Field

from src.shared_kernel.adapters.schemas.base import OutputSchema
from src.tariffication.application.delivery_rate.actions.create_delivery_rate.result import CreateDeliveryRateResult


class CreateDeliveryRateResponse(OutputSchema):
    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 1234})

    @classmethod
    def from_result(cls, dto: CreateDeliveryRateResult) -> CreateDeliveryRateResponse:
        return cls(id=dto.id)
