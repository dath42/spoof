import asyncio
import datetime as dt
import re
from dataclasses import dataclass
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import select, update

from src.shared_kernel.adapters.context_vars import get_correlation_id
from src.shared_kernel.adapters.db.models.outbox import OutboxEventBase
from src.shared_kernel.adapters.db.session_manager import AbstractSessionManager
from src.shared_kernel.adapters.outbox.event_mapper import EventMapper
from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.repo import AlchemyBaseRepo
from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum, OutboxEventStatusesEnum
from src.shared_kernel.application.outbox.abstract_outbox import AbstractOutbox
from src.shared_kernel.application.outbox.dto import (
    GetOutboxEventsRepoOutput,
    OutboxEventRepoOutputDTO,
    UpdateOutboxEventRepoInput,
)
from src.shared_kernel.domain.event import DomainEvent


class AlchemyOutbox[ModelType: OutboxEventBase](AbstractOutbox, AlchemyBaseRepo):
    model: type[ModelType]
    status_for_retrieval: OutboxEventStatusesEnum
    event_mapper: EventMapper

    def __init__(
        self,
        session_manager: AbstractSessionManager,
        logger: AbstractLogger,
    ):
        if not self.model:
            raise ValueError('Должна быть указана модель OutboxEvent')
        if not self.status_for_retrieval:
            raise ValueError('Должен быть указан статус для получения событий')
        if not self.event_mapper:
            raise ValueError('Должен быть указан EventMapper')
        super().__init__(session_manager=session_manager)
        self._logger = logger

    async def add(self, events: list[DomainEvent]):
        if not events:
            return
        events_for_create = []
        for event in events:
            events_for_create.extend(self._build_outbox_events(event))
        if not events_for_create:
            return
        async with self.session_manager.use_transaction() as session:
            session.add_all(events_for_create)

    async def update(self, events: list[UpdateOutboxEventRepoInput]):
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
                if dto.published_at is not None:
                    values['published_at'] = dto.published_at
                if dto.last_failed_at is not None:
                    values['last_failed_at'] = dto.last_failed_at
                payload.append(values)
            await session.execute(update(self.model), payload)

    async def get(self, limit: int) -> GetOutboxEventsRepoOutput:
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
                row.status = OutboxEventStatusesEnum.PUBLISHING.value
            await session.flush()
            events = [self._row_to_outbox_event_dto(row) for row in rows]
            return GetOutboxEventsRepoOutput(total_count=len(events), events=events)

    def _build_outbox_events(self, event: DomainEvent) -> list[ModelType]:
        event_schemas = self._get_event_schemas(event)
        if not event_schemas:
            return []
        outbox_events = []
        source = self._get_source()
        correlation_id = self._get_correlation_id()
        trace_id = self._get_trace_id()
        for event_schema in event_schemas:
            event_data = event_schema.from_event(event)
            outbox_events.append(
                self.model(
                    event_id=uuid4(),
                    status=OutboxEventStatusesEnum.NEW.value,
                    event_type=event_data.event_type.value,
                    event=self._get_event_name(event),
                    source=source,
                    event_version=event_data.version,
                    payload=event_data.data.model_dump(serialize_as_any=True),
                    retry_count=None,
                    last_error=None,
                    published_at=None,
                    correlation_id=correlation_id,
                    trace_id=trace_id,
                    last_failed_at=None,
                ),
            )
        return outbox_events

    def _get_event_schemas(self, event: DomainEvent) -> list[type[OutboxEventSchema]] | None:
        event_schemas = self.event_mapper.get_event_schemas(event.__class__)
        if not event_schemas:
            self._logger.error(msg=f'Событию {event.__class__.__name__} не соответствует ни одна схема.')
            return None
        return event_schemas

    def _get_source(self) -> str:
        # todo: Переделать на передачу домена через DI
        module_path = self.__class__.__module__
        parts = module_path.split('.')
        try:
            src_index = parts.index('src')
            return parts[src_index + 1]
        except (ValueError, IndexError) as exc:
            raise RuntimeError('Не удалось определить домен события') from exc

    @staticmethod
    def _get_event_name(event: DomainEvent) -> str:
        class_name = event.__class__.__name__
        name_without_suffix = class_name.replace('DomainEvent', '')
        return re.sub(r'(?<!^)(?=[A-Z])', '_', name_without_suffix).lower()

    @staticmethod
    def _get_correlation_id() -> UUID:
        correlation_id = get_correlation_id()
        if not correlation_id:
            raise ValueError('Пустой correlation_id')  # todo: https://tracker.yandex.ru/LGS-81 добавить ошибку
        return correlation_id

    @staticmethod
    def _get_trace_id() -> UUID | None:
        return None

    @staticmethod
    def _row_to_outbox_event_dto(row: ModelType) -> OutboxEventRepoOutputDTO:
        return OutboxEventRepoOutputDTO(
            id=row.id,
            uuid=UUID(str(row.event_id)),
            status=row.status,
            type=row.event_type,
            name=row.event,
            source=row.source,
            version=row.event_version,
            payload=row.payload,
            correlation_id=UUID(str(row.correlation_id)),
            trace_id=UUID(str(row.trace_id)) if row.trace_id else None,
            retry_count=row.retry_count,
            last_error=row.last_error,
            published_at=row.published_at,
            last_failed_at=row.last_failed_at,
        )


