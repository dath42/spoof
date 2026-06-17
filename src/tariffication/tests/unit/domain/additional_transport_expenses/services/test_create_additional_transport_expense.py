from __future__ import annotations

from collections.abc import Callable

import pytest

from src.shared_kernel.domain.exceptions import AlreadyExistsException, NotFoundException
from src.tariffication.domain.additional_transport_expenses.services.create.argument import (
    CreateAdditionalTransportExpenseArgument,
)
from src.tariffication.domain.additional_transport_expenses.services.create.domain_event import (
    AdditionalTransportExpenseCreatedDomainEvent,
)
from src.tariffication.domain.additional_transport_expenses.services.create.service import (
    CreateAdditionalTransportExpenseDomainService,
)
from src.tariffication.domain.enums import VehicleTypesEnum
from src.tariffication.tests.unit.domain.additional_transport_expenses.services.conftest import (
    TEST_NOMENCLATURE_ID,
    TEST_PARENT_ID,
)


class TestCreateAdditionalTransportExpenseDomainService:
    @pytest.fixture(autouse=True)
    def setup(self, create_additional_transport_expense_domain_service: CreateAdditionalTransportExpenseDomainService):
        self.service = create_additional_transport_expense_domain_service

    @pytest.mark.asyncio
    async def test_execute__valid_argument__passes_expected_dto_to_repo(
        self,
        additional_transport_expenses_in_memory_repo,
        create_additional_transport_expense_argument_factory: Callable[..., CreateAdditionalTransportExpenseArgument],
    ) -> None:
        # arrange
        argument = create_additional_transport_expense_argument_factory()

        # act
        await self.service.execute(argument)

        # assert
        assert len(additional_transport_expenses_in_memory_repo.created_objects) == 1
        repo_dto = additional_transport_expenses_in_memory_repo.created_objects[1]
        assert repo_dto.name == argument.name
        assert repo_dto.parent_id == argument.parent_id
        assert repo_dto.nomenclature_id == argument.nomenclature_id
        assert repo_dto.is_delivery_rate == argument.is_delivery_rate
        assert repo_dto.vehicle_type == argument.vehicle_type
        assert repo_dto.is_external == argument.is_external
        assert repo_dto.is_archived is False
        assert repo_dto.guid is not None

    @pytest.mark.asyncio
    async def test_execute__valid_argument__returns_domain_result_with_id_event_and_message(
        self,
        additional_transport_expenses_in_memory_repo,
        create_additional_transport_expense_argument_factory: Callable[..., CreateAdditionalTransportExpenseArgument],
    ) -> None:
        # arrange
        argument = create_additional_transport_expense_argument_factory()

        # act
        result = await self.service.execute(argument)

        # assert
        assert result.data.id == 1
        assert len(result.events) == 1
        assert isinstance(result.events[0], AdditionalTransportExpenseCreatedDomainEvent)
        assert result.message == f'Создан Доп расход по транспорту id={result.data.id}'
        assert len(additional_transport_expenses_in_memory_repo.created_objects) == 1

        repo_dto = additional_transport_expenses_in_memory_repo.created_objects[result.data.id]
        domain_event: AdditionalTransportExpenseCreatedDomainEvent = result.events[0]
        assert domain_event.id == result.data.id
        assert domain_event.created_at is not None
        assert domain_event.updated_at is not None
        assert domain_event.name == repo_dto.name
        assert domain_event.parent_id == repo_dto.parent_id
        assert domain_event.nomenclature_id == repo_dto.nomenclature_id
        assert domain_event.is_delivery_rate == repo_dto.is_delivery_rate
        assert domain_event.is_external == repo_dto.is_external
        assert domain_event.is_archived == repo_dto.is_archived
        assert domain_event.guid == repo_dto.guid
        assert domain_event.vehicle_type == repo_dto.vehicle_type

    @pytest.mark.asyncio
    async def test_execute__argument_with_parent_and_nomenclature__passes_expected_dto_to_repo(
        self,
        additional_transport_expenses_in_memory_repo,
        create_additional_transport_expense_argument_factory: Callable[..., CreateAdditionalTransportExpenseArgument],
    ) -> None:
        # arrange
        argument = create_additional_transport_expense_argument_factory(
            parent_id=TEST_PARENT_ID,
            nomenclature_id=TEST_NOMENCLATURE_ID,
            is_delivery_rate=False,
            is_external=True,
            is_archived=False,
            vehicle_type=VehicleTypesEnum.CARRIAGE,
        )

        # act
        result = await self.service.execute(argument)

        # assert
        repo_dto = additional_transport_expenses_in_memory_repo.created_objects[result.data.id]
        assert repo_dto.parent_id == TEST_PARENT_ID
        assert repo_dto.nomenclature_id == TEST_NOMENCLATURE_ID
        assert repo_dto.is_delivery_rate is False
        assert repo_dto.is_external is True
        assert repo_dto.is_archived is False
        assert repo_dto.vehicle_type == argument.vehicle_type

        domain_event: AdditionalTransportExpenseCreatedDomainEvent = result.events[0]
        assert domain_event.id == result.data.id
        assert domain_event.created_at is not None
        assert domain_event.updated_at is not None
        assert domain_event.name == repo_dto.name
        assert domain_event.parent_id == repo_dto.parent_id
        assert domain_event.nomenclature_id == repo_dto.nomenclature_id
        assert domain_event.is_delivery_rate == repo_dto.is_delivery_rate
        assert domain_event.is_external == repo_dto.is_external
        assert domain_event.is_archived == repo_dto.is_archived
        assert domain_event.guid == repo_dto.guid
        assert domain_event.vehicle_type == repo_dto.vehicle_type

    @pytest.mark.asyncio
    async def test_execute__duplicate_exists__raises_already_exists_exception(
        self,
        create_additional_transport_expense_domain_service_factory,
        create_additional_transport_expense_argument_factory: Callable[..., CreateAdditionalTransportExpenseArgument],
    ) -> None:
        # arrange
        service = create_additional_transport_expense_domain_service_factory(is_duplicate_exists=True)
        argument = create_additional_transport_expense_argument_factory()

        # act
        with pytest.raises(AlreadyExistsException) as exc_info:
            await service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Доп расход на транспорт с такими параметрами уже существует.'
        assert exc_info.value.code == 'ADDITIONAL_TRANSPORT_EXPENSE_NOT_EXIST'
        assert exc_info.value.details == {'existing_additional_transport_expense_id': None}
        assert len(service.repo.created_objects) == 0

    @pytest.mark.asyncio
    async def test_execute__parent_not_found__raises_not_found_exception(
        self,
        create_additional_transport_expense_domain_service_factory,
        create_additional_transport_expense_argument_factory: Callable[..., CreateAdditionalTransportExpenseArgument],
    ) -> None:
        # arrange
        service = create_additional_transport_expense_domain_service_factory(is_parent_exists=False)
        argument = create_additional_transport_expense_argument_factory(parent_id=TEST_PARENT_ID)

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Родительская папка не найдена.'
        assert exc_info.value.code == 'PARENT_EXISTS'
        assert exc_info.value.details == {'not_existing_parent_id': TEST_PARENT_ID}
        assert len(service.repo.created_objects) == 0

    @pytest.mark.asyncio
    async def test_execute__nomenclature_not_found__raises_not_found_exception(
        self,
        create_additional_transport_expense_domain_service_factory,
        create_additional_transport_expense_argument_factory: Callable[..., CreateAdditionalTransportExpenseArgument],
    ) -> None:
        # arrange
        service = create_additional_transport_expense_domain_service_factory(is_nomenclature_exists=False)
        argument = create_additional_transport_expense_argument_factory(nomenclature_id=TEST_NOMENCLATURE_ID)

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Номенклатура не найдена.'
        assert exc_info.value.code == 'NOMENCLATURE_EXISTS'
        assert exc_info.value.details == {'not_existing_nomenclature_id': TEST_NOMENCLATURE_ID}
        assert len(service.repo.created_objects) == 0
