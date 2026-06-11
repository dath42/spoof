from pydantic import Field

from src.api.web.tariffication.application.actions.get_additional_transport_expense.query import (
    GetAdditionalTransportExpenseQuery,
)
from src.shared_kernel.adapters.schemas.base import InputQuery


class GetAdditionalTransportExpenseInputQuery(InputQuery):
    """Параметры получения дополнительных расходов на транспорт по идентификатору."""

    id: int = Field(description='ID сущности', json_schema_extra={'example': 123}, gt=0)

    def to_query(self) -> GetAdditionalTransportExpenseQuery:
        return GetAdditionalTransportExpenseQuery(id=self.id)
