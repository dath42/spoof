from typing import Annotated

from fastapi import APIRouter, Query, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.reports.get_report.query import GetReportInputQuery
from src.api.web.tariffication.v1.reports.get_report.response import GetReportResponse


get_report_router_v1 = APIRouter()


@get_report_router_v1.get(
    path='/report',
    name='Получение отчёта по тарифам',
    description='Возвращает отчёт по тарифам с группировкой по местам погрузки, доставки и правилам доставки.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetReportResponse,
)
async def get_report_endpoint(
    input_query: Annotated[GetReportInputQuery, Query()],
):
    pass
