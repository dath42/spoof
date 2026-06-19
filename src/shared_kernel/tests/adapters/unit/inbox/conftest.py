from __future__ import annotations

import uuid
from dataclasses import dataclass
from unittest.mock import AsyncMock, MagicMock

import orjson
import pytest

import src.shared_kernel.adapters.inbox.inbox as inbox_mod
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.adapters.inbox.inbox import Inbox
from src.shared_kernel.adapters.inbox.queue import QueueDefinition
from src.shared_kernel.adapters.inbox.queue_mapper import QueueMapper
from src.shared_kernel.adapters.inbox.schemas import AbstractInboxEventPayloadSchema
from src.shared_kernel.adapters.inbox.subscriber import InboxEventSubscriber
from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.app import AbstractApplication
from src.shared_kernel.application.command import Command
from src.shared_kernel.application.enums import InboxEventStatusesEnum, InboxOutboxEventTypesEnum
from src.shared_kernel.application.inbox.dto import InboxEventRepoDTO
from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.shared_kernel.domain.result import DomainResult
from src.shared_kernel.domain.services import AbstractDomainService
from src.tariffication.adapters.inbox.repo import ReceivedTarifficationInboxInMemoryRepo


INBOX_UNIT_SAMPLE_ROUTING_KEY = 'pytest.sample_event.v1'
INBOX_UNIT_OTHER_ROUTING_KEY = 'pytest.other_event.v1'


@dataclass(frozen=True)
class SampleCommand(Command):
    value: int


@dataclass(frozen=True)
class OtherCommand(Command):
    label: str


class InboxUnitSamplePayloadSchema(AbstractInboxEventPayloadSchema):
    value: int

    def to_command(self) -> Command:
        return SampleCommand(value=self.value)


@dataclass(frozen=True)
class InboxUnitSampleQueue(QueueDefinition):
    routing_keys: list[str] = (INBOX_UNIT_SAMPLE_ROUTING_KEY,)
    domain: str = 'pytest'
    cmd: type[Command] = SampleCommand
    payload_schema: type[AbstractInboxEventPayloadSchema] = InboxUnitSamplePayloadSchema


@dataclass(frozen=True)
class InboxUnitOtherQueue(QueueDefinition):
    routing_keys: list[str] = (INBOX_UNIT_OTHER_ROUTING_KEY,)
    domain: str = 'pytest'
    cmd: type[Command] = OtherCommand
    payload_schema: type[AbstractInboxEventPayloadSchema] = InboxUnitSamplePayloadSchema


class _InboxUnitStubDomainService(AbstractDomainService):
    async def execute(self, argument):
        return DomainResult(events=[])


class _InboxUnitSampleCommandAction(AbstractCommandAction):
    def __init__(
        self,
        *,
        uow: AsyncInMemoryUnitOfWork,
        error: Exception | None = None,
    ) -> None:
        super().__init__(
            uow=uow,
            logger=StubLogger(),
            outbox=MagicMock(),
            domain_service=_InboxUnitStubDomainService(repo=AbstractRepo()),
        )
        self._error = error
        self.calls: list[Command] = []

    async def execute_command(self, cmd: Command):
        self.calls.append(cmd)
        if self._error is not None:
            raise self._error
        return None


class _InboxUnitStubApplication(AbstractApplication):
    def __init__(self, *, command_action: _InboxUnitSampleCommandAction) -> None:
        super().__init__(logger=StubLogger())
        self._command_action = command_action
        self.register_actions()

    def register_actions(self) -> None:
        self.register_command_action(SampleCommand, self._command_action)

    @property
    def command_calls(self) -> list[Command]:
        return self._command_action.calls


@pytest.fixture
def unit_sample_action() -> str:
    return InboxUnitSampleQueue.get_name()


@pytest.fixture
def unit_sample_routing_key() -> str:
    return InboxUnitSampleQueue.routing_keys[0]


@pytest.fixture
def queue_mapper() -> QueueMapper:
    mapper = QueueMapper()
    mapper.register_queue(InboxUnitSampleQueue)
    mapper.register_queue(InboxUnitOtherQueue)
    return mapper


@pytest.fixture
def in_memory_repo() -> ReceivedTarifficationInboxInMemoryRepo:
    return ReceivedTarifficationInboxInMemoryRepo()


@pytest.fixture
def in_memory_uow() -> AsyncInMemoryUnitOfWork:
    return AsyncInMemoryUnitOfWork()


@pytest.fixture
def sample_command_action(in_memory_uow: AsyncInMemoryUnitOfWork) -> _InboxUnitSampleCommandAction:
    return _InboxUnitSampleCommandAction(uow=in_memory_uow)


@pytest.fixture
def app_success(sample_command_action: _InboxUnitSampleCommandAction) -> _InboxUnitStubApplication:
    return _InboxUnitStubApplication(command_action=sample_command_action)


@pytest.fixture
def app_error(in_memory_uow: AsyncInMemoryUnitOfWork) -> _InboxUnitStubApplication:
    command_action = _InboxUnitSampleCommandAction(
        uow=in_memory_uow,
        error=RuntimeError('command failed'),
    )
    return _InboxUnitStubApplication(command_action=command_action)


