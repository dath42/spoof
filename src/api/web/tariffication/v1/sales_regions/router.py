from fastapi import APIRouter

from src.api.web.tariffication.v1.sales_regions.get_sales_region_parents.endpoint import (
    get_sales_region_parents_router_v1,
)
from src.api.web.tariffication.v1.sales_regions.get_sales_regions.endpoint import get_sales_regions_router_v1


sales_regions_router_v1 = APIRouter(prefix='/sales-regions', tags=['sales-regions'])

sales_regions_router_v1.include_router(get_sales_regions_router_v1)
sales_regions_router_v1.include_router(get_sales_region_parents_router_v1)
