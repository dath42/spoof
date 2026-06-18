from fastapi import APIRouter

from src.api.web.tariffication.v1.country_classifiers.get_country_classifiers.endpoint import (
    get_country_classifiers_router_v1,
)


country_classifiers_router_v1 = APIRouter(
    prefix='/country-classifiers',
    tags=['country-classifiers'],
)

country_classifiers_router_v1.include_router(get_country_classifiers_router_v1)
