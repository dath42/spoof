from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.geographic_rules.get_geographic_rule_parents.query import (
    GetGeographicRuleParentsInputQuery,
)
from src.api.web.tariffication.v1.geographic_rules.get_geographic_rule_parents.response import (
    GetGeographicRuleParentsResponse,
)


get_geographic_rule_parents_router_v1 = APIRouter()


@get_geographic_rule_parents_router_v1.get(
    path='/parents',
    name='Получение папочной структуры географических правил',
    description='Возвращает папочную структуру географических правил.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetGeographicRuleParentsResponse,
)
async def get_geographic_rule_parents_endpoint(
    input_query: GetGeographicRuleParentsInputQuery = Depends(),
):
    pass
