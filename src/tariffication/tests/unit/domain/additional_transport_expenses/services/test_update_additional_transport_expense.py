from __future__ import annotations

import pytest

from src.shared_kernel.domain.exceptions import AlreadyExistsException, NotFoundException
from src.tariffication.domain.additional_transport_expenses.services.update.domain_event import (
    AdditionalTransportExpenseUpdatedDomainEvent,
)
from src.tariffication.domain.additional_transport_expenses.services.update.service import (
    UpdateAdditionalTransportExpenseDomainService,
)
from src.tariffication.domain.enums import VehicleTypesEnum
from src.tariffication.tests.unit.domain.additional_transport_expenses.services.conftest import (
    TEST_NOMENCLATURE_ID,
    TEST_PARENT_ID,
)


class TestUpdateAdditionalTransportExpenseDomainService:
    @pytest.fixture(autouse=True)
    def setup(self, update_additional_transport_expense_domain_service: UpdateAdditionalTransportExpenseDomainService):
        self.service = update_additional_transport_expense_domain_service

    @pytest.mark.asyncio
    async def test_execute__valid_argument__passes_expected_dto_to_repo(
        self,
        additional_transport_expenses_in_memory_repo,
        update_additional_transport_expense_argument_factory,
        add_additional_transport_expense_to_in_memory_repo,
    ) -> None:
        # arrange
        expense_id = add_additional_transport_expense_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
        )
        argument = update_additional_transport_expense_argument_factory(id_=expense_id, name='Обновленный доп расход')

        # act
        await self.service.execute(argument)

        # assert
        assert len(additional_transport_expenses_in_memory_repo.updated_objects) == 1
        repo_dto = additional_transport_expenses_in_memory_repo.updated_objects[expense_id]
        assert repo_dto.id == argument.id
        assert repo_dto.name == argument.name
        assert repo_dto.parent_id == argument.parent_id
        assert repo_dto.nomenclature_id == argument.nomenclature_id
        assert repo_dto.is_delivery_rate == argument.is_delivery_rate
        assert repo_dto.vehicle_type == argument.vehicle_type
        assert repo_dto.is_archived == argument.is_archived

    @pytest.mark.asyncio
    async def test_execute__valid_argument__returns_domain_result_with_event_and_message(
        self,
        additional_transport_expenses_in_memory_repo,
        update_additional_transport_expense_argument_factory,
        add_additional_transport_expense_to_in_memory_repo,
    ) -> None:
        # arrange
        expense_id = add_additional_transport_expense_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
        )
        argument = update_additional_transport_expense_argument_factory(id_=expense_id, name='Обновленный доп расход')

        # act
        result = await self.service.execute(argument)

        # assert
        assert result.data is None
        assert len(result.events) == 1
        assert isinstance(result.events[0], AdditionalTransportExpenseUpdatedDomainEvent)
        assert result.message == f'Обновлен Доп расход по транспорту id={expense_id}'

        repo_dto = additional_transport_expenses_in_memory_repo.updated_objects[expense_id]
        created_dto = additional_transport_expenses_in_memory_repo.created_objects[expense_id]
        domain_event: AdditionalTransportExpenseUpdatedDomainEvent = result.events[0]
        assert domain_event.id == expense_id
        assert domain_event.created_at is not None
        assert domain_event.updated_at is not None
        assert domain_event.name == repo_dto.name
        assert domain_event.parent_id == repo_dto.parent_id
        assert domain_event.nomenclature_id == repo_dto.nomenclature_id
        assert domain_event.is_delivery_rate == repo_dto.is_delivery_rate
        assert domain_event.is_external == created_dto.is_external
        assert domain_event.is_archived == repo_dto.is_archived
        assert domain_event.guid == created_dto.guid
        assert domain_event.vehicle_type == repo_dto.vehicle_type

    @pytest.mark.asyncio
    async def test_execute__argument_with_parent_and_nomenclature__passes_expected_dto_to_repo(
        self,
        additional_transport_expenses_in_memory_repo,
        update_additional_transport_expense_argument_factory,
        add_additional_transport_expense_to_in_memory_repo,
    ) -> None:
        # arrange
        expense_id = add_additional_transport_expense_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
        )
        argument = update_additional_transport_expense_argument_factory(
            id_=expense_id,
            name='Обновленный доп расход',
            parent_id=TEST_PARENT_ID,
            nomenclature_id=TEST_NOMENCLATURE_ID,
            is_delivery_rate=False,
            is_archived=True,
            vehicle_type=VehicleTypesEnum.CARRIAGE,
        )

        # act
        result = await self.service.execute(argument)

        # assert
        repo_dto = additional_transport_expenses_in_memory_repo.updated_objects[expense_id]
        created_dto = additional_transport_expenses_in_memory_repo.created_objects[expense_id]
        assert repo_dto.parent_id == TEST_PARENT_ID
        assert repo_dto.nomenclature_id == TEST_NOMENCLATURE_ID
        assert repo_dto.is_delivery_rate is False
        assert repo_dto.is_archived is True
        assert repo_dto.vehicle_type == argument.vehicle_type

        domain_event: AdditionalTransportExpenseUpdatedDomainEvent = result.events[0]
        assert domain_event.id == expense_id
        assert domain_event.created_at is not None
        assert domain_event.updated_at is not None
        assert domain_event.name == repo_dto.name
        assert domain_event.parent_id == repo_dto.parent_id
        assert domain_event.nomenclature_id == repo_dto.nomenclature_id
        assert domain_event.is_delivery_rate == repo_dto.is_delivery_rate
        assert domain_event.is_external == created_dto.is_external
        assert domain_event.is_archived == repo_dto.is_archived
        assert domain_event.guid == created_dto.guid
        assert domain_event.vehicle_type == repo_dto.vehicle_type

    @pytest.mark.asyncio
    async def test_execute__expense_not_found__raises_not_found_exception(
        self,
        update_additional_transport_expense_argument_factory,
    ) -> None:
        # arrange
        argument = update_additional_transport_expense_argument_factory(id_=999)

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await self.service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Доп расход на транспорт не найден.'
        assert exc_info.value.code == 'ADDITIONAL_TRANSPORT_EXPENSE_EXISTS'
        assert exc_info.value.details == {'not_existing_additional_transport_expense_id': 999}
        assert len(self.service.repo.updated_objects) == 0

    @pytest.mark.asyncio
    async def test_execute__duplicate_exists__raises_already_exists_exception(
        self,
        additional_transport_expenses_in_memory_repo,
        update_additional_transport_expense_argument_factory,
        add_additional_transport_expense_to_in_memory_repo,
    ) -> None:
        # arrange
        expense_id = add_additional_transport_expense_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            name='Первый доп расход',
        )
        duplicate_expense_id = add_additional_transport_expense_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            name='Второй доп расход',
            is_delivery_rate=False,
            vehicle_type=VehicleTypesEnum.CARRIAGE,
        )
        argument = update_additional_transport_expense_argument_factory(
            id_=expense_id,
            name='Второй доп расход',
            is_delivery_rate=False,
            vehicle_type=VehicleTypesEnum.CARRIAGE,
        )

        # act
        with pytest.raises(AlreadyExistsException) as exc_info:
            await self.service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Доп расход на транспорт с такими параметрами уже существует.'
        assert exc_info.value.code == 'ADDITIONAL_TRANSPORT_EXPENSE_NOT_EXIST'
        assert exc_info.value.details == {'existing_additional_transport_expense_id': duplicate_expense_id}
        assert len(additional_transport_expenses_in_memory_repo.updated_objects) == 0

    @pytest.mark.asyncio
    async def test_execute__parent_not_found__raises_not_found_exception(
        self,
        additional_transport_expenses_in_memory_repo,
        update_additional_transport_expense_domain_service_factory,
        update_additional_transport_expense_argument_factory,
        add_additional_transport_expense_to_in_memory_repo,
    ) -> None:
        # arrange
        service = update_additional_transport_expense_domain_service_factory(is_parent_exists=False)
        expense_id = add_additional_transport_expense_to_in_memory_repo(repo=service.repo)
        argument = update_additional_transport_expense_argument_factory(id_=expense_id, parent_id=TEST_PARENT_ID)

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Родительская папка не найдена.'
        assert exc_info.value.code == 'PARENT_EXISTS'
        assert exc_info.value.details == {'not_existing_parent_id': TEST_PARENT_ID}
        assert len(service.repo.updated_objects) == 0

    @pytest.mark.asyncio
    async def test_execute__nomenclature_not_found__raises_not_found_exception(
        self,
        update_additional_transport_expense_domain_service_factory,
        update_additional_transport_expense_argument_factory,
        add_additional_transport_expense_to_in_memory_repo,
    ) -> None:
        # arrange
        service = update_additional_transport_expense_domain_service_factory(is_nomenclature_exists=False)
        expense_id = add_additional_transport_expense_to_in_memory_repo(repo=service.repo)
        argument = update_additional_transport_expense_argument_factory(
            id_=expense_id,
            nomenclature_id=TEST_NOMENCLATURE_ID,
        )

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Номенклатура не найдена.'
        assert exc_info.value.code == 'NOMENCLATURE_EXISTS'
        assert exc_info.value.details == {'not_existing_nomenclature_id': TEST_NOMENCLATURE_ID}
        assert len(service.repo.updated_objects) == 0
