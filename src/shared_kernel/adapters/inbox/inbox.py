import asyncio
import datetime as dt
from dataclasses import dataclass
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import select, update

from src.shared_kernel.adapters.db.models.inbox import InboxEventBase
from src.shared_kernel.adapters.db.session_manager import AbstractSessionManager
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.application.enums import InboxEventStatusesEnum, InboxOutboxEventTypesEnum
from src.shared_kernel.application.inbox.abstract_inbox import AbstractInbox
from src.shared_kernel.application.inbox.dto import (
    CreateInboxEventRepoInput,
    InboxEventRepoOutput,
    UpdateInboxEventRepoInput,
)


class AlchemyInbox[ModelType: InboxEventBase](AbstractInbox, AlchemyBaseRepo):
    model: type[ModelType]
    status_for_retrieval: InboxEventStatusesEnum

    def __init__(self, session_manager: AbstractSessionManager):
        if not self.model:
            raise ValueError('Должна быть указана модель InboxEvent')
        if not self.status_for_retrieval:
            raise ValueError('Должен быть указан статус для получения событий')
        super().__init__(session_manager=session_manager)

    async def add(self, event: CreateInboxEventRepoInput) -> int:
        async with self.session_manager.use_transaction() as session:
            row = self._create_model_for_saving_from_dto(event)
            session.add(row)
            await session.flush()
            return row.id

    async def update(self, events: list[UpdateInboxEventRepoInput]):
        if not events:
            return
        payload = []
        async with self.session_manager.use_transaction() as session:
            for dto in events:
                values: dict[str, Any] = {'status': dto.status.value, 'id': dto.id}
                if dto.retry_count is not None:
                    values['retry_count'] = dto.retry_count
                if dto.last_error is not None:
                    values['last_error'] = dto.last_error[:10_000]
                if dto.last_failed_at is not None:
                    values['last_failed_at'] = dto.last_failed_at
                if dto.processed_at is not None:
                    values['processed_at'] = dto.processed_at
                payload.append(values)
            await session.execute(update(self.model), payload)

    async def get(self, limit: int) -> list[InboxEventRepoOutput]:
        async with self.session_manager.use_transaction() as session:
            query = (
                select(self.model)
                .where(self.model.status == self.status_for_retrieval.value)
                .order_by(self.model.created_at.asc())
                .limit(limit)
                .with_for_update(skip_locked=True)
            )
            result = await session.scalars(query)
            rows = list(result)
            for row in rows:
                row.status = InboxEventStatusesEnum.PROCESSING.value
            await session.flush()
            return [self._row_to_inbox_event_dto(row) for row in rows]

    def _create_model_for_saving_from_dto(self, dto: CreateInboxEventRepoInput) -> ModelType:
        return self.model(
            status=InboxEventStatusesEnum.RECEIVED.value,
            event_type=dto.type.value,
            event=dto.name,
            source=dto.source,
            event_version=dto.version,
            payload=dto.payload,
            event_id=uuid4(),
            retry_count=None,
            last_error=None,
            received_at=dto.received_at,
            correlation_id=dto.correlation_id,
            trace_id=dto.trace_id,
            last_failed_at=None,
            processed_at=None,
        )

    @staticmethod
    def _row_to_inbox_event_dto(row: ModelType) -> InboxEventRepoOutput:
        return InboxEventRepoOutput(
            id=row.id,
            type=row.event_type,
            status=row.status,
            uuid=row.event_id,
            name=row.event,
            source=row.source,
            version=row.event_version,
            payload=row.payload,
            received_at=row.received_at,
            correlation_id=row.correlation_id,
            trace_id=row.trace_id,
            last_error=row.last_error,
            retry_count=row.retry_count,
            last_failed_at=row.last_failed_at,
            processed_at=row.processed_at,
        )


@dataclass
class _InboxStoredEvent:
    id: int
    created_at: dt.datetime
    updated_at: dt.datetime
    status: InboxEventStatusesEnum
    type: InboxOutboxEventTypesEnum
    name: str
    source: str
    version: int | None
    payload: dict[str, Any]
    uuid: UUID
    received_at: dt.datetime | None
    correlation_id: UUID
    trace_id: UUID | None
    retry_count: int | None
    last_error: str | None
    last_failed_at: dt.datetime | None
    processed_at: dt.datetime | None


class InMemoryInbox(AbstractInbox):
    """In-memory реализация AbstractInbox для unit-тестов (по поведению рядом с AlchemyInbox)."""

    def __init__(self, status_for_retrieval: InboxEventStatusesEnum) -> None:
        self._status_for_retrieval = status_for_retrieval
        self._lock = asyncio.Lock()
        self._events: dict[int, _InboxStoredEvent] = {}
        self._next_id = 1

    async def add(self, event: CreateInboxEventRepoInput) -> int:
        now = dt.datetime.now(dt.UTC)
        async with self._lock:
            eid = self._next_id
            self._next_id += 1
            self._events[eid] = _InboxStoredEvent(
                id=eid,
                created_at=now,
                updated_at=now,
                status=InboxEventStatusesEnum.RECEIVED,
                type=event.type,
                name=event.name,
                source=event.source,
                version=event.version,
                payload=event.payload,
                uuid=uuid4(),
                received_at=event.received_at,
                correlation_id=event.correlation_id,
                trace_id=event.trace_id,
                retry_count=None,
                last_error=None,
                last_failed_at=None,
                processed_at=None,
            )
            return eid

    async def update(self, events: list[UpdateInboxEventRepoInput]) -> None:
        if not events:
            return
        now = dt.datetime.now(dt.UTC)
        async with self._lock:
            for dto in events:
                row = self._events.get(dto.id)
                if row is None:
                    continue
                row.status = dto.status
                row.updated_at = now
                if dto.retry_count is not None:
                    row.retry_count = dto.retry_count
                if dto.last_error is not None:
                    row.last_error = dto.last_error
                if dto.last_failed_at is not None:
                    row.last_failed_at = dto.last_failed_at
                if dto.processed_at is not None:
                    row.processed_at = dto.processed_at

    async def get(self, limit: int) -> list[InboxEventRepoOutput]:
        async with self._lock:
            candidates = [r for r in self._events.values() if r.status == self._status_for_retrieval]
            candidates.sort(key=lambda r: (r.created_at, r.id))
            selected = candidates[:limit]
            now = dt.datetime.now(dt.UTC)
            for r in selected:
                r.status = InboxEventStatusesEnum.PROCESSING
                r.updated_at = now
            return [self._row_to_inbox_event_dto(r) for r in selected]

    @staticmethod
    def _row_to_inbox_event_dto(row: _InboxStoredEvent) -> InboxEventRepoOutput:
        return InboxEventRepoOutput(
            id=row.id,
            type=row.type,
            status=row.status,
            uuid=row.uuid,
            name=row.name,
            source=row.source,
            version=row.version,
            payload=row.payload,
            received_at=row.received_at,
            correlation_id=row.correlation_id,
            trace_id=row.trace_id,
            last_error=row.last_error,
            retry_count=row.retry_count,
            last_failed_at=row.last_failed_at,
            processed_at=row.processed_at,
        )
