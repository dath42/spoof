from typing import Any

from src.shared_kernel.domain.abstract_rules import AbstractDomainServiceRule
from src.shared_kernel.domain.exceptions import AlreadyExistsException, NotFoundException
from src.tariffication.domain.additional_transport_expenses.repo import AdditionalTransportExpensesAbstractRepo
from src.tariffication.domain.additional_transport_expenses.repo_dto import (
    CheckAdditionalTransportExpenseExistsRepoInput,
)
from src.tariffication.domain.additional_transport_expenses.services.create.argument import (
    CreateAdditionalTransportExpenseArgument,
)


class AdditionalTransportExpenseNotExist(AbstractDomainServiceRule):
    exception_class = AlreadyExistsException
    exception_code = 'ADDITIONAL_TRANSPORT_EXPENSE_NOT_EXIST'
    message = 'Доп расход на транспорт с такими параметрами уже существует.'

    def __init__(
        self,
        argument: CreateAdditionalTransportExpenseArgument,
        repo: AdditionalTransportExpensesAbstractRepo,
    ):
        self.domain_arg = argument
        self.repo = repo
        self._existing_id: int | None = None

    @property
    def details(self) -> dict[str, Any]:
        return {'existing_additional_transport_expense_id': self._existing_id}

    async def is_broken(self) -> bool:
        result = await self.repo.additional_transport_expense_exists_by_fields(
            input=CheckAdditionalTransportExpenseExistsRepoInput(
                name=self.domain_arg.name,
                parent_id=self.domain_arg.parent_id,
                nomenclature_id=self.domain_arg.nomenclature_id,
                is_delivery_rate=self.domain_arg.is_delivery_rate,
                vehicle_type=self.domain_arg.vehicle_type,
            ),
        )
        self._existing_id = result.present_ids[0] if result.present_ids else None
        return result.is_exist


class ParentExists(AbstractDomainServiceRule):
    exception_class = NotFoundException
    exception_code = 'PARENT_EXISTS'
    message = 'Родительская папка не найдена.'

    def __init__(self, id_: int, repo: AdditionalTransportExpensesAbstractRepo):
        self.id_ = id_
        self.repo = repo

    @property
    def details(self) -> dict[str, Any]:
        return {'not_existing_parent_id': self.id_}

    async def is_broken(self) -> bool:
        result = await self.repo.parent_exists(self.id_)
        return not result.is_exist


class NomenclatureExists(AbstractDomainServiceRule):
    exception_class = NotFoundException
    exception_code = 'NOMENCLATURE_EXISTS'
    message = 'Номенклатура не найдена.'

    def __init__(self, id_: int, repo: AdditionalTransportExpensesAbstractRepo):
        self.id_ = id_
        self.repo = repo

    @property
    def details(self) -> dict[str, Any]:
        return {'not_existing_nomenclature_id': self.id_}

    async def is_broken(self) -> bool:
        result = await self.repo.nomenclature_exists(self.id_)
        return not result.is_exist
