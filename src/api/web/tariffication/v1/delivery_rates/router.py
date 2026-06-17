from fastapi import APIRouter, Depends

from src.api.session import required_permissions
from src.api.web.tariffication.v1.delivery_rates.copy_delivery_rate.endpoint import copy_delivery_rate_router_v1
from src.api.web.tariffication.v1.delivery_rates.create_delivery_rate.endpoint import create_delivery_rate_router_v1
from src.api.web.tariffication.v1.delivery_rates.get_delivery_rate.endpoint import get_delivery_rate_router_v1
from src.api.web.tariffication.v1.delivery_rates.get_delivery_rates.endpoint import get_delivery_rates_router_v1
from src.api.web.tariffication.v1.delivery_rates.suggest_direction_costs.endpoint import (
    suggest_direction_costs_router_v1,
)
from src.api.web.tariffication.v1.delivery_rates.update_delivery_rate.endpoint import update_delivery_rate_router_v1
from src.api.web.tariffication.v1.delivery_rates.update_delivery_rate_status.endpoint import (
    update_delivery_rate_status_router_v1,
)
from src.users.domain.permissions import PermissionDomainEnum


delivery_rates_router_v1 = APIRouter(
    prefix='/delivery-rates',
    tags=['delivery_rates'],
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.delivery_rates.ro})),
    ],
)

delivery_rates_router_v1.include_router(copy_delivery_rate_router_v1)
delivery_rates_router_v1.include_router(create_delivery_rate_router_v1)
delivery_rates_router_v1.include_router(get_delivery_rates_router_v1)
delivery_rates_router_v1.include_router(suggest_direction_costs_router_v1)
delivery_rates_router_v1.include_router(get_delivery_rate_router_v1)
delivery_rates_router_v1.include_router(update_delivery_rate_router_v1)
delivery_rates_router_v1.include_router(update_delivery_rate_status_router_v1)
