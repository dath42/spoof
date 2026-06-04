import datetime as dt

from pydantic import Field

from src.api.web.tariffication.application.actions.get_delivery_rates.query import GetDeliveryRatesQuery
from src.api.web.tariffication.application.actions.get_delivery_rates.sorting_enum import DeliveryRateSortingEnum
from src.api.web.tariffication.v1.delivery_rates.enums import RateStatusEnum, TransportationTypesEnum
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.tariffication.domain.enums import StatusesEnum
from src.tariffication.domain.enums import TransportationTypesEnum as DomainTransportationTypesEnum


TRANSPORTATION_TYPE_ENUM_TO_DOMAIN: dict[TransportationTypesEnum, TransportationTypesEnum] = {
    TransportationTypesEnum.AUTO: DomainTransportationTypesEnum.AUTO,
    TransportationTypesEnum.CONTAINER: DomainTransportationTypesEnum.CONTAINER,
    TransportationTypesEnum.RAILWAY: DomainTransportationTypesEnum.RAILWAY,
    TransportationTypesEnum.RAW_MATERIALS_AUTO: DomainTransportationTypesEnum.RAW_MATERIALS_AUTO,
    TransportationTypesEnum.RAW_MATERIALS_RAILWAY: DomainTransportationTypesEnum.RAW_MATERIALS_RAILWAY,
}

RATE_STATUS_ENUM_TO_DOMAIN: dict[RateStatusEnum, StatusesEnum] = {
    RateStatusEnum.ACTIVE: StatusesEnum.ACTIVE,
    RateStatusEnum.EXPIRED: StatusesEnum.EXPIRED,
    RateStatusEnum.DRAFT: StatusesEnum.DRAFT,
}


class GetDeliveryRatesWebInputQuery(PaginationSchema, InputQuery):
    """Параметры запроса списка тарифов доставки."""

    search_str: str | None = Field(
        default=None,
        description='Строка поиска по комментарию',
        json_schema_extra={'example': 'особый тариф'},
        min_length=3,
    )
    date: dt.date | None = Field(
        default=None, description='Фильтр по дате', json_schema_extra={'example': dt.date.today().isoformat()}
    )
    transportation_type: TransportationTypesEnum | None = Field(
        default=None,
        description='Фильтр по виду перевозки',
        json_schema_extra={'example': TransportationTypesEnum.AUTO},
    )
    responsible_person_id: int | None = Field(
        default=None,
        description='Фильтр по ответственному',
        json_schema_extra={'example': 974},
        gt=0,
    )
    currency: CurrencyEnum | None = Field(
        default=None,
        description='Фильтр по валюте',
        json_schema_extra={'example': CurrencyEnum.RUB},
    )
    loading_region_id: int | None = Field(
        default=None,
        description='Фильтр по региону погрузки',
        json_schema_extra={'example': 9764},
        gt=0,
    )
    loading_railway_station_id: int | None = Field(
        default=None,
        description='Фильтр по жд станции погрузки',
        json_schema_extra={'example': 334},
        gt=0,
    )
    status: RateStatusEnum | None = Field(
        default=None,
        description='Фильтр по статусу',
        json_schema_extra={'example': RateStatusEnum.ACTIVE},
    )
    sort_fields: list[DeliveryRateSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={'example': [DeliveryRateSortingEnum.CREATED_AT]},
    )

    def to_query(self) -> GetDeliveryRatesQuery:
        return GetDeliveryRatesQuery(
            pagination=PageSizePagination(page=self.page, size=self.size),
            search_str=self.search_str,
            date=self.date,
            transportation_type=(
                TRANSPORTATION_TYPE_ENUM_TO_DOMAIN[self.transportation_type]
                if self.transportation_type is not None
                else None
            ),
            responsible_person_id=self.responsible_person_id,
            currency=self.currency,
            loading_region_id=self.loading_region_id,
            loading_railway_station_id=self.loading_railway_station_id,
            status=RATE_STATUS_ENUM_TO_DOMAIN[self.status] if self.status is not None else None,
            sort_fields=self.sort_fields,
        )
