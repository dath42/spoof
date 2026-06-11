from __future__ import annotations

import pytest

from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.adapters.outbox.outbox import InMemoryOutbox
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.enums import OutboxEventStatusesEnum
from src.tariffication.adapters.outbox.event_mapper import event_mapper
from src.tariffication.adapters.repositories.additional_transport_expenses_repo import (
    AdditionalTransportExpensesInMemoryRepo,
)
from src.tariffication.application.additional_transport_expenses.actions.create.action import (
    CreateAdditionalTransportExpenseAction,
)
from src.tariffication.application.additional_transport_expenses.actions.create.command import (
    CreateAdditionalTransportExpenseCommand,
)
from src.tariffication.domain.additional_transport_expenses.services.create.service import (
    CreateAdditionalTransportExpenseDomainService,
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
def in_memory_uow() -> AsyncInMemoryUnitOfWork:
    return AsyncInMemoryUnitOfWork()


@pytest.fixture
def stub_logger() -> StubLogger:
    return StubLogger()


@pytest.fixture
def in_memory_outbox(stub_logger: StubLogger) -> InMemoryOutbox:
    return InMemoryOutbox(
        event_mapper=event_mapper,
        logger=stub_logger,
        status_for_retrieval=OutboxEventStatusesEnum.NEW,
    )


@pytest.fixture
def create_additional_transport_expense_action(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    in_memory_outbox: InMemoryOutbox,
    create_additional_transport_expense_domain_service: CreateAdditionalTransportExpenseDomainService,
) -> CreateAdditionalTransportExpenseAction:
    return CreateAdditionalTransportExpenseAction(
        uow=in_memory_uow,
        logger=stub_logger,
        outbox=in_memory_outbox,
        domain_service=create_additional_transport_expense_domain_service,
    )


@pytest.fixture
def create_additional_transport_expense_action_factory(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    in_memory_outbox: InMemoryOutbox,
):
    def _factory(
        *,
        is_duplicate_exists: bool = False,
        is_parent_exists: bool = True,
        is_nomenclature_exists: bool = True,
    ) -> CreateAdditionalTransportExpenseAction:
        repo = AdditionalTransportExpensesInMemoryRepo()
        repo._is_duplicate_exists = is_duplicate_exists
        repo._is_parent_exists = is_parent_exists
        repo._is_nomenclature_exists = is_nomenclature_exists
        return CreateAdditionalTransportExpenseAction(
            uow=in_memory_uow,
            logger=stub_logger,
            outbox=in_memory_outbox,
            domain_service=CreateAdditionalTransportExpenseDomainService(repo=repo),
        )

    return _factory


@pytest.fixture
def create_additional_transport_expense_command() -> CreateAdditionalTransportExpenseCommand:
    return CreateAdditionalTransportExpenseCommand(
        name=TEST_NAME,
        parent_id=None,
        nomenclature_id=None,
        is_delivery_rate=True,
        is_external=False,
        is_archived=None,
        guid=None,
        vehicle_type=VehicleTypesEnum.AUTO,
    )
