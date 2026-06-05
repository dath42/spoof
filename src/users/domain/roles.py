from enum import StrEnum

from src.users.domain.permissions import PermissionDomainEnum


class RoleEnum(StrEnum):
    logist_oks = 'logist_oks'
    logist_kc = 'logist_kc'
    manager_oks = 'manager_oks'
    admin = 'admin'
    doc_specialist = 'doc_specialist'


user_roles: dict[str, list[PermissionDomainEnum]] = {
    'logist_oks': [
        PermissionDomainEnum.tariffication.product_groups.rw,
        PermissionDomainEnum.tariffication.additional_transport_expense.rw,
        PermissionDomainEnum.tariffication.cartographic_polygons.rw,
        PermissionDomainEnum.tariffication.extra_services_use_conditions.rw,
        PermissionDomainEnum.tariffication.delivery_rates.rw,
        PermissionDomainEnum.tariffication.extra_services_rates.rw,
        PermissionDomainEnum.tariffication.tariffs_report.rw,
    ],
    'logist_kc': [
        PermissionDomainEnum.tariffication.product_groups.rw,
        PermissionDomainEnum.tariffication.additional_transport_expense.rw,
        PermissionDomainEnum.tariffication.cartographic_polygons.rw,
        PermissionDomainEnum.tariffication.extra_services_use_conditions.rw,
        PermissionDomainEnum.tariffication.delivery_rates.rw,
        PermissionDomainEnum.tariffication.extra_services_rates.rw,
        PermissionDomainEnum.tariffication.tariffs_report.rw,
    ],
    'manager_oks': [
        PermissionDomainEnum.tariffication.product_groups.ro,
        PermissionDomainEnum.tariffication.additional_transport_expense.ro,
        PermissionDomainEnum.tariffication.cartographic_polygons.rw,
        PermissionDomainEnum.tariffication.extra_services_use_conditions.rw,
        PermissionDomainEnum.tariffication.delivery_rates.ro,
        PermissionDomainEnum.tariffication.extra_services_rates.ro,
    ],
    'admin': [
        PermissionDomainEnum.admin.users.rw,
        PermissionDomainEnum.admin.system_settings.rw,
        PermissionDomainEnum.tariffication.product_groups.rw,
        PermissionDomainEnum.tariffication.additional_transport_expense.rw,
        PermissionDomainEnum.tariffication.cartographic_polygons.rw,
        PermissionDomainEnum.tariffication.extra_services_use_conditions.rw,
        PermissionDomainEnum.tariffication.delivery_rates.rw,
        PermissionDomainEnum.tariffication.extra_services_rates.rw,
        PermissionDomainEnum.tariffication.tariffs_report.rw,
    ],
    'doc_specialist': [],
}
