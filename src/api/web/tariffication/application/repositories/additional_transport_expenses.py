from abc import abstractmethod

from src.api.web.tariffication.application.repo_dto.additional_transport_expenses import (
    GetAdditionalTransportExpenseRepoInput,
    GetAdditionalTransportExpenseRepoOutput,
    GetAdditionalTransportExpensesParentsRepoOutput,
    GetAdditionalTransportExpensesRepoInput,
    GetAdditionalTransportExpensesRepoOutput,
)
from src.shared_kernel.domain.abstract_repo import AbstractRepo


class AdditionalTransportExpensesForReadAbstractRepo(AbstractRepo):
    @abstractmethod
    async def get_additional_transport_expenses_parents(self) -> GetAdditionalTransportExpensesParentsRepoOutput:
        """Получение папочной структуры Доп транспортных расходов"""

    @abstractmethod
    async def get_additional_transport_expenses(
        self,
        *,
        input: GetAdditionalTransportExpensesRepoInput,
    ) -> GetAdditionalTransportExpensesRepoOutput:
        """Получение списка Доп транспортных расходов по фильтрам"""

    @abstractmethod
    async def get_additional_transport_expense(
        self,
        *,
        input: GetAdditionalTransportExpenseRepoInput,
    ) -> GetAdditionalTransportExpenseRepoOutput:
        """Получение детальной информации по Доп расходам на транспорт"""
