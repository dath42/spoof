from __future__ import annotations

import datetime as dt
import uuid
from collections.abc import Awaitable, Callable
from typing import Any
from uuid import UUID

import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.application.enums import InboxEventStatusesEnum, InboxOutboxEventTypesEnum
from src.shared_kernel.application.inbox.dto import CreateInboxEventRepoInput
from src.tariffication.adapters.db.models.inbox import InboxEvent
from src.tariffication.adapters.inbox.repo import (
    FailedTarifficationInboxAlchemyRepo,
    ReceivedTarifficationInboxAlchemyRepo,
)


TARIFFICATION_INBOX_TEST_SOURCE = 'tariffication.tests.integration.inbox'
TARIFFICATION_INBOX_SAMPLE_EVENT = 'pytest.TarifficationInboxSample'
TARIFFICATION_INBOX_SAMPLE_ACTION = 'tariffication.pytest_sample'
TARIFFICATION_INBOX_OTHER_ACTION = 'tariffication.pytest_other'


@pytest.fixture
def tariffication_inbox_sample_action() -> str:
    return TARIFFICATION_INBOX_SAMPLE_ACTION


@pytest.fixture
def tariffication_inbox_other_action() -> str:
    return TARIFFICATION_INBOX_OTHER_ACTION


@pytest.fixture
def tariffication_inbox_repo(
    db_session_in_active_transaction: AsyncSession,
) -> ReceivedTarifficationInboxAlchemyRepo:
    return ReceivedTarifficationInboxAlchemyRepo(session_manager=AsyncAlchemySessionManager())


@pytest.fixture
def tariffication_received_inbox_repo(
    db_session_in_active_transaction: AsyncSession,
) -> ReceivedTarifficationInboxAlchemyRepo:
    return ReceivedTarifficationInboxAlchemyRepo(session_manager=AsyncAlchemySessionManager())


@pytest.fixture
def tariffication_failed_inbox_repo(
    db_session_in_active_transaction: AsyncSession,
) -> FailedTarifficationInboxAlchemyRepo:
    return FailedTarifficationInboxAlchemyRepo(session_manager=AsyncAlchemySessionManager())


@pytest.fixture
def tariffication_inbox_create_dto_factory() -> Callable[..., CreateInboxEventRepoInput]:
    def _func(
        *,
        event_id: UUID | None = None,
        name: str = TARIFFICATION_INBOX_SAMPLE_EVENT,
        source: str = TARIFFICATION_INBOX_TEST_SOURCE,
        action: str = TARIFFICATION_INBOX_SAMPLE_ACTION,
        type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN,
        received_at: dt.datetime | None = None,
        version: int | None = 1,
        payload: dict[str, Any] | None = None,
        correlation_id: UUID | None = None,
        trace_id: UUID | None = None,
    ) -> CreateInboxEventRepoInput:
        return CreateInboxEventRepoInput(
            event_id=event_id if event_id is not None else uuid.uuid4(),
            name=name,
            source=source,
            action=action,
            type=type,
            received_at=received_at if received_at is not None else dt.datetime.now(tz=dt.UTC),
            version=version,
            payload={'n': 1} if payload is None else payload,
            correlation_id=correlation_id if correlation_id is not None else uuid.uuid4(),
            trace_id=trace_id if trace_id is not None else uuid.uuid4(),
        )

    return _func


@pytest.fixture
def tariffication_inbox_insert_row(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(
        *,
        status: InboxEventStatusesEnum = InboxEventStatusesEnum.RECEIVED,
        event_id: UUID | None = None,
        type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN,
        name: str = TARIFFICATION_INBOX_SAMPLE_EVENT,
        source: str = TARIFFICATION_INBOX_TEST_SOURCE,
        action: str = TARIFFICATION_INBOX_SAMPLE_ACTION,
        version: int = 1,
        payload: dict[str, Any] | None = None,
        received_at: dt.datetime | None = None,
        correlation_id: UUID | None = None,
        trace_id: UUID | None = None,
        retry_count: int | None = None,
        last_error: str | None = None,
        last_failed_at: dt.datetime | None = None,
        processed_at: dt.datetime | None = None,
    ) -> int:
        cid = correlation_id if correlation_id is not None else uuid.uuid4()
        eid = event_id if event_id is not None else uuid.uuid4()
        row = InboxEvent(
            event_id=eid,
            status=status.value,
            event_type=type.value,
            event=name,
            source=source,
            action=action,
            event_version=version,
            payload={'n': 1} if payload is None else payload,
            received_at=received_at if received_at is not None else dt.datetime.now(tz=dt.UTC),
            correlation_id=cid,
            trace_id=trace_id if trace_id is not None else uuid.uuid4(),
            retry_count=retry_count,
            last_error=last_error,
            last_failed_at=last_failed_at,
            processed_at=processed_at,
        )
        db_session_in_active_transaction.add(row)
        await db_session_in_active_transaction.flush()
        return row.id

    return _insert


@pytest.fixture
def tariffication_inbox_fetch_by_id(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[int], Awaitable[InboxEvent | None]]:
    async def _fetch(eid: int) -> InboxEvent | None:
        return await db_session_in_active_transaction.get(InboxEvent, eid)

    return _fetch


@pytest.fixture
def tariffication_inbox_fetch_by_correlation_id(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[UUID], Awaitable[InboxEvent | None]]:
    async def _fetch(correlation_id: UUID) -> InboxEvent | None:
        result = await db_session_in_active_transaction.execute(
            select(InboxEvent).where(InboxEvent.correlation_id == correlation_id),
        )
        return result.scalar_one_or_none()

    return _fetch


@pytest.fixture
def tariffication_inbox_count_rows(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[], Awaitable[int]]:
    async def _count() -> int:
        total = await db_session_in_active_transaction.scalar(select(func.count()).select_from(InboxEvent))
        return int(total or 0)

    return _count


@pytest.fixture
def tariffication_inbox_update_row_updated_at(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[int, dt.datetime], Awaitable[None]]:
    async def _update(eid: int, updated_at: dt.datetime) -> None:
        row = await db_session_in_active_transaction.get(InboxEvent, eid)
        assert row is not None
        row.updated_at = updated_at
        await db_session_in_active_transaction.flush()

    return _update
