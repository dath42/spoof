from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.responsible_persons.get_responsible_persons.query import (
    GetResponsiblePersonsInputQuery,
)
from src.api.web.tariffication.v1.responsible_persons.get_responsible_persons.response import (
    GetResponsiblePersonsResponse,
)


get_responsible_persons_router_v1 = APIRouter()


@get_responsible_persons_router_v1.get(
    path='/',
    name='Получение списка ответственных лиц',
    description='Возвращает список ответственных лиц',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetResponsiblePersonsResponse,
)
async def get_responsible_persons_endpoint(
    input_query: GetResponsiblePersonsInputQuery = Depends(),
):
    pass
