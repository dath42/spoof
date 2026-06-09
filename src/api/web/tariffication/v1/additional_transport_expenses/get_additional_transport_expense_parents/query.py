from src.api.web.tariffication.application.actions.get_additional_transport_expenses_parents.query import (
    GetAdditionalTransportExpensesParentsQuery,
)
from src.shared_kernel.adapters.schemas.base import InputQuery


class GetAdditionalTransportExpenseParentsInputQuery(InputQuery):
    def to_query(self) -> GetAdditionalTransportExpensesParentsQuery:
        return GetAdditionalTransportExpensesParentsQuery()
