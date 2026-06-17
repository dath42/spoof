from dataclasses import dataclass

from src.shared_kernel.application.command import Command
from src.shared_kernel.application.dto import PeriodDTO
from src.shared_kernel.domain.enums import CurrencyEnum
from src.tariffication.application.delivery_rate.common_dto import DirectionCostDTO
from src.tariffication.domain.delivery_rate.common_dto import DirectionCostArgumentDTO
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.argument import CreateDeliveryRateArgument
from src.tariffication.domain.enums import DeliveryRulesEnum, TimeControlTypesEnum, TransportationTypesEnum


@dataclass(frozen=True)
class CreateDeliveryRateCommand(Command):
    user_id: int
    railway_station_ids: tuple[int, ...]
    region_ids: tuple[int, ...]
    period: PeriodDTO
    time_control_type: TimeControlTypesEnum
    delivery_rule: DeliveryRulesEnum
    transportation_type: TransportationTypesEnum
    currency: CurrencyEnum
    is_sum_with_vat: bool
    is_time_in_hours: bool
    direction_costs: tuple[DirectionCostDTO, ...]
    comment: str | None

    def to_argument(self) -> CreateDeliveryRateArgument:
        return CreateDeliveryRateArgument(
            user_id=self.user_id,
            railway_station_ids=self.railway_station_ids,
            region_ids=self.region_ids,
            period_start_at=self.period.start_at,
            period_end_at=self.period.end_at,
            time_control_type=self.time_control_type,
            delivery_rule=self.delivery_rule,
            transportation_type=self.transportation_type,
            currency=self.currency,
            is_sum_with_vat=self.is_sum_with_vat,
            is_time_in_hours=self.is_time_in_hours,
            comment=self.comment,
            direction_costs=tuple(
                DirectionCostArgumentDTO(
                    region_id=direction_cost.region_id,
                    railway_station_id=direction_cost.railway_station_id,
                    vehicle_type_ids=direction_cost.vehicle_type_ids,
                    product_group_ids=direction_cost.product_group_ids,
                    customer_delivery_cost=direction_cost.customer_delivery_cost,
                    expeditor_delivery_cost=direction_cost.expeditor_delivery_cost,
                    vat=direction_cost.vat,
                    gross_weight=direction_cost.gross_weight,
                    search_time=direction_cost.search_time,
                    delivery_time=direction_cost.delivery_time,
                )
                for direction_cost in self.direction_costs
            ),
        )
