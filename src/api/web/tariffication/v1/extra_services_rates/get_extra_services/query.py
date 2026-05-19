import datetime as dt

from pydantic import Field

from src.api.web.tariffication.common_enums import PartnerTypeEnum
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema


class GetExtraServicesRatesInputQuery(PaginationSchema, InputQuery):
    """Схема параметров получения списка Тарифов дополнительных услуг."""

    search_str: str | None = Field(default=None, description='Строка поиска', json_schema_extra={'example': 'Поиск'})
    period_start_at: dt.datetime | None = Field(
        default=None,
        description='Фильтр по началу периода',
        json_schema_extra={'example': dt.datetime.now()},
    )
    period_end_at: dt.datetime | None = Field(
        default=None,
        description='Фильтр по концу периода',
        json_schema_extra={'example': dt.datetime.now()},
    )
    unit_id: int | None = Field(
        default=None,
        description='Фильтр по подразделению',
        json_schema_extra={'example': 123},
        gt=0,
    )
    responsible_person_id: int | None = Field(
        default=None,
        description='Фильтр по ответственному',
        json_schema_extra={'example': 974},
        gt=0,
    )
    partner_type: PartnerTypeEnum | None = Field(
        default=None,
        description='Фильтр по типу контрагента',
        json_schema_extra={'example': PartnerTypeEnum.EXPEDITOR},
    )
