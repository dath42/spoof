"""Фикстуры unit-тестов outbox: мок aio_pika.connect и OutboxRmqPublisher с in-memory outbox."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Self
from unittest.mock import AsyncMock

import aio_pika
import pytest

import src.shared_kernel.adapters.outbox.rmq_publisher as rmq_mod
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.adapters.outbox.event_mapper import EventMapper
from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.outbox.outbox import InMemoryOutbox
from src.shared_kernel.adapters.outbox.rmq_publisher import OutboxRmqPublisher
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.command import Command
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum, OutboxEventStatusesEnum
from src.shared_kernel.application.outbox.dto import OutboxEventRepoOutputDTO
from src.shared_kernel.application.result import Result
from src.shared_kernel.domain.abstract_repo import AbstractRepo
from src.shared_kernel.domain.argument import Argument
from src.shared_kernel.domain.event import DomainEvent
from src.shared_kernel.domain.result import DomainResult
from src.shared_kernel.domain.services import AbstractDomainService


OUTBOX_PUBLISHER_SAMPLE_ROUTING_KEY_A = 'pytest.outbox_publisher.a'
OUTBOX_PUBLISHER_SAMPLE_ROUTING_KEY_B = 'pytest.outbox_publisher.b'


@dataclass(frozen=True)
class PublisherSampleEventA(DomainEvent):
    n: int


@dataclass(frozen=True)
class PublisherSampleEventB(DomainEvent):
    label: str


class PublisherSamplePayloadA(BaseSchema):
    n: int


class PublisherSamplePayloadB(BaseSchema):
    label: str


class PublisherSampleSchemaA(OutboxEventSchema):
    data: PublisherSamplePayloadA

    @classmethod
    def from_event(cls, event: DomainEvent) -> Self:
        assert isinstance(event, PublisherSampleEventA)
        return cls(
            data=PublisherSamplePayloadA(n=event.n),
            routing_key=OUTBOX_PUBLISHER_SAMPLE_ROUTING_KEY_A,
            version=1,
            event_type=InboxOutboxEventTypesEnum.DOMAIN,
        )


class PublisherSampleSchemaB(OutboxEventSchema):
    data: PublisherSamplePayloadB

    @classmethod
    def from_event(cls, event: DomainEvent) -> Self:
        assert isinstance(event, PublisherSampleEventB)
        return cls(
            data=PublisherSamplePayloadB(label=event.label),
            routing_key=OUTBOX_PUBLISHER_SAMPLE_ROUTING_KEY_B,
            version=2,
            event_type=InboxOutboxEventTypesEnum.DOMAIN,
        )


@dataclass(frozen=True)
class OutboxPublisherSampleKit:
    routing_key_a: str
    routing_key_b: str
    source_name_a: str
    source_name_b: str

    def event_a(self, n: int) -> PublisherSampleEventA:
        return PublisherSampleEventA(n=n)

    def event_b(self, label: str) -> PublisherSampleEventB:
        return PublisherSampleEventB(label=label)


@pytest.fixture
def outbox_publisher_sample_kit() -> OutboxPublisherSampleKit:
    return OutboxPublisherSampleKit(
        routing_key_a=OUTBOX_PUBLISHER_SAMPLE_ROUTING_KEY_A,
        routing_key_b=OUTBOX_PUBLISHER_SAMPLE_ROUTING_KEY_B,
        source_name_a=PublisherSampleEventA.__name__,
        source_name_b=PublisherSampleEventB.__name__,
    )


@pytest.fixture
def outbox_unit_event_mapper() -> EventMapper:
    mapper = EventMapper()
    mapper.register_event(PublisherSampleEventA, [PublisherSampleSchemaA])
    mapper.register_event(PublisherSampleEventB, [PublisherSampleSchemaB])
    return mapper


@pytest.fixture
def outbox_in_memory_repo(outbox_unit_event_mapper: EventMapper) -> InMemoryOutbox:
    return InMemoryOutbox(
        event_mapper=outbox_unit_event_mapper,
        logger=StubLogger(),
        status_for_retrieval=OutboxEventStatusesEnum.NEW,
    )


@pytest.fixture
def outbox_in_memory_failed_outbox(outbox_unit_event_mapper: EventMapper) -> InMemoryOutbox:
    return InMemoryOutbox(
        event_mapper=outbox_unit_event_mapper,
        logger=StubLogger(),
        status_for_retrieval=OutboxEventStatusesEnum.FAILED,
    )


@pytest.fixture
def outbox_in_memory_uow() -> AsyncInMemoryUnitOfWork:
    return AsyncInMemoryUnitOfWork()


@pytest.fixture
def rmq_connect_mock(monkeypatch: pytest.MonkeyPatch) -> dict[str, AsyncMock]:
    fake_exchange = AsyncMock()
    fake_exchange.publish = AsyncMock()

    fake_channel = AsyncMock()
    fake_channel.is_closed = False
    fake_channel.declare_exchange = AsyncMock(return_value=fake_exchange)
    fake_channel.close = AsyncMock()

    fake_connection = AsyncMock()
    fake_connection.is_closed = False
    fake_connection.channel = AsyncMock(return_value=fake_channel)
    fake_connection.close = AsyncMock()

    connect = AsyncMock(return_value=fake_connection)
    monkeypatch.setattr(rmq_mod.aio_pika, 'connect', connect)

    return {
        'connect': connect,
        'connection': fake_connection,
        'channel': fake_channel,
        'exchange': fake_exchange,
    }


@pytest.fixture
def outbox_rmq_publisher(
    outbox_in_memory_repo: InMemoryOutbox,
    outbox_in_memory_uow: AsyncInMemoryUnitOfWork,
    rmq_connect_mock: dict,
) -> OutboxRmqPublisher:
    return OutboxRmqPublisher(
        outbox=outbox_in_memory_repo,
        uow=outbox_in_memory_uow,
        broker_url='amqp://guest:guest@127.0.0.1:5672/%2F',
        exchange_name='pytest.outbox',
        chunk_size=10,
        idle_timeout_ms=100,
        idle_backoff_batch_threshold=1,
        max_retries=5,
        logger=StubLogger(),
        exchange_type=aio_pika.ExchangeType.TOPIC,
        exchange_durable=True,
    )


@pytest.fixture
def outbox_rmq_publisher_failed(
    outbox_in_memory_failed_outbox: InMemoryOutbox,
    outbox_in_memory_uow: AsyncInMemoryUnitOfWork,
    rmq_connect_mock: dict,
) -> OutboxRmqPublisher:
    return OutboxRmqPublisher(
        outbox=outbox_in_memory_failed_outbox,
        uow=outbox_in_memory_uow,
        broker_url='amqp://guest:guest@127.0.0.1:5672/%2F',
        exchange_name='pytest.outbox',
        chunk_size=10,
        idle_timeout_ms=100,
        idle_backoff_batch_threshold=1,
        max_retries=5,
        logger=StubLogger(),
        exchange_type=aio_pika.ExchangeType.TOPIC,
        exchange_durable=True,
    )


@pytest.fixture
def outbox_failed_row_status(outbox_in_memory_failed_outbox: InMemoryOutbox):
    async def _status(id: int) -> OutboxEventStatusesEnum:
        async with outbox_in_memory_failed_outbox._lock:
            row = outbox_in_memory_failed_outbox._events[id]
            return row.status

    return _status


class _StubDomainService(AbstractDomainService):
    async def execute(self, argument: Argument) -> DomainResult:
        return DomainResult(events=[])


class _OutboxUnitTestCommandAction(AbstractCommandAction):
    async def execute_command(self, cmd: Command) -> Result | None:
        return None


@pytest.fixture
def outbox_command_action_with_memory_outbox(outbox_in_memory_repo: InMemoryOutbox) -> AbstractCommandAction:
    return _OutboxUnitTestCommandAction(
        uow=None,
        logger=StubLogger(),
        outbox=outbox_in_memory_repo,
        domain_service=_StubDomainService(repo=AbstractRepo()),
    )


@pytest.fixture
def outbox_event_dto_factory():
    def _func(**kwargs) -> OutboxEventRepoOutputDTO:
        cid = uuid.uuid4()
        eid = uuid.uuid4()
        base: dict = {
            'id': 1,
            'uuid': eid,
            'status': OutboxEventStatusesEnum.NEW,
            'type': InboxOutboxEventTypesEnum.DOMAIN,
            'name': 'pytest.OutboxSample',
            'source': 'shared_kernel.tests',
            'version': 1,
            'payload': {'n': 1},
            'retry_count': None,
            'last_error': None,
            'published_at': None,
            'last_failed_at': None,
            'correlation_id': cid,
            'trace_id': uuid.uuid4(),
        }
        base.update(**kwargs)
        return OutboxEventRepoOutputDTO(**base)

    return _func


@pytest.fixture
def create_outbox_seed_dto_factory():
    def _func(**kwargs) -> OutboxEventRepoOutputDTO:
        cid = uuid.uuid4()
        eid = uuid.uuid4()
        base: dict = {
            'id': 0,
            'uuid': eid,
            'status': OutboxEventStatusesEnum.NEW,
            'type': InboxOutboxEventTypesEnum.DOMAIN,
            'name': 'pytest.OutboxSample',
            'source': 'shared_kernel.tests',
            'version': 1,
            'payload': {'n': 1},
            'correlation_id': cid,
            'trace_id': uuid.uuid4(),
            'retry_count': None,
            'last_error': None,
            'published_at': None,
            'last_failed_at': None,
        }
        base.update(**kwargs)
        return OutboxEventRepoOutputDTO(**base)

    return _func


@pytest.fixture
def outbox_row_status(outbox_in_memory_repo: InMemoryOutbox):
    async def _status(id: int) -> OutboxEventStatusesEnum:
        async with outbox_in_memory_repo._lock:
            row = outbox_in_memory_repo._events[id]
            return row.status

    return _status
