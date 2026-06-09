from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.additional_transport_expenses.update_additional_transport_expense.request import (
    UpdateAdditionalTransportExpenseRequest,
)
from src.users.domain.permissions import PermissionDomainEnum


update_additional_transport_expense_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.additional_transport_expense.rw})),
    ],
)


@update_additional_transport_expense_router_v1.put(
    path='/',
    name='Обновить дополнительные расходы на транспорт',
    description='Обновляет сущность «Дополнительные расходы на транспорт»',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_additional_transport_expense_endpoint(
    input_schema: UpdateAdditionalTransportExpenseRequest,
):
    pass
