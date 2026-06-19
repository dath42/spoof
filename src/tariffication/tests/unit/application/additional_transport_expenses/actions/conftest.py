from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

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
from src.tariffication.application.additional_transport_expenses.actions.create_parent.action import (
    CreateAdditionalTransportExpenseParentAction,
)
from src.tariffication.application.additional_transport_expenses.actions.create_parent.command import (
    CreateAdditionalTransportExpenseParentCommand,
)
from src.tariffication.application.additional_transport_expenses.actions.create_parent.config import (
    CreateAdditionalTransportExpenseParentConfig,
)
from src.tariffication.application.additional_transport_expenses.actions.update.action import (
    UpdateAdditionalTransportExpenseAction,
)
from src.tariffication.application.additional_transport_expenses.actions.update.command import (
    UpdateAdditionalTransportExpenseCommand,
)
from src.tariffication.application.additional_transport_expenses.actions.update_parent.action import (
    UpdateAdditionalTransportExpenseParentAction,
)
from src.tariffication.application.additional_transport_expenses.actions.update_parent.command import (
    UpdateAdditionalTransportExpenseParentCommand,
)
from src.tariffication.application.additional_transport_expenses.actions.update_parent.config import (
    UpdateAdditionalTransportExpenseParentConfig,
)
from src.tariffication.application.config import TarifficationApplicationConfig
from src.tariffication.domain.additional_transport_expenses.repo_dto import (
    CreateAdditionalTransportExpenseParentRepoOutput,
    CreateAdditionalTransportExpenseRepoInput,
)
from src.tariffication.domain.additional_transport_expenses.services.create.service import (
    CreateAdditionalTransportExpenseDomainService,
)
from src.tariffication.domain.additional_transport_expenses.services.create_parent.service import (
    CreateAdditionalTransportExpenseParentDomainService,
)
from src.tariffication.domain.additional_transport_expenses.services.update.service import (
    UpdateAdditionalTransportExpenseDomainService,
)
from src.tariffication.domain.additional_transport_expenses.services.update_parent.service import (
    UpdateAdditionalTransportExpenseParentDomainService,
)
from src.tariffication.domain.enums import VehicleTypesEnum


TEST_NAME = 'Доп расход на транспорт'
TEST_PARENT_NAME = 'Папка доп расходов'
TEST_NEW_PARENT_NAME = 'Новая родительская папка'
TEST_PARENT_ID = 10
TEST_UPDATING_PARENT_ID = 1
TEST_CHILD_PARENT_ID = 21
TEST_GRANDCHILD_PARENT_ID = 31
TEST_NOMENCLATURE_ID = 20
MAX_NESTED_DEPTH = 3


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
def tariffication_application_config() -> TarifficationApplicationConfig:
    return TarifficationApplicationConfig(max_nesting_depth=MAX_NESTED_DEPTH)


@pytest.fixture
def create_additional_transport_expense_parent_domain_service(
    additional_transport_expenses_in_memory_repo: AdditionalTransportExpensesInMemoryRepo,
) -> CreateAdditionalTransportExpenseParentDomainService:
    return CreateAdditionalTransportExpenseParentDomainService(repo=additional_transport_expenses_in_memory_repo)


@pytest.fixture
def create_additional_transport_expense_parent_action(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    in_memory_outbox: InMemoryOutbox,
    create_additional_transport_expense_parent_domain_service: CreateAdditionalTransportExpenseParentDomainService,
    tariffication_application_config: TarifficationApplicationConfig,
) -> CreateAdditionalTransportExpenseParentAction:
    return CreateAdditionalTransportExpenseParentAction(
        uow=in_memory_uow,
        logger=stub_logger,
        outbox=in_memory_outbox,
        domain_service=create_additional_transport_expense_parent_domain_service,
        config=CreateAdditionalTransportExpenseParentConfig(
            max_nesting_depth=tariffication_application_config.max_nesting_depth,
        ),
    )


