from __future__ import annotations

from uuid import UUID, uuid4

import pytest

from src.tariffication.adapters.repositories.additional_transport_expenses_repo import (
    AdditionalTransportExpensesInMemoryRepo,
)
from src.tariffication.domain.additional_transport_expenses.repo_dto import CreateAdditionalTransportExpenseRepoInput
from src.tariffication.domain.additional_transport_expenses.services.create.argument import (
    CreateAdditionalTransportExpenseArgument,
)
from src.tariffication.domain.additional_transport_expenses.services.create.service import (
    CreateAdditionalTransportExpenseDomainService,
)
from src.tariffication.domain.additional_transport_expenses.services.update.argument import (
    UpdateAdditionalTransportExpenseArgument,
)
from src.tariffication.domain.additional_transport_expenses.services.update.service import (
    UpdateAdditionalTransportExpenseDomainService,
)
from src.tariffication.domain.enums import VehicleTypesEnum


TEST_NAME = 'Доп расход на транспорт'
TEST_PARENT_ID = 10
TEST_NOMENCLATURE_ID = 20


@pytest.fixture
def additional_transport_expenses_in_memory_repo() -> AdditionalTransportExpensesInMemoryRepo:
    return AdditionalTransportExpensesInMemoryRepo()


@pytest.fixture
def create_additional_transport_expense_domain_service(
    additional_transport_expenses_in_memory_repo: AdditionalTransportExpensesInMemoryRepo,
) -> CreateAdditionalTransportExpenseDomainService:
    return CreateAdditionalTransportExpenseDomainService(repo=additional_transport_expenses_in_memory_repo)


@pytest.fixture
def create_additional_transport_expense_domain_service_factory():
    def _factory(
        *,
        is_duplicate_exists: bool = False,
        is_parent_exists: bool = True,
        is_nomenclature_exists: bool = True,
    ) -> CreateAdditionalTransportExpenseDomainService:
        repo = AdditionalTransportExpensesInMemoryRepo()
        repo._is_duplicate_exists = is_duplicate_exists
        repo._is_parent_exists = is_parent_exists
        repo._is_nomenclature_exists = is_nomenclature_exists
        return CreateAdditionalTransportExpenseDomainService(repo=repo)

    return _factory


@pytest.fixture
def create_additional_transport_expense_argument_factory():
    def _factory(
        *,
        name: str = TEST_NAME,
        parent_id: int | None = None,
        nomenclature_id: int | None = None,
        is_delivery_rate: bool | None = True,
        is_external: bool = False,
        is_archived: bool | None = None,
        guid: UUID | None = None,
        vehicle_type: VehicleTypesEnum = VehicleTypesEnum.AUTO,
    ) -> CreateAdditionalTransportExpenseArgument:
        return CreateAdditionalTransportExpenseArgument(
            name=name,
            parent_id=parent_id,
            nomenclature_id=nomenclature_id,
            is_delivery_rate=is_delivery_rate,
            is_external=is_external,
            is_archived=is_archived,
            guid=guid,
            vehicle_type=vehicle_type,
        )

    return _factory


@pytest.fixture
def add_additional_transport_expense_to_in_memory_repo():
    def _factory(
        *,
        repo: AdditionalTransportExpensesInMemoryRepo,
        name: str = TEST_NAME,
        parent_id: int | None = None,
        nomenclature_id: int | None = None,
        is_delivery_rate: bool | None = True,
        is_external: bool = False,
        is_archived: bool = False,
        guid: UUID | None = None,
        vehicle_type: VehicleTypesEnum = VehicleTypesEnum.AUTO,
    ) -> int:
        id_ = uuid4().int
        repo.created_objects[id_] = CreateAdditionalTransportExpenseRepoInput(
            name=name,
            parent_id=parent_id,
            nomenclature_id=nomenclature_id,
            is_delivery_rate=is_delivery_rate,
            is_external=is_external,
            is_archived=is_archived,
            guid=guid or uuid4(),
            vehicle_type=vehicle_type,
        )
        return id_

    return _factory


@pytest.fixture
def update_additional_transport_expense_domain_service(
    additional_transport_expenses_in_memory_repo: AdditionalTransportExpensesInMemoryRepo,
) -> UpdateAdditionalTransportExpenseDomainService:
    return UpdateAdditionalTransportExpenseDomainService(repo=additional_transport_expenses_in_memory_repo)


@pytest.fixture
def update_additional_transport_expense_domain_service_factory():
    def _factory(
        *,
        is_duplicate_exists: bool = False,
        is_parent_exists: bool = True,
        is_nomenclature_exists: bool = True,
    ) -> UpdateAdditionalTransportExpenseDomainService:
        repo = AdditionalTransportExpensesInMemoryRepo()
        repo._is_duplicate_exists = is_duplicate_exists
        repo._is_parent_exists = is_parent_exists
        repo._is_nomenclature_exists = is_nomenclature_exists
        return UpdateAdditionalTransportExpenseDomainService(repo=repo)

    return _factory


@pytest.fixture
def update_additional_transport_expense_argument_factory():
    def _factory(
        *,
        id_: int,
        name: str = TEST_NAME,
        parent_id: int | None = None,
        nomenclature_id: int | None = None,
        is_delivery_rate: bool | None = True,
        is_archived: bool = False,
        vehicle_type: VehicleTypesEnum = VehicleTypesEnum.AUTO,
    ) -> UpdateAdditionalTransportExpenseArgument:
        return UpdateAdditionalTransportExpenseArgument(
            id=id_,
            name=name,
            parent_id=parent_id,
            nomenclature_id=nomenclature_id,
            is_delivery_rate=is_delivery_rate,
            is_archived=is_archived,
            vehicle_type=vehicle_type,
        )

    return _factory
