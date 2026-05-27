from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.extra_service_use_conditions.update_extra_service_use_condition_parent.request import (  # noqa: E501
    UpdateExtraServicesUseConditionParentSchema,
)


update_extra_service_use_condition_parents_router_v1 = APIRouter()


@update_extra_service_use_condition_parents_router_v1.put(
    path='/parents',
    name='Обновление папки для условий применения дополнительных услуг',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_extra_service_use_condition_parents_endpoint(
    input_schema: UpdateExtraServicesUseConditionParentSchema,
):
    pass
