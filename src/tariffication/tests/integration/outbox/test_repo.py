from __future__ import annotations

import datetime as dt
from collections.abc import Awaitable, Callable
from enum import Enum
from uuid import UUID

import pytest

from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum, OutboxEventStatusesEnum
from src.shared_kernel.application.outbox.dto import OutboxEventRepoOutputDTO, UpdateOutboxEventRepoInput
from src.tariffication.adapters.db.models.outbox import OutboxEvent
from src.tariffication.adapters.outbox.outbox import TarifficationOutbox


class TestTarifficationOutbox:
    @staticmethod
    def normalize_outbox_event_model_field_value_to_string(value: object) -> str:
        if isinstance(value, Enum):
            return str(value.value)
        return str(value)

    @pytest.mark.asyncio
    async def test_persist_create_dto__valid_dto__inserts_outbox_row_with_expected_field_values(
        self,
        tariffication_outbox_insert_create_dto: Callable[[OutboxEventRepoOutputDTO], Awaitable[int]],
        tariffication_outbox_create_dto_factory: Callable[..., OutboxEventRepoOutputDTO],
        tariffication_outbox_fetch_by_correlation_id: Callable[[UUID], Awaitable[OutboxEvent | None]],
    ) -> None:
        # arrange
        cid = UUID('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb')
        dto = tariffication_outbox_create_dto_factory(
            correlation_id=cid,
            payload={'x': 2},
            version=3,
            type=InboxOutboxEventTypesEnum.INTEGRATION,
        )

        # act
        await tariffication_outbox_insert_create_dto(dto)

        # assert
        row = await tariffication_outbox_fetch_by_correlation_id(cid)
        assert row is not None
        assert self.normalize_outbox_event_model_field_value_to_string(row.status) == (
            OutboxEventStatusesEnum.NEW.value
        )
        assert self.normalize_outbox_event_model_field_value_to_string(row.event_type) == (
            InboxOutboxEventTypesEnum.INTEGRATION.value
        )
        assert row.event == dto.name
        assert row.source == dto.source
        assert row.event_version == dto.version
        assert row.payload == dto.payload
        assert row.correlation_id == cid
        assert row.trace_id == dto.trace_id
        assert row.event_id == dto.uuid
        assert row.retry_count is None
        assert row.last_error is None
        assert row.published_at is None

    @pytest.mark.asyncio
    async def test_persist_create_dto__two_valid_dtos__inserts_two_rows_with_matching_columns(
        self,
        tariffication_outbox_insert_create_dto: Callable[[OutboxEventRepoOutputDTO], Awaitable[int]],
        tariffication_outbox_create_dto_factory: Callable[..., OutboxEventRepoOutputDTO],
        tariffication_outbox_fetch_by_correlation_id: Callable[[UUID], Awaitable[OutboxEvent | None]],
    ) -> None:
        # arrange
        dto1 = tariffication_outbox_create_dto_factory(payload={'k': 1})
        dto2 = tariffication_outbox_create_dto_factory(payload={'k': 2})

        # act
        await tariffication_outbox_insert_create_dto(dto1)
        await tariffication_outbox_insert_create_dto(dto2)

        # assert
        row1 = await tariffication_outbox_fetch_by_correlation_id(dto1.correlation_id)
        row2 = await tariffication_outbox_fetch_by_correlation_id(dto2.correlation_id)
        assert row1 is not None and row2 is not None
        assert row1.id != row2.id
        assert row1.payload == {'k': 1}
        assert row2.payload == {'k': 2}

    @pytest.mark.asyncio
    async def test_insert_many_create_dtos__empty_list__does_not_insert_rows(
        self,
        tariffication_outbox_insert_many_create_dtos: Callable[[list[OutboxEventRepoOutputDTO]], Awaitable[list[int]]],
        tariffication_outbox_count_rows: Callable[[], Awaitable[int]],
    ) -> None:
        # arrange
        count_before = await tariffication_outbox_count_rows()

        # act
        await tariffication_outbox_insert_many_create_dtos([])

        # assert
        assert await tariffication_outbox_count_rows() == count_before

    @pytest.mark.asyncio
    async def test_update__existing_row__sets_failed_status_retry_last_error_and_published_at_in_repo(
        self,
        tariffication_outbox_repo: TarifficationOutbox,
        tariffication_outbox_insert_create_dto: Callable[[OutboxEventRepoOutputDTO], Awaitable[int]],
        tariffication_outbox_create_dto_factory: Callable[..., OutboxEventRepoOutputDTO],
        tariffication_outbox_fetch_by_correlation_id: Callable[[UUID], Awaitable[OutboxEvent | None]],
    ) -> None:
        # arrange
        dto = tariffication_outbox_create_dto_factory()
        await tariffication_outbox_insert_create_dto(dto)
        row_before = await tariffication_outbox_fetch_by_correlation_id(dto.correlation_id)
        eid = row_before.id
        published_at = dt.datetime(2026, 4, 20, 12, 0, 0)

        # act
        await tariffication_outbox_repo.update(
            [
                UpdateOutboxEventRepoInput(
                    id=eid,
                    status=OutboxEventStatusesEnum.FAILED,
                    retry_count=2,
                    last_error='boom',
                    published_at=published_at,
                ),
            ],
        )

        # assert
        row = await tariffication_outbox_fetch_by_correlation_id(dto.correlation_id)
        assert row is not None
        assert self.normalize_outbox_event_model_field_value_to_string(row.status) == (
            OutboxEventStatusesEnum.FAILED.value
        )
        assert row.retry_count == 2
        assert row.last_error == 'boom'
        assert row.published_at == published_at

    @pytest.mark.asyncio
    async def test_update__empty_events_list__does_not_change_existing_row(
        self,
        tariffication_outbox_repo: TarifficationOutbox,
        tariffication_outbox_insert_create_dto: Callable[[OutboxEventRepoOutputDTO], Awaitable[int]],
        tariffication_outbox_create_dto_factory: Callable[..., OutboxEventRepoOutputDTO],
        tariffication_outbox_fetch_by_correlation_id: Callable[[UUID], Awaitable[OutboxEvent | None]],
    ) -> None:
        # arrange
        dto = tariffication_outbox_create_dto_factory()
        await tariffication_outbox_insert_create_dto(dto)

        # act
        await tariffication_outbox_repo.update([])

        # assert
        row = await tariffication_outbox_fetch_by_correlation_id(dto.correlation_id)
        assert row is not None
        assert self.normalize_outbox_event_model_field_value_to_string(row.status) == (
            OutboxEventStatusesEnum.NEW.value
        )

    @pytest.mark.asyncio
    async def test_update__batch_of_two_rows__persists_status_retry_last_error_and_published_at_per_row(
        self,
        tariffication_outbox_repo: TarifficationOutbox,
        tariffication_outbox_insert_create_dto: Callable[[OutboxEventRepoOutputDTO], Awaitable[int]],
        tariffication_outbox_create_dto_factory: Callable[..., OutboxEventRepoOutputDTO],
        tariffication_outbox_fetch_by_correlation_id: Callable[[UUID], Awaitable[OutboxEvent | None]],
    ) -> None:
        # arrange
        dto1 = tariffication_outbox_create_dto_factory()
        dto2 = tariffication_outbox_create_dto_factory()
        await tariffication_outbox_insert_create_dto(dto1)
        await tariffication_outbox_insert_create_dto(dto2)
        row1_before = await tariffication_outbox_fetch_by_correlation_id(dto1.correlation_id)
        row2_before = await tariffication_outbox_fetch_by_correlation_id(dto2.correlation_id)
        published_at = dt.datetime(2026, 4, 21, 15, 30, 0)

        # act
        await tariffication_outbox_repo.update(
            [
                UpdateOutboxEventRepoInput(id=row1_before.id, status=OutboxEventStatusesEnum.PUBLISHED),
                UpdateOutboxEventRepoInput(
                    id=row2_before.id,
                    status=OutboxEventStatusesEnum.DEAD,
                    retry_count=5,
                    last_error='dead letter',
                    published_at=published_at,
                ),
            ],
        )

        # assert
        row1 = await tariffication_outbox_fetch_by_correlation_id(dto1.correlation_id)
        row2 = await tariffication_outbox_fetch_by_correlation_id(dto2.correlation_id)
        assert row1 is not None and row2 is not None
        assert self.normalize_outbox_event_model_field_value_to_string(row1.status) == (
            OutboxEventStatusesEnum.PUBLISHED.value
        )
        assert self.normalize_outbox_event_model_field_value_to_string(row2.status) == (
            OutboxEventStatusesEnum.DEAD.value
        )
        assert row2.retry_count == 5
        assert row2.last_error == 'dead letter'
        assert row2.published_at == published_at

    @pytest.mark.asyncio
    async def test_get__one_new_row__returns_publishing_and_updates_row_in_repo(
        self,
        tariffication_outbox_repo: TarifficationOutbox,
        tariffication_outbox_insert_create_dto: Callable[[OutboxEventRepoOutputDTO], Awaitable[int]],
        tariffication_outbox_create_dto_factory: Callable[..., OutboxEventRepoOutputDTO],
        tariffication_outbox_fetch_by_id: Callable[[int], Awaitable[OutboxEvent | None]],
        tariffication_outbox_fetch_by_correlation_id: Callable[[UUID], Awaitable[OutboxEvent | None]],
    ) -> None:
        # arrange
        dto = tariffication_outbox_create_dto_factory()
        await tariffication_outbox_insert_create_dto(dto)
        row_new = await tariffication_outbox_fetch_by_correlation_id(dto.correlation_id)
        eid = row_new.id

        # act
        result = await tariffication_outbox_repo.get(limit=10)

        # assert
        assert result.total_count == 1
        assert len(result.events) == 1
        ev = result.events[0]
        assert ev.id == eid
        assert self.normalize_outbox_event_model_field_value_to_string(ev.status) == (
            OutboxEventStatusesEnum.PUBLISHING.value
        )

        row = await tariffication_outbox_fetch_by_id(eid)
        assert row is not None
        assert self.normalize_outbox_event_model_field_value_to_string(row.status) == (
            OutboxEventStatusesEnum.PUBLISHING.value
        )

    @pytest.mark.asyncio
    async def test_get__two_new_rows__claims_oldest_first_under_limit_then_next(
        self,
        tariffication_outbox_repo: TarifficationOutbox,
        tariffication_outbox_insert_create_dto: Callable[[OutboxEventRepoOutputDTO], Awaitable[int]],
        tariffication_outbox_create_dto_factory: Callable[..., OutboxEventRepoOutputDTO],
        tariffication_outbox_fetch_by_id: Callable[[int], Awaitable[OutboxEvent | None]],
    ) -> None:
        # arrange
        await tariffication_outbox_insert_create_dto(
            tariffication_outbox_create_dto_factory(payload={'ord': 1}),
        )
        await tariffication_outbox_insert_create_dto(
            tariffication_outbox_create_dto_factory(payload={'ord': 2}),
        )

        # act
        result = await tariffication_outbox_repo.get(limit=1)
        result2 = await tariffication_outbox_repo.get(limit=10)

        # assert
        assert result.total_count == 1
        assert len(result.events) == 1
        eid_first = result.events[0].id
        row_first = await tariffication_outbox_fetch_by_id(eid_first)
        assert row_first is not None
        assert self.normalize_outbox_event_model_field_value_to_string(row_first.status) == (
            OutboxEventStatusesEnum.PUBLISHING.value
        )
        assert result2.total_count == 1
        assert len(result2.events) == 1
        eid_second = result2.events[0].id
        assert eid_second != eid_first
        row_second = await tariffication_outbox_fetch_by_id(eid_second)
        assert row_second is not None
        assert self.normalize_outbox_event_model_field_value_to_string(row_second.status) == (
            OutboxEventStatusesEnum.PUBLISHING.value
        )

    @pytest.mark.asyncio
    async def test_get__only_published_rows_in_store__returns_empty_events_list(
        self,
        tariffication_outbox_repo: TarifficationOutbox,
        tariffication_outbox_insert_create_dto: Callable[[OutboxEventRepoOutputDTO], Awaitable[int]],
        tariffication_outbox_create_dto_factory: Callable[..., OutboxEventRepoOutputDTO],
        tariffication_outbox_fetch_by_correlation_id: Callable[[UUID], Awaitable[OutboxEvent | None]],
    ) -> None:
        # arrange
        dto = tariffication_outbox_create_dto_factory()
        await tariffication_outbox_insert_create_dto(dto)
        row_new = await tariffication_outbox_fetch_by_correlation_id(dto.correlation_id)
        assert row_new is not None
        await tariffication_outbox_repo.update(
            [
                UpdateOutboxEventRepoInput(
                    id=row_new.id,
                    status=OutboxEventStatusesEnum.PUBLISHED,
                ),
            ],
        )

        # act
        result = await tariffication_outbox_repo.get(limit=10)

        # assert
        assert result.total_count == 0
        assert result.events == []
