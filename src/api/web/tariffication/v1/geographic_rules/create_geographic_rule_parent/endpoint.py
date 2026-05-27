from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.geographic_rules.create_geographic_rule_parent.request import (
    CreateGeographicRuleParentSchema,
)
from src.api.web.tariffication.v1.geographic_rules.create_geographic_rule_parent.response import (
    CreateGeographicRuleParentResponse,
)


create_geographic_rule_parents_router_v1 = APIRouter()


@create_geographic_rule_parents_router_v1.post(
    path='/parents',
    name='Создание папки для географических правил',
    description='Возвращает созданную папку для географических правил.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=CreateGeographicRuleParentResponse,
)
async def create_geographic_rule_parents_endpoint(
    input_schema: CreateGeographicRuleParentSchema,
):
    pass
