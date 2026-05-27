from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.extra_service_use_conditions.create_extra_service_use_condition_parent.request import (  # noqa: E501
    CreateExtraServicesUseConditionParentSchema,
)
from src.api.web.tariffication.v1.extra_service_use_conditions.create_extra_service_use_condition_parent.response import (  # noqa: E501
    CreateExtraServicesUseConditionParentResponse,
)


create_extra_service_use_condition_parents_router_v1 = APIRouter()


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
