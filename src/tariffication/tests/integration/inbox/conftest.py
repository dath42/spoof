from __future__ import annotations

import datetime as dt
import uuid
from collections.abc import Awaitable, Callable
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
    def _func(**kwargs: object) -> CreateInboxEventRepoInput:
        cid = kwargs.pop('correlation_id', uuid.uuid4())
        eid = kwargs.pop('event_id', uuid.uuid4())
        base: dict[str, object] = {
            'event_id': eid,
            'name': TARIFFICATION_INBOX_SAMPLE_EVENT,
            'source': TARIFFICATION_INBOX_TEST_SOURCE,
            'action': TARIFFICATION_INBOX_SAMPLE_ACTION,
            'type': InboxOutboxEventTypesEnum.DOMAIN,
            'received_at': dt.datetime.now(tz=dt.UTC),
            'version': 1,
            'payload': {'n': 1},
            'correlation_id': cid,
            'trace_id': uuid.uuid4(),
        }
        base.update(kwargs)
        return CreateInboxEventRepoInput(**base)

    return _func


@pytest.fixture
def tariffication_inbox_insert_row(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[..., Awaitable[int]]:
    async def _insert(
        *,
        status: InboxEventStatusesEnum = InboxEventStatusesEnum.RECEIVED,
        **kwargs: object,
    ) -> int:
        cid = kwargs.pop('correlation_id', uuid.uuid4())
        eid = kwargs.pop('event_id', uuid.uuid4())
        row = InboxEvent(
            event_id=eid,
            status=status.value,
            event_type=kwargs.pop('type', InboxOutboxEventTypesEnum.DOMAIN).value,
            event=kwargs.pop('name', TARIFFICATION_INBOX_SAMPLE_EVENT),
            source=kwargs.pop('source', TARIFFICATION_INBOX_TEST_SOURCE),
            action=kwargs.pop('action', TARIFFICATION_INBOX_SAMPLE_ACTION),
            event_version=kwargs.pop('version', 1),
            payload=kwargs.pop('payload', {'n': 1}),
            received_at=kwargs.pop('received_at', dt.datetime.now(tz=dt.UTC)),
            correlation_id=cid,
            trace_id=kwargs.pop('trace_id', uuid.uuid4()),
            retry_count=kwargs.pop('retry_count', None),
            last_error=kwargs.pop('last_error', None),
            last_failed_at=kwargs.pop('last_failed_at', None),
            processed_at=kwargs.pop('processed_at', None),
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
