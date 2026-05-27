from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.geographic_rules.create_geographic_rule.request import (
    CreateGeographicRuleRequest,
)
from src.api.web.tariffication.v1.geographic_rules.create_geographic_rule.response import (
    CreateGeographicRuleResponse,
)


create_geographic_rule_router_v1 = APIRouter()


@create_geographic_rule_router_v1.post(
    path='/',
    name='Создание географического правила',
    description='Создаёт сущность «Географическое правило».',
    status_code=status.HTTP_201_CREATED,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=CreateGeographicRuleResponse,
)
async def create_geographic_rule_endpoint(
    input_schema: CreateGeographicRuleRequest,
):
    pass
