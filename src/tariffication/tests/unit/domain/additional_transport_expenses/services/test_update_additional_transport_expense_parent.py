from __future__ import annotations

from uuid import uuid4

import pytest

from src.shared_kernel.domain.exceptions import InvalidDataException, NotFoundException
from src.tariffication.domain.additional_transport_expenses.services.update_parent.domain_event import (
    AdditionalTransportExpenseParentUpdatedDomainEvent,
)
from src.tariffication.tests.unit.domain.additional_transport_expenses.services.conftest import (
    MAX_NESTED_DEPTH,
    TEST_CHILD_PARENT_ID,
    TEST_GRANDCHILD_PARENT_ID,
    TEST_NEW_PARENT_NAME,
    TEST_PARENT_ID,
    TEST_UPDATING_PARENT_ID,
)


class TestUpdateAdditionalTransportExpenseParentDomainService:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        update_additional_transport_expense_parent_domain_service,
    ):
        self.service = update_additional_transport_expense_parent_domain_service

    @pytest.mark.asyncio
    async def test_execute__valid_argument_without_parent_change__updates_parent_in_repo(
        self,
        additional_transport_expenses_in_memory_repo,
        add_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_argument_factory,
    ) -> None:
        # arrange
        parent_guid = uuid4()
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_UPDATING_PARENT_ID,
            guid=parent_guid,
            nested_depth=0,
        )
        argument = update_additional_transport_expense_parent_argument_factory(
            name='Обновлённое название',
            parent_id=None,
        )

        # act
        await self.service.execute(argument)

        # assert
        repo_dto = additional_transport_expenses_in_memory_repo.created_parents[TEST_UPDATING_PARENT_ID]
        assert repo_dto.name == argument.name
        assert repo_dto.guid == parent_guid
        assert repo_dto.parent_id is None
        assert repo_dto.nested_depth == 0

    @pytest.mark.asyncio
    async def test_execute__valid_argument__returns_domain_result_with_event_and_message(
        self,
        additional_transport_expenses_in_memory_repo,
        add_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_argument_factory,
    ) -> None:
        # arrange
        parent_guid = uuid4()
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_UPDATING_PARENT_ID,
            guid=parent_guid,
            nested_depth=0,
        )
        argument = update_additional_transport_expense_parent_argument_factory()

        # act
        result = await self.service.execute(argument)

        # assert
        assert result.data is None
        assert len(result.events) == 1
        assert isinstance(result.events[0], AdditionalTransportExpenseParentUpdatedDomainEvent)
        assert result.message == f'Обновлена папка для Доп расходов по транспорту id={TEST_UPDATING_PARENT_ID}'

        repo_dto = additional_transport_expenses_in_memory_repo.created_parents[TEST_UPDATING_PARENT_ID]
        domain_event: AdditionalTransportExpenseParentUpdatedDomainEvent = result.events[0]
        assert domain_event.id == TEST_UPDATING_PARENT_ID
        assert domain_event.name == repo_dto.name
        assert domain_event.guid == parent_guid
        assert domain_event.parent_id == repo_dto.parent_id
        assert domain_event.nested_depth == repo_dto.nested_depth
        assert domain_event.created_at == repo_dto.created_at
        assert domain_event.updated_at == repo_dto.updated_at

    @pytest.mark.asyncio
    async def test_execute__valid_argument_with_new_parent__updates_parent_and_children_in_repo(
        self,
        additional_transport_expenses_in_memory_repo,
        add_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_argument_factory,
    ) -> None:
        # arrange
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_UPDATING_PARENT_ID,
            nested_depth=0,
        )
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_PARENT_ID,
            name=TEST_NEW_PARENT_NAME,
            nested_depth=1,
        )
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_CHILD_PARENT_ID,
            name='Дочерняя папка',
            parent_id=TEST_UPDATING_PARENT_ID,
            nested_depth=1,
        )
        argument = update_additional_transport_expense_parent_argument_factory(
            parent_id=TEST_PARENT_ID,
        )

        # act
        await self.service.execute(argument)

        # assert
        updated_parent = additional_transport_expenses_in_memory_repo.created_parents[TEST_UPDATING_PARENT_ID]
        updated_child = additional_transport_expenses_in_memory_repo.created_parents[TEST_CHILD_PARENT_ID]
        assert updated_parent.name == argument.name
        assert updated_parent.parent_id == TEST_PARENT_ID
        assert updated_parent.nested_depth == 2
        assert updated_child.nested_depth == 3

    @pytest.mark.asyncio
    async def test_execute__updating_parent_not_found__raises_not_found_exception(
        self,
        update_additional_transport_expense_parent_argument_factory,
    ) -> None:
        # arrange
        argument = update_additional_transport_expense_parent_argument_factory()

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await self.service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Родительская папка не найдена.'
        assert exc_info.value.code == 'PARENT_EXISTS'
        assert exc_info.value.details == {'not_existing_parent_id': TEST_UPDATING_PARENT_ID}

    @pytest.mark.asyncio
    async def test_execute__new_parent_not_found__raises_not_found_exception(
        self,
        additional_transport_expenses_in_memory_repo,
        add_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_argument_factory,
    ) -> None:
        # arrange
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_UPDATING_PARENT_ID,
            nested_depth=0,
        )
        argument = update_additional_transport_expense_parent_argument_factory(
            parent_id=TEST_PARENT_ID,
        )

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await self.service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Родительская папка не найдена.'
        assert exc_info.value.code == 'PARENT_EXISTS'
        assert exc_info.value.details == {'not_existing_parent_id': TEST_PARENT_ID}

    @pytest.mark.asyncio
    async def test_execute__new_parent_equals_updating_parent__raises_invalid_data_exception(
        self,
        additional_transport_expenses_in_memory_repo,
        add_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_argument_factory,
    ) -> None:
        # arrange
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_PARENT_ID,
            nested_depth=0,
        )
        argument = update_additional_transport_expense_parent_argument_factory(
            id_=TEST_PARENT_ID,
            parent_id=TEST_PARENT_ID,
        )

        # act
        with pytest.raises(InvalidDataException) as exc_info:
            await self.service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Родительская папка не может быть текущей папкой'
        assert exc_info.value.code == 'PARENTS_PARENT_NOT_EQUAL_PARENT'
        assert not exc_info.value.details

    @pytest.mark.asyncio
    async def test_execute__new_parent_in_updating_parent_subtree__raises_invalid_data_exception(
        self,
        additional_transport_expenses_in_memory_repo,
        add_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_argument_factory,
    ) -> None:
        # arrange
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_UPDATING_PARENT_ID,
            nested_depth=0,
        )
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_CHILD_PARENT_ID,
            name='Дочерняя папка',
            parent_id=TEST_UPDATING_PARENT_ID,
            nested_depth=1,
        )
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_GRANDCHILD_PARENT_ID,
            name='Вложенная дочерняя папка',
            parent_id=TEST_CHILD_PARENT_ID,
            nested_depth=2,
        )
        argument = update_additional_transport_expense_parent_argument_factory(
            parent_id=TEST_CHILD_PARENT_ID,
        )

        # act
        with pytest.raises(InvalidDataException) as exc_info:
            await self.service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Родительская папка не может быть одной из дочерних папок текущей папки.'
        assert exc_info.value.code == 'PARENTS_PARENT_NOT_IN_PARENTS_CHILDREN'
        assert not exc_info.value.details

    @pytest.mark.asyncio
    async def test_execute__parent_nested_depth_exceeded__raises_invalid_data_exception(
        self,
        additional_transport_expenses_in_memory_repo,
        add_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_argument_factory,
    ) -> None:
        # arrange
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_UPDATING_PARENT_ID,
            nested_depth=0,
        )
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_PARENT_ID,
            name=TEST_NEW_PARENT_NAME,
            nested_depth=MAX_NESTED_DEPTH,
        )
        argument = update_additional_transport_expense_parent_argument_factory(
            parent_id=TEST_PARENT_ID,
        )

        # act
        with pytest.raises(InvalidDataException) as exc_info:
            await self.service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Вложенность папки превышает допустимое значение.'
        assert exc_info.value.code == 'PARENT_NESTED_DEPTH_NOT_EXCEEDED'
        assert exc_info.value.details == {
            'parent_nested_depth': MAX_NESTED_DEPTH + 1,
            'max_nested_depth': MAX_NESTED_DEPTH,
        }

    @pytest.mark.asyncio
    async def test_execute__children_nested_depth_exceeded__raises_invalid_data_exception(
        self,
        additional_transport_expenses_in_memory_repo,
        add_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_argument_factory,
    ) -> None:
        # arrange
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_UPDATING_PARENT_ID,
            nested_depth=0,
        )
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_PARENT_ID,
            name=TEST_NEW_PARENT_NAME,
            nested_depth=2,
        )
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_CHILD_PARENT_ID,
            name='Дочерняя папка',
            parent_id=TEST_UPDATING_PARENT_ID,
            nested_depth=1,
        )
        argument = update_additional_transport_expense_parent_argument_factory(
            parent_id=TEST_PARENT_ID,
        )

        # act
        with pytest.raises(InvalidDataException) as exc_info:
            await self.service.execute(argument)

        # assert
        assert str(exc_info.value) == 'Вложенность одной или нескольких дочерних папок превышает допустимое значение.'
        assert exc_info.value.code == 'PARENTS_ALL_CHILDREN_NESTED_DEPTH_NOT_EXCEEDED'
        assert exc_info.value.details == {
            'children_nested_depth': [
                {'parent_id': TEST_CHILD_PARENT_ID, 'nested_depth': MAX_NESTED_DEPTH + 1},
            ],
            'max_nested_depth': MAX_NESTED_DEPTH,
        }
