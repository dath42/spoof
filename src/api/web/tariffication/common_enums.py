from src.shared_kernel.adapters.enums import LabeledStrEnum
from src.tariffication.domain.enums import StatusesEnum
from src.tariffication.domain.enums import VehicleTypesEnum as DomainVehicleTypeEnum


class LoadingPlaceTypesEnum(LabeledStrEnum):
    RAILWAY_STATION = 'RAILWAY_STATION', 'ЖД станция'
    REGION = 'REGION', 'Регион'


class PartnerTypeEnum(LabeledStrEnum):
    EXPEDITOR = 'EXPEDITOR', 'Экспедитор'
    CUSTOMER = 'CUSTOMER', 'Покупатель'


class DeliveryRulesEnum(LabeledStrEnum):
    DEFAULT = 'DEFAULT', 'Стандартный'
    ESHOP = 'ESHOP', 'Интернет магазин'
    DIY = 'DIY', 'DIY'


class StatusEnum(LabeledStrEnum):
    ACTIVE = 'ACTIVE', 'Действует'
    EXPIRED = 'EXPIRED', 'Истек'
    DRAFT = 'DRAFT', 'Черновик'


class FilterTypeEnum(LabeledStrEnum):
    EQUAL = 'EQUAL', 'Равно'
    NOT_EQUAL = 'NOT_EQUAL', 'Не равно'
    LESS_THAN_OR_EQUAL = 'LESS_THAN_OR_EQUAL', 'Меньше или равно'
    LESS_THAN = 'LESS_THAN', 'Меньше'
    GREATER_THAN_OR_EQUAL = 'GREATER_THAN_OR_EQUAL', 'Больше или равно'
    GREATER_THAN = 'GREATER_THAN', 'Больше'
    CONTAINS = 'CONTAINS', 'Содержит'
    DOES_NOT_CONTAIN = 'DOES_NOT_CONTAIN', 'Не содержит'
    STARTS_WITH = 'STARTS_WITH', 'Начинается с'
    DOES_NOT_START_WITH = 'DOES_NOT_START_WITH', 'Не начинается с'
    IN_GROUP_FROM_LIST = 'IN_GROUP_FROM_LIST', 'В группе из списка'
    NOT_IN_GROUP_FROM_LIST = 'NOT_IN_GROUP_FROM_LIST', 'Не в группе из списка'


class SearchTimeControlModeEnum(LabeledStrEnum):
    DEFAULT = 'DEFAULT', 'Стандартный'
    ESHOP = 'ESHOP', 'Интернет магазин'
    DIY = 'DIY', 'DIY'


class ContractorTypeEnum(LabeledStrEnum):
    CUSTOMER = 'CUSTOMER', 'Покупатель'
    EXPEDITOR = 'EXPEDITOR', 'Экспедитор'


class DetailsSourceTypesEnum(LabeledStrEnum):
    CUSTOMER_ORDER = 'CUSTOMER_ORDER', 'Заказ покупателя'
    DELIVERY_REQUEST = 'DELIVERY_REQUEST', 'Заявка на транспорт'


class PlaceTypesEnum(LabeledStrEnum):
    REGION = 'REGION', 'Регион'
    RAILWAY_STATION = 'RAILWAY_STATION', 'ЖД станция'


class OperationTypeEnum(LabeledStrEnum):
    """Вид операции"""

    SALE_COMMISSION = 'SALE', 'Продажа, комиссия'
    REWORK = 'REWORK', 'Переработка'
    COMMERCIAL_OFFER = 'COMMERCIAL_OFFER', 'Коммерческое предложение'
    ADVERTISING_PRODUCT = 'ADVERTISING_PRODUCT', 'Рекламная продукция'
    ADVERTISING_SAMPLES = 'ADVERTISING_SAMPLES', 'Рекламные образцы'


class ShippingMethodEnum(LabeledStrEnum):
    """Способ отгрузки"""

    CUSTOMER_TRANSPORT = 'CUSTOMER_TRANSPORT', 'Транспорт покупателя'
    SELLER_TRANSPORT = 'SELLER_TRANSPORT', 'Транспорт продавца'


class PlanningMethodEnum(LabeledStrEnum):
    """Способ планирования"""

    HOURS_24 = 'HOURS_24', '24 часа'
    DAYS_3 = 'DAYS_3', '3 дня'
    ON_ORDER = 'ON_ORDER', 'Под заказ'
    STOCK = 'STOCK', 'Остатки'
    NOT_PRODUCED = 'NOT_PRODUCED', 'Не производится'
    HOURS_24_TOP_A = 'HOURS_24_TOP_A', '24 часа топ - категория А'


