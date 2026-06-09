from fastapi import APIRouter, Depends

from src.api.session import required_permissions
from src.api.web.tariffication.v1.reports.get_report.endpoint import get_report_router_v1
from src.users.domain.permissions import PermissionDomainEnum


reports_router_v1 = APIRouter(
    prefix='/reports',
    tags=['reports'],
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.tariffs_report.ro})),
    ],
)

reports_router_v1.include_router(get_report_router_v1)
