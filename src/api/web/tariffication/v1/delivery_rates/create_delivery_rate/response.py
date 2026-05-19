from pydantic import Field

from src.shared_kernel.adapters.schemas.base import OutputSchema


class CreateDeliveryRateResponse(OutputSchema):
    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 1234})
