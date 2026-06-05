import datetime as dt

from pydantic import Field

from src.api.web.tariffication.common_schemas import (
    LoadingPlaceSchema,
    PeriodSchema,
    ResponsiblePersonSchema,
)
from src.api.web.tariffication.v1.delivery_rates.enums import RateStatusEnum, TransportationTypesEnum
from src.api.web.tariffication.v1.delivery_rates.schemas import ProductGroupSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema
from src.shared_kernel.domain.finance.currency import CurrencyEnum


class DeliveryRateListItemSchema(BaseSchema):
    """Тариф доставки (стоимость доставки и время поиска)."""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 1234})
    status: RateStatusEnum = Field(description='Статус', json_schema_extra={'example': RateStatusEnum.ACTIVE})
    created_at: dt.datetime = Field(description='Дата создания', json_schema_extra={'example': dt.datetime.now()})
    transportation_type: TransportationTypesEnum = Field(
        description='Тип перевозки', json_schema_extra={'example': TransportationTypesEnum.AUTO}
    )
    loading_places: list[LoadingPlaceSchema] = Field(description='Места погрузки')
    product_groups: list[ProductGroupSchema] = Field(description='Группы товаров')
    period: PeriodSchema = Field(description='Период')
    currency: CurrencyEnum = Field(description='Валюта', json_schema_extra={'example': CurrencyEnum.RUB})
    comment: str | None = Field(description='Комментарий', default=None, json_schema_extra={'example': 'Комментарий'})
    responsible_person: ResponsiblePersonSchema = Field(description='Ответственное лицо')


class GetDeliveryRatesWebResponse(OutputSchema):
    """Схема ответа получения списка Тарифов доставки."""

    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})
    delivery_rates: list[DeliveryRateListItemSchema] = Field(description='Список тарифов доставки')
