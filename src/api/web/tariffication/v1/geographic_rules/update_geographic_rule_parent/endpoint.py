from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.geographic_rules.update_geographic_rule_parent.request import (
    UpdateGeographicRuleParentSchema,
)


update_geographic_rule_parents_router_v1 = APIRouter()


@update_geographic_rule_parents_router_v1.put(
    path='/parents',
    name='Обновление папки для географических правил',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_geographic_rule_parents_endpoint(
    input_schema: UpdateGeographicRuleParentSchema,
):
    pass
