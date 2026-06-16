from src.shared_kernel.adapters.enums import LabeledStrEnum
from src.shared_kernel.domain.enums import VATEnum as DomainVATEnum
from src.shared_kernel.domain.finance.vat import VATEnum as ApiVATEnum
from src.tariffication.domain.enums import TimeControlTypesEnum as DomainTimeControlTypesEnum


class TransportationTypesEnum(LabeledStrEnum):
    AUTO = 'AUTO', 'Авто'
    CONTAINER = 'CONTAINER', 'Контейнер'
    RAILWAY = 'RAILWAY', 'ЖД-транспорт'
    RAW_MATERIALS_AUTO = 'RAW_MATERIALS_AUTO', 'Сырье: Авто'
    RAW_MATERIALS_RAILWAY = 'RAW_MATERIALS_RAILWAY', 'Сырье: ЖД-транспорт'


class RateStatusEnum(LabeledStrEnum):
    ACTIVE = 'ACTIVE', 'Действует'
    EXPIRED = 'EXPIRED', 'Истек'
    DRAFT = 'DRAFT', 'Черновик'


class TimeControlTypesEnum(LabeledStrEnum):
    VIOLATION_WARNINGS = 'VIOLATION_WARNING', 'Предупреждение о нарушении'
    VIOLATION_PROHIBITION = 'VIOLATION_PROHIBITION', 'Запрет нарушения'


API_TO_DOMAIN_TIME_CONTROL_TYPE = {
    TimeControlTypesEnum.VIOLATION_WARNINGS: DomainTimeControlTypesEnum.VIOLATION_WARNINGS,
    TimeControlTypesEnum.VIOLATION_PROHIBITION: DomainTimeControlTypesEnum.VIOLATION_PROHIBITION,
}

DOMAIN_TO_API_TIME_CONTROL_TYPE = {value: key for key, value in API_TO_DOMAIN_TIME_CONTROL_TYPE.items()}

API_TO_DOMAIN_VAT = {
    ApiVATEnum.WITHOUT_VAT: DomainVATEnum.WITHOUT_VAT,
    ApiVATEnum.VAT_22_PERCENT: DomainVATEnum.VAT_TWENTY_TWO,
}

DOMAIN_TO_API_VAT = {value: key for key, value in API_TO_DOMAIN_VAT.items()}
