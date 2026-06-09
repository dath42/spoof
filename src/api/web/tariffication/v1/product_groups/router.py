from fastapi import APIRouter, Depends

from src.api.session import required_permissions
from src.api.web.tariffication.v1.product_groups.create_product_group.endpoint import create_product_group_router_v1
from src.api.web.tariffication.v1.product_groups.create_product_group_parent.endpoint import (
    create_product_group_parents_router_v1,
)
from src.api.web.tariffication.v1.product_groups.get_product_group.endpoint import get_product_group_router_v1
from src.api.web.tariffication.v1.product_groups.get_product_group_parents.endpoint import (
    get_product_group_parents_router_v1,
)
from src.api.web.tariffication.v1.product_groups.get_product_groups.endpoint import get_product_groups_router_v1
from src.api.web.tariffication.v1.product_groups.update_product_group.endpoint import update_product_group_router_v1
from src.api.web.tariffication.v1.product_groups.update_product_group_parent.endpoint import (
    update_product_group_parents_router_v1,
)
from src.users.domain.permissions import PermissionDomainEnum


product_groups_router_v1 = APIRouter(
    prefix='/product-groups',
    tags=['product_groups'],
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.product_groups.ro})),
    ],
)

product_groups_router_v1.include_router(create_product_group_router_v1)
product_groups_router_v1.include_router(create_product_group_parents_router_v1)
product_groups_router_v1.include_router(get_product_groups_router_v1)
product_groups_router_v1.include_router(get_product_group_parents_router_v1)
product_groups_router_v1.include_router(get_product_group_router_v1)
product_groups_router_v1.include_router(update_product_group_router_v1)
product_groups_router_v1.include_router(update_product_group_parents_router_v1)
