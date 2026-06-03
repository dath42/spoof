from __future__ import annotations

from typing import TYPE_CHECKING, Annotated

from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.app_pool import AppPool, get_app_pool
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.application.actions.get_geographic_rule_parents.query import (
    GetGeographicRuleParentsQuery,
)
from src.api.web.tariffication.v1.geographic_rules.get_geographic_rule_parents.response import (
    GetGeographicRuleParentsResponse,
)


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_geographic_rule_parents.result import (
        GetGeographicRuleParentsResult,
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
async def get_geographic_rule_parents_endpoint(app_pool: Annotated[AppPool, Depends(get_app_pool)]):
    result: GetGeographicRuleParentsResult = await app_pool[APIApplication].call_query_action(
        query=GetGeographicRuleParentsQuery(),
    )
    return GetGeographicRuleParentsResponse.from_result(dto=result)
