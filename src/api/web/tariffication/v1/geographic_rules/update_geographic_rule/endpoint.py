from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.geographic_rules.update_geographic_rule.request import (
    UpdateGeographicRuleRequest,
)


update_geographic_rule_router_v1 = APIRouter()


@update_geographic_rule_router_v1.put(
    path='/',
    name='Обновление географического правила',
    description='Обновляет сущность «Географическое правило».',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_geographic_rule_endpoint(
    input_schema: UpdateGeographicRuleRequest,
):
    pass
