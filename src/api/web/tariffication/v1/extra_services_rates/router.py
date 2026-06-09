from fastapi import APIRouter, Depends

from src.api.session import required_permissions
from src.api.web.tariffication.v1.extra_services_rates.create_extra_service.endpoint import (
    create_extra_service_router_v1,
)
from src.api.web.tariffication.v1.extra_services_rates.get_extra_service.endpoint import get_extra_service_router_v1
from src.api.web.tariffication.v1.extra_services_rates.get_extra_services.endpoint import get_extra_services_router_v1
from src.api.web.tariffication.v1.extra_services_rates.update_extra_service.endpoint import (
    update_extra_service_router_v1,
)
from src.api.web.tariffication.v1.extra_services_rates.update_status.endpoint import (
    update_extra_service_status_router_v1,
)
from src.users.domain.permissions import PermissionDomainEnum


extra_services_rates_router_v1 = APIRouter(
    prefix='/extra-services-rates',
    tags=['extra_services_rates'],
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.extra_services_rates.ro})),
    ],
)

extra_services_rates_router_v1.include_router(update_extra_service_status_router_v1)
extra_services_rates_router_v1.include_router(create_extra_service_router_v1)
extra_services_rates_router_v1.include_router(get_extra_service_router_v1)
extra_services_rates_router_v1.include_router(get_extra_services_router_v1)
extra_services_rates_router_v1.include_router(update_extra_service_router_v1)
