from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.geographic_rules.get_geographic_rule.query import GetGeographicRuleInputQuery
from src.api.web.tariffication.v1.geographic_rules.get_geographic_rule.response import GetGeographicRuleSchema


get_geographic_rule_router_v1 = APIRouter()


@get_geographic_rule_router_v1.get(
    path='/{id}',
    name='Получение географического правила',
    description='Возвращает детальную информацию по географическому правилу.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetGeographicRuleSchema,
)
async def get_geographic_rule_endpoint(
    input_query: GetGeographicRuleInputQuery = Depends(),
):
    pass
