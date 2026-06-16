from __future__ import annotations

import uuid
from unittest.mock import AsyncMock

import orjson
import pytest

from src.shared_kernel.adapters.inbox.exceptions import InboxEventAlreadyExistsException
from src.shared_kernel.adapters.inbox.inbox import Inbox
from src.shared_kernel.adapters.inbox.queue_mapper import QueueMapper
from src.shared_kernel.adapters.inbox.schemas import InboxRMQMessage
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.shared_kernel.domain.exceptions import RepoException
from src.tariffication.adapters.inbox.repo import ReceivedTarifficationInboxInMemoryRepo


class TestInbox:
    @pytest.fixture(autouse=True)
    def setup(self, unit_sample_action, unit_sample_routing_key) -> None:
        self.INBOX_UNIT_SAMPLE_ACTION = unit_sample_action
        self.INBOX_UNIT_SAMPLE_ROUTING_KEY = unit_sample_routing_key

    def test_define_queues__known_action_names__appends_queue_definitions(
        self,
        inbox: Inbox,
    ) -> None:
        # act
        inbox._define_queues([self.INBOX_UNIT_SAMPLE_ACTION])

        # assert
        assert len(inbox._queue_definitions) == 1
        assert inbox._queue_definitions[0].get_name() == self.INBOX_UNIT_SAMPLE_ACTION

    def test_define_queues__empty_action_names__uses_all_mapper_queues(
        self,
        inbox: Inbox,
        queue_mapper: QueueMapper,
    ) -> None:
        # act
        inbox._define_queues([])

        # assert
        assert len(inbox._queue_definitions) == len(queue_mapper.mapping)

    def test_define_queues__unknown_action__raises_value_error(
        self,
        inbox: Inbox,
    ) -> None:
        # act & assert
        with pytest.raises(ValueError, match='Неизвестная очередь'):
            inbox._define_queues(['unknown.action'])

    def test_define_queues__empty_mapper__raises_value_error(
        self,
        inbox: Inbox,
    ) -> None:
        # arrange
        inbox._queue_mapper = QueueMapper()

        # act & assert
        with pytest.raises(ValueError, match='Нет очередей для обработки'):
            inbox._define_queues([])

    def test_get_dlq_name__queue_name__returns_name_with_dlq_suffix(self) -> None:
        # arrange
        queue_name = 'pytest.sample_action'

        # act
        dlq_name = Inbox._get_dlq_name(queue_name)

        # assert
        assert dlq_name == f'{queue_name}{Inbox.DLQ_NAME_SUFFIX}'

    def test_get_retry_count__no_retry_header__returns_none(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        message = rmq_message_factory()

        # act
        retry_count = inbox._get_retry_count(message)

        # assert
        assert retry_count == 0

    def test_get_retry_count__retry_header_present__returns_int_value(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        message = rmq_message_factory(headers={Inbox.RETRY_COUNT_HEADER: 3})

        # act
        retry_count = inbox._get_retry_count(message)

        # assert
        assert retry_count == 4

    def test_build_dlx_headers__existing_headers__sets_retry_count(
        self,
        inbox: Inbox,
    ) -> None:
        # arrange
        headers = {'correlation_id': 'cid-1'}

        # act
        dlx_headers = inbox._build_dlx_headers(headers, retry_count=2)

        # assert
        assert dlx_headers['correlation_id'] == 'cid-1'
        assert dlx_headers[Inbox.RETRY_COUNT_HEADER] == 2

    @pytest.mark.asyncio
    async def test_declare_queue__dlq_mode_disabled__declares_queue_with_dead_letter_exchange(
        self,
        inbox: Inbox,
    ) -> None:
        # arrange
        inbox._define_queues([self.INBOX_UNIT_SAMPLE_ACTION])
        fake_channel = AsyncMock()
        fake_queue = AsyncMock()
        fake_channel.declare_queue = AsyncMock(return_value=fake_queue)
        inbox._channel = fake_channel
        inbox._exchange = AsyncMock()
        inbox._dlx_exchange = AsyncMock()
        queue_definition = inbox._queue_definitions[0]

        # act
        declared_queue = await inbox._declare_queue(queue_definition=queue_definition)

        # assert
        fake_channel.declare_queue.assert_awaited_once_with(
            name=queue_definition.get_name(),
            durable=True,
            arguments={'x-dead-letter-exchange': inbox._dlx_exchange_name},
        )
        fake_queue.bind.assert_awaited()
        bind_exchange = fake_queue.bind.await_args.args[0]
        assert bind_exchange is inbox._exchange
        assert declared_queue is fake_queue

    @pytest.mark.asyncio
    async def test_declare_queue__dlq_mode_enabled__declares_dlq_queue_and_binds_to_dlx_exchange(
        self,
        inbox_dlq: Inbox,
    ) -> None:
        # arrange
        inbox_dlq._define_queues([self.INBOX_UNIT_SAMPLE_ACTION])
        fake_channel = AsyncMock()
        fake_queue = AsyncMock()
        fake_channel.declare_queue = AsyncMock(return_value=fake_queue)
        inbox_dlq._channel = fake_channel
        inbox_dlq._exchange = AsyncMock()
        inbox_dlq._dlx_exchange = AsyncMock()
        queue_definition = inbox_dlq._queue_definitions[0]

        # act
        declared_queue = await inbox_dlq._declare_queue(queue_definition=queue_definition)

        # assert
        fake_channel.declare_queue.assert_awaited_once_with(
            name=Inbox._get_dlq_name(queue_definition.get_name()),
            durable=True,
        )
        fake_queue.bind.assert_awaited()
        bind_exchange = fake_queue.bind.await_args.args[0]
        assert bind_exchange is inbox_dlq._dlx_exchange
        assert declared_queue is fake_queue

    @pytest.mark.asyncio
    async def test_publish_to_dlx__dlx_exchange_initialized__publishes_message_with_retry_count(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        message = rmq_message_factory(headers={'correlation_id': 'cid-1'})
        inbox._dlx_exchange = AsyncMock()

        # act
        await inbox._publish_to_dlx(message=message, retry_count=2)

        # assert
        inbox._dlx_exchange.publish.assert_awaited_once()
        publish_call = inbox._dlx_exchange.publish.await_args
        published_message = publish_call.args[0]
        assert publish_call.kwargs['routing_key'] == message.routing_key
        assert published_message.body == message.body
        assert published_message.headers[Inbox.RETRY_COUNT_HEADER] == 2
        assert published_message.headers['correlation_id'] == 'cid-1'

    @pytest.mark.asyncio
    async def test_publish_to_dlx__dlx_exchange_not_initialized__raises_runtime_error(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        message = rmq_message_factory()
        inbox._dlx_exchange = None

        # act & assert
        with pytest.raises(RuntimeError, match='DLX exchange не инициализирован'):
            await inbox._publish_to_dlx(message=message, retry_count=1)

    @pytest.mark.asyncio
    async def test_handle_repo_failure__retry_count_below_max__publishes_to_dlx_and_acks_message(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        message = rmq_message_factory()
        inbox._max_retries = 5
        inbox._dlx_exchange = AsyncMock()

        # act
        await inbox._handle_repo_failure(message=message, retry_count=3)

        # assert
        inbox._dlx_exchange.publish.assert_awaited_once()
        message.ack.assert_awaited_once()
        message.nack.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_handle_repo_failure__retry_count_exceeds_max__nacks_message_without_requeue(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        message = rmq_message_factory()
        inbox._max_retries = 5
        inbox._dlx_exchange = AsyncMock()

        # act
        await inbox._handle_repo_failure(message=message, retry_count=6)

        # assert
        inbox._dlx_exchange.publish.assert_not_awaited()
        message.nack.assert_awaited_once_with(requeue=False)
        message.ack.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_handle_repo_failure__publish_raises__nacks_message_with_requeue(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        message = rmq_message_factory()
        inbox._max_retries = 5
        inbox._dlx_exchange = AsyncMock()
        inbox._dlx_exchange.publish = AsyncMock(side_effect=RuntimeError('publish failed'))

        # act
        await inbox._handle_repo_failure(message=message, retry_count=1)

        # assert
        message.nack.assert_awaited_once_with(requeue=True)
        message.ack.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_handle_message__process_succeeds__acks_message(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        message = rmq_message_factory()
        inbox._process_message = AsyncMock()

        # act
        await inbox._handle_message(message)

        # assert
        inbox._process_message.assert_awaited_once_with(message)
        message.ack.assert_awaited_once()
        message.nack.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_handle_message__process_raises_non_repo_exception__nacks_message_without_requeue(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        message = rmq_message_factory()
        inbox._process_message = AsyncMock(side_effect=RuntimeError('fail'))

        # act
        await inbox._handle_message(message)

        # assert
        message.nack.assert_awaited_once_with(requeue=False)
        message.ack.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_handle_message__process_raises_repo_exception__publishes_to_dlx_and_acks_message(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        message = rmq_message_factory()
        inbox._max_retries = 5
        inbox._dlx_exchange = AsyncMock()
        inbox._process_message = AsyncMock(side_effect=RepoException('db error'))

        # act
        await inbox._handle_message(message)

        # assert
        inbox._dlx_exchange.publish.assert_awaited_once()
        published_message = inbox._dlx_exchange.publish.await_args.args[0]
        assert published_message.headers[Inbox.RETRY_COUNT_HEADER] == 0
        message.ack.assert_awaited_once()
        message.nack.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_handle_message__process_raises_repo_exception_with_retry_header__increments_retry_count(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        message = rmq_message_factory(headers={Inbox.RETRY_COUNT_HEADER: 2})
        inbox._max_retries = 5
        inbox._dlx_exchange = AsyncMock()
        inbox._process_message = AsyncMock(side_effect=RepoException('db error'))

        # act
        await inbox._handle_message(message)

        # assert
        published_message = inbox._dlx_exchange.publish.await_args.args[0]
        assert published_message.headers[Inbox.RETRY_COUNT_HEADER] == 3
        message.ack.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_handle_message__process_raises_repo_exception_with_max_retries_exceeded__nacks_without_requeue(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        message = rmq_message_factory(headers={Inbox.RETRY_COUNT_HEADER: 5})
        inbox._max_retries = 5
        inbox._dlx_exchange = AsyncMock()
        inbox._process_message = AsyncMock(side_effect=RepoException('db error'))

        # act
        await inbox._handle_message(message)

        # assert
        inbox._dlx_exchange.publish.assert_not_awaited()
        message.nack.assert_awaited_once_with(requeue=False)
        message.ack.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_handle_message__process_raises_inbox_event_already_exists__nacks_message_without_requeue(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        message = rmq_message_factory()
        inbox._process_message = AsyncMock(
            side_effect=InboxEventAlreadyExistsException('duplicate'),
        )

        # act
        await inbox._handle_message(message)

        # assert
        message.nack.assert_awaited_once_with(requeue=False)
        message.ack.assert_not_awaited()

    def test_build_message__valid_message__returns_inbox_rmq_message(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        correlation_id = uuid.uuid4()
        trace_id = uuid.uuid4()
        body = {
            'event_id': str(uuid.uuid4()),
            'event': 'sample_event',
            'event_version': 1,
            'event_type': InboxOutboxEventTypesEnum.DOMAIN.value,
            'source': 'pytest',
            'payload': {'value': 1},
            'correlation_id': str(correlation_id),
            'trace_id': str(trace_id),
        }
        incoming_message = rmq_message_factory(
            body=body,
            routing_key=self.INBOX_UNIT_SAMPLE_ROUTING_KEY,
            headers={'correlation_id': correlation_id, 'trace_id': trace_id},
        )

        # act
        message = inbox._build_message(incoming_message)

        # assert
        assert isinstance(message, InboxRMQMessage)
        assert message.event == 'sample_event'
        assert message.correlation_id == correlation_id
        assert message.trace_id == trace_id

    def test_build_message__invalid_json_body__raises_value_error(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        incoming_message = rmq_message_factory()
        incoming_message.body = b'not-json'

        # act & assert
        with pytest.raises(ValueError, match='Невалидное JSON-тело'):
            inbox._build_message(incoming_message)

    def test_build_message__body_not_matching_schema__raises_value_error(
        self,
        inbox: Inbox,
        rmq_message_factory,
    ) -> None:
        # arrange
        incoming_message = rmq_message_factory(body={'event': 'only_name'})

        # act & assert
        with pytest.raises(ValueError, match='не соответствует схеме'):
            inbox._build_message(incoming_message)

    @pytest.mark.asyncio
    async def test_process_message__valid_message__persists_event_via_repo(
        self,
        inbox: Inbox,
        in_memory_repo: ReceivedTarifficationInboxInMemoryRepo,
        rmq_message_factory,
    ) -> None:
        # arrange
        inbox._define_queues([self.INBOX_UNIT_SAMPLE_ACTION])
        message = rmq_message_factory(routing_key=self.INBOX_UNIT_SAMPLE_ROUTING_KEY)

        # act
        await inbox._process_message(message)

        # assert
        async with in_memory_repo._lock:
            assert len(in_memory_repo._events) == 1
            stored = next(iter(in_memory_repo._events.values()))
        body = orjson.loads(message.body)
        assert stored.uuid == uuid.UUID(body['event_id'])
        assert stored.action == self.INBOX_UNIT_SAMPLE_ACTION
