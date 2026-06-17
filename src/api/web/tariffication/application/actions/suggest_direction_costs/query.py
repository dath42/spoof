from dataclasses import dataclass

from src.api.web.tariffication.application.repo_dto.delivery_rates import SuggestDirectionCostsRepoInput
from src.shared_kernel.application.dto import PeriodDTO
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class SuggestDirectionCostsQuery(Query):
    period: PeriodDTO
    loading_region_ids: tuple[int, ...] | None = None
    loading_railway_station_ids: tuple[int, ...] | None = None
    vehicle_type_id: int | None = None
    product_group_id: int | None = None

    def to_repo_input(self) -> SuggestDirectionCostsRepoInput:
        return SuggestDirectionCostsRepoInput(
            period=self.period,
            loading_region_ids=self.loading_region_ids or (),
            loading_railway_station_ids=self.loading_railway_station_ids or (),
            vehicle_type_id=self.vehicle_type_id,
            product_group_id=self.product_group_id,
        )
