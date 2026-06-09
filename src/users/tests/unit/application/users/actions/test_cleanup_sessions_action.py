from __future__ import annotations

from uuid import uuid4

import pytest

from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.adapters.outbox.outbox import InMemoryOutbox
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum, OutboxEventStatusesEnum
from src.users.adapters.outbox.event_mapper import event_mapper
from src.users.adapters.repositories.digital_profile_repo import DigitalProfileInMemoryRepo
from src.users.adapters.repositories.users_alchemy_repo import UsersInMemoryRepo
from src.users.application.actions.cleanup_sessions.action import CleanupSessionsAction
from src.users.application.actions.cleanup_sessions.command import CleanupSessionsCommand
from src.users.application.repo.dto import GetSessionRepoOutput
from src.users.domain.roles import RoleEnum
from src.users.domain.services.cleanup_sessions.service import CleanupSessionsDomainService


class TestCleanupSessionsAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = UsersInMemoryRepo()
        self.digital_profile_repo = DigitalProfileInMemoryRepo()
        self.in_memory_outbox = InMemoryOutbox(
            event_mapper=event_mapper,
            logger=StubLogger(),
            status_for_retrieval=OutboxEventStatusesEnum.NEW,
        )
        self.action = CleanupSessionsAction(
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
            outbox=self.in_memory_outbox,
            domain_service=CleanupSessionsDomainService(repo=self.repo),
        )

    @pytest.mark.asyncio
    async def test_execute_command__valid_command__returns_result_persists_repo_and_saves_outbox_event(self) -> None:
        # arrange
        session = GetSessionRepoOutput(
            session_id=1,
            user_id=1,
            user_role=RoleEnum.admin,
            email='test_user@logistics.ru',
            permissions=set(),
            full_name='Иванов Иван Иванович',
            tn_id=uuid4(),
        )
        self.repo.sessions[uuid4()] = session
        cmd = CleanupSessionsCommand()

        # act
        with correlation_id_scope(uuid4()):
            await self.action.execute_command(cmd)

        # assert
        async with self.in_memory_outbox._lock:
            assert len(self.in_memory_outbox._events) == 1
            outbox_event = next(iter(self.in_memory_outbox._events.values()))

        assert outbox_event.name == 'session_cleaned_up'
        assert outbox_event.type == InboxOutboxEventTypesEnum.DOMAIN
        assert outbox_event.payload == {'sessionId': 1}
