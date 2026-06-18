from fastapi import APIRouter

from src.api.web.tariffication.v1.customs_codes_intrastat.get_customs_codes_intrastat.endpoint import (
    get_customs_codes_intrastat_router_v1,
)


customs_codes_intrastat_router_v1 = APIRouter(
    prefix='/customs-codes-intrastat',
    tags=['customs-codes-intrastat'],
)

customs_codes_intrastat_router_v1.include_router(get_customs_codes_intrastat_router_v1)
