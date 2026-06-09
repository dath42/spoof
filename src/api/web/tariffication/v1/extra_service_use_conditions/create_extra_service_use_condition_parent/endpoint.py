from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.extra_service_use_conditions.create_extra_service_use_condition_parent.request import (  # noqa: E501
    CreateExtraServicesUseConditionParentSchema,
)
from src.api.web.tariffication.v1.extra_service_use_conditions.create_extra_service_use_condition_parent.response import (  # noqa: E501
    CreateExtraServicesUseConditionParentResponse,
)
from src.users.domain.permissions import PermissionDomainEnum


create_extra_service_use_condition_parents_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.extra_services_use_conditions.rw})),
    ],
)


@create_extra_service_use_condition_parents_router_v1.post(
    path='/parents',
    name='Создание папки для условий применения дополнительных услуг',
    description='Возвращает созданную папку для условий применения дополнительных услуг.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=CreateExtraServicesUseConditionParentResponse,
)
async def create_extra_service_use_condition_parents_endpoint(
    input_schema: CreateExtraServicesUseConditionParentSchema,
):
    pass
