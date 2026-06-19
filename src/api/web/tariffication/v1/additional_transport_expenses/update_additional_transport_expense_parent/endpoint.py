from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session, required_permissions
from src.api.web.tariffication.v1.additional_transport_expenses.update_additional_transport_expense_parent.request import (  # noqa: E501
    UpdateAdditionalTransportExpenseParentSchema,
)
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.tariffication.application.app import TarifficationApplication
from src.users.application.repo.dto import GetSessionRepoOutput
from src.users.domain.permissions import PermissionDomainEnum


update_additional_transport_expense_parents_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.additional_transport_expense.rw})),
    ],
)


@update_additional_transport_expense_parents_router_v1.put(
    path='/parents',
    name='Обновление папки для дополнительных расходов на транспорт',
    description='Обновляет папку для дополнительных расходов на транспорт.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_additional_transport_expense_parents_endpoint(
    input_schema: UpdateAdditionalTransportExpenseParentSchema,
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    cmd = input_schema.to_command()
    await app_pool[TarifficationApplication].call_command_action(cmd=cmd)
