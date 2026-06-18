import asyncio
import datetime as dt
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from sqlalchemy import exists, func, select, update
from sqlalchemy.orm import load_only

from src.shared_kernel.adapters.db.models.inbox import InboxEventBase
from src.shared_kernel.adapters.db.session_manager import AbstractSessionManager
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.application.enums import InboxEventStatusesEnum, InboxOutboxEventTypesEnum
from src.shared_kernel.application.inbox.dto import (
    CreateInboxEventRepoInput,
    GetInboxEventsRepoOutput,
    GetProcessingInboxEventsRepoOutput,
    InboxEventRepoDTO,
    UpdateInboxEventRepoInput,
)
from src.shared_kernel.application.inbox.repo import InboxAbstractRepo


@dataclass
class _InboxStoredEvent:
    id: int
    created_at: dt.datetime
    status: InboxEventStatusesEnum
    type: InboxOutboxEventTypesEnum
    name: str
    source: str
    action: str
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


class InboxInMemoryRepo(InboxAbstractRepo):
    """In-memory реализация InboxAbstractRepo для unit-тестов (по поведению рядом с InboxAlchemyRepo)."""

    status_for_retrieval: InboxEventStatusesEnum

    def __init__(self) -> None:
        if not self.status_for_retrieval:
            raise ValueError('Должен быть указан статус для получения событий')
        self._lock = asyncio.Lock()
        self._events: dict[int, _InboxStoredEvent] = {}
        self._next_id = 1
        self._stuck_events: list[GetProcessingInboxEventsRepoOutput] = []

    async def add(self, dto: CreateInboxEventRepoInput):
        now = dt.datetime.now(tz=dt.UTC)
        async with self._lock:
            eid = self._next_id
            self._next_id += 1
            self._events[eid] = _InboxStoredEvent(
                id=eid,
                created_at=now,
                status=InboxEventStatusesEnum.RECEIVED,
                type=dto.type,
                name=dto.name,
                source=dto.source,
                action=dto.action,
                version=dto.version,
                payload=dto.payload,
                uuid=dto.event_id,
                received_at=dto.received_at,
                correlation_id=dto.correlation_id,
                trace_id=dto.trace_id,
                retry_count=None,
                last_error=None,
                last_failed_at=None,
                processed_at=None,
            )

    async def update(self, events: list[UpdateInboxEventRepoInput]) -> None:
        if not events:
            return
        async with self._lock:
            for dto in events:
                row = self._events.get(dto.id)
                if row is None:
                    continue
                row.status = dto.status
                row.retry_count = dto.retry_count
                if dto.last_error is not None:
                    row.last_error = dto.last_error[:10_000]
                if dto.last_failed_at is not None:
                    row.last_failed_at = dto.last_failed_at
                if dto.processed_at is not None:
                    row.processed_at = dto.processed_at

    async def get(self, actions: list[str], limit: int) -> GetInboxEventsRepoOutput:
        async with self._lock:
            candidates = [
                r for r in self._events.values() if r.status == self.status_for_retrieval and r.action in actions
            ]
            candidates.sort(key=lambda r: (r.created_at, r.id))
            selected = candidates[:limit]
            for row in selected:
                row.status = InboxEventStatusesEnum.PROCESSING
            return GetInboxEventsRepoOutput(
                total_count=len(selected),
                events=[self._row_to_inbox_event_dto(row) for row in selected],
            )

    async def get_stuck_in_processing(self, duration: int) -> list[GetProcessingInboxEventsRepoOutput]:
        return self._stuck_events

    async def exists(self, event_id: UUID, action: str) -> bool:
        async with self._lock:
            return any(row.uuid == event_id and row.action == action for row in self._events.values())

    async def seed_event(
        self,
        *,
        action: str,
        initial_status: InboxEventStatusesEnum,
        **kwargs: object,
    ) -> int:
        """Для тестов: сохранить строку с заданным статусом (без прохождения через add)."""
        now = dt.datetime.now(tz=dt.UTC)
        async with self._lock:
            eid = self._next_id
            self._next_id += 1
            self._events[eid] = _InboxStoredEvent(
                id=eid,
                created_at=kwargs.pop('created_at', now),
                status=initial_status,
                type=kwargs.pop('type', InboxOutboxEventTypesEnum.DOMAIN),
                name=kwargs.pop('name', 'pytest.InboxSample'),
                source=kwargs.pop('source', 'shared_kernel.tests'),
                action=action,
                version=kwargs.pop('version', 1),
                payload=kwargs.pop('payload', {'n': 1}),
                uuid=kwargs.pop('uuid', UUID('00000000-0000-0000-0000-000000000001')),
                received_at=kwargs.pop('received_at', now),
                correlation_id=kwargs.pop('correlation_id', UUID('11111111-1111-1111-1111-111111111111')),
                trace_id=kwargs.pop('trace_id', None),
                retry_count=kwargs.pop('retry_count', None),
                last_error=kwargs.pop('last_error', None),
                last_failed_at=kwargs.pop('last_failed_at', None),
                processed_at=kwargs.pop('processed_at', None),
            )
            return eid

    @staticmethod
    def _row_to_inbox_event_dto(row: _InboxStoredEvent) -> InboxEventRepoDTO:
        return InboxEventRepoDTO(
            id=row.id,
            type=row.type,
            status=row.status,
            uuid=row.uuid,
            name=row.name,
            source=row.source,
            action=row.action,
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


class InboxAlchemyRepo[ModelType: InboxEventBase](InboxAbstractRepo, AlchemyBaseRepo):
    model: type[ModelType]
    status_for_retrieval: InboxEventStatusesEnum

    def __init__(self, session_manager: AbstractSessionManager):
        if not self.model:
            raise ValueError('Должна быть указана модель InboxEvent')
        if not self.status_for_retrieval:
            raise ValueError('Должен быть указан статус для получения событий')
        super().__init__(session_manager=session_manager)

    async def add(self, dto: CreateInboxEventRepoInput):
        async with self.session_manager.use_transaction() as session:
            row = self.model(
                status=InboxEventStatusesEnum.RECEIVED.value,
                event_type=dto.type.value,
                event=dto.name,
                source=dto.source,
                action=dto.action,
                event_version=dto.version,
                payload=dto.payload,
                event_id=dto.event_id,
                received_at=dto.received_at,
                correlation_id=dto.correlation_id,
                trace_id=dto.trace_id,
                last_failed_at=None,
                processed_at=None,
                retry_count=None,
                last_error=None,
            )
            session.add(row)
            await session.flush()

    async def update(self, events: list[UpdateInboxEventRepoInput]):
        if not events:
            return
        payload = []
        async with self.session_manager.use_transaction() as session:
            for dto in events:
                values: dict[str, Any] = {
                    'id': dto.id,
                    'status': dto.status.value,
                    'retry_count': dto.retry_count,
                }
                if dto.last_error is not None:
                    values['last_error'] = dto.last_error[:10_000]
                if dto.last_failed_at is not None:
                    values['last_failed_at'] = dto.last_failed_at
                if dto.processed_at is not None:
                    values['processed_at'] = dto.processed_at
                payload.append(values)
            await session.execute(update(self.model), payload)

    async def get(self, actions: list[str], limit: int) -> GetInboxEventsRepoOutput:
        async with self.session_manager.use_transaction() as session:
            query = (
                select(self.model)
                .where(
                    self.model.status == self.status_for_retrieval.value,
                    self.model.action.in_(actions),
                )
                .order_by(self.model.created_at.asc())
                .limit(limit)
                .with_for_update(skip_locked=True)
            )
            result = await session.scalars(query)
            rows = list(result)
            for row in rows:
                row.status = InboxEventStatusesEnum.PROCESSING.value
            await session.flush()
            return GetInboxEventsRepoOutput(
                total_count=len(rows),
                events=[self._row_to_inbox_event_dto(row) for row in rows],
            )

    async def get_stuck_in_processing(self, duration: int) -> list[GetProcessingInboxEventsRepoOutput]:
        stmt = (
            select(self.model)
            .options(load_only(self.model.id, self.model.retry_count))
            .where(
                self.model.status == InboxEventStatusesEnum.PROCESSING.value,
                func.now() - self.model.updated_at > dt.timedelta(minutes=duration),
            )
        )
        async with self.session_manager.use_session() as session:
            events = (await session.execute(stmt)).scalars().all()
        return [
            GetProcessingInboxEventsRepoOutput(
                id=event.id,
                retry_count=event.retry_count,
            )
            for event in events
        ]

    async def exists(self, event_id: UUID, action: str) -> bool:
        async with self.session_manager.use_session() as session:
            query = exists().where(self.model.event_id == event_id, self.model.action == action).select()
            return bool(await session.scalar(query))

    @staticmethod
    def _row_to_inbox_event_dto(row: ModelType) -> InboxEventRepoDTO:
        return InboxEventRepoDTO(
            id=row.id,
            type=row.event_type,
            status=row.status,
            uuid=row.event_id,
            name=row.event,
            source=row.source,
            action=row.action,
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
