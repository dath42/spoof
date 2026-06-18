from fastapi import APIRouter

from src.api.web.tariffication.v1.uom_classifiers.get_uom_classifiers.endpoint import get_uom_classifiers_router_v1


uom_classifiers_router_v1 = APIRouter(
    prefix='/uom-classifiers',
    tags=['uom-classifiers'],
)

uom_classifiers_router_v1.include_router(get_uom_classifiers_router_v1)
