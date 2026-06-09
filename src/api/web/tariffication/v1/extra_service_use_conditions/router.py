from fastapi import APIRouter, Depends

from src.api.session import required_permissions
from src.api.web.tariffication.v1.extra_service_use_conditions.create_extra_service_use_condition.endpoint import (
    create_extra_service_use_condition_router_v1,
)
from src.api.web.tariffication.v1.extra_service_use_conditions.create_extra_service_use_condition_parent.endpoint import (  # noqa: E501
    create_extra_service_use_condition_parents_router_v1,
)
from src.api.web.tariffication.v1.extra_service_use_conditions.get_extra_service_use_condition.endpoint import (
    get_extra_service_use_condition_router_v1,
)
from src.api.web.tariffication.v1.extra_service_use_conditions.get_extra_service_use_condition_parents.endpoint import (
    get_extra_service_use_condition_parents_router_v1,
)
from src.api.web.tariffication.v1.extra_service_use_conditions.get_extra_service_use_conditions.endpoint import (
    get_extra_service_use_conditions_router_v1,
)
from src.api.web.tariffication.v1.extra_service_use_conditions.update_extra_service_use_condition.endpoint import (
    update_extra_service_use_condition_router_v1,
)
from src.api.web.tariffication.v1.extra_service_use_conditions.update_extra_service_use_condition_parent.endpoint import (  # noqa: E501
    update_extra_service_use_condition_parents_router_v1,
)
from src.users.domain.permissions import PermissionDomainEnum


extra_service_use_conditions_router_v1 = APIRouter(
    prefix='/extra-services-use-conditions',
    tags=['extra_service_use_conditions'],
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.extra_services_use_conditions.ro})),
    ],
)

extra_service_use_conditions_router_v1.include_router(create_extra_service_use_condition_router_v1)
extra_service_use_conditions_router_v1.include_router(create_extra_service_use_condition_parents_router_v1)
extra_service_use_conditions_router_v1.include_router(get_extra_service_use_conditions_router_v1)
extra_service_use_conditions_router_v1.include_router(get_extra_service_use_condition_parents_router_v1)
extra_service_use_conditions_router_v1.include_router(get_extra_service_use_condition_router_v1)
extra_service_use_conditions_router_v1.include_router(update_extra_service_use_condition_router_v1)
extra_service_use_conditions_router_v1.include_router(update_extra_service_use_condition_parents_router_v1)
