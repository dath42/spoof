from __future__ import annotations

import pytest

from src.shared_kernel.adapters.inbox.queue_mapper import QueueMapper
from src.shared_kernel.adapters.inbox.subscriber import InboxEventSubscriber
from src.shared_kernel.application.enums import InboxEventStatusesEnum


class TestInboxEventSubscriber:
    @pytest.fixture(autouse=True)
    def setup(self, unit_sample_action) -> None:
        self.INBOX_UNIT_SAMPLE_ACTION = unit_sample_action

    def test_define_actions__known_action_names__stores_actions(
        self,
        inbox_event_subscriber: InboxEventSubscriber,
    ) -> None:
        # act
        inbox_event_subscriber._define_actions([self.INBOX_UNIT_SAMPLE_ACTION])

        # assert
        assert inbox_event_subscriber._action == [self.INBOX_UNIT_SAMPLE_ACTION]

    def test_define_actions__empty_action_names__uses_all_mapper_actions(
        self,
        inbox_event_subscriber: InboxEventSubscriber,
        queue_mapper: QueueMapper,
    ) -> None:
        # act
        inbox_event_subscriber._define_actions([])

        # assert
        assert set(inbox_event_subscriber._action) == set(queue_mapper.mapping.keys())

    def test_define_actions__empty_mapper__raises_value_error(
        self,
        inbox_event_subscriber: InboxEventSubscriber,
    ) -> None:
        # arrange
        inbox_event_subscriber._queue_mapper = QueueMapper()

        # act & assert
        with pytest.raises(ValueError, match='Нет обработчиков событий'):
            inbox_event_subscriber._define_actions([])

    def test_prepare_events__valid_payload__returns_command_without_error(
        self,
        inbox_event_subscriber: InboxEventSubscriber,
        inbox_event_dto_factory,
    ) -> None:
        # arrange
        event = inbox_event_dto_factory(payload={'value': 7})

        # act
        prepared = inbox_event_subscriber._prepare_events([event])

        # assert
        assert len(prepared) == 1
        assert prepared[0].error is None
        assert prepared[0].command is not None
        assert prepared[0].command.value == 7

    def test_prepare_events__invalid_payload__returns_error_without_command(
        self,
        inbox_event_subscriber: InboxEventSubscriber,
        inbox_event_dto_factory,
    ) -> None:
        # arrange
        event = inbox_event_dto_factory(payload={'bad': 1})

        # act
        prepared = inbox_event_subscriber._prepare_events([event])

        # assert
        assert len(prepared) == 1
        assert prepared[0].command is None
        assert prepared[0].error is not None

    @pytest.mark.asyncio
    async def test_handle_events__one_valid_event__returns_processed_update(
        self,
        inbox_event_subscriber: InboxEventSubscriber,
        inbox_event_dto_factory,
        app_success,
    ) -> None:
        # arrange
        event = inbox_event_dto_factory(id=1)

        # act
        updates = await inbox_event_subscriber._handle_events([event])

        # assert
        assert len(updates) == 1
        assert updates[0].id == 1
        assert updates[0].status == InboxEventStatusesEnum.PROCESSED
        assert updates[0].retry_count == 0
        assert len(app_success.command_calls) == 1

    @pytest.mark.asyncio
    async def test_handle_events__command_error_retry_count_none__returns_failed_with_retry_zero(
        self,
        inbox_event_subscriber: InboxEventSubscriber,
        inbox_event_dto_factory,
        app_error,
    ) -> None:
        # arrange
        inbox_event_subscriber._app = app_error
        event = inbox_event_dto_factory(id=2, retry_count=None)

        # act
        updates = await inbox_event_subscriber._handle_events([event])

        # assert
        assert len(updates) == 1
        assert updates[0].status == InboxEventStatusesEnum.FAILED
        assert updates[0].retry_count == 0

    @pytest.mark.asyncio
    async def test_handle_events__command_error_retry_below_max__returns_failed_with_incremented_retry(
        self,
        inbox_event_subscriber: InboxEventSubscriber,
        inbox_event_dto_factory,
        app_error,
    ) -> None:
        # arrange
        inbox_event_subscriber._app = app_error
        inbox_event_subscriber._max_retries = 3
        event = inbox_event_dto_factory(id=3, retry_count=1)

        # act
        updates = await inbox_event_subscriber._handle_events([event])

        # assert
        assert len(updates) == 1
        assert updates[0].status == InboxEventStatusesEnum.FAILED
        assert updates[0].retry_count == 2

    @pytest.mark.asyncio
    async def test_handle_events__command_error_retry_at_max__returns_dead_with_incremented_retry(
        self,
        inbox_event_subscriber: InboxEventSubscriber,
        inbox_event_dto_factory,
        app_error,
    ) -> None:
        # arrange
        inbox_event_subscriber._app = app_error
        inbox_event_subscriber._max_retries = 3
        event = inbox_event_dto_factory(id=4, retry_count=3)

        # act
        updates = await inbox_event_subscriber._handle_events([event])

        # assert
        assert len(updates) == 1
        assert updates[0].status == InboxEventStatusesEnum.DEAD
        assert updates[0].retry_count == 4

    @pytest.mark.asyncio
    async def test_handle_events__invalid_payload__returns_dead_update_without_calling_app(
        self,
        inbox_event_subscriber: InboxEventSubscriber,
        inbox_event_dto_factory,
        app_success,
    ) -> None:
        # arrange
        event = inbox_event_dto_factory(id=5, payload={'bad': 1})

        # act
        updates = await inbox_event_subscriber._handle_events([event])

        # assert
        assert len(updates) == 1
        assert updates[0].status == InboxEventStatusesEnum.DEAD
        assert updates[0].last_error is not None
        assert len(app_success.command_calls) == 0
