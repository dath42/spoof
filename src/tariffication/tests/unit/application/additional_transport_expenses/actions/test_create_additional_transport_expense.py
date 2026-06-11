from __future__ import annotations

from uuid import uuid4

import pytest

from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.shared_kernel.domain.exceptions import AlreadyExistsException, NotFoundException
from src.tariffication.application.additional_transport_expenses.actions.create.command import (
    CreateAdditionalTransportExpenseCommand,
)
from src.tariffication.application.additional_transport_expenses.actions.create.result import (
    CreateAdditionalTransportExpenseResult,
)
from src.tariffication.domain.enums import VehicleTypesEnum
from src.tariffication.tests.unit.application.additional_transport_expenses.actions.conftest import (
    TEST_NOMENCLATURE_ID,
    TEST_PARENT_ID,
)


class TestCreateAdditionalTransportExpenseAction:
    @pytest.fixture(autouse=True)
    def setup(self, create_additional_transport_expense_action):
        self.action = create_additional_transport_expense_action

    @pytest.mark.asyncio
    async def test_execute_command__valid_command__returns_result_and_persists_repo(
        self,
        create_additional_transport_expense_command,
        additional_transport_expenses_in_memory_repo,
    ) -> None:
        # arrange
        cmd = create_additional_transport_expense_command

        # act
        with correlation_id_scope(uuid4()):
            result = await self.action.execute_command(cmd)

        # assert
        assert isinstance(result, CreateAdditionalTransportExpenseResult)
        assert result.id == 1
        assert len(additional_transport_expenses_in_memory_repo.created_objects) == 1
        repo_dto = additional_transport_expenses_in_memory_repo.created_objects[1]
        assert repo_dto.name == cmd.name
        assert repo_dto.parent_id == cmd.parent_id
        assert repo_dto.nomenclature_id == cmd.nomenclature_id
        assert repo_dto.is_delivery_rate == cmd.is_delivery_rate
        assert repo_dto.vehicle_type == cmd.vehicle_type
        assert repo_dto.is_external == cmd.is_external
        assert repo_dto.is_archived is False

    @pytest.mark.asyncio
    async def test_execute_command__duplicate_exists__raises_already_exists_exception(
        self,
        create_additional_transport_expense_action_factory,
        create_additional_transport_expense_command,
    ) -> None:
        # arrange
        action = create_additional_transport_expense_action_factory(is_duplicate_exists=True)

        # act
        with pytest.raises(AlreadyExistsException) as exc_info:
            await action.execute_command(create_additional_transport_expense_command)

        # assert
        assert exc_info.value.code == 'ADDITIONAL_TRANSPORT_EXPENSE_NOT_EXIST'
        assert len(action.domain_service.repo.created_objects) == 0

    @pytest.mark.asyncio
    async def test_execute_command__parent_not_found__raises_not_found_exception(
        self,
        create_additional_transport_expense_action_factory,
    ) -> None:
        # arrange
        action = create_additional_transport_expense_action_factory(is_parent_exists=False)
        cmd = CreateAdditionalTransportExpenseCommand(
            name='pytest.create_additional_transport_expense_action',
            parent_id=TEST_PARENT_ID,
            nomenclature_id=None,
            is_delivery_rate=True,
            is_external=False,
            is_archived=None,
            guid=None,
            vehicle_type=VehicleTypesEnum.AUTO,
        )

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await action.execute_command(cmd)

        # assert
        assert exc_info.value.code == 'PARENT_EXISTS'
        assert exc_info.value.details == {'not_existing_parent_id': TEST_PARENT_ID}
        assert len(action.domain_service.repo.created_objects) == 0

    @pytest.mark.asyncio
    async def test_execute_command__nomenclature_not_found__raises_not_found_exception(
        self,
        create_additional_transport_expense_action_factory,
        create_additional_transport_expense_command,
    ) -> None:
        # arrange
        action = create_additional_transport_expense_action_factory(is_nomenclature_exists=False)
        cmd = CreateAdditionalTransportExpenseCommand(
            name=create_additional_transport_expense_command.name,
            parent_id=None,
            nomenclature_id=TEST_NOMENCLATURE_ID,
            is_delivery_rate=create_additional_transport_expense_command.is_delivery_rate,
            is_external=create_additional_transport_expense_command.is_external,
            is_archived=create_additional_transport_expense_command.is_archived,
            guid=create_additional_transport_expense_command.guid,
            vehicle_type=create_additional_transport_expense_command.vehicle_type,
        )

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await action.execute_command(cmd)

        # assert
        assert exc_info.value.code == 'NOMENCLATURE_EXISTS'
        assert exc_info.value.details == {'not_existing_nomenclature_id': TEST_NOMENCLATURE_ID}
        assert len(action.domain_service.repo.created_objects) == 0
