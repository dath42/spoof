from fastapi import APIRouter

from src.api.web.tariffication.v1.nomenclatures.get_nomenclature_parents.endpoint import (
    get_nomenclature_parents_router_v1,
)
from src.api.web.tariffication.v1.nomenclatures.get_nomenclatures.endpoint import get_nomenclatures_router_v1


nomenclatures_router_v1 = APIRouter(prefix='/nomenclatures', tags=['nomenclatures'])

nomenclatures_router_v1.include_router(get_nomenclatures_router_v1)
nomenclatures_router_v1.include_router(get_nomenclature_parents_router_v1)
