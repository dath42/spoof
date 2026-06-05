from pydantic import Field

from src.api.web.tariffication.common_enums import DeliveryRulesEnum
from src.api.web.tariffication.common_schemas import PeriodSchema
from src.api.web.tariffication.v1.delivery_rates.enums import TimeControlTypesEnum, TransportationTypesEnum
from src.api.web.tariffication.v1.delivery_rates.schemas import DirectionCostSchema
from src.shared_kernel.adapters.schemas.base import IDSchema, InputSchema
from src.shared_kernel.domain.finance.currency import CurrencyEnum


class UpdateDeliveryRateRequest(IDSchema, InputSchema):
    """Запрос обновления Тарифа доставки"""

    loading_region_ids: list[int] = Field(
        description='Регионы погрузки', json_schema_extra={'example': [123]}, default=[], alias='loadingRegionIDs'
    )
    loading_railway_station_ids: list[int] = Field(
        description='ЖД станции погрузки',
        json_schema_extra={'example': [123]},
        default=[],
        alias='loadingRailwayStationIDs',
    )
    period: PeriodSchema = Field(description='Период')
    time_control_type: TimeControlTypesEnum = Field(
        description='Режим контроля времени поиска',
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
    direction_costs: list[DirectionCostSchema] = Field(description='Стоимость доставки по направлениям')
