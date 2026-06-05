from decimal import Decimal

from pydantic import Field

from src.api.web.tariffication.common_enums import DeliveryRulesEnum
from src.api.web.tariffication.common_schemas import (
    LoadingPlaceSchema,
    PeriodSchema,
    ResponsiblePersonSchema,
)
from src.api.web.tariffication.v1.delivery_rates.enums import TimeControlTypesEnum, TransportationTypesEnum
from src.api.web.tariffication.v1.delivery_rates.schemas import ProductGroupSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema, IDSchema, OutputSchema
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.shared_kernel.domain.finance.vat import VATEnum


class VehicleTypeSchema(IDSchema, BaseSchema):
    """Схема вида ТС"""

    name: str = Field(description='Название вида ТС', json_schema_extra={'example': 'Название ТС'})


class DirectionPriceSchema(BaseSchema):
    """Стоимость по направлению"""

    loading_place: LoadingPlaceSchema = Field(description='Направление')
    region: str = Field(description='Область', json_schema_extra={'example': 'Московская'})
    products_group: list[ProductGroupSchema] = Field(description='Группа товаров')
    customer_delivery_cost: Decimal = Field(
        description='Стоимость покупателя (макс. стоимость)',
        json_schema_extra={'example': Decimal('322.52')},
    )
    expeditor_delivery_cost: Decimal = Field(
        description='Стоимость перевозчика',
        json_schema_extra={'example': Decimal('322.52')},
    )
    vat: VATEnum = Field(description='НДС', json_schema_extra={'example': VATEnum.VAT_22_PERCENT})
    gross_weight: int = Field(description='Вес брутто')
    search_time: Decimal = Field(description='Время поиска (в часах)', json_schema_extra={'example': Decimal('1.5')})
    delivery_time: Decimal = Field(
        description='Время доставки (в часах)', json_schema_extra={'example': Decimal('2.5')}
    )
    vehicle_type: VehicleTypeSchema = Field(description='Вид ТС')


class GetDeliveryRateResponse(OutputSchema):
    """Схема ответа детальной информации об "Стоимость доставки и время поиска"."""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 1234})
    loading_places: list[LoadingPlaceSchema] = Field(description='Список мест погрузки')
    period: PeriodSchema = Field(description='Период')
    time_control_type: TimeControlTypesEnum = Field(
        description='Реакция на нарушение лимитов времени поиска или доставки',
        json_schema_extra={'example': TimeControlTypesEnum.VIOLATION_WARNINGS},
    )
    delivery_rule: DeliveryRulesEnum = Field(
        description='Вариант правил доставки', json_schema_extra={'example': DeliveryRulesEnum.DEFAULT}
    )
    transportation_type: TransportationTypesEnum = Field(
        description='Тип перевозки', json_schema_extra={'example': TransportationTypesEnum.AUTO}
    )
    currency: CurrencyEnum = Field(description='Валюта', json_schema_extra={'example': CurrencyEnum.RUB})
    is_sum_with_vat: bool = Field(description='Сумма включает НДС')
    is_time_in_hours: bool = Field(description='Время поиска и доставки в часах')
    comment: str | None = Field(description='Комментарий', default=None)
    direction_prices: list[DirectionPriceSchema] = Field(description='Стоимость доставки по направлениям')
    responsible_person: ResponsiblePersonSchema = Field(description='Ответственное лицо')
