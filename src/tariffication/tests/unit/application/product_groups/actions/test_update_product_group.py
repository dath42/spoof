from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

import pytest

from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.adapters.outbox.outbox import InMemoryOutbox
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum, OutboxEventStatusesEnum
from src.tariffication.adapters.outbox.event_mapper import event_mapper
from src.tariffication.adapters.repositories.product_groups_repo import ProductGroupsInMemoryRepo
from src.tariffication.application.product_groups.actions.update.action import UpdateProductGroupAction
from src.tariffication.application.product_groups.actions.update.command import UpdateProductGroupCommand
from src.tariffication.application.product_groups.actions.update.result import UpdateProductGroupResult
from src.tariffication.domain.exceptions import ProductGroupNotFoundException
from src.tariffication.domain.product_groups.repo_dto import ProductGroupRepoOutput
from src.tariffication.domain.product_groups.services.update.service import UpdateProductGroupDomainService


class TestUpdateProductGroupAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.logger = StubLogger()
        self.repo = ProductGroupsInMemoryRepo()
        self.in_memory_outbox = InMemoryOutbox(
            event_mapper=event_mapper,
            logger=StubLogger(),
            status_for_retrieval=OutboxEventStatusesEnum.NEW,
        )
        self.action = UpdateProductGroupAction(
            uow=AsyncInMemoryUnitOfWork(),
            logger=self.logger,
            outbox=self.in_memory_outbox,
            domain_service=UpdateProductGroupDomainService(repo=self.repo),
        )

    @pytest.mark.asyncio
    async def test_execute_command__valid_command__returns_result_persists_repo_and_saves_outbox_event(self) -> None:
        # arrange
        self.repo.objects[1] = ProductGroupRepoOutput(
            id=1,
            name='old_test_name',
            is_all_products_required=False,
            parent_id=1,
            is_external=False,
            is_archived=False,
            guid=uuid4(),
            created_at=datetime.now(UTC),
            nomenclature_ids=[3],
        )
        self.repo.nomenclatures = [1, 2, 3]
        cmd = UpdateProductGroupCommand(
            id=1,
            name='TEST_PROGUCT_GROUP',
            is_all_products_in_group_required=True,
            parent_id=2,
            is_archived=True,
            nomenclature_ids=[1],
        )
        expected_event_payload = {
            'id': cmd.id,
            'name': cmd.name,
            'isAllProductsRequired': cmd.is_all_products_in_group_required,
            'parentId': cmd.parent_id,
            'isArchived': cmd.is_archived,
            'nomenclatureIds': cmd.nomenclature_ids,
        }

        # act
        with correlation_id_scope(uuid4()):
            result = await self.action.execute_command(cmd)

        # assert
        assert isinstance(result, UpdateProductGroupResult)

        assert len(self.repo.objects) == 1

        async with self.in_memory_outbox._lock:
            assert len(self.in_memory_outbox._events) == 1
            outbox_event = next(iter(self.in_memory_outbox._events.values()))

        assert outbox_event.name == 'product_group_updated'
        assert outbox_event.type == InboxOutboxEventTypesEnum.DOMAIN
        for key in expected_event_payload:
            assert outbox_event.payload[key] == expected_event_payload[key]

    @pytest.mark.asyncio
    async def test_execute_command__product_group_not_found__raises_exception(self) -> None:
        # arrange
        self.repo.nomenclatures = [1, 2, 3]
        cmd = UpdateProductGroupCommand(
            id=1,
            name='TEST_PROGUCT_GROUP',
            is_all_products_in_group_required=True,
            parent_id=2,
            is_archived=True,
            nomenclature_ids=[1],
        )

        # act
        with pytest.raises(ProductGroupNotFoundException) as exc_info:
            await self.action.execute_command(cmd)

        # assert
        assert str(exc_info.value) == (f'Группа товаров id={cmd.id} не найдена')
        assert len(self.repo.objects) == 0
        async with self.in_memory_outbox._lock:
            assert len(self.in_memory_outbox._events) == 0
