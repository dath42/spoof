from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.nomenclatures.get_nomenclature_parents.response import (
    GetNomenclatureParentsResponse,
)


get_nomenclature_parents_router_v1 = APIRouter()


@get_nomenclature_parents_router_v1.get(
    path='/parents',
    name='Получение папочной структуры номенклатур',
    description='Возвращает папочную структуру номенклатур.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetNomenclatureParentsResponse,
)
async def get_nomenclature_parents_endpoint():
    pass
