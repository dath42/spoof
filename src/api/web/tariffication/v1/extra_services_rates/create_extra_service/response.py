from pydantic import Field

from src.shared_kernel.adapters.schemas.base import IDSchema, OutputSchema


class CreateExtraServicesRateResponse(IDSchema, OutputSchema):
    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 1234})
