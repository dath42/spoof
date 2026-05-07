from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from src.shared_kernel.application.enums import InboxEventStatusesEnum
from src.shared_kernel.application.inbox.dto import UpdateInboxEventRepoInput


class TestInboxRmqSubscriber:
    @pytest.mark.asyncio
    async def test_is_duplicate_processed__when_false__returns_false(
        self,
        inbox_subscriber_factory,
        inbox_envelope_factory,
    ) -> None:
        # arrange
        env, _ = inbox_envelope_factory()
        subscriber = inbox_subscriber_factory(is_duplicate_processed=False)

        # act
        is_dup = await subscriber._is_duplicate_processed(env)

        # assert
        assert is_dup is False

    @pytest.mark.asyncio
    async def test_is_duplicate_processed__when_true__returns_true(
        self,
        inbox_subscriber_factory,
        inbox_envelope_factory,
    ) -> None:
        # arrange
        env, _ = inbox_envelope_factory()
        subscriber = inbox_subscriber_factory(is_duplicate_processed=True)

        # act
        is_dup = await subscriber._is_duplicate_processed(env)

        # assert
        assert is_dup is True

    @pytest.mark.asyncio
    async def test_persist_received__valid_payload__inserts_received_row(
        self,
        inbox_subscriber_factory,
        inbox_envelope_factory,
        inbox_incoming_message_factory,
        inbox_fetch_row,
        inbox_sample_schema,
    ) -> None:
        # arrange
        env, _ = inbox_envelope_factory()
        domain = inbox_sample_schema.model_validate(env.payload)
        subscriber = inbox_subscriber_factory()

        # act
        _id = await subscriber._persist_received(env, domain)

        # assert
        assert _id is not None
        row = await inbox_fetch_row(_id)
        assert row.status == InboxEventStatusesEnum.RECEIVED
        assert row.name == env.event
        assert row.correlation_id == env.correlation_id
        assert row.payload == domain.model_dump(mode='json', serialize_as_any=True)

    @pytest.mark.asyncio
    async def test_mark_processing__received_row__updates_status_in_repo(
        self,
        inbox_subscriber_factory,
        inbox_create_dto_factory,
        inbox_in_memory_repo,
        inbox_fetch_row,
    ) -> None:
        # arrange
        _id = await inbox_in_memory_repo.add(
            inbox_create_dto_factory(),
        )
        subscriber = inbox_subscriber_factory()

        # act
        await subscriber._mark_processing(_id)

        # assert
        row = await inbox_fetch_row(_id)
        assert row.status == InboxEventStatusesEnum.PROCESSING

    @pytest.mark.asyncio
    async def test_mark_processed__row__sets_processed_in_repo(
        self,
        inbox_subscriber_factory,
        inbox_create_dto_factory,
        inbox_in_memory_repo,
        inbox_fetch_row,
    ) -> None:
        # arrange
        _id = await inbox_in_memory_repo.add(
            inbox_create_dto_factory(),
        )
        await inbox_in_memory_repo.update(
            [UpdateInboxEventRepoInput(id=_id, status=InboxEventStatusesEnum.PROCESSING)],
        )
        subscriber = inbox_subscriber_factory()

        # act
        await subscriber._mark_processed(_id)

        # assert
        row = await inbox_fetch_row(_id)
        assert row.status == InboxEventStatusesEnum.PROCESSED

    @pytest.mark.asyncio
    async def test_mark_failed__row__sets_failed_retry_and_last_error_in_repo(
        self,
        inbox_subscriber_factory,
        inbox_create_dto_factory,
        inbox_in_memory_repo,
        inbox_fetch_row,
    ) -> None:
        # arrange
        _id = await inbox_in_memory_repo.add(
            inbox_create_dto_factory(),
        )
        await inbox_in_memory_repo.update(
            [UpdateInboxEventRepoInput(id=_id, status=InboxEventStatusesEnum.PROCESSING)],
        )
        subscriber = inbox_subscriber_factory()
        err = ValueError('domain failure')

        # act
        await subscriber._mark_failed(_id, err)

        # assert
        row = await inbox_fetch_row(_id)
        assert row.status == InboxEventStatusesEnum.FAILED
        assert row.retry_count == 0
        assert row.last_error == 'domain failure'

    @pytest.mark.asyncio
    async def test_handle_message__invalid_envelope_body__nacks_without_repo_insert(
        self,
        inbox_subscriber_factory,
        inbox_incoming_message_factory,
        inbox_repo_row_count,
    ) -> None:
        # arrange
        before = await inbox_repo_row_count()
        message = inbox_incoming_message_factory(body=b'not-json')
        subscriber = inbox_subscriber_factory()

        # act
        await subscriber._handle_message(message)

        # assert
        assert await inbox_repo_row_count() == before
        message.nack.assert_awaited_once_with(requeue=False)
        message.ack.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_handle_message__unknown_routing_key__nacks_without_repo_insert(
        self,
        inbox_subscriber_factory,
        inbox_envelope_factory,
        inbox_incoming_message_factory,
        inbox_repo_row_count,
    ) -> None:
        # arrange
        _, body = inbox_envelope_factory()
        before = await inbox_repo_row_count()
        message = inbox_incoming_message_factory(body=body, routing_key='no.schema.for.this')
        subscriber = inbox_subscriber_factory()

        # act
        await subscriber._handle_message(message)

        # assert
        assert await inbox_repo_row_count() == before
        message.nack.assert_awaited_once_with(requeue=False)
        message.ack.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_handle_message__invalid_domain_payload__nacks_without_repo_insert(
        self,
        inbox_subscriber_factory,
        inbox_envelope_factory,
        inbox_incoming_message_factory,
        inbox_repo_row_count,
    ) -> None:
        # arrange
        _, wrong_body = inbox_envelope_factory(payload={'wrong_field': 1})
        before = await inbox_repo_row_count()
        message = inbox_incoming_message_factory(body=wrong_body)
        subscriber = inbox_subscriber_factory()

        # act
        await subscriber._handle_message(message)

        # assert
        assert await inbox_repo_row_count() == before
        message.nack.assert_awaited_once_with(requeue=False)
        message.ack.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_handle_message__already_processed_duplicate__acks_without_new_row(
        self,
        inbox_subscriber_factory,
        inbox_envelope_factory,
        inbox_incoming_message_factory,
        inbox_repo_row_count,
    ) -> None:
        # arrange
        _, body = inbox_envelope_factory()
        before = await inbox_repo_row_count()
        message = inbox_incoming_message_factory(body=body)
        subscriber = inbox_subscriber_factory(is_duplicate_processed=True)

        # act
        await subscriber._handle_message(message)

        # assert
        assert await inbox_repo_row_count() == before
        message.ack.assert_awaited_once()
        message.nack.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_handle_message__handle_success__persists_processed_and_ack(
        self,
        inbox_subscriber_factory,
        inbox_envelope_factory,
        inbox_incoming_message_factory,
        inbox_fetch_row,
        inbox_sample_event_name: str,
    ) -> None:
        # arrange
        _, body = inbox_envelope_factory()
        message = inbox_incoming_message_factory(body=body)
        subscriber = inbox_subscriber_factory(handle_raises=False)

        # act
        await subscriber._handle_message(message)

        # assert
        message.ack.assert_awaited_once()
        message.nack.assert_not_awaited()
        row = await inbox_fetch_row(1)
        assert row.status == InboxEventStatusesEnum.PROCESSED
        assert row.name == inbox_sample_event_name

    @pytest.mark.asyncio
    async def test_handle_message__handle_raises__marks_failed_and_ack_was_sent_before_handle(
        self,
        inbox_subscriber_factory,
        inbox_envelope_factory,
        inbox_incoming_message_factory,
        inbox_fetch_row,
    ) -> None:
        # arrange
        _, body = inbox_envelope_factory()
        message = inbox_incoming_message_factory(body=body)
        subscriber = inbox_subscriber_factory(handle_raises=True)

        # act
        await subscriber._handle_message(message)

        # assert
        message.ack.assert_awaited_once()
        row = await inbox_fetch_row(1)
        assert row.status == InboxEventStatusesEnum.FAILED
        assert row.retry_count == 0
        assert 'inbox handle test failure' in (row.last_error or '')

    @pytest.mark.asyncio
    async def test_handle_message__ack_raises_after_persist__leaves_row_received_and_skips_handle(
        self,
        inbox_subscriber_factory,
        inbox_envelope_factory,
        inbox_incoming_message_factory,
        inbox_fetch_row,
    ) -> None:
        # arrange
        _, body = inbox_envelope_factory()
        message = inbox_incoming_message_factory(body=body)
        message.ack = AsyncMock(side_effect=RuntimeError('ack failed'))
        subscriber = inbox_subscriber_factory(handle_raises=False)
        handle_mock = AsyncMock(wraps=subscriber.handle)
        subscriber.handle = handle_mock  # type: ignore[method-assign]

        # act
        await subscriber._handle_message(message)

        # assert
        row = await inbox_fetch_row(1)
        assert row.status == InboxEventStatusesEnum.RECEIVED
        handle_mock.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_start__connect_robust_raises__reraises_and_does_not_open_channel(
        self,
        inbox_subscriber_factory,
        inbox_connect_robust_mock: AsyncMock,
    ) -> None:
        # arrange
        subscriber = inbox_subscriber_factory()

        # act
        with pytest.raises(ConnectionError):
            await subscriber.start()

        # assert
        inbox_connect_robust_mock.assert_awaited_once()
