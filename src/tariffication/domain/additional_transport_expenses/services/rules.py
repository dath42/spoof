from typing import Any

from src.shared_kernel.domain.abstract_rules import AbstractDomainServiceRule
from src.shared_kernel.domain.exceptions import AlreadyExistsException, InvalidDataException, NotFoundException
from src.tariffication.domain.additional_transport_expenses.repo import AdditionalTransportExpensesAbstractRepo
from src.tariffication.domain.additional_transport_expenses.repo_dto import (
    CheckAdditionalTransportExpenseExistsRepoInput,
    ParentFlatChildUpdateRepoDTO,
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


class ParentsAllChildrenNestedDepthNotExceeded(AbstractDomainServiceRule):
    exception_class = InvalidDataException
    exception_code = 'PARENTS_ALL_CHILDREN_NESTED_DEPTH_NOT_EXCEEDED'
    message = 'Вложенность одной или нескольких дочерних папок превышает допустимое значение.'

    def __init__(self, children: tuple[ParentFlatChildUpdateRepoDTO, ...], max_nested_depth: int):
        self.children = children
        self.max_nested_depth = max_nested_depth
        self._problem_children: list[ParentFlatChildUpdateRepoDTO] = []

    @property
    def details(self) -> dict[str, Any]:
        return {
            'children_nested_depth': [
                {'parent_id': child.id, 'nested_depth': child.nested_depth} for child in self._problem_children
            ],
            'max_nested_depth': self.max_nested_depth,
        }

    async def is_broken(self) -> bool:
        for child in self.children:
            if child.nested_depth > self.max_nested_depth:
                self._problem_children.append(child)
        return bool(self._problem_children)


class ParentsParentNotEqualParent(AbstractDomainServiceRule):
    exception_class = InvalidDataException
    exception_code = 'PARENTS_PARENT_NOT_EQUAL_PARENT'
    message = 'Родительская папка не может быть текущей папкой'

    def __init__(self, parent_id: int, parent_parent_id: int):
        self.parent_id = parent_id
        self.parent_parent_id = parent_parent_id

    async def is_broken(self) -> bool:
        return self.parent_parent_id == self.parent_id


class ParentsParentNotInParentsChildren(AbstractDomainServiceRule):
    exception_class = InvalidDataException
    exception_code = 'PARENTS_PARENT_NOT_IN_PARENTS_CHILDREN'
    message = 'Родительская папка не может быть одной из дочерних папок текущей папки.'

    def __init__(self, parent_parent_id: int, children_ids: tuple[int, ...]):
        self.parent_parent_id = parent_parent_id
        self.children_ids = children_ids

    async def is_broken(self) -> bool:
        return self.parent_parent_id in self.children_ids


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
