from fastapi import APIRouter, Depends

from src.api.session import required_permissions
from src.api.web.tariffication.v1.additional_transport_expenses.create_additional_transport_expense.endpoint import (
    create_additional_transport_expense_router_v1,
)
from src.api.web.tariffication.v1.additional_transport_expenses.create_additional_transport_expense_parents.endpoint import (  # noqa: E501
    create_additional_transport_expense_parents_router_v1,
)
from src.api.web.tariffication.v1.additional_transport_expenses.get_additional_transport_expense.endpoint import (
    get_additional_transport_expense_router_v1,
)
from src.api.web.tariffication.v1.additional_transport_expenses.get_additional_transport_expense_parents.endpoint import (  # noqa: E501
    get_additional_transport_expense_parents_router_v1,
)
from src.api.web.tariffication.v1.additional_transport_expenses.get_additional_transport_expenses.endpoint import (
    get_additional_transport_expenses_router_v1,
)
from src.api.web.tariffication.v1.additional_transport_expenses.update_additional_transport_expense.endpoint import (
    update_additional_transport_expense_router_v1,
)
from src.api.web.tariffication.v1.additional_transport_expenses.update_additional_transport_expense_parent.endpoint import (  # noqa: E501
    update_additional_transport_expense_parents_router_v1,
)
from src.users.domain.permissions import PermissionDomainEnum


additional_transport_expenses_router_v1 = APIRouter(
    prefix='/additional-transport-expenses',
    tags=['additional_transport_expenses'],
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.additional_transport_expense.ro})),
    ],
)

additional_transport_expenses_router_v1.include_router(create_additional_transport_expense_router_v1)
additional_transport_expenses_router_v1.include_router(create_additional_transport_expense_parents_router_v1)
additional_transport_expenses_router_v1.include_router(get_additional_transport_expense_parents_router_v1)
additional_transport_expenses_router_v1.include_router(get_additional_transport_expense_router_v1)
additional_transport_expenses_router_v1.include_router(get_additional_transport_expenses_router_v1)
additional_transport_expenses_router_v1.include_router(update_additional_transport_expense_router_v1)
additional_transport_expenses_router_v1.include_router(update_additional_transport_expense_parents_router_v1)
