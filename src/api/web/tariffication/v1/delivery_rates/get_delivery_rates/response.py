from __future__ import annotations

import datetime as dt

from pydantic import Field

from src.api.web.tariffication.application.actions.get_delivery_rates.result import (
    DeliveryRateResultDTO,
    GetDeliveryRatesResult,
)
from src.api.web.tariffication.common_schemas import PeriodSchema, ResponsiblePersonSchema
from src.api.web.tariffication.v1.delivery_rates.enums import RateStatusEnum, TransportationTypesEnum
from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema
from src.shared_kernel.domain.finance.currency import CurrencyEnum


class DeliveryRateListItemSchema(BaseSchema):
    """Тариф доставки (стоимость доставки и время поиска)."""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 1234})
    status: RateStatusEnum = Field(description='Статус', json_schema_extra={'example': RateStatusEnum.ACTIVE})
    created_at: dt.datetime = Field(description='Дата создания', json_schema_extra={'example': dt.datetime.now()})
    transportation_type: TransportationTypesEnum = Field(
        description='Вид перевозки', json_schema_extra={'example': TransportationTypesEnum.AUTO}
    )
    loading_places: str = Field(
        description='Места погрузки',
        json_schema_extra={'example': 'Москва, Санкт-Петербург'},
    )
    period: PeriodSchema = Field(
        description='Период',
        json_schema_extra={
            'example': {
                'startAt': dt.datetime.now().isoformat(),
                'endAt': dt.datetime.now().isoformat(),
            },
        },
    )
    currency: CurrencyEnum = Field(description='Валюта', json_schema_extra={'example': CurrencyEnum.RUB})
    comment: str | None = Field(description='Комментарий', default=None, json_schema_extra={'example': 'Комментарий'})
    responsible_person: ResponsiblePersonSchema = Field(
        description='Ответственное лицо',
        json_schema_extra={
            'example': {
                'ID': 12333,
                'fullName': 'Иванов Иван Иванович',
                'division': 'Склад Техно',
            },
        },
    )


class GetDeliveryRatesWebResponse(OutputSchema):
    """Схема ответа получения списка Тарифов доставки."""

    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})
    delivery_rates: list[DeliveryRateListItemSchema] = Field(
        description='Список тарифов доставки',
        json_schema_extra={'example': []},
    )

    @classmethod
    def from_result(cls, result: GetDeliveryRatesResult) -> GetDeliveryRatesWebResponse:
        return GetDeliveryRatesWebResponse(
            total_count=result.total_count,
            delivery_rates=[cls._map_delivery_rate(rate) for rate in result.delivery_rates],
        )

    @classmethod
    def _map_delivery_rate(cls, rate: DeliveryRateResultDTO) -> DeliveryRateListItemSchema:
        return DeliveryRateListItemSchema(
            id=rate.id,
            status=RateStatusEnum(rate.status),
            created_at=rate.created_at,
            transportation_type=TransportationTypesEnum(rate.transportation_type),
            loading_places=rate.loading_places,
            period=PeriodSchema(start_at=rate.period_start_at, end_at=rate.period_end_at),
            currency=rate.currency,
            comment=rate.comment,
            responsible_person=ResponsiblePersonSchema(
                id=rate.responsible_person.id,
                full_name=rate.responsible_person.full_name,
                division=rate.responsible_person.division,
            ),
        )
