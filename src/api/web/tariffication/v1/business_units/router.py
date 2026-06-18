from fastapi import APIRouter

from src.api.web.tariffication.v1.business_units.get_business_unit_parents.endpoint import (
    get_business_unit_parents_router_v1,
)
from src.api.web.tariffication.v1.business_units.get_business_units.endpoint import (
    get_business_units_router_v1,
)


business_units_router_v1 = APIRouter(
    prefix='/business-units',
    tags=['business_units'],
)

business_units_router_v1.include_router(get_business_units_router_v1)
business_units_router_v1.include_router(get_business_unit_parents_router_v1)
