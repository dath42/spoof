from __future__ import annotations

from collections.abc import Awaitable, Callable
from enum import Enum
from uuid import UUID

import pytest

from src.shared_kernel.adapters.inbox.inbox import AlchemyInbox
from src.shared_kernel.application.enums import InboxEventStatusesEnum, InboxOutboxEventTypesEnum
from src.shared_kernel.application.inbox.dto import CreateInboxEventRepoInput, UpdateInboxEventRepoInput
from src.tariffication.adapters.db.models.inbox import InboxEvent


class TestTarifficationInboxAlchemy:
    @staticmethod
    def normalize_inbox_event_model_field_value_to_string(value: object) -> str:
        if isinstance(value, Enum):
            return str(value.value)
        return str(value)

    @pytest.mark.asyncio
    async def test_add__valid_dto__inserts_inbox_row_with_expected_field_values(
        self,
        tariffication_inbox_repo: AlchemyInbox[InboxEvent],
        tariffication_inbox_create_dto_factory: Callable[..., CreateInboxEventRepoInput],
        tariffication_inbox_fetch_by_id: Callable[[int], Awaitable[InboxEvent | None]],
    ) -> None:
        # arrange
        cid = UUID('aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee')
        dto = tariffication_inbox_create_dto_factory(
            correlation_id=cid,
            payload={'x': 2},
            version=3,
            type=InboxOutboxEventTypesEnum.INTEGRATION,
        )

        # act
        eid = await tariffication_inbox_repo.add(event=dto)

        # assert
        row = await tariffication_inbox_fetch_by_id(eid)
        assert row is not None
        assert self.normalize_inbox_event_model_field_value_to_string(row.status) == (
            InboxEventStatusesEnum.RECEIVED.value
        )
        assert self.normalize_inbox_event_model_field_value_to_string(row.event_type) == (
            InboxOutboxEventTypesEnum.INTEGRATION.value
        )
        assert row.event == dto.name
        assert row.source == dto.source
        assert row.event_version == dto.version
        assert row.payload == dto.payload
        assert row.correlation_id == cid
        assert row.trace_id == dto.trace_id
        assert row.event_id is not None
        assert row.retry_count is None
        assert row.last_error is None

    @pytest.mark.asyncio
    async def test_update__existing_row__sets_failed_status_retry_and_last_error_in_repo(
        self,
        tariffication_inbox_repo: AlchemyInbox[InboxEvent],
        tariffication_inbox_create_dto_factory: Callable[..., CreateInboxEventRepoInput],
        tariffication_inbox_fetch_by_id: Callable[[int], Awaitable[InboxEvent | None]],
    ) -> None:
        # arrange
        eid = await tariffication_inbox_repo.add(event=tariffication_inbox_create_dto_factory())

        # act
        await tariffication_inbox_repo.update(
            [
                UpdateInboxEventRepoInput(
                    id=eid,
                    status=InboxEventStatusesEnum.FAILED,
                    retry_count=2,
                    last_error='boom',
                ),
            ],
        )

        # assert
        row = await tariffication_inbox_fetch_by_id(eid)
        assert row is not None
        assert self.normalize_inbox_event_model_field_value_to_string(row.status) == (
            InboxEventStatusesEnum.FAILED.value
        )
        assert row.retry_count == 2
        assert row.last_error == 'boom'

    @pytest.mark.asyncio
    async def test_update__empty_events_list__does_not_change_existing_row(
        self,
        tariffication_inbox_repo: AlchemyInbox[InboxEvent],
        tariffication_inbox_create_dto_factory: Callable[..., CreateInboxEventRepoInput],
        tariffication_inbox_fetch_by_id: Callable[[int], Awaitable[InboxEvent | None]],
    ) -> None:
        # arrange
        eid = await tariffication_inbox_repo.add(event=tariffication_inbox_create_dto_factory())

        # act
        await tariffication_inbox_repo.update([])

        # assert
        row = await tariffication_inbox_fetch_by_id(eid)
        assert row is not None
        assert self.normalize_inbox_event_model_field_value_to_string(row.status) == (
            InboxEventStatusesEnum.RECEIVED.value
        )

    @pytest.mark.asyncio
    async def test_update__batch_of_two_rows__persists_status_retry_and_last_error_per_row(
        self,
        tariffication_inbox_repo: AlchemyInbox[InboxEvent],
        tariffication_inbox_create_dto_factory: Callable[..., CreateInboxEventRepoInput],
        tariffication_inbox_fetch_by_id: Callable[[int], Awaitable[InboxEvent | None]],
    ) -> None:
        # arrange
        eid1 = await tariffication_inbox_repo.add(event=tariffication_inbox_create_dto_factory())
        eid2 = await tariffication_inbox_repo.add(event=tariffication_inbox_create_dto_factory())

        # act
        await tariffication_inbox_repo.update(
            [
                UpdateInboxEventRepoInput(id=eid1, status=InboxEventStatusesEnum.PROCESSED),
                UpdateInboxEventRepoInput(
                    id=eid2,
                    status=InboxEventStatusesEnum.DEAD,
                    retry_count=5,
                    last_error='dead letter',
                ),
            ],
        )

        # assert
        row1 = await tariffication_inbox_fetch_by_id(eid1)
        row2 = await tariffication_inbox_fetch_by_id(eid2)
        assert row1 is not None and row2 is not None
        assert self.normalize_inbox_event_model_field_value_to_string(row1.status) == (
            InboxEventStatusesEnum.PROCESSED.value
        )
        assert self.normalize_inbox_event_model_field_value_to_string(row2.status) == (
            InboxEventStatusesEnum.DEAD.value
        )
        assert row2.retry_count == 5
        assert row2.last_error == 'dead letter'

    @pytest.mark.asyncio
    async def test_get__one_received_row__returns_processing_and_updates_row_in_repo(
        self,
        tariffication_inbox_repo: AlchemyInbox[InboxEvent],
        tariffication_inbox_create_dto_factory: Callable[..., CreateInboxEventRepoInput],
        tariffication_inbox_fetch_by_id: Callable[[int], Awaitable[InboxEvent | None]],
    ) -> None:
        # arrange
        eid = await tariffication_inbox_repo.add(event=tariffication_inbox_create_dto_factory())

        # act
        batch = await tariffication_inbox_repo.get(limit=10)

        # assert
        assert len(batch) == 1
        dto = batch[0]
        assert dto.id == eid
        assert self.normalize_inbox_event_model_field_value_to_string(dto.status) == (
            InboxEventStatusesEnum.PROCESSING.value
        )

        row = await tariffication_inbox_fetch_by_id(eid)
        assert row is not None
        assert self.normalize_inbox_event_model_field_value_to_string(row.status) == (
            InboxEventStatusesEnum.PROCESSING.value
        )

    @pytest.mark.asyncio
    async def test_get__two_received_rows__claims_oldest_first_under_limit_then_next(
        self,
        tariffication_inbox_repo: AlchemyInbox[InboxEvent],
        tariffication_inbox_create_dto_factory: Callable[..., CreateInboxEventRepoInput],
        tariffication_inbox_fetch_by_id: Callable[[int], Awaitable[InboxEvent | None]],
    ) -> None:
        # arrange
        eid_first = await tariffication_inbox_repo.add(
            event=tariffication_inbox_create_dto_factory(payload={'ord': 1}),
        )
        eid_second = await tariffication_inbox_repo.add(
            event=tariffication_inbox_create_dto_factory(payload={'ord': 2}),
        )

        # act
        batch = await tariffication_inbox_repo.get(limit=1)

        # assert
        assert len(batch) == 1
        assert batch[0].id == eid_first
        row_first = await tariffication_inbox_fetch_by_id(eid_first)
        assert row_first is not None
        assert self.normalize_inbox_event_model_field_value_to_string(row_first.status) == (
            InboxEventStatusesEnum.PROCESSING.value
        )

        # act
        batch2 = await tariffication_inbox_repo.get(limit=10)

        # assert
        assert len(batch2) == 1
        assert batch2[0].id == eid_second

    @pytest.mark.asyncio
    async def test_get__only_processed_rows_in_store__returns_empty_list(
        self,
        tariffication_inbox_repo: AlchemyInbox[InboxEvent],
        tariffication_inbox_create_dto_factory: Callable[..., CreateInboxEventRepoInput],
    ) -> None:
        # arrange
        eid = await tariffication_inbox_repo.add(event=tariffication_inbox_create_dto_factory())
        await tariffication_inbox_repo.update(
            [UpdateInboxEventRepoInput(id=eid, status=InboxEventStatusesEnum.PROCESSED)],
        )

        # act
        batch = await tariffication_inbox_repo.get(limit=10)

        # assert
        assert batch == []
