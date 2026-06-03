from __future__ import annotations

from typing import TYPE_CHECKING, Annotated

from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.app_pool import AppPool, get_app_pool
from src.api.responses import BASE_EXCEPTIONS_RESPONSES, HTTP_404_NOT_FOUND
from src.api.web.tariffication.application.actions.get_geographic_rule.result import GetGeographicRuleResult
from src.api.web.tariffication.v1.geographic_rules.get_geographic_rule.query import GetGeographicRuleInputQuery
from src.api.web.tariffication.v1.geographic_rules.get_geographic_rule.response import GetGeographicRuleSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_geographic_rule.query import GetGeographicRuleQuery


get_geographic_rule_router_v1 = APIRouter()


@get_geographic_rule_router_v1.get(
    path='/{id}',
    name='Получение географического правила',
    description='Возвращает детальную информацию по географическому правилу.',
    status_code=status.HTTP_200_OK,
    responses={
        **BASE_EXCEPTIONS_RESPONSES,
        status.HTTP_404_NOT_FOUND: HTTP_404_NOT_FOUND,
    },
    response_model=GetGeographicRuleSchema,
)
async def get_geographic_rule_endpoint(
    input_query: Annotated[GetGeographicRuleInputQuery, Depends()],
    app_pool: Annotated[AppPool, Depends(get_app_pool)],
):
    query: GetGeographicRuleQuery = input_query.to_query()
    result: GetGeographicRuleResult = await app_pool[APIApplication].call_query_action(query=query)
    return GetGeographicRuleSchema.from_result(dto=result)
