from __future__ import annotations

import asyncio
import datetime as dt
import os
from dataclasses import dataclass
from enum import Enum
from typing import Any
from uuid import UUID

import aio_pika
import orjson
from aio_pika.abc import AbstractChannel, AbstractConnection, AbstractExchange
from aio_pika.exceptions import CONNECTION_EXCEPTIONS
from aiormq import AuthenticationError, ProbableAuthenticationError

from src.shared_kernel.adapters.exceptions import PublicationException
from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum, OutboxEventStatusesEnum
from src.shared_kernel.application.outbox.abstract_outbox import AbstractOutbox
from src.shared_kernel.application.outbox.dto import (
    GetOutboxEventsRepoOutput,
    OutboxEventRepoOutputDTO,
    UpdateOutboxEventRepoInput,
)


@dataclass(frozen=True, slots=True)
class PreparedOutboxRmqMessage:
    """Собранное сообщение для публикации в RabbitMQ (тело, заголовки, routing key)."""

    body: bytes
    headers: dict[str, Any]
    routing_key: str


class OutboxRmqPublisher:
    def __init__(
        self,
        outbox: AbstractOutbox,
        uow: AbstractUnitOfWork,
        logger: AbstractLogger,
        chunk_size: int,
        idle_timeout_ms: int,
        idle_backoff_batch_threshold: int,
        max_retries: int,
        broker_url: str,
        exchange_name: str,
        exchange_type: aio_pika.ExchangeType = aio_pika.ExchangeType.TOPIC,
        exchange_durable: bool = True,
    ) -> None:
        if chunk_size < 1:
            raise ValueError('chunk_size < 1')
        if idle_timeout_ms < 0:
            raise ValueError('idle_timeout_ms < 0')
        if idle_backoff_batch_threshold < 1:
            raise ValueError('idle_backoff_batch_threshold < 1')
        if max_retries < 0:
            raise ValueError('max_retries < 0')
        self._outbox = outbox
        self._uow = uow
        self._broker_url = broker_url
        self._exchange_name = exchange_name
        self._chunk_size = chunk_size
        self._idle_timeout_ms = idle_timeout_ms
        self._idle_backoff_batch_threshold = idle_backoff_batch_threshold
        self._max_retries = max_retries
        self._logger = logger
        self._exchange_type = exchange_type
        self._exchange_durable = exchange_durable

        self._connection: AbstractConnection | None = None
        self._channel: AbstractChannel | None = None
        self._exchange: AbstractExchange | None = None

        self._pid: int | None = None

    def _is_rmq_ready(self) -> bool:
        if self._connection is None or self._connection.is_closed:
            return False
        if self._channel is None or self._channel.is_closed:
            return False
        return self._exchange is not None

    async def start(self, stop: asyncio.Event | None = None):
        self._pid = os.getpid()
        stop_event = stop or asyncio.Event()
        self._logger.info(f'Старт паблишера (ожидание подключения к RabbitMQ) pid={self._pid}.')
        try:
            await self._ensure_connected()
            self._logger.info(f'Основной цикл запущен pid={self._pid}.')
            while not stop_event.is_set():
                await self._publish()
        finally:
            self._logger.info(f'Остановка паблишера, закрываем подключение к RabbitMQ pid={self._pid}.')
            await self._close()

    async def _publish(self):
        retrieved_events = await self._get_events()
        processed_events = await self._publish_events(retrieved_events.events)
        await self._update_events(processed_events)
        if retrieved_events.total_count < self._idle_backoff_batch_threshold:
            await asyncio.sleep(self._idle_timeout_ms / 1000)

    async def _publish_events(self, events: list[OutboxEventRepoOutputDTO]) -> list[UpdateOutboxEventRepoInput]:
        processed_events = []
        publishing_results = await asyncio.gather(
            *[self._publish_event(event) for event in events],
            return_exceptions=True,
        )

        for event_number, publishing_result in enumerate(publishing_results):
            event = events[event_number]
            retry_count = event.retry_count + 1 if event.retry_count is not None else 0
            if isinstance(publishing_result, Exception):
                self._logger.error(
                    f'Событие id: {event.id} помечено как FAILED после ошибки publish: {publishing_result}'
                    f' pid={self._pid}',
                )
                if retry_count >= self._max_retries:
                    processed_events.append(
                        UpdateOutboxEventRepoInput(
                            id=event.id,
                            status=OutboxEventStatusesEnum.DEAD,
                            retry_count=retry_count,
                            last_error=str(publishing_result),
                            last_failed_at=dt.datetime.now(tz=dt.UTC),
                        ),
                    )
                else:
                    processed_events.append(
                        UpdateOutboxEventRepoInput(
                            id=event.id,
                            status=OutboxEventStatusesEnum.FAILED,
                            retry_count=retry_count,
                            last_error=str(publishing_result),
                            last_failed_at=dt.datetime.now(tz=dt.UTC),
                        ),
                    )
            else:
                processed_events.append(
                    UpdateOutboxEventRepoInput(
                        id=event.id,
                        status=OutboxEventStatusesEnum.PUBLISHED,
                        published_at=dt.datetime.now(tz=dt.UTC),
                        retry_count=retry_count,
                    ),
                )

        return processed_events

    async def _close(self) -> None:
        if self._channel is not None:
            if not self._channel.is_closed:
                self._logger.info(f'RabbitMQ: закрываем channel pid={self._pid}.')
                await self._channel.close()
            self._channel = None
            self._exchange = None
            self._logger.info(f'RabbitMQ: channel закрыт pid={self._pid}.')

        if self._connection is not None:
            if not self._connection.is_closed:
                self._logger.info(f'RabbitMQ: закрываем connection pid={self._pid}.')
                await self._connection.close()
            self._connection = None
            self._logger.info(f'RabbitMQ: подключение закрыто pid={self._pid}.')

    async def _ensure_connected(self) -> None:
        if self._is_rmq_ready():
            return
        self._logger.warning(
            f'RabbitMQ: подключение неактивно. Выполняем переподключение pid={self._pid}.',
        )
        await self._connect_rmq()

    async def _connect_rmq(self) -> None:
        self._logger.info(f'RabbitMQ: устанавливаем подключение pid={self._pid}.')
        await self._close()
        try:
            self._logger.info(f'RabbitMQ: создаём connection pid={self._pid}.')
            self._connection = await aio_pika.connect(self._broker_url)
            self._logger.info(f'RabbitMQ: connection создан, открываем channel pid={self._pid}.')
            self._channel = await self._connection.channel()
            self._logger.info(f'RabbitMQ: channel открыт, объявляем exchange {self._exchange_name} pid={self._pid}.')
            self._exchange = await self._channel.declare_exchange(
                self._exchange_name,
                self._exchange_type,
                durable=self._exchange_durable,
            )
        except (AuthenticationError, ProbableAuthenticationError) as exc:
            self._logger.error(
                f'RabbitMQ: ошибка аутентификации pid={self._pid} '
                f'(AuthenticationError / ProbableAuthenticationError), проверьте credentials: {exc}',
            )
            await self._close()
            raise
        except CONNECTION_EXCEPTIONS as exc:
            self._logger.error(
                f'RabbitMQ: ошибка подключения pid={self._pid} (CONNECTION_EXCEPTIONS), '
                f'проверьте broker_url / network / vhost: {exc}',
            )
            await self._close()
            raise
        except Exception as exc:
            self._logger.error(f'RabbitMQ: неожиданная ошибка при подключении pid={self._pid}: {exc}')
            await self._close()
            raise

        self._logger.info(f'RabbitMQ: подключение успешно pid={self._pid}.')

    @staticmethod
    def _normalize_header_value(value: Any) -> Any:
        if isinstance(value, UUID):
            return str(value)
        if isinstance(value, Enum):
            return value.value
        return value

    @staticmethod
    def _build_message_body(event: OutboxEventRepoOutputDTO) -> bytes:
        event_type = event.type.value if isinstance(event.type, InboxOutboxEventTypesEnum) else event.type
        return orjson.dumps(
            {
                'event_id': event.uuid,
                'event_type': event_type,
                'event': event.name,
                'source': event.source,
                'event_version': event.version,
                'payload': event.payload,
            },
        )

    def _prepare_outbox_message(self, event: OutboxEventRepoOutputDTO) -> PreparedOutboxRmqMessage:
        return PreparedOutboxRmqMessage(
            body=self._build_message_body(event),
            headers={
                'correlation_id': str(event.correlation_id),
                'trace_id': str(event.trace_id) if event.trace_id else '',
            },
            routing_key=f'{event.source}.{event.name}' + (f'.v{event.version}' if event.version is not None else ''),
        )

    async def _publish_event(self, event: OutboxEventRepoOutputDTO) -> None:
        await self._ensure_connected()

        prepared = self._prepare_outbox_message(event)
        message = aio_pika.Message(
            body=prepared.body,
            headers=prepared.headers,
            content_type='application/json',
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )

        try:
            # mandatory=False делается для того, чтобы не выпадала ошибка в случае отсутствия подписки на событие
            await self._exchange.publish(message, routing_key=prepared.routing_key, mandatory=False)
        except Exception as exc:
            self._logger.error(
                f'RabbitMQ: ошибка публикации event id:{event.id}, routing_key: {prepared.routing_key} pid={self._pid}',
            )
            raise PublicationException('Не удалось опубликовать сообщение в RabbitMQ') from exc

        self._logger.info(
            f'RabbitMQ: успешно опубликовано event id:{event.id}, routing_key: {prepared.routing_key} pid={self._pid}',
        )

    async def _get_events(self) -> GetOutboxEventsRepoOutput:
        async with self._uow.use_session() as session, self._uow.use_transaction(session):
            return await self._outbox.get(limit=self._chunk_size)

    async def _update_events(self, events: list[UpdateOutboxEventRepoInput]):
        async with self._uow.use_session() as session, self._uow.use_transaction(session):
            await self._outbox.update(events=events)
