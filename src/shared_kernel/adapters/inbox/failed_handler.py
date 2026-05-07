from __future__ import annotations

import asyncio
import datetime as dt
import fnmatch
import os
from dataclasses import dataclass

from src.shared_kernel.adapters.inbox.subscriber import InboxRmqSubscriber
from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork
from src.shared_kernel.application.command import Command
from src.shared_kernel.application.enums import InboxEventStatusesEnum
from src.shared_kernel.application.inbox.abstract_inbox import AbstractInbox
from src.shared_kernel.application.inbox.dto import InboxEventRepoOutput, UpdateInboxEventRepoInput


@dataclass
class EventSubscriberContainer:
    """Контейнер, который объединяет в себе необходимую информацию для удобства обработки упавших событий.

    Данный контейнер нужен для связи события, его обработчиком и результатом обработки (упал или не упал)
    """

    event: InboxEventRepoOutput
    subscriber: InboxRmqSubscriber | None
    command: Command | None
    error_message: str | None = None


class InboxEventFailedHandler:
    """Сервис, который обрабатывает упавшие события из InboxEvent

    Крутится в бесконечном цикле и обрабатывает пачку упавших событий, которые не получилось обработать на момент
    получения из кролика
    """

    def __init__(
        self,
        inbox: AbstractInbox,
        uow: AbstractUnitOfWork,
        subscribers: list[InboxRmqSubscriber],
        logger: AbstractLogger,
        max_retry_count: int,
        idle_timeout_ms: int,
        chunk_size: int,
        idle_backoff_batch_threshold: int,
    ) -> None:
        if chunk_size < 1:
            raise ValueError('chunk_size < 1')
        if idle_timeout_ms < 0:
            raise ValueError('idle_timeout_ms < 0')
        if max_retry_count < 0:
            raise ValueError('max_retry_count < 0')
        if idle_backoff_batch_threshold < 1:
            raise ValueError('idle_backoff_batch_threshold < 1')
        self._subscribers = list(subscribers)
        self._logger = logger
        self._chunk_size = chunk_size
        self._max_retry_count = max_retry_count
        self._idle_timeout_ms = idle_timeout_ms
        self._idle_backoff_batch_threshold = idle_backoff_batch_threshold
        self._inbox = inbox
        self._uow = uow

        self._pid: int | None = None

    async def start(self, *, stop_event: asyncio.Event | None = None) -> None:
        self._pid = os.getpid()
        self._logger.info(f'Старт обработчика упавших InboxEvent pid={self._pid}.')
        if not self._subscribers:
            self._logger.info(f'Отсутствуют обрабатываемые подписчики pid={self._pid}.')
            return
        stop_event = stop_event or asyncio.Event()
        try:
            self._logger.info(f'Основной цикл запущен pid={self._pid}.')
            while not stop_event.is_set():
                await self._process_events()
        finally:
            self._logger.info(f'Остановка обработчика упавших InboxEvent pid={self._pid}.')

    async def _process_events(self):
        async with self._uow.use_session() as session, self._uow.use_transaction(session):
            events = await self._inbox.get(limit=self._chunk_size)
        subscriber_events = await self._prepare_subscribers_for_events(events=events)
        rejected_events = [sub_event for sub_event in subscriber_events if not sub_event.subscriber]
        allowed_events = [sub_event for sub_event in subscriber_events if sub_event.subscriber]

        handle_results = await asyncio.gather(
            *[allowed_event.subscriber.handle(cmd=allowed_event.command) for allowed_event in allowed_events],
            return_exceptions=True,
        )

        for event_number, handle_result in enumerate(handle_results):
            if isinstance(handle_result, Exception):
                allowed_events[event_number].error_message = str(handle_result)

        events_dto = []
        for processed_event in allowed_events + rejected_events:
            if processed_event.error_message:
                self._logger.warning(
                    f'При обработке InboxEvent id={processed_event.event.id}'
                    f' возникла ошибка {processed_event.error_message} pid={self._pid}',
                )
                if (processed_event.event.retry_count or 0) < self._max_retry_count:
                    dto = UpdateInboxEventRepoInput(
                        id=processed_event.event.id,
                        status=InboxEventStatusesEnum.FAILED,
                        retry_count=(processed_event.event.retry_count or 0) + 1,
                        last_error=processed_event.error_message,
                        last_failed_at=dt.datetime.now(tz=dt.UTC),
                    )
                else:
                    dto = UpdateInboxEventRepoInput(
                        id=processed_event.event.id,
                        status=InboxEventStatusesEnum.DEAD,
                        last_error=processed_event.error_message,
                    )
            else:
                self._logger.info(
                    f'Обработка InboxEvent id={processed_event.event.id} выполнена успешно pid={self._pid}',
                )
                dto = UpdateInboxEventRepoInput(
                    id=processed_event.event.id,
                    status=InboxEventStatusesEnum.PROCESSED,
                    processed_at=dt.datetime.now(tz=dt.UTC),
                )
            events_dto.append(dto)

        async with self._uow.use_session() as session, self._uow.use_transaction(session):
            await self._inbox.update(events_dto)
        if len(events) < self._idle_backoff_batch_threshold:
            self._logger.info(f'Пауза между итерациями pid={self._pid}.')
            await asyncio.sleep(self._idle_timeout_ms / 1000)

    async def _prepare_subscribers_for_events(
        self,
        events: list[InboxEventRepoOutput],
    ) -> list[EventSubscriberContainer]:
        result = []
        for event in events:
            subscriber = self._subscriber_for_routing_key(event.name)
            if subscriber is None:
                self._logger.warning(
                    f'Нет подписчика для routing_key={event.name!r}, inbox id={event.id} pid={self._pid}',
                )
                result.append(
                    EventSubscriberContainer(
                        event=event,
                        subscriber=None,
                        command=None,
                        error_message=f'Нет подписчика для routing_key={event.name!r}, inbox id={event.id}',
                    ),
                )
                continue

            schema_cls = subscriber.schema_for_routing_key(event.name)
            if schema_cls is None:
                self._logger.warning(
                    f'Нет схемы для routing_key={event.name!r}, inbox id={event.id} pid={self._pid}',
                )
                result.append(
                    EventSubscriberContainer(
                        event=event,
                        subscriber=None,
                        command=None,
                        error_message=f'Нет схемы для routing_key={event.name!r}',
                    ),
                )
                continue

            try:
                domain_schema = schema_cls.model_validate(event.payload)
            except Exception as exc:
                self._logger.warning(
                    f'Payload не прошёл валидацию схемой {schema_cls.__name__}: {exc}. '
                    f'Inbox id={event.id} pid={self._pid}.',
                )
                result.append(
                    EventSubscriberContainer(
                        event=event,
                        subscriber=None,
                        error_message=str(exc),
                        command=None,
                    ),
                )
                continue

            result.append(
                EventSubscriberContainer(
                    event=event,
                    subscriber=subscriber,
                    command=domain_schema.to_command(),
                    error_message=None,
                )
            )
        return result

    def _subscriber_for_routing_key(self, message_routing_key: str) -> InboxRmqSubscriber | None:
        for subscriber in self._subscribers:
            for route in subscriber.queue_definition.route_map:
                for pattern in route.routing_keys:
                    if fnmatch.fnmatch(message_routing_key, pattern):
                        return subscriber
        return None
