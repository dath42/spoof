from __future__ import annotations

import uuid
from collections.abc import Callable

import pytest

from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.shared_kernel.adapters.outbox.outbox import InMemoryOutbox
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.shared_kernel.domain.exceptions import AlreadyExistsException, NotFoundException
from src.tariffication.adapters.outbox.events.user_created import UserCreatedOutboxEventSchema
from src.tariffication.adapters.repositories.users_repo import UsersInMemoryRepo
from src.tariffication.application.user.actions.create_user.action import CreateUserAction
from src.tariffication.application.user.actions.create_user.command import CreateUserCommand
from src.tariffication.domain.user.services.create_user.domain_event import UserCreatedDomainEvent
from src.tariffication.tests.unit.application.user.actions.conftest import (
    CREATE_USER_ACTION_TEST_EMAIL,
    CREATE_USER_ACTION_TEST_USER_ID,
)


class TestCreateUserAction:
    @pytest.fixture(autouse=True)
    def setup(self, create_user_action: CreateUserAction):
        self.action = create_user_action

    @pytest.mark.asyncio
    async def test_execute_command__valid_command__persists_repo_and_saves_outbox_event(
        self,
        create_user_command: CreateUserCommand,
        users_in_memory_repo: UsersInMemoryRepo,
        in_memory_outbox: InMemoryOutbox,
    ) -> None:
        # arrange
        cmd = create_user_command

        # act
        with correlation_id_scope(uuid.uuid4()):
            await self.action.execute_command(cmd)

        # assert
        assert len(users_in_memory_repo.created_objects) == 1
        repo_output = users_in_memory_repo.created_objects[0]
        assert repo_output.id == cmd.id
        assert repo_output.email == cmd.email

        async with in_memory_outbox._lock:
            assert len(in_memory_outbox._events) == 1
            outbox_event = next(iter(in_memory_outbox._events.values()))

        assert outbox_event.name == 'user_created'
        assert outbox_event.type == InboxOutboxEventTypesEnum.DOMAIN
        domain_event = UserCreatedDomainEvent(
            email=repo_output.email,
            responsible_person_guid=repo_output.responsible_person_guid,
        )
        assert outbox_event.payload == UserCreatedOutboxEventSchema.from_event(
            domain_event,
        ).data.model_dump(serialize_as_any=True)

    @pytest.mark.asyncio
    async def test_execute_command__user_already_exists__raises_already_exists_exception(
        self,
        create_user_command: CreateUserCommand,
        create_user_action_factory: Callable[..., CreateUserAction],
        in_memory_outbox: InMemoryOutbox,
    ) -> None:
        # arrange
        action = create_user_action_factory(is_exists=True)
        cmd = create_user_command

        # act
        with pytest.raises(AlreadyExistsException) as exc_info:
            await action.execute_command(cmd)

        # assert
        assert str(exc_info.value) == f'Пользователь с id={CREATE_USER_ACTION_TEST_USER_ID} уже существует.'
        assert exc_info.value.code == 'USER_NOT_EXISTS'
        assert len(action.domain_service.repo.created_objects) == 0
        async with in_memory_outbox._lock:
            assert len(in_memory_outbox._events) == 0

    @pytest.mark.asyncio
    async def test_execute_command__responsible_person_not_exists__raises_not_found_exception(
        self,
        create_user_command: CreateUserCommand,
        create_user_action_factory: Callable[..., CreateUserAction],
        in_memory_outbox: InMemoryOutbox,
    ) -> None:
        # arrange
        action = create_user_action_factory(is_exists_responsible_person=False)
        cmd = create_user_command

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await action.execute_command(cmd)

        # assert
        assert str(exc_info.value) == f'Ответственное лицо с email={CREATE_USER_ACTION_TEST_EMAIL} не существует.'
        assert exc_info.value.code == 'RESPONSIBLE_PERSON_EXISTS'
        assert len(action.domain_service.repo.created_objects) == 0
        async with in_memory_outbox._lock:
            assert len(in_memory_outbox._events) == 0
