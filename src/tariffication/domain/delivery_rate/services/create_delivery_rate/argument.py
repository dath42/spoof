import datetime as dt
from dataclasses import dataclass

from src.shared_kernel.domain.argument import Argument
from src.shared_kernel.domain.enums import CurrencyEnum
from src.tariffication.domain.delivery_rate.common_dto import DirectionCostArgumentDTO
from src.tariffication.domain.enums import DeliveryRulesEnum, TimeControlTypesEnum, TransportationTypesEnum


@dataclass(frozen=True)
class CreateDeliveryRateArgument(Argument):
    user_id: int
    railway_station_ids: tuple[int, ...]
    region_ids: tuple[int, ...]
    period_start_at: dt.datetime
    period_end_at: dt.datetime | None
    time_control_type: TimeControlTypesEnum
    delivery_rule: DeliveryRulesEnum
    transportation_type: TransportationTypesEnum
    currency: CurrencyEnum
    is_sum_with_vat: bool
    is_time_in_hours: bool
    direction_costs: tuple[DirectionCostArgumentDTO, ...]
    comment: str | None
