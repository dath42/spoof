from __future__ import annotations

from uuid import uuid4

import pytest

from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.shared_kernel.domain.exceptions import AlreadyExistsException, NotFoundException
from src.tariffication.application.additional_transport_expenses.actions.update.action import (
    UpdateAdditionalTransportExpenseAction,
)
from src.tariffication.application.additional_transport_expenses.actions.update.command import (
    UpdateAdditionalTransportExpenseCommand,
)
from src.tariffication.domain.enums import VehicleTypesEnum
from src.tariffication.tests.unit.application.additional_transport_expenses.actions.conftest import (
    TEST_NOMENCLATURE_ID,
    TEST_PARENT_ID,
)


class TestUpdateAdditionalTransportExpenseAction:
    @pytest.fixture(autouse=True)
    def setup(
        self,
        in_memory_uow,
        stub_logger,
        in_memory_outbox,
        update_additional_transport_expense_domain_service,
    ):
        self.action = UpdateAdditionalTransportExpenseAction(
            uow=in_memory_uow,
            logger=stub_logger,
            outbox=in_memory_outbox,
            domain_service=update_additional_transport_expense_domain_service,
        )

    @pytest.mark.asyncio
    async def test_execute_command__valid_command__persists_repo(
        self,
        update_additional_transport_expense_command_factory,
        additional_transport_expenses_in_memory_repo,
        add_additional_transport_expense_to_in_memory_repo,
    ) -> None:
        # arrange
        expense_id = add_additional_transport_expense_to_in_memory_repo(
            repo=additional_transport_expenses_in_memory_repo,
        )
        cmd = update_additional_transport_expense_command_factory(expense_id)

        # act
        with correlation_id_scope(uuid4()):
            result = await self.action.execute_command(cmd)

        # assert
        assert result is None
        assert len(additional_transport_expenses_in_memory_repo.updated_objects) == 1
        repo_dto = additional_transport_expenses_in_memory_repo.updated_objects[expense_id]
        assert repo_dto.id == cmd.id
        assert repo_dto.name == cmd.name
        assert repo_dto.parent_id == cmd.parent_id
        assert repo_dto.nomenclature_id == cmd.nomenclature_id
        assert repo_dto.is_delivery_rate == cmd.is_delivery_rate
        assert repo_dto.vehicle_type == cmd.vehicle_type
        assert repo_dto.is_archived == cmd.is_archived

    @pytest.mark.asyncio
    async def test_execute_command__expense_not_found__raises_not_found_exception(
        self,
        update_additional_transport_expense_command_factory,
        additional_transport_expenses_in_memory_repo,
    ) -> None:
        # arrange
        cmd = update_additional_transport_expense_command_factory(id_=999)

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await self.action.execute_command(cmd)

        # assert
        assert exc_info.value.code == 'ADDITIONAL_TRANSPORT_EXPENSE_EXISTS'
        assert exc_info.value.details == {'not_existing_additional_transport_expense_id': 999}
        assert len(additional_transport_expenses_in_memory_repo.updated_objects) == 0

    @pytest.mark.asyncio
    async def test_execute_command__duplicate_exists__raises_already_exists_exception(
        self,
        update_additional_transport_expense_action_factory,
        update_additional_transport_expense_command_factory,
        add_additional_transport_expense_to_in_memory_repo,
    ) -> None:
        # arrange
        action = update_additional_transport_expense_action_factory(is_duplicate_exists=True)
        expense_id = add_additional_transport_expense_to_in_memory_repo(repo=action.domain_service.repo)
        cmd = update_additional_transport_expense_command_factory(expense_id)

        # act
        with pytest.raises(AlreadyExistsException) as exc_info:
            await action.execute_command(cmd)

        # assert
        assert exc_info.value.code == 'ADDITIONAL_TRANSPORT_EXPENSE_NOT_EXIST'
        assert len(action.domain_service.repo.updated_objects) == 0

    @pytest.mark.asyncio
    async def test_execute_command__parent_not_found__raises_not_found_exception(
        self,
        update_additional_transport_expense_action_factory,
        add_additional_transport_expense_to_in_memory_repo,
    ) -> None:
        # arrange
        action = update_additional_transport_expense_action_factory(is_parent_exists=False)
        expense_id = add_additional_transport_expense_to_in_memory_repo(repo=action.domain_service.repo)
        cmd = UpdateAdditionalTransportExpenseCommand(
            id=expense_id,
            name='Обновленный доп расход',
            parent_id=TEST_PARENT_ID,
            nomenclature_id=None,
            is_delivery_rate=True,
            is_archived=False,
            vehicle_type=VehicleTypesEnum.AUTO,
        )

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await action.execute_command(cmd)

        # assert
        assert exc_info.value.code == 'PARENT_EXISTS'
        assert exc_info.value.details == {'not_existing_parent_id': TEST_PARENT_ID}
        assert len(action.domain_service.repo.updated_objects) == 0

    @pytest.mark.asyncio
    async def test_execute_command__nomenclature_not_found__raises_not_found_exception(
        self,
        update_additional_transport_expense_action_factory,
        update_additional_transport_expense_command_factory,
        add_additional_transport_expense_to_in_memory_repo,
    ) -> None:
        # arrange
        action = update_additional_transport_expense_action_factory(is_nomenclature_exists=False)
        expense_id = add_additional_transport_expense_to_in_memory_repo(repo=action.domain_service.repo)
        cmd = UpdateAdditionalTransportExpenseCommand(
            id=expense_id,
            name=update_additional_transport_expense_command_factory(expense_id).name,
            parent_id=None,
            nomenclature_id=TEST_NOMENCLATURE_ID,
            is_delivery_rate=True,
            is_archived=False,
            vehicle_type=VehicleTypesEnum.AUTO,
        )

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await action.execute_command(cmd)

        # assert
        assert exc_info.value.code == 'NOMENCLATURE_EXISTS'
        assert exc_info.value.details == {'not_existing_nomenclature_id': TEST_NOMENCLATURE_ID}
        assert len(action.domain_service.repo.updated_objects) == 0

    @pytest.mark.asyncio
    async def test_execute_command__another_expense_with_same_fields__raises_already_exists_exception(
        self,
        update_additional_transport_expense_action_factory,
        add_additional_transport_expense_to_in_memory_repo,
    ) -> None:
        # arrange
        action = update_additional_transport_expense_action_factory()
        expense_id = add_additional_transport_expense_to_in_memory_repo(
            repo=action.domain_service.repo,
            name='Первый доп расход',
        )
        duplicate_expense_id = add_additional_transport_expense_to_in_memory_repo(
            repo=action.domain_service.repo,
            name='Второй доп расход',
            is_delivery_rate=False,
            vehicle_type=VehicleTypesEnum.CARRIAGE,
        )
        cmd = UpdateAdditionalTransportExpenseCommand(
            id=expense_id,
            name='Второй доп расход',
            parent_id=None,
            nomenclature_id=None,
            is_delivery_rate=False,
            is_archived=False,
            vehicle_type=VehicleTypesEnum.CARRIAGE,
        )

        # act
        with pytest.raises(AlreadyExistsException) as exc_info:
            await action.execute_command(cmd)

        # assert
        assert exc_info.value.code == 'ADDITIONAL_TRANSPORT_EXPENSE_NOT_EXIST'
        assert exc_info.value.details == {'existing_additional_transport_expense_id': duplicate_expense_id}
        assert len(action.domain_service.repo.updated_objects) == 0
