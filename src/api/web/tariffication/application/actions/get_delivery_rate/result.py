from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING, Self

from src.api.web.tariffication.common_enums import LoadingPlaceTypesEnum
from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.delivery_rates import GetDeliveryRateRepoOutput
from src.shared_kernel.domain.enums import VATEnum
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.tariffication.domain.enums import (
    DeliveryRulesEnum,
    GrossWeightTypesEnum,
    TimeControlTypesEnum,
    TransportationTypesEnum,
)


@dataclass(frozen=True)
class LoadingPlaceResultDTO:
    id: int
    name: str
    type: LoadingPlaceTypesEnum


@dataclass(frozen=True)
class DirectionCostProductGroupResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class DirectionCostVehicleTypeResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class DirectionCostResultDTO:
    id: int
    loading_place: LoadingPlaceResultDTO
    region: str
    product_groups: tuple[DirectionCostProductGroupResultDTO, ...]
    customer_delivery_cost: Decimal
    expeditor_delivery_cost: Decimal
    vat: VATEnum
    gross_weight: GrossWeightTypesEnum
    search_time: Decimal
    delivery_time: Decimal
    vehicle_types: tuple[DirectionCostVehicleTypeResultDTO, ...]


@dataclass(frozen=True)
class ResponsiblePersonResultDTO:
    id: int
    full_name: str
    division: str | None


@dataclass(frozen=True)
class GetDeliveryRateResult(Result):
    id: int
    loading_places: tuple[LoadingPlaceResultDTO, ...]
    period_start_at: dt.datetime
    period_end_at: dt.datetime | None
    time_control_type: TimeControlTypesEnum
    delivery_rule: DeliveryRulesEnum
    transportation_type: TransportationTypesEnum
    currency: CurrencyEnum
    is_sum_with_vat: bool
    is_time_in_hours: bool
    comment: str | None
    direction_costs: tuple[DirectionCostResultDTO, ...]
    responsible_person: ResponsiblePersonResultDTO

    @classmethod
    def from_repo_output(cls: type[Self], repo_output: GetDeliveryRateRepoOutput) -> Self:
        return cls(
            id=repo_output.id,
            loading_places=tuple(
                LoadingPlaceResultDTO(
                    id=loading_place.id,
                    name=loading_place.name,
                    type=loading_place.type,
                )
                for loading_place in repo_output.loading_places
            ),
            period_start_at=repo_output.period_start_at,
            period_end_at=repo_output.period_end_at,
            time_control_type=repo_output.time_control_type,
            delivery_rule=repo_output.delivery_rule,
            transportation_type=repo_output.transportation_type,
            currency=repo_output.currency,
            is_sum_with_vat=repo_output.is_sum_with_vat,
            is_time_in_hours=repo_output.is_time_in_hours,
            comment=repo_output.comment,
            direction_costs=tuple(
                DirectionCostResultDTO(
                    id=direction_cost.id,
                    loading_place=LoadingPlaceResultDTO(
                        id=direction_cost.loading_place.id,
                        name=direction_cost.loading_place.name,
                        type=direction_cost.loading_place.type,
                    ),
                    region=direction_cost.region,
                    product_groups=tuple(
                        DirectionCostProductGroupResultDTO(
                            id=product_group.id,
                            name=product_group.name,
                        )
                        for product_group in direction_cost.product_groups
                    ),
                    customer_delivery_cost=direction_cost.customer_delivery_cost,
                    expeditor_delivery_cost=direction_cost.expeditor_delivery_cost,
                    vat=direction_cost.vat,
                    gross_weight=direction_cost.gross_weight,
                    search_time=direction_cost.search_time,
                    delivery_time=direction_cost.delivery_time,
                    vehicle_types=tuple(
                        DirectionCostVehicleTypeResultDTO(
                            id=vehicle_type.id,
                            name=vehicle_type.name,
                        )
                        for vehicle_type in direction_cost.vehicle_types
                    ),
                )
                for direction_cost in repo_output.direction_costs
            ),
            responsible_person=ResponsiblePersonResultDTO(
                id=repo_output.responsible_person.id,
                full_name=repo_output.responsible_person.full_name,
                division=repo_output.responsible_person.division,
            ),
        )