class LoadCapacityTypeEnum(LabeledStrEnum):
    TO_1_5_TONS = 'TO_1_5_TONS', 'До 1,5 тонн'
    TO_3_TONS = 'TO_3_TONS', 'До 3 тонн'
    TO_5_TONS = 'TO_5_TONS', 'До 5 тонн'
    TO_10_TONS = 'TO_10_TONS', 'До 10 тонн'
    TO_20_TONS = 'TO_20_TONS', 'До 20 тонн'
    TO_60_TONS = 'TO_60_TONS', 'До 60 тонн'


class GrossWeightEnum(LabeledStrEnum):
    UP_TO_5_TONS = 'UP_TO_5_TONS', 'До 5 тонн'
    FROM_5_TONS = 'FROM_5_TONS', '5 тонн и выше'


class BodyTypeEnum(LabeledStrEnum):
    CURTAIN = 'CURTAIN', 'Тент'
    REEFER = 'REEFER', 'Рефрижератор'
    ISOTHERMAL = 'ISOTHERMAL', 'Изотерм'
    OPEN = 'OPEN', 'Открытый'
    CLOSED = 'CLOSED', 'Закрытый'


class VehicleTypeEnum(LabeledStrEnum):
    AUTO = 'AUTO', 'Автомобиль'
    CONTAINER = 'CONTAINER', 'Контейнер'
    CARRIAGE = 'CARRIAGE', 'Вагон'


VEHICLE_TYPE_DOMAIN_ENUM_TO_SCHEMA_ENUM: dict[DomainVehicleTypeEnum, VehicleTypeEnum] = {
    DomainVehicleTypeEnum.AUTO: VehicleTypeEnum.AUTO,
    DomainVehicleTypeEnum.CONTAINER: VehicleTypeEnum.CONTAINER,
    DomainVehicleTypeEnum.CARRIAGE: VehicleTypeEnum.CARRIAGE,
}
VEHICLE_TYPE_SCHEMA_ENUM_TO_DOMAIN_ENUM: dict[VehicleTypeEnum, DomainVehicleTypeEnum] = {
    v: k for k, v in VEHICLE_TYPE_DOMAIN_ENUM_TO_SCHEMA_ENUM.items()
}


class ExtraServiceCountTypeEnum(LabeledStrEnum):
    EQUAL_CONSIGNEE = 'EQUAL_CONSIGNE', 'Равно количеству грузополучателей'
    EQUAL_CHECKPOINTS_COUNT = 'EQUAL_CHECKPOINTS_COUNT', 'Равно количеству КПП с выполненным условием плюс'
    FIXED = 'FIXED', 'Фиксированно'


