from abc import abstractmethod

from src.api.web.tariffication.application.repo_dto.additional_transport_expenses import (
    GetAdditionalTransportExpensesParentsRepoOutput,
)
from src.shared_kernel.domain.abstract_repo import AbstractRepo


class AdditionalTransportExpensesForReadAbstractRepo(AbstractRepo):
    @abstractmethod
    async def get_additional_transport_expenses_parents(self) -> GetAdditionalTransportExpensesParentsRepoOutput:
        """Получение папочной структуры Доп транспортных расходов"""
