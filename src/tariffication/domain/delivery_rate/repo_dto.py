import datetime as dt
from dataclasses import dataclass
from decimal import Decimal

from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput
from src.shared_kernel.domain.enums import CurrencyEnum, VATEnum
from src.tariffication.domain.enums import DeliveryRulesEnum, TimeControlTypesEnum, TransportationTypesEnum


@dataclass(frozen=True)
class DirectionCostRepoDTO:
    region_id: int | None
    railway_station_id: int | None
    vehicle_type_id: int
    product_group_ids: tuple[int, ...]
    customer_delivery_cost: Decimal
    expeditor_delivery_cost: Decimal
    vat: VATEnum
    gross_weight: int
    search_time: Decimal
    delivery_time: Decimal


@dataclass(frozen=True)
class CreateDeliveryRateRepoInput(RepoInput):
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
    direction_costs: tuple[DirectionCostRepoDTO, ...]
    comment: str | None


@dataclass(frozen=True)
class CreateDeliveryRateRepoOutput(RepoOutput):
    id: int
