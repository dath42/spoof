import datetime as dt

from pydantic import Field

from src.api.web.tariffication.v1.delivery_rates.enums import RateStatusEnum, TransportationTypesEnum
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema


class GetDeliveryRatesWebInputQuery(PaginationSchema, InputQuery):
    """Параметры запроса списка тарифов доставки."""

    search_str: str | None = Field(default=None, description='Строка поиска', json_schema_extra={'example': 'Поиск'})
    date: dt.date | None = Field(
        default=None, description='Фильтр по дате', json_schema_extra={'example': dt.date.today().isoformat()}
    )
    transportation_type: TransportationTypesEnum | None = Field(
        default=None,
        description='Фильтр по типу перевозки',
        json_schema_extra={'example': TransportationTypesEnum.AUTO},
    )
    responsible_person_id: int | None = Field(
        default=None,
        description='Фильтр по ответственному',
        json_schema_extra={'example': 974},
        gt=0,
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
    comment: str | None = Field(
        default=None,
        description='Фильтр по комментарию',
        json_schema_extra={'example': 'Комментарий'},
    )
    status: RateStatusEnum | None = Field(
        default=None,
        description='Фильтр по статусу',
        json_schema_extra={'example': RateStatusEnum.ACTIVE},
    )
