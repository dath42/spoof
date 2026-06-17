from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from src.api.web.tariffication.application.actions.get_delivery_rate.result import (
    DirectionCostProductGroupResultDTO,
    DirectionCostResultDTO,
    DirectionCostVehicleTypeResultDTO,
    LoadingPlaceResultDTO,
)
from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.delivery_rates import SuggestDirectionCostsRepoOutput


@dataclass(frozen=True)
class SuggestDirectionCostsResult(Result):
    direction_costs: tuple[DirectionCostResultDTO, ...]

    @classmethod
    def from_repo_output(cls: type[Self], repo_output: SuggestDirectionCostsRepoOutput) -> Self:
        return cls(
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
        )
