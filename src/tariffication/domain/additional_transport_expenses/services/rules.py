from typing import Any

from src.shared_kernel.domain.abstract_rules import AbstractDomainServiceRule
from src.shared_kernel.domain.exceptions import AlreadyExistsException, InvalidDataException, NotFoundException
from src.tariffication.domain.additional_transport_expenses.repo import AdditionalTransportExpensesAbstractRepo
from src.tariffication.domain.additional_transport_expenses.repo_dto import (
    CheckAdditionalTransportExpenseExistsRepoInput,
)
from src.tariffication.domain.additional_transport_expenses.services.create.argument import (
    CreateAdditionalTransportExpenseArgument,
)
from src.tariffication.domain.additional_transport_expenses.services.update.argument import (
    UpdateAdditionalTransportExpenseArgument,
)


class AdditionalTransportExpenseNotExist(AbstractDomainServiceRule):
    exception_class = AlreadyExistsException
    exception_code = 'ADDITIONAL_TRANSPORT_EXPENSE_NOT_EXIST'
    message = 'Доп расход на транспорт с такими параметрами уже существует.'

    def __init__(
        self,
        argument: CreateAdditionalTransportExpenseArgument | UpdateAdditionalTransportExpenseArgument,
        repo: AdditionalTransportExpensesAbstractRepo,
    ):
        self.domain_arg = argument
        self.repo = repo
        self._existing_id: int | None = None

    @property
    def details(self) -> dict[str, Any]:
        return {'existing_additional_transport_expense_id': self._existing_id}

    async def is_broken(self) -> bool:
        exclude_id: int | None = None
        if isinstance(self.domain_arg, UpdateAdditionalTransportExpenseArgument):
            exclude_id = self.domain_arg.id

        result = await self.repo.additional_transport_expense_exists_by_fields(
            input=CheckAdditionalTransportExpenseExistsRepoInput(
                name=self.domain_arg.name,
                parent_id=self.domain_arg.parent_id,
                nomenclature_id=self.domain_arg.nomenclature_id,
                is_delivery_rate=self.domain_arg.is_delivery_rate,
                vehicle_type=self.domain_arg.vehicle_type,
                exclude_id=exclude_id,
            ),
        )
        self._existing_id = result.present_ids[0] if result.present_ids else None
        return result.is_exist


class AdditionalTransportExpenseExists(AbstractDomainServiceRule):
    exception_class = NotFoundException
    exception_code = 'ADDITIONAL_TRANSPORT_EXPENSE_EXISTS'
    message = 'Доп расход на транспорт не найден.'

    def __init__(self, id_: int, repo: AdditionalTransportExpensesAbstractRepo):
        self.id_ = id_
        self.repo = repo

    @property
    def details(self) -> dict[str, Any]:
        return {'not_existing_additional_transport_expense_id': self.id_}

    async def is_broken(self) -> bool:
        result = await self.repo.additional_transport_expense_exists_by_id(self.id_)
        return not result.is_exist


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


class ParentNestedDepthNotExceeded(AbstractDomainServiceRule):
    exception_class = InvalidDataException
    exception_code = 'PARENT_NESTED_DEPTH_NOT_EXCEEDED'
    message = 'Вложенность папки превышает допустимое значение.'

    def __init__(self, parent_nested_depth: int, max_nested_depth: int):
        self.parent_nested_depth = parent_nested_depth
        self.max_nested_depth = max_nested_depth

    @property
    def details(self) -> dict[str, Any]:
        return {
            'parent_nested_depth': self.parent_nested_depth,
            'max_nested_depth': self.max_nested_depth,
        }

    async def is_broken(self) -> bool:
        return self.parent_nested_depth > self.max_nested_depth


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
