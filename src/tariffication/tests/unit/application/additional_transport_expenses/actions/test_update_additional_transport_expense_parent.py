from __future__ import annotations

from uuid import uuid4

import pytest

from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.shared_kernel.domain.exceptions import InvalidDataException, NotFoundException
from src.tariffication.tests.unit.application.additional_transport_expenses.actions.conftest import (
    MAX_NESTED_DEPTH,
    TEST_NEW_PARENT_NAME,
    TEST_PARENT_ID,
    TEST_UPDATING_PARENT_ID,
)


class TestUpdateAdditionalTransportExpenseParentAction:
    @pytest.fixture(autouse=True)
    def setup(self, update_additional_transport_expense_parent_action):
        self.action = update_additional_transport_expense_parent_action

    @pytest.mark.asyncio
    async def test_execute_command__valid_command__updates_parent_in_repo(
        self,
        update_additional_transport_expense_parent_command_factory,
        additional_transport_expenses_in_memory_repo,
        add_parent_to_in_memory_repo,
    ) -> None:
        # arrange
        parent_guid = uuid4()
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_UPDATING_PARENT_ID,
            guid=parent_guid,
            nested_depth=0,
        )
        cmd = update_additional_transport_expense_parent_command_factory()

        # act
        with correlation_id_scope(uuid4()):
            result = await self.action.execute_command(cmd)

        # assert
        assert result is None
        repo_dto = additional_transport_expenses_in_memory_repo.created_parents[TEST_UPDATING_PARENT_ID]
        assert repo_dto.name == cmd.name
        assert repo_dto.guid == parent_guid
        assert repo_dto.parent_id == cmd.parent_id
        assert repo_dto.nested_depth == 0

    @pytest.mark.asyncio
    async def test_execute_command__updating_parent_not_found__raises_not_found_exception(
        self,
        update_additional_transport_expense_parent_command_factory,
    ) -> None:
        # arrange
        cmd = update_additional_transport_expense_parent_command_factory()

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await self.action.execute_command(cmd)

        # assert
        assert str(exc_info.value) == 'Родительская папка не найдена.'
        assert exc_info.value.code == 'PARENT_EXISTS'
        assert exc_info.value.details == {'not_existing_parent_id': TEST_UPDATING_PARENT_ID}

    @pytest.mark.asyncio
    async def test_execute_command__new_parent_not_found__raises_not_found_exception(
        self,
        additional_transport_expenses_in_memory_repo,
        add_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_command_factory,
    ) -> None:
        # arrange
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_UPDATING_PARENT_ID,
            nested_depth=0,
        )
        cmd = update_additional_transport_expense_parent_command_factory(parent_id=TEST_PARENT_ID)

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await self.action.execute_command(cmd)

        # assert
        assert str(exc_info.value) == 'Родительская папка не найдена.'
        assert exc_info.value.code == 'PARENT_EXISTS'
        assert exc_info.value.details == {'not_existing_parent_id': TEST_PARENT_ID}

    @pytest.mark.asyncio
    async def test_execute_command__new_parent_equals_updating_parent__raises_invalid_data_exception(
        self,
        additional_transport_expenses_in_memory_repo,
        add_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_command_factory,
    ) -> None:
        # arrange
        add_parent_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
            id_=TEST_PARENT_ID,
            nested_depth=0,
        )
        cmd = update_additional_transport_expense_parent_command_factory(
            id_=TEST_PARENT_ID,
            parent_id=TEST_PARENT_ID,
        )

        # act
        with pytest.raises(InvalidDataException) as exc_info:
            await self.action.execute_command(cmd)

        # assert
        assert str(exc_info.value) == 'Родительская папка не может быть текущей папкой'
        assert exc_info.value.code == 'PARENTS_PARENT_NOT_EQUAL_PARENT'

    @pytest.mark.asyncio
    async def test_execute_command__parent_nested_depth_exceeded__raises_invalid_data_exception(
        self,
        additional_transport_expenses_in_memory_repo,
        add_parent_to_in_memory_repo,
        update_additional_transport_expense_parent_command_factory,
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
        cmd = update_additional_transport_expense_parent_command_factory(parent_id=TEST_PARENT_ID)

        # act
        with pytest.raises(InvalidDataException) as exc_info:
            await self.action.execute_command(cmd)

        # assert
        assert str(exc_info.value) == 'Вложенность папки превышает допустимое значение.'
        assert exc_info.value.code == 'PARENT_NESTED_DEPTH_NOT_EXCEEDED'
        assert exc_info.value.details == {
            'parent_nested_depth': MAX_NESTED_DEPTH + 1,
            'max_nested_depth': MAX_NESTED_DEPTH,
        }
