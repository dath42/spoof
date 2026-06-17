from abc import abstractmethod

from src.api.web.tariffication.application.repo_dto.delivery_rates import (
    GetDeliveryRateRepoInput,
    GetDeliveryRateRepoOutput,
    GetDeliveryRatesRepoInput,
    GetDeliveryRatesRepoOutput,
    SuggestDirectionCostsRepoInput,
    SuggestDirectionCostsRepoOutput,
)
from src.shared_kernel.domain.abstract_repo import AbstractRepo


class DeliveryRatesForReadAbstractRepo(AbstractRepo):
    @abstractmethod
    async def get_delivery_rates(self, repo_input: GetDeliveryRatesRepoInput) -> GetDeliveryRatesRepoOutput: ...

    @abstractmethod
    async def get_delivery_rate(self, repo_input: GetDeliveryRateRepoInput) -> GetDeliveryRateRepoOutput: ...

    @abstractmethod
    async def suggest_direction_costs(
        self,
        repo_input: SuggestDirectionCostsRepoInput,
    ) -> SuggestDirectionCostsRepoOutput: ...
