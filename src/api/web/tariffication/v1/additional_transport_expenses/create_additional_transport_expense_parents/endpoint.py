from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.additional_transport_expenses.create_additional_transport_expense_parents.request import (  # noqa: E501
    CreateAdditionalTransportExpenseParentSchema,
)
from src.api.web.tariffication.v1.additional_transport_expenses.create_additional_transport_expense_parents.response import (  # noqa: E501
    CreateAdditionalTransportExpenseParentResponse,
)


create_additional_transport_expense_parents_router_v1 = APIRouter()


@create_additional_transport_expense_parents_router_v1.post(
    path='/parents',
    name='Создание папки для дополнительных расходов на транспорт',
    description='Возвращает созданную папку для дополнительных расходов на транспорт.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=CreateAdditionalTransportExpenseParentResponse,
)
async def create_additional_transport_expense_parents_endpoint(
    input_schema: CreateAdditionalTransportExpenseParentSchema,
):
    pass
