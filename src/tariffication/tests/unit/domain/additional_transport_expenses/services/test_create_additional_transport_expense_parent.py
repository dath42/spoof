from __future__ import annotations

import pytest

from src.shared_kernel.domain.exceptions import InvalidDataException, NotFoundException
from src.tariffication.domain.additional_transport_expenses.services.create_parent.domain_event import (
    AdditionalTransportExpenseParentCreatedDomainEvent,
)
from src.tariffication.tests.unit.domain.additional_transport_expenses.services.conftest import (
    MAX_NESTED_DEPTH,
    TEST_PARENT_ID,
)


class TestCreateAdditionalTransportExpenseParentDomainService:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        create_additional_transport_expense_parent_domain_service,
    ):
        self.service = create_additional_transport_expense_parent_domain_service

    @pytest.mark.asyncio
    async def test_execute__valid_argument_without_parent__passes_expected_dto_to_repo(
        self,
        additional_transport_expenses_in_memory_repo,
        create_additional_transport_expense_parent_argument_factory,
    ) -> None:
        # arrange
        argument = create_additional_transport_expense_parent_argument_factory()

        # act
        await self.service.execute(argument)

        # assert
        assert len(additional_transport_expenses_in_memory_repo.created_parents) == 1
        repo_dto = additional_transport_expenses_in_memory_repo.created_parents[1]
        assert repo_dto.name == argument.name
        assert repo_dto.guid == argument.guid
        assert repo_dto.parent_id is None
        assert repo_dto.nested_depth == 0

    @pytest.mark.asyncio
    async def test_execute__valid_argument__returns_domain_result_with_id_event_and_message(
        self,
        additional_transport_expenses_in_memory_repo,
        create_additional_transport_expense_parent_argument_factory,
    ) -> None:
        # arrange
        argument = create_additional_transport_expense_parent_argument_factory()

        # act
        result = await self.service.execute(argument)

        # assert
        assert result.data.id == 1
        assert len(result.events) == 1
        assert isinstance(result.events[0], AdditionalTransportExpenseParentCreatedDomainEvent)
        assert result.message == f'Создана папка для Доп расходов по транспорту id={result.data.id}'
        assert len(additional_transport_expenses_in_memory_repo.created_parents) == 1

        repo_dto = additional_transport_expenses_in_memory_repo.created_parents[result.data.id]
        domain_event: AdditionalTransportExpenseParentCreatedDomainEvent = result.events[0]
        assert domain_event.id == result.data.id
        assert domain_event.created_at is not None
        assert domain_event.updated_at is not None
        assert domain_event.name == repo_dto.name
        assert domain_event.guid == repo_dto.guid
        assert domain_event.parent_id == repo_dto.parent_id
        assert domain_event.nested_depth == repo_dto.nested_depth

    @pytest.mark.asyncio
    async def test_execute__argument_with_parent__passes_expected_nested_depth_to_repo(
        self,
        create_additional_transport_expense_parent_domain_service_factory,
        create_additional_transport_expense_parent_argument_factory,
    ) -> None:
        # arrange
        service = create_additional_transport_expense_parent_domain_service_factory(parent_nested_depth=2)
        argument = create_additional_transport_expense_parent_argument_factory(parent_id=TEST_PARENT_ID)

        # act
        result = await service.execute(argument)

        # assert
        repo_dto = service.repo.created_parents[result.data.id]
        assert repo_dto.parent_id == TEST_PARENT_ID
        assert repo_dto.nested_depth == 3

        domain_event: AdditionalTransportExpenseParentCreatedDomainEvent = result.events[0]
        assert domain_event.parent_id == TEST_PARENT_ID
        assert domain_event.nested_depth == 3

    @pytest.mark.asyncio
    async def test_execute__parent_not_found__raises_not_found_exception(
        self,
        create_additional_transport_expense_parent_domain_service_factory,
        create_additional_transport_expense_parent_argument_factory,
    ) -> None:
        # arrange
        service = create_additional_transport_expense_parent_domain_service_factory(is_parent_exists=False)
        argument = create_additional_transport_expense_parent_argument_factory(parent_id=TEST_PARENT_ID)

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Родительская папка не найдена.'
        assert exc_info.value.code == 'PARENT_EXISTS'
        assert exc_info.value.details == {'not_existing_parent_id': TEST_PARENT_ID}
        assert len(service.repo.created_parents) == 0

    @pytest.mark.asyncio
    async def test_execute__nested_depth_exceeded__raises_invalid_data_exception(
        self,
        create_additional_transport_expense_parent_domain_service_factory,
        create_additional_transport_expense_parent_argument_factory,
    ) -> None:
        # arrange
        service = create_additional_transport_expense_parent_domain_service_factory(
            parent_nested_depth=MAX_NESTED_DEPTH,
        )
        argument = create_additional_transport_expense_parent_argument_factory(parent_id=TEST_PARENT_ID)

        # act
        with pytest.raises(InvalidDataException) as exc_info:
            await service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Вложенность папки превышает допустимое значение.'
        assert exc_info.value.code == 'PARENT_NESTED_DEPTH_NOT_EXCEEDED'
        assert exc_info.value.details == {
            'parent_nested_depth': MAX_NESTED_DEPTH + 1,
            'max_nested_depth': MAX_NESTED_DEPTH,
        }
        assert service.repo.created_parents.keys() == {TEST_PARENT_ID}