@pytest.fixture
def inbox_rmq_connect_robust_mock(monkeypatch: pytest.MonkeyPatch) -> dict[str, AsyncMock]:
    fake_exchange = AsyncMock()

    fake_queue = AsyncMock()
    fake_queue.bind = AsyncMock()
    fake_queue.consume = AsyncMock()

    fake_channel = AsyncMock()
    fake_channel.set_qos = AsyncMock()
    fake_channel.declare_queue = AsyncMock(return_value=fake_queue)
    fake_channel.declare_exchange = AsyncMock(return_value=fake_exchange)

    fake_connection = AsyncMock()
    fake_connection.channel = AsyncMock(return_value=fake_channel)
    fake_connection.__aenter__ = AsyncMock(return_value=fake_connection)
    fake_connection.__aexit__ = AsyncMock(return_value=None)

    connect_robust = AsyncMock(return_value=fake_connection)
    monkeypatch.setattr(inbox_mod, 'connect_robust', connect_robust)

    return {
        'connect_robust': connect_robust,
        'connection': fake_connection,
        'channel': fake_channel,
        'queue': fake_queue,
        'exchange': fake_exchange,
    }


@pytest.fixture
def inbox(
    in_memory_repo: ReceivedTarifficationInboxInMemoryRepo,
    in_memory_uow: AsyncInMemoryUnitOfWork,
    queue_mapper: QueueMapper,
) -> Inbox:
    return Inbox(
        logger=StubLogger(),
        uow=in_memory_uow,
        repo=in_memory_repo,
        queue_mapper=queue_mapper,
        broker_url='amqp://guest:guest@127.0.0.1:5672/%2F',
        exchange_name='pytest.inbox',
        prefetch_count=1,
    )


@pytest.fixture
def inbox_dlq(
    in_memory_repo: ReceivedTarifficationInboxInMemoryRepo,
    in_memory_uow: AsyncInMemoryUnitOfWork,
    queue_mapper: QueueMapper,
) -> Inbox:
    return Inbox(
        logger=StubLogger(),
        uow=in_memory_uow,
        repo=in_memory_repo,
        queue_mapper=queue_mapper,
        broker_url='amqp://guest:guest@127.0.0.1:5672/%2F',
        exchange_name='pytest.inbox',
        prefetch_count=1,
        is_dlq_mode=True,
    )


@pytest.fixture
def inbox_event_subscriber(
    in_memory_repo: ReceivedTarifficationInboxInMemoryRepo,
    in_memory_uow: AsyncInMemoryUnitOfWork,
    queue_mapper: QueueMapper,
    app_success: _InboxUnitStubApplication,
) -> InboxEventSubscriber:
    return InboxEventSubscriber(
        repo=in_memory_repo,
        queue_mapper=queue_mapper,
        app=app_success,
        uow=in_memory_uow,
        logger=StubLogger(),
        chunk_size=10,
        idle_timeout_ms=100,
        idle_backoff_batch_threshold=1,
        max_retries=3,
    )


@pytest.fixture
def inbox_event_subscriber_with_stuck_detection(
    in_memory_repo: ReceivedTarifficationInboxInMemoryRepo,
    in_memory_uow: AsyncInMemoryUnitOfWork,
    queue_mapper: QueueMapper,
    app_success: _InboxUnitStubApplication,
) -> InboxEventSubscriber:
    return InboxEventSubscriber(
        repo=in_memory_repo,
        queue_mapper=queue_mapper,
        app=app_success,
        uow=in_memory_uow,
        logger=StubLogger(),
        chunk_size=10,
        idle_timeout_ms=100,
        idle_backoff_batch_threshold=1,
        max_retries=3,
        max_processing_duration=30,
    )


@pytest.fixture
def inbox_event_dto_factory(unit_sample_action):
    def _func(**kwargs) -> InboxEventRepoDTO:
        cid = uuid.uuid4()
        eid = uuid.uuid4()
        base: dict = {
            'id': 1,
            'type': InboxOutboxEventTypesEnum.DOMAIN,
            'status': InboxEventStatusesEnum.RECEIVED,
            'uuid': eid,
            'name': 'pytest.InboxSample',
            'source': 'shared_kernel.tests',
            'version': 1,
            'payload': {'value': 1},
            'action': unit_sample_action,
            'received_at': None,
            'correlation_id': cid,
            'trace_id': uuid.uuid4(),
            'retry_count': None,
            'last_error': None,
            'last_failed_at': None,
            'processed_at': None,
        }
        base.update(kwargs)
        return InboxEventRepoDTO(**base)

    return _func


@pytest.fixture
def rmq_message_factory(unit_sample_routing_key):
    def _func(
        *,
        body: dict | None = None,
        routing_key: str | None = None,
        headers: dict | None = None,
    ) -> AsyncMock:
        payload = body or _valid_inbox_rmq_body()
        message = AsyncMock()
        message.routing_key = routing_key if routing_key is not None else unit_sample_routing_key
        message.body = orjson.dumps(payload)
        if headers is not None:
            message.headers = headers
        elif 'correlation_id' in payload:
            message.headers = {
                'correlation_id': payload['correlation_id'],
                'trace_id': payload.get('trace_id'),
            }
        else:
            message.headers = None
        message.ack = AsyncMock()
        message.nack = AsyncMock()
        return message

    return _func


def _valid_inbox_rmq_body() -> dict:
    return {
        'event_id': str(uuid.uuid4()),
        'event': 'sample_event',
        'event_version': 1,
        'event_type': InboxOutboxEventTypesEnum.DOMAIN.value,
        'source': 'pytest',
        'payload': {'value': 1},
        'correlation_id': str(uuid.uuid4()),
        'trace_id': str(uuid.uuid4()),
    }
