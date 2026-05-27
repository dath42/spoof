from fastapi import APIRouter

from src.api.web.tariffication.v1.reports.get_report.endpoint import get_report_router_v1


reports_router_v1 = APIRouter(prefix='/reports', tags=['reports'])

reports_router_v1.include_router(get_report_router_v1)
