from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

import pytest

from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.adapters.outbox.outbox import InMemoryOutbox
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum, OutboxEventStatusesEnum
from src.shared_kernel.domain.exceptions import InvalidDataException, NotFoundException
from src.tariffication.adapters.outbox.event_mapper import event_mapper
from src.tariffication.adapters.repositories.product_groups_repo import ProductGroupsInMemoryRepo
from src.tariffication.application.product_groups.actions.update_parent.action import UpdateProductGroupParentAction
from src.tariffication.application.product_groups.actions.update_parent.command import UpdateProductGroupParentCommand
from src.tariffication.application.product_groups.actions.update_parent.config import UpdateProductGroupParentConfig
from src.tariffication.application.product_groups.actions.update_parent.result import UpdateProductGroupParentResult
from src.tariffication.domain.product_groups.repo_dto import ProductGroupParentRepoOutput
from src.tariffication.domain.product_groups.services.update_parent.service import UpdateProductGroupParentDomainService


class TestUpdateProductGroupParentAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.logger = StubLogger()
        self.repo = ProductGroupsInMemoryRepo()
        self.in_memory_outbox = InMemoryOutbox(
            event_mapper=event_mapper,
            logger=StubLogger(),
            status_for_retrieval=OutboxEventStatusesEnum.NEW,
        )
        self.action = UpdateProductGroupParentAction(
            uow=AsyncInMemoryUnitOfWork(),
            logger=self.logger,
            outbox=self.in_memory_outbox,
            domain_service=UpdateProductGroupParentDomainService(repo=self.repo),
            config=UpdateProductGroupParentConfig(max_nesting_depth=3),
        )

    @pytest.mark.asyncio
    async def test_execute_command__valid_command__returns_result_persists_repo_and_saves_outbox_event(self) -> None:
        # arrange
        cmd = UpdateProductGroupParentCommand(
            id=1,
            name='TEST_PROGUCT_GROUP_PARENT',
            parent_id=2,
        )
        self.repo.parents[1] = ProductGroupParentRepoOutput(
            id=1,
            guid=uuid4(),
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            name='OLD_NAME',
            parent_id=None,
            nested_depth=0,
        )
        self.repo.parents[2] = ProductGroupParentRepoOutput(
            id=2,
            guid=uuid4(),
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            name='PARENT_NAME',
            parent_id=None,
            nested_depth=0,
        )
        expected_event_payload = {
            'id': 1,
            'name': cmd.name,
            'parentId': cmd.parent_id,
            'nestedDepth': 1,
        }

        # act
        with correlation_id_scope(uuid4()):
            result = await self.action.execute_command(cmd)

        # assert
        assert isinstance(result, UpdateProductGroupParentResult)

        assert len(self.repo.parents) == 2

        async with self.in_memory_outbox._lock:
            assert len(self.in_memory_outbox._events) == 1
            outbox_event = next(iter(self.in_memory_outbox._events.values()))

        assert outbox_event.name == 'product_group_parent_updated'
        assert outbox_event.type == InboxOutboxEventTypesEnum.DOMAIN
        for key in expected_event_payload:
            assert outbox_event.payload[key] == expected_event_payload[key]

    @pytest.mark.asyncio
    async def test_execute_command__parent_not_exists__raises_exception(self) -> None:
        # arrange
        cmd = UpdateProductGroupParentCommand(
            id=1,
            name='TEST_PROGUCT_GROUP_PARENT',
            parent_id=2,
        )

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await self.action.execute_command(cmd)

        # assert
        assert str(exc_info.value) == (f'Папка группы товаров id={cmd.id} не найдена')
        assert len(self.repo.parents) == 0
        async with self.in_memory_outbox._lock:
            assert len(self.in_memory_outbox._events) == 0

    @pytest.mark.asyncio
    async def test_execute_command__parent_maximum_nested_depth__raises_exception(self) -> None:
        # arrange
        cmd = UpdateProductGroupParentCommand(
            id=1,
            name='TEST_PROGUCT_GROUP_PARENT',
            parent_id=2,
        )
        self.repo.parents[1] = ProductGroupParentRepoOutput(
            id=1,
            guid=uuid4(),
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            parent_id=None,
            name='OLD_PARENT',
            nested_depth=1,
        )
        self.repo.parents[2] = ProductGroupParentRepoOutput(
            id=2,
            guid=uuid4(),
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            parent_id=None,
            name='OLD_PARENT2',
            nested_depth=3,
        )

        # act
        with pytest.raises(InvalidDataException) as exc_info:
            await self.action.execute_command(cmd)

        # assert
        assert str(exc_info.value) == (
            f'Невозможно разместить новую папку внутри папки id={cmd.parent_id}.'
            f' Достигнут максимальный уровень вложенности'
        )
        assert exc_info.value.code == 'PRODUCT_GROUP_PARENT_NOT_MAXIMUM_NESTED_DEPTH'
        assert len(self.repo.parents) == 2
        async with self.in_memory_outbox._lock:
            assert len(self.in_memory_outbox._events) == 0
