from __future__ import annotations

import uuid
from unittest.mock import AsyncMock

import pytest
from aio_pika.abc import AbstractIncomingMessage

import src.shared_kernel.adapters.inbox.subscriber as inbox_subscriber_mod
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.adapters.inbox.inbox import InMemoryInbox
from src.shared_kernel.adapters.inbox.schemas import AbstractInboxSubscriberSchema, InboxRmqEnvelope
from src.shared_kernel.adapters.inbox.subscriber import InboxRmqSubscriber, MappingQueueDefinition, RouteDefinition
from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.command import Command
from src.shared_kernel.application.enums import InboxEventStatusesEnum, InboxOutboxEventTypesEnum
from src.shared_kernel.application.inbox.dto import CreateInboxEventRepoInput
from src.shared_kernel.application.result import Result
from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.shared_kernel.domain.argument import Argument
from src.shared_kernel.domain.result import DomainResult
from src.shared_kernel.domain.services import AbstractDomainService

SAMPLE_ROUTING_KEY = 'pytest.InboxSample'
SAMPLE_EVENT_NAME = 'pytest.InboxSample'


class InboxSampleSchema(AbstractInboxSubscriberSchema):
    n: int

    def to_command(self) -> Command:
        return Command()


class _StubDomainService(AbstractDomainService):
    async def execute(self, argument: Argument) -> DomainResult:
        return DomainResult(events=[])


class _StubInboxCommandAction(AbstractCommandAction):
    async def execute_command(self, cmd: Command) -> Result | None:
        return None


class UnitTestInboxRmqSubscriber(InboxRmqSubscriber):
    queue_definition = MappingQueueDefinition(
        name='pytest.inbox.queue',
        route_map=[
            RouteDefinition(
                routing_keys=[SAMPLE_ROUTING_KEY, 'alt.*'],
                schema=InboxSampleSchema,
            ),
        ],
    )

    def __init__(
        self,
        *,
        handle_raises: bool = False,
        is_duplicate_processed: bool = False,
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self._handle_raises = handle_raises
        self._is_duplicate_processed_result = is_duplicate_processed

    async def handle(self, cmd: Command) -> None:
        if self._handle_raises:
            raise RuntimeError('inbox handle test failure')
        return None

    async def _is_duplicate_processed(self, envelope: InboxRmqEnvelope) -> bool:
        return self._is_duplicate_processed_result


@pytest.fixture
def inbox_sample_event_name() -> str:
    return SAMPLE_EVENT_NAME


@pytest.fixture
def inbox_sample_schema() -> type[InboxSampleSchema]:
    return InboxSampleSchema


@pytest.fixture
def inbox_connect_robust_mock(monkeypatch: pytest.MonkeyPatch) -> AsyncMock:
    connect = AsyncMock(side_effect=ConnectionError('refused'))
    monkeypatch.setattr(inbox_subscriber_mod, 'connect_robust', connect)
    return connect


@pytest.fixture
def inbox_in_memory_repo() -> InMemoryInbox:
    return InMemoryInbox(status_for_retrieval=InboxEventStatusesEnum.FAILED)


@pytest.fixture
def inbox_in_memory_uow() -> AsyncInMemoryUnitOfWork:
    return AsyncInMemoryUnitOfWork()


@pytest.fixture
def inbox_command_action() -> AbstractCommandAction:
    return _StubInboxCommandAction(
        uow=None,
        logger=StubLogger(),
        outbox=None,
        domain_service=_StubDomainService(repo=AbstractRepo()),
    )


@pytest.fixture
def inbox_subscriber_factory(
    inbox_in_memory_repo: InMemoryInbox,
    inbox_in_memory_uow: AsyncInMemoryUnitOfWork,
    inbox_command_action: AbstractCommandAction,
):
    def _factory(
        *,
        handle_raises: bool = False,
        is_duplicate_processed: bool = False,
        action: AbstractCommandAction | None = None,
    ) -> UnitTestInboxRmqSubscriber:
        return UnitTestInboxRmqSubscriber(
            action=action or inbox_command_action,
            broker_url='amqp://guest:guest@127.0.0.1:5672/%2F',
            exchange_name='pytest.inbox',
            inbox=inbox_in_memory_repo,
            uow=inbox_in_memory_uow,
            logger=StubLogger(),
            consumer_tag='pytest-inbox',
            handle_raises=handle_raises,
            is_duplicate_processed=is_duplicate_processed,
        )

    return _factory


@pytest.fixture
def inbox_create_dto_factory():
    def _func(**kwargs) -> CreateInboxEventRepoInput:
        cid = kwargs.pop('correlation_id', uuid.uuid4())
        base: dict = {
            'type': InboxOutboxEventTypesEnum.DOMAIN,
            'name': SAMPLE_EVENT_NAME,
            'source': 'shared_kernel.tests.inbox',
            'version': 1,
            'payload': {'n': 1},
            'received_at': None,
            'correlation_id': cid,
            'trace_id': uuid.uuid4(),
        }
        base.update(**kwargs)
        return CreateInboxEventRepoInput(**base)

    return _func


@pytest.fixture
def inbox_envelope_factory():
    def _func(
        *,
        correlation_id: uuid.UUID | None = None,
        payload: dict | None = None,
        event: str = SAMPLE_EVENT_NAME,
        event_version: int = 1,
    ) -> tuple[InboxRmqEnvelope, bytes]:
        cid = correlation_id or uuid.uuid4()
        envelope = InboxRmqEnvelope(
            event=event,
            event_version=event_version,
            event_type=InboxOutboxEventTypesEnum.DOMAIN,
            source='shared_kernel.tests.inbox',
            payload=payload if payload is not None else {'n': 42},
            correlation_id=cid,
            trace_id=None,
            event_id=uuid.uuid4(),
        )
        return envelope, envelope.model_dump_json(by_alias=True).encode('utf-8')

    return _func


@pytest.fixture
def inbox_incoming_message_factory():
    def _func(
        *,
        body: bytes,
        routing_key: str = SAMPLE_ROUTING_KEY,
        headers: dict | None = None,
        message_id: str | None = 'pytest-msg-id',
    ) -> AsyncMock:
        mock = AsyncMock(spec=AbstractIncomingMessage)
        mock.body = body
        mock.routing_key = routing_key
        mock.headers = headers or {}
        mock.message_id = message_id
        mock.ack = AsyncMock()
        mock.nack = AsyncMock()
        return mock

    return _func


@pytest.fixture
def inbox_fetch_row(inbox_in_memory_repo: InMemoryInbox):
    async def _fetch(id: int):
        async with inbox_in_memory_repo._lock:
            return inbox_in_memory_repo._events[id]

    return _fetch


@pytest.fixture
def inbox_repo_row_count(inbox_in_memory_repo: InMemoryInbox):
    async def _count() -> int:
        async with inbox_in_memory_repo._lock:
            return len(inbox_in_memory_repo._events)

    return _count
