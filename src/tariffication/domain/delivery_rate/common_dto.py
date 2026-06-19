from dataclasses import dataclass
from decimal import Decimal

from src.shared_kernel.domain.enums import VATEnum
from src.tariffication.domain.enums import GrossWeightTypesEnum


@dataclass(frozen=True)
class DirectionCostArgumentDTO:
    region_id: int | None
    railway_station_id: int | None
    vehicle_type_ids: tuple[int, ...]
    product_group_ids: tuple[int, ...]
    customer_delivery_cost: Decimal
    expeditor_delivery_cost: Decimal
    vat: VATEnum
    gross_weight: GrossWeightTypesEnum
    search_time: Decimal
    delivery_time: Decimal
