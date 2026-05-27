from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.additional_transport_expenses.update_additional_transport_expense_parent.request import (  # noqa: E501
    UpdateAdditionalTransportExpenseParentSchema,
)


update_additional_transport_expense_parents_router_v1 = APIRouter()


@update_additional_transport_expense_parents_router_v1.put(
    path='/parents',
    name='Обновление папки для дополнительных расходов на транспорт',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_additional_transport_expense_parents_endpoint(
    input_schema: UpdateAdditionalTransportExpenseParentSchema,
):
    pass