class FieldTypeEnum(LabeledStrEnum):
    DATE = 'DATE', 'Дата'
    CURRENCY = 'CURRENCY', 'Валюта'
    FOR_PRINTING = 'FOR_PRINTING', 'Для печати'
    COMMENT = 'COMMENT', 'Комментарий'
    OPERATION_TYPE = 'OPERATION_TYPE', 'Вид операции'
    SHIPPING_METHOD = 'SHIPPING_METHOD', 'Способ отгрузки'
    ADDITIONAL_INFO = 'ADDITIONAL_INFO', 'Доп. сведения'
    VEHICLE_KIND = 'VEHICLE_KIND', 'Вид ТС'
    VEHICLE_TYPE = 'VEHICLE_TYPE', 'Тип ТС'
    BODY_TYPE = 'BODY_TYPE', 'Тип кузова'
    VEHICLE_COUNT = 'VEHICLE_COUNT', 'Количество ТС'
    LOAD_CAPACITY = 'LOAD_CAPACITY', 'Грузоподъемность'
    CAPACITY = 'CAPACITY', 'Вместимость'
    CAPACITY_UNIT = 'CAPACITY_UNIT', 'Единица вместимости'
    COUNTERPARTY = 'COUNTERPARTY', 'Контрагент'
    COUNTERPARTY_TERRITORIAL_AFFILIATION = (
        'COUNTERPARTY_TERRITORIAL_AFFILIATION',
        'Территориальная принадлежность КА',
    )
    COUNTERPARTY_COUNTRY = 'COUNTERPARTY_COUNTRY', 'Страна КА'
    EXPORT = 'EXPORT', 'Экспорт'
    ONLINE_STORE = 'ONLINE_STORE', 'Интернет-магазин'
    SHIPMENT_ON_CREDIT = 'SHIPMENT_ON_CREDIT', 'Отгрузка в кредит'
    RECIPIENT_LINE_NUMBER = 'RECIPIENT_LINE_NUMBER', 'Номер строки получателя'
    DELIVERY_DATE = 'DELIVERY_DATE', 'Дата доставки'
    DELIVERY_PLACE = 'DELIVERY_PLACE', 'Место доставки'
    DELIVERY_DISTRICT = 'DELIVERY_DISTRICT', 'Район доставки'
    DELIVERY_PLACE_REGION = 'DELIVERY_PLACE_REGION', 'Область места доставки'
    DELIVERY_PLACE_FEDERAL_DISTRICT = (
        'DELIVERY_PLACE_FEDERAL_DISTRICT',
        'Федеральный округ места доставки',
    )
    DELIVERY_PLACE_COUNTRY = 'DELIVERY_PLACE_COUNTRY', 'Страна места доставки'
    CUSTOMS_CLEARANCE_PLACE = (
        'CUSTOMS_CLEARANCE_PLACE',
        'Место таможенной очистки груза',
    )
    UNLOADING_TYPE = 'UNLOADING_TYPE', 'Тип разгрузки'
    RAILWAY_STATION = 'RAILWAY_STATION', 'ЖД станция'
    DELIVERY_TO_WAREHOUSE = 'DELIVERY_TO_WAREHOUSE', 'Доставка до склада'
    RECEIPT_BY_FORWARDER = 'RECEIPT_BY_FORWARDER', 'Получение экспедитором'
    DELIVERY_ADDRESS = 'DELIVERY_ADDRESS', 'Адрес доставки'
    ORGANIZATION = 'ORGANIZATION', 'Организация'
    DEPARTMENTS = 'DEPARTMENTS', 'Подразделения'
    OKS_DEPARTMENTS = 'OKS_DEPARTMENTS', 'ОКС подразделения'
    MAIN_KPP = 'MAIN_KPP', 'Основной КПП'
    LOADING_TYPE = 'LOADING_TYPE', 'Тип загрузки'
    SHIPMENT_DATE = 'SHIPMENT_DATE', 'Дата отгрузки'
    SHIPMENT_NEEDED_ON_AGREED_DATE = (
        'SHIPMENT_NEEDED_ON_AGREED_DATE',
        'Отгрузка нужна в согласованную дату',
    )
    VIRTUAL_SPIDER = 'VIRTUAL_SPIDER', 'Виртуальный паук'
    TRANSPORT_ASSEMBLY = 'TRANSPORT_ASSEMBLY', 'Сборка транспорта'
    NOMENCLATURE = 'NOMENCLATURE', 'Номенклатура'
    LINE_OF_BUSINESS = 'LINE_OF_BUSINESS', 'Направление деятельности'
    BUSINESS_UNIT = 'BUSINESS_UNIT', 'Бизнес-единица'
    STRATEGIC_BUSINESS_UNITS = 'STRATEGIC_BUSINESS_UNITS', 'Стратегические бизнес-единицы'
    CUSTOMS_CODE = 'CUSTOMS_CODE', 'Таможенный код'
    PLANNING_METHOD = 'PLANNING_METHOD', 'Способ планирования'
    WEIGHT = 'WEIGHT', 'Вес'
    VOLUME = 'VOLUME', 'Объем'
    STRIPING_WEIGHT = 'STRIPING_WEIGHT', 'Вес расшивки'
    STRATEGIC_BUSINESS_UNITS_COUNT = (
        'STRATEGIC_BUSINESS_UNITS_COUNT',
        'Количество стратегических бизнес-единиц',
    )
    LOADING_WITH_STRIPING = 'LOADING_WITH_STRIPING', 'Погрузка с расшивкой'
    SPECIAL_ORDER = 'SPECIAL_ORDER', 'Специальный заказ'
    SPECIAL_ORDER_CONFIRMED = 'SPECIAL_ORDER_CONFIRMED', 'Специальный заказ подтвержден'
    RAW_MATERIAL_TRANSPORTATION = 'RAW_MATERIAL_TRANSPORTATION', 'Перевозка сырья'


MAP_API_TO_DOMAIN_STATUS = {
    StatusEnum.DRAFT: StatusesEnum.DRAFT,
    StatusEnum.ACTIVE: StatusesEnum.ACTIVE,
    StatusEnum.EXPIRED: StatusesEnum.EXPIRED,
}
