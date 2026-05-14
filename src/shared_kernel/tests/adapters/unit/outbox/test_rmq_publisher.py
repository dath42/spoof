from __future__ import annotations

import asyncio
import datetime as dt
from unittest.mock import AsyncMock, MagicMock, patch

import aio_pika
import orjson
import pytest

import src.shared_kernel.adapters.outbox.rmq_publisher as rmq_mod
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.adapters.outbox.outbox import InMemoryOutbox
from src.shared_kernel.adapters.outbox.rmq_publisher import OutboxRmqPublisher
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum, OutboxEventStatusesEnum
from src.shared_kernel.application.outbox.dto import (
    GetOutboxEventsRepoOutput,
    UpdateOutboxEventRepoInput,
)


class TestOutboxRMQPublisher:
    @pytest.mark.asyncio
    async def test_prepare_outbox_message__default_event__returns_matching_body_headers_and_routing(
        self,
        outbox_rmq_publisher: OutboxRmqPublisher,
        outbox_event_dto_factory,
    ) -> None:
        # arrange
        event = outbox_event_dto_factory()

        # act
        prepared = outbox_rmq_publisher._prepare_outbox_message(event)

        # assert
        expected_routing_key = f'{event.source}.{event.name}' + (
            f'.v{event.version}' if event.version is not None else ''
        )
        assert prepared.routing_key == expected_routing_key
        body = orjson.loads(prepared.body)
        assert body['event'] == event.name
        expected_event_type = event.type.value if isinstance(event.type, InboxOutboxEventTypesEnum) else event.type
        assert body['event_type'] == expected_event_type
        assert body['payload'] == event.payload
        assert prepared.headers.get('correlation_id') == str(event.correlation_id)
        assert prepared.headers.get('trace_id') == (str(event.trace_id) if event.trace_id else '')

    @pytest.mark.asyncio
    async def test_publish_event__after_ensure_connected__publishes_persistent_json_message(
        self,
        outbox_rmq_publisher: OutboxRmqPublisher,
        rmq_connect_mock: dict,
        outbox_event_dto_factory,
    ) -> None:
        # arrange
        await outbox_rmq_publisher._ensure_connected()
        event = outbox_event_dto_factory()

        # act
        await outbox_rmq_publisher._publish_event(event)

        # assert
        fake_exchange = rmq_connect_mock['exchange']
        fake_exchange.publish.assert_awaited_once()
        call = fake_exchange.publish.await_args
        message, kwargs = call[0][0], call[1]
        assert isinstance(message, aio_pika.Message)
        assert message.content_type == 'application/json'
        assert message.delivery_mode == aio_pika.DeliveryMode.PERSISTENT
        expected_routing_key = f'{event.source}.{event.name}' + (
            f'.v{event.version}' if event.version is not None else ''
        )
        assert kwargs['routing_key'] == expected_routing_key
        assert orjson.loads(message.body)['event'] == event.name

    @pytest.mark.asyncio
    async def test_publish__one_new_event__claims_publishes_and_marks_published(
        self,
        outbox_in_memory_repo: InMemoryOutbox,
        outbox_rmq_publisher: OutboxRmqPublisher,
        rmq_connect_mock: dict,
        create_outbox_seed_dto_factory,
        outbox_row_status,
    ) -> None:
        # arrange
        await outbox_in_memory_repo.seed_from_create_dto([create_outbox_seed_dto_factory()])
        await outbox_rmq_publisher._ensure_connected()
        sleep_target = 'src.shared_kernel.adapters.outbox.rmq_publisher.asyncio.sleep'

        # act
        with patch(sleep_target, new_callable=AsyncMock):
            await outbox_rmq_publisher._publish()

        # assert
        rmq_connect_mock['exchange'].publish.assert_awaited_once()
        assert await outbox_row_status(1) == OutboxEventStatusesEnum.PUBLISHED

    @pytest.mark.asyncio
    async def test_publish__two_new_rows_chunk_one__claims_only_first_by_order(
        self,
        outbox_in_memory_repo: InMemoryOutbox,
        outbox_rmq_publisher: OutboxRmqPublisher,
        outbox_row_status,
        create_outbox_seed_dto_factory,
    ) -> None:
        # arrange
        outbox_rmq_publisher._chunk_size = 1
        await outbox_in_memory_repo.seed_from_create_dto(
            [
                create_outbox_seed_dto_factory(name='claim.order.a'),
            ],
        )
        await outbox_in_memory_repo.seed_from_create_dto(
            [
                create_outbox_seed_dto_factory(name='claim.order.b'),
            ],
        )
        await outbox_rmq_publisher._ensure_connected()

        # act
        await outbox_rmq_publisher._publish()

        # assert
        assert await outbox_row_status(1) == OutboxEventStatusesEnum.PUBLISHED
        assert await outbox_row_status(2) == OutboxEventStatusesEnum.NEW

    @pytest.mark.asyncio
    async def test_publish__no_new_rows__sleeps_idle_timeout(
        self,
        outbox_in_memory_repo: InMemoryOutbox,
        outbox_rmq_publisher: OutboxRmqPublisher,
    ) -> None:
        # arrange
        await outbox_rmq_publisher._ensure_connected()
        sleep_target = 'src.shared_kernel.adapters.outbox.rmq_publisher.asyncio.sleep'

        # act
        with patch(sleep_target, new_callable=AsyncMock) as sleep_mock:
            await outbox_rmq_publisher._publish()

        # assert
        sleep_mock.assert_awaited_once_with(outbox_rmq_publisher._idle_timeout_ms / 1000)

    @pytest.mark.asyncio
    async def test_publish__two_events_fits_chunk__does_not_sleep_after_processing(
        self,
        outbox_in_memory_repo: InMemoryOutbox,
        outbox_rmq_publisher: OutboxRmqPublisher,
        rmq_connect_mock: dict,
        create_outbox_seed_dto_factory,
    ) -> None:
        # arrange
        outbox_rmq_publisher._chunk_size = 2
        await outbox_in_memory_repo.seed_from_create_dto(
            [
                create_outbox_seed_dto_factory(name='a.one'),
                create_outbox_seed_dto_factory(name='a.two'),
            ],
        )
        await outbox_rmq_publisher._ensure_connected()
        sleep_target = 'src.shared_kernel.adapters.outbox.rmq_publisher.asyncio.sleep'

        # act
        with patch(sleep_target, new_callable=AsyncMock) as sleep_mock:
            await outbox_rmq_publisher._publish()

        # assert
        sleep_mock.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_publish__failed_publish__persists_failed_via_outbox(
        self,
        outbox_in_memory_repo: InMemoryOutbox,
        outbox_rmq_publisher: OutboxRmqPublisher,
        outbox_row_status,
        create_outbox_seed_dto_factory,
    ) -> None:
        # arrange
        await outbox_in_memory_repo.seed_from_create_dto([create_outbox_seed_dto_factory()])
        await outbox_rmq_publisher._ensure_connected()
        assert outbox_rmq_publisher._exchange is not None
        outbox_rmq_publisher._exchange.publish = AsyncMock(side_effect=RuntimeError('rmq publish failed'))

        # act
        await outbox_rmq_publisher._publish()

        # assert
        assert await outbox_row_status(1) == OutboxEventStatusesEnum.FAILED
        async with outbox_in_memory_repo._lock:
            assert 'Не удалось опубликовать сообщение в RabbitMQ' in (outbox_in_memory_repo._events[1].last_error or '')

    @pytest.mark.asyncio
    async def test_start__stop_set_before_loop__connects_then_closes_rmq(
        self,
        outbox_in_memory_repo: InMemoryOutbox,
        rmq_connect_mock: dict,
    ) -> None:
        # arrange
        publisher = OutboxRmqPublisher(
            outbox=outbox_in_memory_repo,
            uow=AsyncInMemoryUnitOfWork(),
            broker_url='amqp://guest:guest@127.0.0.1:5672/%2F',
            exchange_name='pytest.outbox',
            chunk_size=10,
            idle_timeout_ms=100,
            idle_backoff_batch_threshold=1,
            max_retries=5,
            logger=StubLogger(),
        )
        stop = asyncio.Event()
        stop.set()
        publisher._publish = AsyncMock()  # type: ignore[method-assign]

        # act
        await publisher.start(stop=stop)

        # assert
        rmq_connect_mock['connect'].assert_awaited()
        rmq_connect_mock['channel'].close.assert_awaited()
        rmq_connect_mock['connection'].close.assert_awaited()

    @pytest.mark.asyncio
    async def test_publish_failed_outbox__failed_row_under_max_retries__publishes_and_sets_published(
        self,
        outbox_in_memory_failed_outbox: InMemoryOutbox,
        outbox_rmq_publisher_failed: OutboxRmqPublisher,
        outbox_failed_row_status,
        rmq_connect_mock: dict,
        create_outbox_seed_dto_factory,
        outbox_row_status,
    ) -> None:
        # arrange
        await outbox_in_memory_failed_outbox.seed_from_create_dto(
            [create_outbox_seed_dto_factory()],
            initial_status=OutboxEventStatusesEnum.FAILED,
        )
        async with outbox_in_memory_failed_outbox._lock:
            outbox_in_memory_failed_outbox._events[1].retry_count = 0
        await outbox_rmq_publisher_failed._ensure_connected()

        # act
        await outbox_rmq_publisher_failed._publish()

        # assert
        rmq_connect_mock['exchange'].publish.assert_awaited_once()
        assert await outbox_failed_row_status(1) == OutboxEventStatusesEnum.PUBLISHED

    @pytest.mark.asyncio
    async def test_publish_failed_outbox__failed_publish_when_incremented_retry_reaches_max__marks_dead(
        self,
        outbox_in_memory_failed_outbox: InMemoryOutbox,
        outbox_failed_row_status,
        rmq_connect_mock: dict,
        create_outbox_seed_dto_factory,
    ) -> None:
        # arrange: после неудачной публикации счётчик = prior_retry + 1; при равенстве max_retries — DEAD
        publisher = OutboxRmqPublisher(
            outbox=outbox_in_memory_failed_outbox,
            uow=AsyncInMemoryUnitOfWork(),
            broker_url='amqp://guest:guest@127.0.0.1:5672/%2F',
            exchange_name='pytest.outbox',
            chunk_size=10,
            idle_timeout_ms=100,
            idle_backoff_batch_threshold=1,
            max_retries=2,
            logger=StubLogger(),
        )
        await outbox_in_memory_failed_outbox.seed_from_create_dto(
            [create_outbox_seed_dto_factory()],
            initial_status=OutboxEventStatusesEnum.FAILED,
        )
        async with outbox_in_memory_failed_outbox._lock:
            outbox_in_memory_failed_outbox._events[1].retry_count = 1
            outbox_in_memory_failed_outbox._events[1].last_error = 'prior'
        await publisher._ensure_connected()
        assert publisher._exchange is not None
        publisher._exchange.publish = AsyncMock(side_effect=RuntimeError('rmq publish failed'))

        # act
        await publisher._publish()

        # assert
        rmq_connect_mock['exchange'].publish.assert_awaited_once()
        assert await outbox_failed_row_status(1) == OutboxEventStatusesEnum.DEAD

    @pytest.mark.asyncio
    async def test_publish__failed_publish_when_incremented_retry_reaches_max__update_events_dead(
        self,
        outbox_rmq_publisher: OutboxRmqPublisher,
        outbox_event_dto_factory,
    ) -> None:
        # arrange: prior retry_count=1, max_retries=2 → после ошибки publish счётчик 2 == max → DEAD
        failed_at_threshold = outbox_event_dto_factory(
            status=OutboxEventStatusesEnum.FAILED,
            retry_count=1,
        )
        outbox_rmq_publisher._max_retries = 2
        outbox_rmq_publisher._get_events = AsyncMock(  # type: ignore[method-assign]
            return_value=GetOutboxEventsRepoOutput(total_count=1, events=[failed_at_threshold]),
        )
        outbox_rmq_publisher._publish_event = AsyncMock(side_effect=RuntimeError('rmq failed'))  # type: ignore[method-assign]
        outbox_rmq_publisher._update_events = AsyncMock()  # type: ignore[method-assign]

        # act
        await outbox_rmq_publisher._publish()

        # assert
        outbox_rmq_publisher._publish_event.assert_awaited_once_with(failed_at_threshold)
        outbox_rmq_publisher._update_events.assert_awaited_once()
        update_payload = outbox_rmq_publisher._update_events.await_args.args[0]
        assert len(update_payload) == 1
        assert update_payload[0].id == failed_at_threshold.id
        assert update_payload[0].status == OutboxEventStatusesEnum.DEAD

    @pytest.mark.asyncio
    async def test_publish_failed_outbox__empty_queue__sleeps_failed_idle_timeout(
        self,
        outbox_in_memory_failed_outbox: InMemoryOutbox,
        outbox_rmq_publisher_failed: OutboxRmqPublisher,
        rmq_connect_mock: dict,
    ) -> None:
        # arrange
        await outbox_rmq_publisher_failed._ensure_connected()
        sleep_target = 'src.shared_kernel.adapters.outbox.rmq_publisher.asyncio.sleep'

        # act
        with patch(sleep_target, new_callable=AsyncMock) as sleep_mock:
            await outbox_rmq_publisher_failed._publish()

        # assert
        sleep_mock.assert_awaited_once_with(outbox_rmq_publisher_failed._idle_timeout_ms / 1000)

    @pytest.mark.asyncio
    async def test_connect_rmq__connection_refused__raises_connection_error(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        # arrange
        connect = AsyncMock(side_effect=ConnectionError('refused'))
        monkeypatch.setattr(rmq_mod.aio_pika, 'connect', connect)
        publisher = OutboxRmqPublisher(
            outbox=MagicMock(),
            uow=AsyncInMemoryUnitOfWork(),
            broker_url='amqp://guest:guest@127.0.0.1:5672/%2F',
            exchange_name='x',
            chunk_size=1,
            idle_timeout_ms=0,
            idle_backoff_batch_threshold=1,
            max_retries=0,
            logger=StubLogger(),
        )

        # act
        with pytest.raises(ConnectionError):
            await publisher._connect_rmq()

        # assert
        connect.assert_awaited()

    @pytest.mark.asyncio
    async def test_update_outbox__via_seed_get_and_update_roundtrip_for_published_fields(
        self,
        outbox_in_memory_repo: InMemoryOutbox,
        create_outbox_seed_dto_factory,
    ) -> None:
        # arrange
        await outbox_in_memory_repo.seed_from_create_dto([create_outbox_seed_dto_factory()])
        await outbox_in_memory_repo.get(10)
        now = dt.datetime.now(dt.UTC)

        # act
        await outbox_in_memory_repo.update(
            [
                UpdateOutboxEventRepoInput(
                    id=1,
                    status=OutboxEventStatusesEnum.PUBLISHED,
                    published_at=now,
                    last_error=None,
                ),
            ],
        )

        # assert
        async with outbox_in_memory_repo._lock:
            row = outbox_in_memory_repo._events[1]
        assert row.status == OutboxEventStatusesEnum.PUBLISHED
        assert row.published_at is not None
        assert row.last_error is None

    @pytest.mark.asyncio
    async def test_update_outbox__failed_mapping__writes_status_retry_and_last_error(
        self,
        outbox_in_memory_repo: InMemoryOutbox,
        create_outbox_seed_dto_factory,
    ) -> None:
        # arrange
        await outbox_in_memory_repo.seed_from_create_dto([create_outbox_seed_dto_factory()])
        await outbox_in_memory_repo.get(10)

        # act
        await outbox_in_memory_repo.update(
            [
                UpdateOutboxEventRepoInput(
                    id=1,
                    status=OutboxEventStatusesEnum.FAILED,
                    retry_count=0,
                    last_error='integration failure',
                ),
            ],
        )

        # assert
        async with outbox_in_memory_repo._lock:
            row = outbox_in_memory_repo._events[1]
        assert row.status == OutboxEventStatusesEnum.FAILED
        assert row.retry_count == 0
        assert row.last_error == 'integration failure'
