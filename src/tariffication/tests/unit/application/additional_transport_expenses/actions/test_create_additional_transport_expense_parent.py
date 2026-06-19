from __future__ import annotations

from uuid import uuid4

import pytest

from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.shared_kernel.domain.exceptions import InvalidDataException, NotFoundException
from src.tariffication.application.additional_transport_expenses.actions.create_parent.command import (
    CreateAdditionalTransportExpenseParentCommand,
)
from src.tariffication.application.additional_transport_expenses.actions.create_parent.result import (
    CreateAdditionalTransportExpenseParentResult,
)
from src.tariffication.tests.unit.application.additional_transport_expenses.actions.conftest import (
    MAX_NESTED_DEPTH,
    TEST_PARENT_ID,
    TEST_PARENT_NAME,
)


class TestCreateAdditionalTransportExpenseParentAction:
    @pytest.fixture(autouse=True)
    def setup(self, create_additional_transport_expense_parent_action):
        self.action = create_additional_transport_expense_parent_action

    @pytest.mark.asyncio
    async def test_execute_command__valid_command__returns_result_and_persists_repo(
        self,
        create_additional_transport_expense_parent_command,
        additional_transport_expenses_in_memory_repo,
    ) -> None:
        # arrange
        cmd = create_additional_transport_expense_parent_command

        # act
        with correlation_id_scope(uuid4()):
            result = await self.action.execute_command(cmd)

        # assert
        assert isinstance(result, CreateAdditionalTransportExpenseParentResult)
        assert result.id == 1
        assert len(additional_transport_expenses_in_memory_repo.created_parents) == 1
        repo_dto = additional_transport_expenses_in_memory_repo.created_parents[1]
        assert repo_dto.name == cmd.name
        assert repo_dto.guid is not None
        assert repo_dto.parent_id == cmd.parent_id
        assert repo_dto.nested_depth == 0

    @pytest.mark.asyncio
    async def test_execute_command__parent_not_found__raises_not_found_exception(
        self,
        create_additional_transport_expense_parent_action_factory,
    ) -> None:
        # arrange
        action = create_additional_transport_expense_parent_action_factory(is_parent_exists=False)
        cmd = CreateAdditionalTransportExpenseParentCommand(
            name=TEST_PARENT_NAME,
            guid=None,
            parent_id=TEST_PARENT_ID,
        )

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await action.execute_command(cmd)

        # assert
        assert exc_info.value.code == 'PARENT_EXISTS'
        assert exc_info.value.details == {'not_existing_parent_id': TEST_PARENT_ID}
        assert len(action.domain_service.repo.created_parents) == 0

    @pytest.mark.asyncio
    async def test_execute_command__nested_depth_exceeded__raises_invalid_data_exception(
        self,
        create_additional_transport_expense_parent_action_factory,
    ) -> None:
        # arrange
        action = create_additional_transport_expense_parent_action_factory(
            parent_nested_depth=MAX_NESTED_DEPTH,
        )
        cmd = CreateAdditionalTransportExpenseParentCommand(
            name=TEST_PARENT_NAME,
            guid=None,
            parent_id=TEST_PARENT_ID,
        )

        # act
        with pytest.raises(InvalidDataException) as exc_info:
            await action.execute_command(cmd)

        # assert
        assert exc_info.value.code == 'PARENT_NESTED_DEPTH_NOT_EXCEEDED'
        assert exc_info.value.details == {
            'parent_nested_depth': MAX_NESTED_DEPTH + 1,
            'max_nested_depth': MAX_NESTED_DEPTH,
        }
        assert action.domain_service.repo.created_parents.keys() == {TEST_PARENT_ID}
