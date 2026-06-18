from fastapi import APIRouter

from src.api.web.tariffication.v1.counterparties.get_counterparties.endpoint import get_counterparties_router_v1


counterparties_router_v1 = APIRouter(prefix='/counterparties', tags=['counterparties'])

counterparties_router_v1.include_router(get_counterparties_router_v1)
