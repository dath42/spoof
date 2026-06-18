from fastapi import APIRouter

from src.api.web.tariffication.v1.strategic_business_units.get_strategic_business_unit_parents.endpoint import (
    get_strategic_business_unit_parents_router_v1,
)
from src.api.web.tariffication.v1.strategic_business_units.get_strategic_business_units.endpoint import (
    get_strategic_business_units_router_v1,
)


strategic_business_units_router_v1 = APIRouter(
    prefix='/strategic-business-units',
    tags=['strategic_business_units'],
)

strategic_business_units_router_v1.include_router(get_strategic_business_units_router_v1)
strategic_business_units_router_v1.include_router(get_strategic_business_unit_parents_router_v1)
