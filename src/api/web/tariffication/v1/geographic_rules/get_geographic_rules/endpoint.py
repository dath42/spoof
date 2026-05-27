from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.geographic_rules.get_geographic_rules.query import GetGeographicRulesInputQuery
from src.api.web.tariffication.v1.geographic_rules.get_geographic_rules.response import GetGeographicRulesResponse


get_geographic_rules_router_v1 = APIRouter()


@get_geographic_rules_router_v1.get(
    path='/',
    name='Получение списка географических правил',
    description='Возвращает пагинированный список географических правил.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetGeographicRulesResponse,
)
async def get_geographic_rules_endpoint(
    input_query: GetGeographicRulesInputQuery = Depends(),
):
    pass
