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
from src.users.application.actions.login.action import LoginAction
from src.users.application.actions.login.command import LoginCommand
from src.users.application.repo.dto import DigitalProfileRepoOutput
from src.users.domain.exceptions import UserNotFoundException
from src.users.domain.services.login.service import LoginDomainService


class TestLoginAction:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.repo = UsersInMemoryRepo()
        self.digital_profile_repo = DigitalProfileInMemoryRepo()
        self.in_memory_outbox = InMemoryOutbox(
            event_mapper=event_mapper,
            logger=StubLogger(),
            status_for_retrieval=OutboxEventStatusesEnum.NEW,
        )
        self.action = LoginAction(
            uow=AsyncInMemoryUnitOfWork(),
            logger=StubLogger(),
            outbox=self.in_memory_outbox,
            domain_service=LoginDomainService(repo=self.repo, digital_profile_repo=self.digital_profile_repo),
        )

    @pytest.mark.asyncio
    async def test_execute_command__valid_command__returns_result_persists_repo_and_saves_outbox_event(self) -> None:
        # arrange
        self.repo.users[1] = 'test_user@admin.com'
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
            refresh_token='digital-profile-refresh-token',
            sid=None,
            status=None,
            timezone=None,
            tn_id=str(uuid4()),
            win_account_name=None,
        )

        cmd = LoginCommand(code=code, redirect_uri='https://example.com')

        # act
        with correlation_id_scope(uuid4()):
            result = await self.action.execute_command(cmd)

        # assert
        assert result.expires_at == expires_at.replace(microsecond=0)

        async with self.in_memory_outbox._lock:
            assert len(self.in_memory_outbox._events) == 1
            outbox_event = next(iter(self.in_memory_outbox._events.values()))

        assert outbox_event.name == 'user_logged_in'
        assert outbox_event.type == InboxOutboxEventTypesEnum.DOMAIN
        assert outbox_event.payload == {'userId': 1, 'email': 'test_user@admin.com'}

    @pytest.mark.asyncio
    async def test_execute_command__user_not_found__raises_exception(self) -> None:
        # arrange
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
            refresh_token='digital-profile-refresh-token',
            sid=None,
            status=None,
            timezone=None,
            tn_id=str(uuid4()),
            win_account_name=None,
        )
        cmd = LoginCommand(code=code, redirect_uri='https://example.com')

        # act
        with pytest.raises(UserNotFoundException) as exc_info:
            await self.action.execute_command(cmd)

        # assert
        assert str(exc_info.value) == (
            f'Пользователь с email={self.digital_profile_repo.objects[code].email} не найден в системе'
        )
        async with self.in_memory_outbox._lock:
            assert len(self.in_memory_outbox._events) == 0
