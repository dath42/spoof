from __future__ import annotations

import datetime as dt
from collections.abc import Awaitable, Callable
from enum import Enum
from uuid import UUID

import pytest

from src.shared_kernel.application.enums import InboxEventStatusesEnum, InboxOutboxEventTypesEnum
from src.shared_kernel.application.inbox.dto import (
    CreateInboxEventRepoInput,
    GetProcessingInboxEventsRepoOutput,
    UpdateInboxEventRepoInput,
)
from src.tariffication.adapters.db.models.inbox import InboxEvent
from src.tariffication.adapters.inbox.repo import (
    ReceivedTarifficationInboxAlchemyRepo,
)


class TestTarifficationInboxRepo:
    @pytest.fixture(autouse=True)
    def setup(self, tariffication_inbox_sample_action, tariffication_inbox_other_action) -> None:
        self.TARIFFICATION_INBOX_SAMPLE_ACTION = tariffication_inbox_sample_action
        self.TARIFFICATION_INBOX_OTHER_ACTION = tariffication_inbox_other_action

    @staticmethod
    def normalize_inbox_event_model_field_value_to_string(value: object) -> str:
        if isinstance(value, Enum):
            return str(value.value)
        return str(value)

    @pytest.mark.asyncio
    async def test_add__valid_dto__inserts_inbox_row_with_expected_field_values(
        self,
        tariffication_inbox_repo: ReceivedTarifficationInboxAlchemyRepo,
        tariffication_inbox_create_dto_factory: Callable[..., CreateInboxEventRepoInput],
        tariffication_inbox_fetch_by_correlation_id: Callable[[UUID], Awaitable[InboxEvent | None]],
    ) -> None:
        # arrange
        cid = UUID('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb')
        dto = tariffication_inbox_create_dto_factory(
            correlation_id=cid,
            payload={'x': 2},
            version=3,
            type=InboxOutboxEventTypesEnum.INTEGRATION,
        )

        # act
        await tariffication_inbox_repo.add(dto=dto)

        # assert
        row = await tariffication_inbox_fetch_by_correlation_id(cid)
        assert row is not None
        assert self.normalize_inbox_event_model_field_value_to_string(row.status) == (
            InboxEventStatusesEnum.RECEIVED.value
        )
        assert self.normalize_inbox_event_model_field_value_to_string(row.event_type) == (
            InboxOutboxEventTypesEnum.INTEGRATION.value
        )
        assert row.event == dto.name
        assert row.source == dto.source
        assert row.action == dto.action
        assert row.event_version == dto.version
        assert row.payload == dto.payload
        assert row.event_id == dto.event_id
        assert row.correlation_id == cid
        assert row.trace_id == dto.trace_id
        assert row.retry_count is None
        assert row.last_error is None
        assert row.processed_at is None

    @pytest.mark.asyncio
    async def test_add__two_valid_dtos__inserts_two_rows_with_matching_columns(
        self,
        tariffication_inbox_repo: ReceivedTarifficationInboxAlchemyRepo,
        tariffication_inbox_create_dto_factory: Callable[..., CreateInboxEventRepoInput],
        tariffication_inbox_fetch_by_correlation_id: Callable[[UUID], Awaitable[InboxEvent | None]],
    ) -> None:
        # arrange
        dto1 = tariffication_inbox_create_dto_factory(payload={'k': 1})
        dto2 = tariffication_inbox_create_dto_factory(payload={'k': 2})

        # act
        await tariffication_inbox_repo.add(dto=dto1)
        await tariffication_inbox_repo.add(dto=dto2)

        # assert
        row1 = await tariffication_inbox_fetch_by_correlation_id(dto1.correlation_id)
        row2 = await tariffication_inbox_fetch_by_correlation_id(dto2.correlation_id)
        assert row1 is not None and row2 is not None
        assert row1.id != row2.id
        assert row1.payload == {'k': 1}
        assert row2.payload == {'k': 2}

    @pytest.mark.asyncio
    async def test_update__existing_row__sets_failed_status_retry_last_error_and_processed_at_in_repo(
        self,
        tariffication_inbox_repo: ReceivedTarifficationInboxAlchemyRepo,
        tariffication_inbox_create_dto_factory: Callable[..., CreateInboxEventRepoInput],
        tariffication_inbox_fetch_by_correlation_id: Callable[[UUID], Awaitable[InboxEvent | None]],
    ) -> None:
        # arrange
        dto = tariffication_inbox_create_dto_factory()
        await tariffication_inbox_repo.add(dto=dto)
        row_before = await tariffication_inbox_fetch_by_correlation_id(dto.correlation_id)
        eid = row_before.id
        last_failed_at = dt.datetime(2026, 4, 20, 12, 0, 0)

        # act
        await tariffication_inbox_repo.update(
            [
                UpdateInboxEventRepoInput(
                    id=eid,
                    status=InboxEventStatusesEnum.FAILED,
                    retry_count=2,
                    last_error='boom',
                    last_failed_at=last_failed_at,
                ),
            ],
        )

        # assert
        row = await tariffication_inbox_fetch_by_correlation_id(dto.correlation_id)
        assert row is not None
        assert self.normalize_inbox_event_model_field_value_to_string(row.status) == (
            InboxEventStatusesEnum.FAILED.value
        )
        assert row.retry_count == 2
        assert row.last_error == 'boom'
        assert row.last_failed_at == last_failed_at

    @pytest.mark.asyncio
    async def test_update__empty_events_list__does_not_change_existing_row(
        self,
        tariffication_inbox_repo: ReceivedTarifficationInboxAlchemyRepo,
        tariffication_inbox_create_dto_factory: Callable[..., CreateInboxEventRepoInput],
        tariffication_inbox_fetch_by_correlation_id: Callable[[UUID], Awaitable[InboxEvent | None]],
    ) -> None:
        # arrange
        dto = tariffication_inbox_create_dto_factory()
        await tariffication_inbox_repo.add(dto=dto)

        # act
        await tariffication_inbox_repo.update([])

        # assert
        row = await tariffication_inbox_fetch_by_correlation_id(dto.correlation_id)
        assert row is not None
        assert self.normalize_inbox_event_model_field_value_to_string(row.status) == (
            InboxEventStatusesEnum.RECEIVED.value
        )

    @pytest.mark.asyncio
    async def test_update__batch_of_two_rows__persists_status_retry_and_timestamps_per_row(
        self,
        tariffication_inbox_repo: ReceivedTarifficationInboxAlchemyRepo,
        tariffication_inbox_create_dto_factory: Callable[..., CreateInboxEventRepoInput],
        tariffication_inbox_fetch_by_correlation_id: Callable[[UUID], Awaitable[InboxEvent | None]],
    ) -> None:
        # arrange
        dto1 = tariffication_inbox_create_dto_factory()
        dto2 = tariffication_inbox_create_dto_factory()
        await tariffication_inbox_repo.add(dto=dto1)
        await tariffication_inbox_repo.add(dto=dto2)
        row1_before = await tariffication_inbox_fetch_by_correlation_id(dto1.correlation_id)
        row2_before = await tariffication_inbox_fetch_by_correlation_id(dto2.correlation_id)
        processed_at = dt.datetime(2026, 4, 21, 15, 30, 0)
        last_failed_at = dt.datetime(2026, 4, 21, 15, 30, 0)

        # act
        await tariffication_inbox_repo.update(
            [
                UpdateInboxEventRepoInput(
                    id=row1_before.id,
                    status=InboxEventStatusesEnum.PROCESSED,
                    retry_count=0,
                    processed_at=processed_at,
                ),
                UpdateInboxEventRepoInput(
                    id=row2_before.id,
                    status=InboxEventStatusesEnum.DEAD,
                    retry_count=5,
                    last_error='dead letter',
                    last_failed_at=last_failed_at,
                ),
            ],
        )

        # assert
        row1 = await tariffication_inbox_fetch_by_correlation_id(dto1.correlation_id)
        row2 = await tariffication_inbox_fetch_by_correlation_id(dto2.correlation_id)
        assert row1 is not None and row2 is not None
        assert self.normalize_inbox_event_model_field_value_to_string(row1.status) == (
            InboxEventStatusesEnum.PROCESSED.value
        )
        assert self.normalize_inbox_event_model_field_value_to_string(row2.status) == (
            InboxEventStatusesEnum.DEAD.value
        )
        assert row2.retry_count == 5
        assert row2.last_error == 'dead letter'
        assert row2.last_failed_at == last_failed_at

    @pytest.mark.asyncio
    async def test_exists__matching_event_id_and_action__returns_true(
        self,
        tariffication_inbox_repo: ReceivedTarifficationInboxAlchemyRepo,
        tariffication_inbox_insert_row: Callable[..., Awaitable[int]],
    ) -> None:
        # arrange
        event_id = UUID('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa')
        await tariffication_inbox_insert_row(
            event_id=event_id,
            action=self.TARIFFICATION_INBOX_SAMPLE_ACTION,
        )

        # act
        result = await tariffication_inbox_repo.exists(
            event_id=event_id,
            action=self.TARIFFICATION_INBOX_SAMPLE_ACTION,
        )

        # assert
        assert result is True

    @pytest.mark.asyncio
    async def test_exists__no_matching_row__returns_false(
        self,
        tariffication_inbox_repo: ReceivedTarifficationInboxAlchemyRepo,
    ) -> None:
        # act
        result = await tariffication_inbox_repo.exists(
            event_id=UUID('00000000-0000-0000-0000-000000000099'),
            action=self.TARIFFICATION_INBOX_SAMPLE_ACTION,
        )

        # assert
        assert result is False

    @pytest.mark.asyncio
    async def test_exists__same_event_id_different_action__returns_false(
        self,
        tariffication_inbox_repo: ReceivedTarifficationInboxAlchemyRepo,
        tariffication_inbox_insert_row: Callable[..., Awaitable[int]],
    ) -> None:
        # arrange
        event_id = UUID('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb')
        await tariffication_inbox_insert_row(
            event_id=event_id,
            action=self.TARIFFICATION_INBOX_SAMPLE_ACTION,
        )

        # act
        result = await tariffication_inbox_repo.exists(
            event_id=event_id,
            action=self.TARIFFICATION_INBOX_OTHER_ACTION,
        )

        # assert
        assert result is False

    @pytest.mark.asyncio
    async def test_exists__same_action_different_event_id__returns_false(
        self,
        tariffication_inbox_repo: ReceivedTarifficationInboxAlchemyRepo,
        tariffication_inbox_insert_row: Callable[..., Awaitable[int]],
    ) -> None:
        # arrange
        await tariffication_inbox_insert_row(
            event_id=UUID('cccccccc-cccc-cccc-cccc-cccccccccccc'),
            action=self.TARIFFICATION_INBOX_SAMPLE_ACTION,
        )

        # act
        result = await tariffication_inbox_repo.exists(
            event_id=UUID('dddddddd-dddd-dddd-dddd-dddddddddddd'),
            action=self.TARIFFICATION_INBOX_SAMPLE_ACTION,
        )

        # assert
        assert result is False

    @pytest.mark.asyncio
    async def test_exists__row_with_non_received_status__still_returns_true(
        self,
        tariffication_inbox_repo: ReceivedTarifficationInboxAlchemyRepo,
        tariffication_inbox_insert_row: Callable[..., Awaitable[int]],
    ) -> None:
        # arrange
        event_id = UUID('eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee')
        await tariffication_inbox_insert_row(
            event_id=event_id,
            action=self.TARIFFICATION_INBOX_SAMPLE_ACTION,
            status=InboxEventStatusesEnum.PROCESSED,
        )

        # act
        result = await tariffication_inbox_repo.exists(
            event_id=event_id,
            action=self.TARIFFICATION_INBOX_SAMPLE_ACTION,
        )

        # assert
        assert result is True

    @pytest.mark.parametrize(
        ('repo_fixture', 'seed_status'),
        [
            ('tariffication_received_inbox_repo', InboxEventStatusesEnum.RECEIVED),
            ('tariffication_failed_inbox_repo', InboxEventStatusesEnum.FAILED),
        ],
    )
    @pytest.mark.asyncio
    async def test_get__one_matching_row__returns_processing_and_updates_row_in_repo(
        self,
        repo_fixture: str,
        seed_status: InboxEventStatusesEnum,
        request: pytest.FixtureRequest,
        tariffication_inbox_insert_row: Callable[..., Awaitable[int]],
        tariffication_inbox_fetch_by_id: Callable[[int], Awaitable[InboxEvent | None]],
    ) -> None:
        # arrange
        repo = request.getfixturevalue(repo_fixture)
        eid = await tariffication_inbox_insert_row(status=seed_status)

        # act
        result = await repo.get(actions=[self.TARIFFICATION_INBOX_SAMPLE_ACTION], limit=10)

        # assert
        assert result.total_count == 1
        assert len(result.events) == 1
        ev = result.events[0]
        assert ev.id == eid
        assert self.normalize_inbox_event_model_field_value_to_string(ev.status) == (
            InboxEventStatusesEnum.PROCESSING.value
        )

        row = await tariffication_inbox_fetch_by_id(eid)
        assert row is not None
        assert self.normalize_inbox_event_model_field_value_to_string(row.status) == (
            InboxEventStatusesEnum.PROCESSING.value
        )

    @pytest.mark.parametrize(
        ('repo_fixture', 'seed_status'),
        [
            ('tariffication_received_inbox_repo', InboxEventStatusesEnum.RECEIVED),
            ('tariffication_failed_inbox_repo', InboxEventStatusesEnum.FAILED),
        ],
    )
    @pytest.mark.asyncio
    async def test_get__two_matching_rows__claims_oldest_first_under_limit_then_next(
        self,
        repo_fixture: str,
        seed_status: InboxEventStatusesEnum,
        request: pytest.FixtureRequest,
        tariffication_inbox_insert_row: Callable[..., Awaitable[int]],
        tariffication_inbox_fetch_by_id: Callable[[int], Awaitable[InboxEvent | None]],
    ) -> None:
        # arrange
        repo = request.getfixturevalue(repo_fixture)
        await tariffication_inbox_insert_row(status=seed_status, payload={'ord': 1})
        await tariffication_inbox_insert_row(status=seed_status, payload={'ord': 2})

        # act
        result = await repo.get(actions=[self.TARIFFICATION_INBOX_SAMPLE_ACTION], limit=1)
        result2 = await repo.get(actions=[self.TARIFFICATION_INBOX_SAMPLE_ACTION], limit=10)

        # assert
        assert result.total_count == 1
        eid_first = result.events[0].id
        row_first = await tariffication_inbox_fetch_by_id(eid_first)
        assert row_first is not None
        assert self.normalize_inbox_event_model_field_value_to_string(row_first.status) == (
            InboxEventStatusesEnum.PROCESSING.value
        )
        assert result2.total_count == 1
        eid_second = result2.events[0].id
        assert eid_second != eid_first

    @pytest.mark.parametrize(
        ('repo_fixture', 'seed_status'),
        [
            ('tariffication_received_inbox_repo', InboxEventStatusesEnum.RECEIVED),
            ('tariffication_failed_inbox_repo', InboxEventStatusesEnum.FAILED),
        ],
    )
    @pytest.mark.asyncio
    async def test_get__subset_of_actions__returns_only_rows_for_requested_actions(
        self,
        repo_fixture: str,
        seed_status: InboxEventStatusesEnum,
        request: pytest.FixtureRequest,
        tariffication_inbox_insert_row: Callable[..., Awaitable[int]],
    ) -> None:
        # arrange
        repo = request.getfixturevalue(repo_fixture)
        await tariffication_inbox_insert_row(status=seed_status, action=self.TARIFFICATION_INBOX_SAMPLE_ACTION)
        other_id = await tariffication_inbox_insert_row(
            status=seed_status,
            action=self.TARIFFICATION_INBOX_OTHER_ACTION,
        )

        # act
        result = await repo.get(actions=[self.TARIFFICATION_INBOX_SAMPLE_ACTION], limit=10)

        # assert
        assert result.total_count == 1
        assert result.events[0].action == self.TARIFFICATION_INBOX_SAMPLE_ACTION
        assert result.events[0].id != other_id

    @pytest.mark.parametrize(
        ('repo_fixture', 'seed_status', 'absent_status'),
        [
            (
                'tariffication_received_inbox_repo',
                InboxEventStatusesEnum.RECEIVED,
                InboxEventStatusesEnum.FAILED,
            ),
            (
                'tariffication_failed_inbox_repo',
                InboxEventStatusesEnum.FAILED,
                InboxEventStatusesEnum.RECEIVED,
            ),
        ],
    )
    @pytest.mark.asyncio
    async def test_get__no_rows_with_retrieval_status__returns_empty_events_list(
        self,
        repo_fixture: str,
        seed_status: InboxEventStatusesEnum,
        absent_status: InboxEventStatusesEnum,
        request: pytest.FixtureRequest,
        tariffication_inbox_insert_row: Callable[..., Awaitable[int]],
    ) -> None:
        # arrange
        repo = request.getfixturevalue(repo_fixture)
        await tariffication_inbox_insert_row(status=absent_status)

        # act
        result = await repo.get(actions=[self.TARIFFICATION_INBOX_SAMPLE_ACTION], limit=10)

        # assert
        assert result.total_count == 0
        assert result.events == []

    @pytest.mark.asyncio
    async def test_get_stuck_in_processing__events_within_and_beyond_duration__returns_only_stuck_events(
        self,
        tariffication_inbox_repo: ReceivedTarifficationInboxAlchemyRepo,
        tariffication_inbox_insert_row: Callable[..., Awaitable[int]],
        tariffication_inbox_update_row_updated_at: Callable[[int, dt.datetime], Awaitable[None]],
    ) -> None:
        # arrange
        duration_minutes = 30
        recent_updated_at = dt.datetime.now(tz=dt.UTC) - dt.timedelta(minutes=10)
        stuck_updated_at = dt.datetime.now(tz=dt.UTC) - dt.timedelta(minutes=60)
        recent_id = await tariffication_inbox_insert_row(
            status=InboxEventStatusesEnum.PROCESSING,
            retry_count=0,
        )
        stuck_id = await tariffication_inbox_insert_row(
            status=InboxEventStatusesEnum.PROCESSING,
            retry_count=2,
        )
        await tariffication_inbox_update_row_updated_at(recent_id, recent_updated_at)
        await tariffication_inbox_update_row_updated_at(stuck_id, stuck_updated_at)

        # act
        result = await tariffication_inbox_repo.get_stuck_in_processing(duration=duration_minutes)

        # assert
        result_ids = {event.id for event in result}
        assert recent_id not in result_ids
        assert stuck_id in result_ids
        assert len(result) == 1
        stuck_event = next(event for event in result if event.id == stuck_id)
        assert isinstance(stuck_event, GetProcessingInboxEventsRepoOutput)
        assert stuck_event.retry_count == 2
