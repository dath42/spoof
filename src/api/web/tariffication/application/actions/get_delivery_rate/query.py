from dataclasses import dataclass

from src.api.web.tariffication.application.repo_dto.delivery_rates import GetDeliveryRateRepoInput
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetDeliveryRateQuery(Query):
    id: int

    def to_repo_input(self) -> GetDeliveryRateRepoInput:
        return GetDeliveryRateRepoInput(id=self.id)