@pytest.fixture
def create_additional_transport_expense_parent_action_factory(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    in_memory_outbox: InMemoryOutbox,
    tariffication_application_config: TarifficationApplicationConfig,
):
    def _factory(
        *,
        is_parent_exists: bool = True,
        parent_nested_depth: int = 1,
    ) -> CreateAdditionalTransportExpenseParentAction:
        repo = AdditionalTransportExpensesInMemoryRepo()
        repo._is_parent_exists = is_parent_exists
        if is_parent_exists:
            now = datetime.now(UTC)
            repo.created_parents[TEST_PARENT_ID] = CreateAdditionalTransportExpenseParentRepoOutput(
                id=TEST_PARENT_ID,
                name=TEST_PARENT_NAME,
                guid=uuid4(),
                parent_id=None,
                nested_depth=parent_nested_depth,
                created_at=now,
                updated_at=now,
            )
        return CreateAdditionalTransportExpenseParentAction(
            uow=in_memory_uow,
            logger=stub_logger,
            outbox=in_memory_outbox,
            domain_service=CreateAdditionalTransportExpenseParentDomainService(repo=repo),
            config=CreateAdditionalTransportExpenseParentConfig(
                max_nesting_depth=tariffication_application_config.max_nesting_depth,
            ),
        )

    return _factory


@pytest.fixture
def create_additional_transport_expense_parent_command() -> CreateAdditionalTransportExpenseParentCommand:
    return CreateAdditionalTransportExpenseParentCommand(
        name=TEST_PARENT_NAME,
        guid=None,
        parent_id=None,
    )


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
def update_additional_transport_expense_action_factory(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    in_memory_outbox: InMemoryOutbox,
):
    def _factory(
        *,
        is_duplicate_exists: bool = False,
        is_parent_exists: bool = True,
        is_nomenclature_exists: bool = True,
    ) -> UpdateAdditionalTransportExpenseAction:
        repo = AdditionalTransportExpensesInMemoryRepo()
        repo._is_duplicate_exists = is_duplicate_exists
        repo._is_parent_exists = is_parent_exists
        repo._is_nomenclature_exists = is_nomenclature_exists

        return UpdateAdditionalTransportExpenseAction(
            uow=in_memory_uow,
            logger=stub_logger,
            outbox=in_memory_outbox,
            domain_service=UpdateAdditionalTransportExpenseDomainService(repo=repo),
        )

    return _factory


@pytest.fixture
def update_additional_transport_expense_command_factory():
    def _factory(id_: int) -> UpdateAdditionalTransportExpenseCommand:
        return UpdateAdditionalTransportExpenseCommand(
            id=id_,
            name='Обновленный доп расход',
            parent_id=None,
            nomenclature_id=None,
            is_delivery_rate=True,
            is_archived=False,
            vehicle_type=VehicleTypesEnum.AUTO,
        )

    return _factory


@pytest.fixture
def add_parent_to_in_memory_repo():
    def _factory(
        *,
        repo: AdditionalTransportExpensesInMemoryRepo,
        id_: int,
        name: str = TEST_PARENT_NAME,
        guid: UUID | None = None,
        parent_id: int | None = None,
        nested_depth: int = 0,
    ) -> int:
        now = datetime.now(UTC)
        repo.created_parents[id_] = CreateAdditionalTransportExpenseParentRepoOutput(
            id=id_,
            name=name,
            guid=guid or uuid4(),
            parent_id=parent_id,
            nested_depth=nested_depth,
            created_at=now,
            updated_at=now,
        )
        return id_

    return _factory


@pytest.fixture
def update_additional_transport_expense_parent_domain_service(
    additional_transport_expenses_in_memory_repo: AdditionalTransportExpensesInMemoryRepo,
) -> UpdateAdditionalTransportExpenseParentDomainService:
    return UpdateAdditionalTransportExpenseParentDomainService(repo=additional_transport_expenses_in_memory_repo)


@pytest.fixture
def update_additional_transport_expense_parent_action(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    in_memory_outbox: InMemoryOutbox,
    update_additional_transport_expense_parent_domain_service: UpdateAdditionalTransportExpenseParentDomainService,
    tariffication_application_config: TarifficationApplicationConfig,
) -> UpdateAdditionalTransportExpenseParentAction:
    return UpdateAdditionalTransportExpenseParentAction(
        uow=in_memory_uow,
        logger=stub_logger,
        outbox=in_memory_outbox,
        domain_service=update_additional_transport_expense_parent_domain_service,
        config=UpdateAdditionalTransportExpenseParentConfig(
            max_nesting_depth=tariffication_application_config.max_nesting_depth,
        ),
    )


@pytest.fixture
def update_additional_transport_expense_parent_command_factory():
    def _factory(
        *,
        id_: int = TEST_UPDATING_PARENT_ID,
        name: str = 'Обновлённая папка',
        parent_id: int | None = None,
    ) -> UpdateAdditionalTransportExpenseParentCommand:
        return UpdateAdditionalTransportExpenseParentCommand(
            id=id_,
            name=name,
            parent_id=parent_id,
        )

    return _factory
