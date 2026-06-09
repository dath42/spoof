from __future__ import annotations

from datetime import UTC, datetime, timedelta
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
from src.users.application.actions.refresh_token.action import RefreshTokenAction
from src.users.application.actions.refresh_token.command import RefreshTokenCommand
from src.users.application.repo.dto import DigitalProfileRepoOutput, GetRefreshTokenRepoOutput
from src.users.domain.services.refresh_token.service import RefreshTokenDomainService


class TestRefreshTokenAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = UsersInMemoryRepo()
        self.digital_profile_repo = DigitalProfileInMemoryRepo()
        self.in_memory_outbox = InMemoryOutbox(
            event_mapper=event_mapper,
            logger=StubLogger(),
            status_for_retrieval=OutboxEventStatusesEnum.NEW,
        )
        self.action = RefreshTokenAction(
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
            outbox=self.in_memory_outbox,
            domain_service=RefreshTokenDomainService(repo=self.repo, digital_profile_repo=self.digital_profile_repo),
        )

    @pytest.mark.asyncio
    async def test_execute_command__valid_command__returns_result_persists_repo_and_saves_outbox_event(self) -> None:
        # arrange
        user_id = 1
        refresh_token = uuid4().hex
        self.repo.users[user_id] = 'test_user@admin.com'
        self.repo.refresh_tokens[user_id] = GetRefreshTokenRepoOutput(
            session_id=1,
            refresh_token=refresh_token,
        )
        code = uuid4().hex
        expires_at = datetime.now(UTC) + timedelta(days=1)
        self.digital_profile_repo.objects[code] = DigitalProfileRepoOutput(
            department=None,
            description=None,
            email='test_user@admin.com',
            position=None,
            exp=int(expires_at.timestamp()),
            first_name='Ivan',
            iat=int(datetime.now(UTC).timestamp()),
            last_name='Ivanov',
            patronymic=None,
            phone=None,
            refresh_token=refresh_token,
            sid=None,
            status=None,
            timezone=None,
            tn_id=str(uuid4()),
            win_account_name=None,
        )

        cmd = RefreshTokenCommand(user_id=user_id)

        # act
        with correlation_id_scope(uuid4()):
            result = await self.action.execute_command(cmd)

        # assert
        assert result.expires_at == expires_at.replace(microsecond=0)

        async with self.in_memory_outbox._lock:
            assert len(self.in_memory_outbox._events) == 1
            outbox_event = next(iter(self.in_memory_outbox._events.values()))

        assert outbox_event.name == 'user_token_refreshed'
        assert outbox_event.type == InboxOutboxEventTypesEnum.DOMAIN
        assert outbox_event.payload == {'userId': 1, 'email': 'test_user@admin.com'}
