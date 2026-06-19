from __future__ import annotations

import asyncio
import datetime as dt
import os
from dataclasses import dataclass

from src.shared_kernel.adapters.inbox.exceptions import InvalidInboxEventPayload
from src.shared_kernel.adapters.inbox.queue_mapper import QueueMapper
from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork
from src.shared_kernel.application.app import AbstractApplication
from src.shared_kernel.application.command import Command
from src.shared_kernel.application.enums import InboxEventStatusesEnum
from src.shared_kernel.application.inbox.dto import (
    GetInboxEventsRepoOutput,
    InboxEventRepoDTO,
    UpdateInboxEventRepoInput,
)
from src.shared_kernel.application.inbox.repo import InboxAbstractRepo


@dataclass
class PreparedEvent:
    payload: InboxEventRepoDTO
    command: Command | None
    error: str | None


class InboxEventSubscriber:
    def __init__(
        self,
        repo: InboxAbstractRepo,
        queue_mapper: QueueMapper,
        app: AbstractApplication,
        uow: AbstractUnitOfWork,
        logger: AbstractLogger,
        chunk_size: int,
        idle_timeout_ms: int,
        idle_backoff_batch_threshold: int,
        max_retries: int,
        max_processing_duration: int | None = None,
    ):
        self._repo = repo
        self._queue_mapper = queue_mapper
        self._uow = uow
        self._logger = logger
        self._app = app
        self._chunk_size = chunk_size
        self._idle_timeout_ms = idle_timeout_ms
        self._idle_backoff_batch_threshold = idle_backoff_batch_threshold
        self._max_retries = max_retries
        self._max_processing_duration = max_processing_duration

        self._pid: int = None
        self._action: list[str] = []

    async def start(self, action_names: list[str]):
        self._pid = os.getpid()
        self._logger.info(
            f'InboxEventSubscriber: старт подписчика для событий в статусе {self._repo.status_for_retrieval.value} '
            f'pid={self._pid}.',
        )
        self._define_actions(action_names)
        while True:
            await self._process_events()

    async def _process_events(self):
        retrieved_events = await self._get_events()
        handled_events = await self._handle_events(retrieved_events.events)
        # Если передан duration для processing events, то добавляем к записи события, которые зависли.
        if self._max_processing_duration:
            handled_events.extend(await self._get_stuck_events())
        await self._update_events(handled_events)
        if retrieved_events.total_count < self._idle_backoff_batch_threshold:
            await asyncio.sleep(self._idle_timeout_ms / 1000)

    async def _get_events(self) -> GetInboxEventsRepoOutput:
        async with self._uow.use_session() as session, self._uow.use_transaction(session=session):
            return await self._repo.get(actions=self._action, limit=self._chunk_size)

    async def _get_stuck_events(self) -> list[UpdateInboxEventRepoInput]:
        if not self._max_processing_duration:
            return []
        events = await self._repo.get_stuck_in_processing(duration=self._max_processing_duration)
        result = []
        for event in events:
            retry_count = event.retry_count + 1 if event.retry_count else 0
            status = InboxEventStatusesEnum.FAILED if retry_count < self._max_retries else InboxEventStatusesEnum.DEAD
            result.append(
                UpdateInboxEventRepoInput(
                    id=event.id,
                    status=status,
                    retry_count=retry_count,
                    last_failed_at=dt.datetime.now(tz=dt.UTC),
                    last_error=f'Событие зависло в статусе PROCESSING. duration={self._max_processing_duration} min.',
                ),
            )
        return result

    async def _handle_events(self, events: list[InboxEventRepoDTO]) -> list[UpdateInboxEventRepoInput]:
        prepared_events = self._prepare_events(events)
        # События, которые не получилось подготовить (сопоставить со схемой) сразу помечаются как мертвые
        # так как невозможно собрать схему для обработки
        handled_events = [
            UpdateInboxEventRepoInput(
                id=prepared_event.payload.id,
                status=InboxEventStatusesEnum.DEAD,
                retry_count=(
                    prepared_event.payload.retry_count + 1 if prepared_event.payload.retry_count is not None else 0
                ),
                last_failed_at=dt.datetime.now(tz=dt.UTC),
                last_error=prepared_event.error,
            )
            for prepared_event in prepared_events
            if prepared_event.error
        ]
        allowed_events = [prepared_event for prepared_event in prepared_events if prepared_event.command]
        handle_results = await asyncio.gather(
            *[self._app.call_command_action(cmd=event.command) for event in allowed_events],
            return_exceptions=True,
        )
        for event_number, handle_result in enumerate(handle_results):
            prepared_event = allowed_events[event_number]
            retry_count = (
                prepared_event.payload.retry_count + 1 if prepared_event.payload.retry_count is not None else 0
            )
            if isinstance(handle_result, Exception):
                self._logger.error(
                    f'InboxEventSubscriber: событие id={prepared_event.payload.id} помечено как FAILED после ошибки '
                    f'обработки retry_count={retry_count} pid={self._pid}.',
                )
                if retry_count >= self._max_retries:
                    status = InboxEventStatusesEnum.DEAD
                else:
                    status = InboxEventStatusesEnum.FAILED
                handled_events.append(
                    UpdateInboxEventRepoInput(
                        id=prepared_event.payload.id,
                        status=status,
                        retry_count=retry_count,
                        last_failed_at=dt.datetime.now(tz=dt.UTC),
                        last_error=str(handle_result),
                    )
                )
            else:
                handled_events.append(
                    UpdateInboxEventRepoInput(
                        id=prepared_event.payload.id,
                        status=InboxEventStatusesEnum.PROCESSED,
                        retry_count=retry_count,
                        processed_at=dt.datetime.now(tz=dt.UTC),
                    )
                )
        return handled_events

    async def _update_events(self, events: list[UpdateInboxEventRepoInput]):
        async with self._uow.use_session() as session, self._uow.use_transaction(session=session):
            await self._repo.update(events=events)

    def _prepare_events(self, events: list[InboxEventRepoDTO]) -> list[PreparedEvent]:
        prepared_events = []
        for event in events:
            queue_definition = self._queue_mapper.get_queue(event.action)
            try:
                schema = queue_definition.payload_schema.from_payload(event.payload)
            except InvalidInboxEventPayload as exc:
                self._logger.error(
                    f'InboxEventSubscriber: событие id={event.id} не подходит под схему обработки pid={self._pid}.',
                )
                prepared_events.append(PreparedEvent(payload=event, command=None, error=str(exc)))
                continue
            prepared_events.append(PreparedEvent(payload=event, command=schema.to_command(), error=None))
        return prepared_events

    def _define_actions(self, action_names: list[str]):
        if action_names:
            for action_name in action_names:
                if self._queue_mapper.get_queue(action_name):
                    self._action.append(action_name)
        else:
            self._action.extend(list(self._queue_mapper.mapping.keys()))
        if not self._action:
            raise ValueError('Нет обработчиков событий')
