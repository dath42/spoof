from abc import abstractmethod

from src.api.web.tariffication.application.repo_dto.delivery_rates import (
    GetDeliveryRatesRepoInput,
    GetDeliveryRatesRepoOutput,
)
from src.shared_kernel.domain.abstract_repo import AbstractRepo


class DeliveryRatesForReadAbstractRepo(AbstractRepo):
    @abstractmethod
    async def get_delivery_rates(self, repo_input: GetDeliveryRatesRepoInput) -> GetDeliveryRatesRepoOutput: ...
