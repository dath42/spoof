from pydantic import Field

from src.shared_kernel.adapters.schemas.base import InputQuery


class GetExtraServicesRateInputQuery(InputQuery):
    """Схема параметров получения детальной информации по Тарифу дополнительных услуг."""

    id: int = Field(description='ID сущности', json_schema_extra={'example': 123}, gt=0)
