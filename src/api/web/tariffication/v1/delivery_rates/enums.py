from src.shared_kernel.adapters.enums import LabeledStrEnum


class DeliveryTypeEnum(LabeledStrEnum):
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
    VIOLATION_WARNING = 'VIOLATION_WARNING', 'Предупреждение о нарушении'
    VIOLATION_PROHIBITION = 'VIOLATION_PROHIBITION', 'Запрет нарушения'
