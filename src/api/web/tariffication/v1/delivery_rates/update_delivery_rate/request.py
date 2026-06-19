from __future__ import annotations

from pydantic import Field

from src.api.web.tariffication.common_enums import DeliveryRulesEnum
from src.api.web.tariffication.common_schemas import PeriodSchema
from src.api.web.tariffication.v1.delivery_rates.enums import (
    API_TO_DOMAIN_TIME_CONTROL_TYPE,
    API_TO_DOMAIN_VAT,
    TimeControlTypesEnum,
    TransportationTypesEnum,
)
from src.api.web.tariffication.v1.delivery_rates.schemas import DirectionCostSchema
from src.shared_kernel.adapters.schemas.base import IDSchema, InputSchema
from src.shared_kernel.application.dto import PeriodDTO
from src.shared_kernel.domain.enums import CurrencyEnum as DomainCurrencyEnum
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.tariffication.application.delivery_rate.actions.update_delivery_rate.command import UpdateDeliveryRateCommand
from src.tariffication.application.delivery_rate.common_dto import DirectionCostDTO
from src.tariffication.domain.enums import DeliveryRulesEnum as DomainDeliveryRulesEnum
from src.tariffication.domain.enums import GrossWeightTypesEnum
from src.tariffication.domain.enums import TransportationTypesEnum as DomainTransportationTypesEnum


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

    def to_command(self) -> UpdateDeliveryRateCommand:
        return UpdateDeliveryRateCommand(
            id=self.id,
            railway_station_ids=self.loading_railway_station_ids,
            region_ids=self.loading_region_ids,
            period=PeriodDTO(
                start_at=self.period.start_at,
                end_at=self.period.end_at,
            ),
            time_control_type=API_TO_DOMAIN_TIME_CONTROL_TYPE[self.time_control_type],
            delivery_rule=DomainDeliveryRulesEnum(self.delivery_rule.name),
            transportation_type=DomainTransportationTypesEnum(self.transportation_type.name),
            currency=DomainCurrencyEnum(self.currency.name),
            is_sum_with_vat=self.is_sum_with_vat,
            is_time_in_hours=self.is_time_in_hours,
            comment=self.comment,
            direction_costs=[
                DirectionCostDTO(
                    region_id=direction_cost.region_id,
                    railway_station_id=direction_cost.railway_station_id,
                    vehicle_type_ids=tuple(direction_cost.vehicle_type_ids),
                    product_group_ids=tuple(direction_cost.product_group_ids),
                    customer_delivery_cost=direction_cost.customer_delivery_cost,
                    expeditor_delivery_cost=direction_cost.expeditor_delivery_cost,
                    vat=API_TO_DOMAIN_VAT[direction_cost.vat],
                    gross_weight=GrossWeightTypesEnum(direction_cost.gross_weight.name),
                    search_time=direction_cost.search_time,
                    delivery_time=direction_cost.delivery_time,
                )
                for direction_cost in self.direction_costs
            ],
        )
