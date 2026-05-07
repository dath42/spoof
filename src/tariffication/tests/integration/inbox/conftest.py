from __future__ import annotations

import uuid
from collections.abc import Awaitable, Callable

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.adapters.inbox.inbox import AlchemyInbox
from src.shared_kernel.application.enums import InboxEventStatusesEnum, InboxOutboxEventTypesEnum
from src.shared_kernel.application.inbox.dto import CreateInboxEventRepoInput
from src.tariffication.adapters.db.models.inbox import InboxEvent

TARIFFICATION_INBOX_TEST_SOURCE = 'tariffication.tests.integration.inbox'
TARIFFICATION_INBOX_SAMPLE_EVENT = 'pytest.TarifficationInboxSample'


class _ReceivedInboxUnderTest(AlchemyInbox[InboxEvent]):
    """Локально для интеграционных тестов выборки по RECEIVED (не продакшен-класс домена)."""

    model = InboxEvent
    status_for_retrieval = InboxEventStatusesEnum.RECEIVED


@pytest.fixture
def tariffication_inbox_repo(
    db_session_in_active_transaction: AsyncSession,
) -> _ReceivedInboxUnderTest:
    return _ReceivedInboxUnderTest(session_manager=AsyncAlchemySessionManager())


@pytest.fixture
def tariffication_inbox_create_dto_factory() -> Callable[..., CreateInboxEventRepoInput]:
    def _func(**kwargs: object) -> CreateInboxEventRepoInput:
        cid = kwargs.pop('correlation_id', uuid.uuid4())
        base: dict[str, object] = {
            'type': InboxOutboxEventTypesEnum.DOMAIN,
            'name': TARIFFICATION_INBOX_SAMPLE_EVENT,
            'source': TARIFFICATION_INBOX_TEST_SOURCE,
            'version': 1,
            'payload': {'n': 1},
            'received_at': None,
            'correlation_id': cid,
            'trace_id': uuid.uuid4(),
        }
        base.update(kwargs)
        return CreateInboxEventRepoInput(**base)

    return _func


@pytest.fixture
def tariffication_inbox_fetch_by_id(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[int], Awaitable[InboxEvent | None]]:
    async def _fetch(eid: int) -> InboxEvent | None:
        return await db_session_in_active_transaction.get(InboxEvent, eid)

    return _fetch
