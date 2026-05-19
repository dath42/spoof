from pydantic import Field

from src.shared_kernel.adapters.schemas.base import InputQuery


class GetExtraServicesUseConditionInputQuery(InputQuery):
    """Параметры получения условия применения дополнительных услуг по идентификатору."""

    id: int = Field(description='ID сущности', json_schema_extra={'example': 123}, gt=0)
