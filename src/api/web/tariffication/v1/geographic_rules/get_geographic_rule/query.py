from pydantic import Field

from src.shared_kernel.adapters.schemas.base import InputQuery


class GetGeographicRuleInputQuery(InputQuery):
    """Параметры получения географического правила по идентификатору."""

    id: int = Field(description='ID сущности', json_schema_extra={'example': 123}, gt=0)