@dataclass
class _OutboxStoredEvent:
    id: int
    created_at: dt.datetime
    updated_at: dt.datetime
    status: OutboxEventStatusesEnum
    type: InboxOutboxEventTypesEnum
    name: str
    source: str
    version: int | None
    payload: dict[str, Any]
    uuid: UUID
    correlation_id: UUID
    trace_id: UUID | None
    retry_count: int | None
    last_error: str | None
    published_at: dt.datetime | None
    last_failed_at: dt.datetime | None


class InMemoryOutbox(AbstractOutbox):
    """In-memory реализация AbstractOutbox для unit-тестов (по поведению рядом с AlchemyOutbox)."""

    def __init__(
        self,
        *,
        event_mapper: EventMapper,
        logger: AbstractLogger,
        status_for_retrieval: OutboxEventStatusesEnum,
    ) -> None:
        self._event_mapper = event_mapper
        self._logger = logger
        self._status_for_retrieval = status_for_retrieval
        self._lock = asyncio.Lock()
        self._events: dict[int, _OutboxStoredEvent] = {}
        self._next_id = 1

    async def add(self, events: list[DomainEvent]):
        if not events:
            return
        now = dt.datetime.now(dt.UTC)
        async with self._lock:
            for event in events:
                for row in self._build_rows_for_domain_event(event, now):
                    eid = self._next_id
                    self._next_id += 1
                    self._events[eid] = _OutboxStoredEvent(
                        id=eid,
                        created_at=row.created_at,
                        updated_at=row.updated_at,
                        status=row.status,
                        type=row.type,
                        name=row.name,
                        source=row.source,
                        version=row.version,
                        payload=row.payload,
                        uuid=row.uuid,
                        correlation_id=row.correlation_id,
                        trace_id=row.trace_id,
                        retry_count=row.retry_count,
                        last_error=row.last_error,
                        published_at=row.published_at,
                        last_failed_at=row.last_failed_at,
                    )

    def _build_rows_for_domain_event(
        self,
        event: DomainEvent,
        now: dt.datetime,
    ) -> list[_OutboxStoredEvent]:
        rows: list[_OutboxStoredEvent] = []
        for event_schema in self._event_schemas_or_empty(event):
            event_data = event_schema.from_event(event)
            rows.append(
                _OutboxStoredEvent(
                    id=0,
                    created_at=now,
                    updated_at=now,
                    status=OutboxEventStatusesEnum.NEW,
                    type=event_data.event_type,
                    name=self._get_event_name(event),
                    source=self._get_source(),
                    version=event_data.version,
                    payload=event_data.data.model_dump(serialize_as_any=True),
                    uuid=uuid4(),
                    correlation_id=self._get_correlation_id(),
                    trace_id=self._get_trace_id(),
                    retry_count=None,
                    last_error=None,
                    published_at=None,
                    last_failed_at=None,
                ),
            )
        return rows

    def _event_schemas_or_empty(self, event: DomainEvent) -> list[type[OutboxEventSchema]]:
        event_schemas = self._event_mapper.get_event_schemas(event.__class__)
        if not event_schemas:
            self._logger.error(msg=f'Событию {event.__class__.__name__} не соответствует ни одна схема.')
            return []
        return event_schemas

    def _get_source(self) -> str:
        module_path = self.__class__.__module__
        parts = module_path.split('.')
        try:
            src_index = parts.index('src')
            return parts[src_index + 1]
        except (ValueError, IndexError) as exc:
            raise RuntimeError('Не удалось определить домен события') from exc

    @staticmethod
    def _get_event_name(event: DomainEvent) -> str:
        class_name = event.__class__.__name__
        name_without_suffix = class_name.replace('DomainEvent', '')
        return re.sub(r'(?<!^)(?=[A-Z])', '_', name_without_suffix).lower()

    @staticmethod
    def _get_correlation_id() -> UUID:
        correlation_id = get_correlation_id()
        if not correlation_id:
            raise ValueError('Пустой correlation_id')
        return correlation_id

    @staticmethod
    def _get_trace_id() -> UUID | None:
        return None

    async def update(self, events: list[UpdateOutboxEventRepoInput]) -> None:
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
                if dto.published_at is not None:
                    row.published_at = dto.published_at
                if dto.last_failed_at is not None:
                    row.last_failed_at = dto.last_failed_at

    async def get(self, limit: int) -> GetOutboxEventsRepoOutput:
        async with self._lock:
            candidates = [r for r in self._events.values() if r.status == self._status_for_retrieval]
            candidates.sort(key=lambda r: (r.created_at, r.id))
            selected = candidates[:limit]
            now = dt.datetime.now(dt.UTC)
            for r in selected:
                r.status = OutboxEventStatusesEnum.PUBLISHING
                r.updated_at = now
            events = [self._row_to_outbox_event_dto(row) for row in selected]
            return GetOutboxEventsRepoOutput(total_count=len(events), events=events)

    @staticmethod
    def _row_to_outbox_event_dto(row: _OutboxStoredEvent) -> OutboxEventRepoOutputDTO:
        return OutboxEventRepoOutputDTO(
            id=row.id,
            uuid=row.uuid,
            status=row.status,
            type=row.type,
            name=row.name,
            source=row.source,
            version=row.version,
            payload=row.payload,
            correlation_id=row.correlation_id,
            trace_id=row.trace_id,
            retry_count=row.retry_count,
            last_error=row.last_error,
            published_at=row.published_at,
            last_failed_at=row.last_failed_at,
        )

    async def seed_from_create_dto(
        self,
        dtos: list[OutboxEventRepoOutputDTO],
        *,
        initial_status: OutboxEventStatusesEnum = OutboxEventStatusesEnum.NEW,
    ) -> None:
        """Для unit-тестов: сохранить строки как при прямом создании из DTO (без DomainEvent)."""
        if not dtos:
            return
        now = dt.datetime.now(dt.UTC)
        async with self._lock:
            for dto in dtos:
                eid = self._next_id
                self._next_id += 1
                self._events[eid] = _OutboxStoredEvent(
                    id=eid,
                    created_at=now,
                    updated_at=now,
                    status=initial_status,
                    type=dto.type,
                    name=dto.name,
                    source=dto.source,
                    version=dto.version,
                    payload=dto.payload,
                    uuid=dto.uuid,
                    correlation_id=dto.correlation_id,
                    trace_id=dto.trace_id,
                    retry_count=None,
                    last_error=None,
                    published_at=None,
                    last_failed_at=None,
                )
