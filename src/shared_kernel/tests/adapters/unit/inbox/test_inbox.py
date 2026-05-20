from __future__ import annotations

import uuid
from unittest.mock import AsyncMock

import orjson
import pytest

from src.shared_kernel.adapters.inbox.inbox import Inbox
from src.shared_kernel.adapters.inbox.queue_mapper import QueueMapper
from src.shared_kernel.adapters.inbox.schemas import InboxRMQMessage
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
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
    async def test_handle_message__process_raises__nacks_message(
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
        message.nack.assert_awaited_once()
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
