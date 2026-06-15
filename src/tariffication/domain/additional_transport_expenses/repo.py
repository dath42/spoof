from abc import abstractmethod

from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.shared_kernel.domain.dto.repo_dto import ObjectsExistRepoOutput
from src.tariffication.domain.additional_transport_expenses.repo_dto import (
    CheckAdditionalTransportExpenseExistsRepoInput,
    CheckAdditionalTransportExpenseExistsRepoOutput,
    CreateAdditionalTransportExpenseRepoInput,
    CreateAdditionalTransportExpenseRepoOutput,
)


class AdditionalTransportExpensesAbstractRepo(AbstractRepo):
    """Абстрактный репозиторий Доп расходов на транспорт"""

    @abstractmethod
    async def create(
        self,
        input: CreateAdditionalTransportExpenseRepoInput,
    ) -> CreateAdditionalTransportExpenseRepoOutput:
        """Создание Доп расхода по транспорту"""

    @abstractmethod
    async def additional_transport_expense_exists_by_fields(
        self,
        input: CheckAdditionalTransportExpenseExistsRepoInput,
    ) -> CheckAdditionalTransportExpenseExistsRepoOutput:
        """Проверка существования Доп расхода по транспорту по набору полей"""

    @abstractmethod
    async def nomenclature_exists(self, id_: int) -> ObjectsExistRepoOutput:
        """Проверка существования Номенклатуры по ID"""

    @abstractmethod
    async def parent_exists(self, id_: int) -> ObjectsExistRepoOutput:
        """Проверка существования Папки Доп расходов по транспорту по ID"""
