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
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum, OutboxEventStatusesEnum
from src.shared_kernel.application.outbox.dto import OutboxEventRepoOutputDTO
from src.tariffication.adapters.db.models.outbox import OutboxEvent
from src.tariffication.adapters.outbox.outbox import TarifficationOutbox


TARIFFICATION_OUTBOX_TEST_SOURCE = 'tariffication.tests.integration.outbox'
TARIFFICATION_OUTBOX_SAMPLE_EVENT = 'pytest.TarifficationOutboxSample'


@pytest.fixture
def tariffication_outbox_repo(
    db_session_in_active_transaction: AsyncSession,
) -> TarifficationOutbox:
    return TarifficationOutbox(
        session_manager=AsyncAlchemySessionManager(),
        logger=StubLogger(),
    )


@pytest.fixture
def tariffication_outbox_create_dto_factory() -> Callable[..., OutboxEventRepoOutputDTO]:
    def _func(
        *,
        id: int = 0,
        event_uuid: UUID | None = None,
        status: OutboxEventStatusesEnum = OutboxEventStatusesEnum.NEW,
        type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN,
        name: str = TARIFFICATION_OUTBOX_SAMPLE_EVENT,
        source: str = TARIFFICATION_OUTBOX_TEST_SOURCE,
        version: int | None = 1,
        payload: dict[str, Any] | None = None,
        correlation_id: UUID | None = None,
        trace_id: UUID | None = None,
        retry_count: int | None = None,
        last_error: str | None = None,
        published_at: dt.datetime | None = None,
        last_failed_at: dt.datetime | None = None,
    ) -> OutboxEventRepoOutputDTO:
        return OutboxEventRepoOutputDTO(
            id=id,
            uuid=event_uuid if event_uuid is not None else uuid.uuid4(),
            status=status,
            type=type,
            name=name,
            source=source,
            version=version,
            payload={'n': 1} if payload is None else payload,
            correlation_id=correlation_id if correlation_id is not None else uuid.uuid4(),
            trace_id=trace_id if trace_id is not None else uuid.uuid4(),
            retry_count=retry_count,
            last_error=last_error,
            published_at=published_at,
            last_failed_at=last_failed_at,
        )

    return _func


@pytest.fixture
def tariffication_outbox_insert_many_create_dtos(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[list[OutboxEventRepoOutputDTO]], Awaitable[list[int]]]:
    async def _insert(dtos: list[OutboxEventRepoOutputDTO]) -> list[int]:
        ids: list[int] = []
        for dto in dtos:
            row = OutboxEvent(
                event_id=dto.uuid,
                status=OutboxEventStatusesEnum.NEW.value,
                event_type=dto.type.value,
                event=dto.name,
                source=dto.source,
                event_version=dto.version,
                payload=dto.payload,
                correlation_id=dto.correlation_id,
                trace_id=dto.trace_id,
                retry_count=None,
                last_error=None,
                published_at=None,
                last_failed_at=None,
            )
            db_session_in_active_transaction.add(row)
            await db_session_in_active_transaction.flush()
            ids.append(row.id)
        return ids

    return _insert


@pytest.fixture
def tariffication_outbox_insert_create_dto(
    tariffication_outbox_insert_many_create_dtos: Callable[[list[OutboxEventRepoOutputDTO]], Awaitable[list[int]]],
) -> Callable[[OutboxEventRepoOutputDTO], Awaitable[int]]:
    async def _insert(dto: OutboxEventRepoOutputDTO) -> int:
        ids = await tariffication_outbox_insert_many_create_dtos([dto])
        return ids[0]

    return _insert


@pytest.fixture
def tariffication_outbox_fetch_by_id(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[int], Awaitable[OutboxEvent | None]]:
    async def _fetch(eid: int) -> OutboxEvent | None:
        return await db_session_in_active_transaction.get(OutboxEvent, eid)

    return _fetch


@pytest.fixture
def tariffication_outbox_fetch_by_correlation_id(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[UUID], Awaitable[OutboxEvent | None]]:
    async def _fetch(correlation_id: UUID) -> OutboxEvent | None:
        result = await db_session_in_active_transaction.execute(
            select(OutboxEvent).where(OutboxEvent.correlation_id == correlation_id),
        )
        return result.scalar_one_or_none()

    return _fetch


@pytest.fixture
def tariffication_outbox_count_rows(
    db_session_in_active_transaction: AsyncSession,
) -> Callable[[], Awaitable[int]]:
    async def _count() -> int:
        total = await db_session_in_active_transaction.scalar(select(func.count()).select_from(OutboxEvent))
        return int(total or 0)

    return _count
