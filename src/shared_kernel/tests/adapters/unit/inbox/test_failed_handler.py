from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.adapters.inbox.failed_handler import InboxEventFailedHandler
from src.shared_kernel.adapters.inbox.inbox import InMemoryInbox
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.enums import InboxEventStatusesEnum
from src.shared_kernel.application.inbox.dto import UpdateInboxEventRepoInput


class TestInboxEventFailedHandler:
    @pytest.mark.asyncio
    async def test_inbox_event_failed_handler__successful_handle__row_status_processed_in_repo(
        self,
        inbox_in_memory_repo: InMemoryInbox,
        inbox_in_memory_uow: AsyncInMemoryUnitOfWork,
        inbox_subscriber_factory,
        inbox_create_dto_factory,
        inbox_fetch_row,
        inbox_sample_event_name: str,
    ) -> None:
        # arrange
        _id = await inbox_in_memory_repo.add(
            inbox_create_dto_factory(name=inbox_sample_event_name),
        )
        await inbox_in_memory_repo.update(
            [
                UpdateInboxEventRepoInput(
                    id=_id,
                    status=InboxEventStatusesEnum.FAILED,
                    retry_count=0,
                    last_error='previous',
                ),
            ],
        )
        subscriber = inbox_subscriber_factory(handle_raises=False)
        handle_mock = AsyncMock(wraps=subscriber.handle)
        subscriber.handle = handle_mock  # type: ignore[method-assign]
        handler = InboxEventFailedHandler(
            inbox=inbox_in_memory_repo,
            uow=inbox_in_memory_uow,
            subscribers=[subscriber],
            logger=StubLogger(),
            max_retry_count=3,
            idle_timeout_ms=0,
            chunk_size=10,
            idle_backoff_batch_threshold=1,
        )

        # act
        await handler._process_events()

        # assert
        handle_mock.assert_awaited_once()
        row = await inbox_fetch_row(_id)
        assert row.status == InboxEventStatusesEnum.PROCESSED

    @pytest.mark.asyncio
    async def test_inbox_event_failed_handler__received_and_failed_rows_in_repo__only_failed_row_updated(
        self,
        inbox_in_memory_repo: InMemoryInbox,
        inbox_in_memory_uow: AsyncInMemoryUnitOfWork,
        inbox_subscriber_factory,
        inbox_create_dto_factory,
        inbox_fetch_row,
        inbox_sample_event_name: str,
    ) -> None:
        # arrange
        failed_id = await inbox_in_memory_repo.add(
            inbox_create_dto_factory(name=inbox_sample_event_name),
        )
        await inbox_in_memory_repo.update(
            [UpdateInboxEventRepoInput(id=failed_id, status=InboxEventStatusesEnum.FAILED, retry_count=0)],
        )
        received_id = await inbox_in_memory_repo.add(
            inbox_create_dto_factory(name=inbox_sample_event_name),
        )
        subscriber = inbox_subscriber_factory(handle_raises=False)
        handler = InboxEventFailedHandler(
            inbox=inbox_in_memory_repo,
            uow=inbox_in_memory_uow,
            subscribers=[subscriber],
            logger=StubLogger(),
            max_retry_count=3,
            idle_timeout_ms=0,
            chunk_size=10,
            idle_backoff_batch_threshold=1,
        )

        # act
        await handler._process_events()

        # assert
        failed_row = await inbox_fetch_row(failed_id)
        received_row = await inbox_fetch_row(received_id)
        assert failed_row.status == InboxEventStatusesEnum.PROCESSED
        assert received_row.status == InboxEventStatusesEnum.RECEIVED

    @pytest.mark.asyncio
    async def test_inbox_event_failed_handler__handle_raises__row_failed_with_incremented_retry(
        self,
        inbox_in_memory_repo: InMemoryInbox,
        inbox_in_memory_uow: AsyncInMemoryUnitOfWork,
        inbox_subscriber_factory,
        inbox_create_dto_factory,
        inbox_fetch_row,
        inbox_sample_event_name: str,
    ) -> None:
        # arrange
        _id = await inbox_in_memory_repo.add(
            inbox_create_dto_factory(name=inbox_sample_event_name),
        )
        await inbox_in_memory_repo.update(
            [UpdateInboxEventRepoInput(id=_id, status=InboxEventStatusesEnum.FAILED, retry_count=0)],
        )
        subscriber = inbox_subscriber_factory(handle_raises=True)
        handler = InboxEventFailedHandler(
            inbox=inbox_in_memory_repo,
            uow=inbox_in_memory_uow,
            subscribers=[subscriber],
            logger=StubLogger(),
            max_retry_count=3,
            idle_timeout_ms=0,
            chunk_size=10,
            idle_backoff_batch_threshold=1,
        )

        # act
        await handler._process_events()

        # assert
        row = await inbox_fetch_row(_id)
        assert row.status == InboxEventStatusesEnum.FAILED
        assert row.retry_count == 1
        assert row.last_error is not None
        assert 'inbox handle test failure' in row.last_error

    @pytest.mark.asyncio
    async def test_inbox_event_failed_handler__handle_raises_when_retry_equals_max__row_status_dead(
        self,
        inbox_in_memory_repo: InMemoryInbox,
        inbox_in_memory_uow: AsyncInMemoryUnitOfWork,
        inbox_subscriber_factory,
        inbox_create_dto_factory,
        inbox_fetch_row,
        inbox_sample_event_name: str,
    ) -> None:
        # arrange
        max_retry = 2
        _id = await inbox_in_memory_repo.add(
            inbox_create_dto_factory(name=inbox_sample_event_name),
        )
        await inbox_in_memory_repo.update(
            [UpdateInboxEventRepoInput(id=_id, status=InboxEventStatusesEnum.FAILED, retry_count=max_retry)],
        )
        subscriber = inbox_subscriber_factory(handle_raises=True)
        handler = InboxEventFailedHandler(
            inbox=inbox_in_memory_repo,
            uow=inbox_in_memory_uow,
            subscribers=[subscriber],
            logger=StubLogger(),
            max_retry_count=max_retry,
            idle_timeout_ms=0,
            chunk_size=10,
            idle_backoff_batch_threshold=1,
        )

        # act
        await handler._process_events()

        # assert
        row = await inbox_fetch_row(_id)
        assert row.status == InboxEventStatusesEnum.DEAD
        assert 'inbox handle test failure' in (row.last_error or '')

    @pytest.mark.asyncio
    async def test_inbox_event_failed_handler__invalid_payload__row_failed_without_calling_handle(
        self,
        inbox_in_memory_repo: InMemoryInbox,
        inbox_in_memory_uow: AsyncInMemoryUnitOfWork,
        inbox_subscriber_factory,
        inbox_create_dto_factory,
        inbox_fetch_row,
        inbox_sample_event_name: str,
    ) -> None:
        # arrange
        _id = await inbox_in_memory_repo.add(
            inbox_create_dto_factory(
                name=inbox_sample_event_name,
                payload={'wrong_field': 1},
            ),
        )
        await inbox_in_memory_repo.update(
            [UpdateInboxEventRepoInput(id=_id, status=InboxEventStatusesEnum.FAILED, retry_count=0)],
        )
        subscriber = inbox_subscriber_factory(handle_raises=False)
        handle_mock = AsyncMock(wraps=subscriber.handle)
        subscriber.handle = handle_mock  # type: ignore[method-assign]
        handler = InboxEventFailedHandler(
            inbox=inbox_in_memory_repo,
            uow=inbox_in_memory_uow,
            subscribers=[subscriber],
            logger=StubLogger(),
            max_retry_count=3,
            idle_timeout_ms=0,
            chunk_size=10,
            idle_backoff_batch_threshold=1,
        )

        # act
        await handler._process_events()

        # assert
        handle_mock.assert_not_awaited()
        row = await inbox_fetch_row(_id)
        assert row.status == InboxEventStatusesEnum.FAILED
        assert row.retry_count == 1
        assert row.last_error is not None
