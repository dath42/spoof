from __future__ import annotations

import uuid
from datetime import datetime

import pytest

from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.adapters.outbox.outbox import InMemoryOutbox
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum, OutboxEventStatusesEnum
from src.shared_kernel.domain.exceptions import AlreadyExistsException, NotFoundException
from src.tariffication.adapters.outbox.event_mapper import event_mapper
from src.tariffication.adapters.repositories.product_groups_repo import ProductGroupsInMemoryRepo
from src.tariffication.application.product_groups.actions.create.action import CreateProductGroupAction
from src.tariffication.application.product_groups.actions.create.command import CreateProductGroupCommand
from src.tariffication.application.product_groups.actions.create.result import CreateProductGroupResult
from src.tariffication.domain.product_groups.repo_dto import ProductGroupRepoOutput
from src.tariffication.domain.product_groups.services.create.service import CreateProductGroupDomainService


class TestCreateProductGroupAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.logger = StubLogger()
        self.repo = ProductGroupsInMemoryRepo()
        self.in_memory_outbox = InMemoryOutbox(
            event_mapper=event_mapper,
            logger=StubLogger(),
            status_for_retrieval=OutboxEventStatusesEnum.NEW,
        )
        self.action = CreateProductGroupAction(
            uow=AsyncInMemoryUnitOfWork(),
            logger=self.logger,
            outbox=self.in_memory_outbox,
            domain_service=CreateProductGroupDomainService(repo=self.repo),
        )

    @pytest.mark.asyncio
    async def test_execute_command__valid_command__returns_result_persists_repo_and_saves_outbox_event(self) -> None:
        # arrange
        cmd = CreateProductGroupCommand(
            name='TEST_PROGUCT_GROUP',
            is_all_products_in_group_required=True,
            nomenclature_ids=(1,),
            parent_id=1,
        )
        self.repo.nomenclatures = [1]
        expected_event_payload = {
            'id': 1,
            'name': cmd.name,
            'isAllProductsRequired': cmd.is_all_products_in_group_required,
            'parentId': cmd.parent_id,
            'isExternal': cmd.is_external,
            'isArchived': False,
            'nomenclatureIds': cmd.nomenclature_ids,
        }

        # act
        with correlation_id_scope(uuid.uuid4()):
            result = await self.action.execute_command(cmd)

        # assert
        assert isinstance(result, CreateProductGroupResult)

        assert len(self.repo.objects) == 1

        async with self.in_memory_outbox._lock:
            assert len(self.in_memory_outbox._events) == 1
            outbox_event = next(iter(self.in_memory_outbox._events.values()))

        assert outbox_event.name == 'product_group_created'
        assert outbox_event.type == InboxOutboxEventTypesEnum.DOMAIN
        for key in expected_event_payload:
            assert outbox_event.payload[key] == expected_event_payload[key]

    @pytest.mark.asyncio
    async def test_execute_command__nomenclature_not_exists__raises_exception(self) -> None:
        # arrange
        cmd = CreateProductGroupCommand(
            name='TEST_PROGUCT_GROUP',
            is_all_products_in_group_required=True,
            nomenclature_ids=(1,),
            parent_id=1,
        )

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await self.action.execute_command(cmd)

        # assert
        assert str(exc_info.value) == (f'Номенклатуры id={[1]} не найдены')
        assert exc_info.value.code == 'NOMENCLATURES_EXIST'
        assert len(self.repo.objects) == 0
        async with self.in_memory_outbox._lock:
            assert len(self.in_memory_outbox._events) == 0

    @pytest.mark.asyncio
    async def test_execute_command__product_group_with_parent_and_nomenclatures_exists__raises_exception(self) -> None:
        # arrange
        cmd = CreateProductGroupCommand(
            name='TEST_PROGUCT_GROUP',
            is_all_products_in_group_required=True,
            nomenclature_ids=(1,),
            parent_id=1,
        )
        self.repo.objects = [
            ProductGroupRepoOutput(
                id=1,
                name=cmd.name,
                is_all_products_required=False,
                parent_id=cmd.parent_id,
                is_external=False,
                is_archived=False,
                guid=uuid.uuid4(),
                created_at=datetime.utcnow(),
                nomenclature_ids=(1,),
            ),
        ]
        self.nomenclatures = [1, 2, 3]

        # act
        with pytest.raises(AlreadyExistsException) as exc_info:
            await self.action.execute_command(cmd)

        # assert
        assert str(exc_info.value) == (
            f'В папке parent_id={cmd.parent_id} уже есть группа товаров с наименованием {cmd.name} '
            f'с привязанными номенклатурами id={cmd.nomenclature_ids}.'
        )
        assert exc_info.value.code == 'PRODUCT_GROUP_WITH_PARENT_AND_NOMENCLATURES_NOT_EXISTS'
        assert len(self.repo.objects) == 1
        async with self.in_memory_outbox._lock:
            assert len(self.in_memory_outbox._events) == 0
