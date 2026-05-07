from __future__ import annotations

import asyncio
import datetime as dt
import fnmatch
import os
import traceback
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Any
from uuid import UUID

from aio_pika import ExchangeType, connect_robust
from aio_pika.abc import (
    AbstractChannel,
    AbstractExchange,
    AbstractIncomingMessage,
    AbstractQueue,
    AbstractRobustConnection,
)
from aio_pika.exceptions import CONNECTION_EXCEPTIONS
from aiormq import AuthenticationError, ProbableAuthenticationError

from src.shared_kernel.adapters.inbox.schemas import AbstractInboxSubscriberSchema, InboxRmqEnvelope
from src.shared_kernel.application.abstract_action import AbstractCommandAction
from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork
from src.shared_kernel.application.command import Command
from src.shared_kernel.application.enums import InboxEventStatusesEnum
from src.shared_kernel.application.inbox.abstract_inbox import AbstractInbox
from src.shared_kernel.application.inbox.dto import CreateInboxEventRepoInput, UpdateInboxEventRepoInput


@dataclass(frozen=True)
class RouteDefinition:
    routing_keys: list[str]
    schema: type[AbstractInboxSubscriberSchema]


@dataclass(frozen=True)
class MappingQueueDefinition:
    name: str
    route_map: list[RouteDefinition]

    @property
    def routing_keys(self) -> list[str]:
        return [routing_key for route in self.route_map for routing_key in route.routing_keys]


class InboxRmqSubscriber(ABC):
    queue_definition: MappingQueueDefinition

    def __init__(
        self,
        *,
        action: AbstractCommandAction,
        inbox: AbstractInbox,
        uow: AbstractUnitOfWork,
        broker_url: str,
        exchange_name: str,
        logger: AbstractLogger,
        consumer_tag: str,
        exchange_type: ExchangeType = ExchangeType.TOPIC,
        exchange_durable: bool = True,
        prefetch_count: int = 1,
    ) -> None:
        if prefetch_count < 1:
            raise ValueError('prefetch_count < 1')
        self._broker_url = broker_url
        self._exchange_name = exchange_name
        self._logger = logger
        self._consumer_tag = consumer_tag
        self._exchange_type = exchange_type
        self._exchange_durable = exchange_durable
        self._prefetch_count = prefetch_count
        self._action = action
        self._inbox = inbox
        self._uow = uow

        self._connection: AbstractRobustConnection | None = None
        self._channel: AbstractChannel | None = None
        self._exchange: AbstractExchange | None = None
        self._queue: AbstractQueue | None = None
        self._pid: int | None = None

    @abstractmethod
    async def handle(self, cmd: Command) -> None:
        raise NotImplementedError

    async def start(self) -> None:
        self._pid = os.getpid()
        try:
            self._connection = await connect_robust(self._broker_url)
        except (AuthenticationError, ProbableAuthenticationError) as exc:
            self._logger.error(
                'RabbitMQ (inbox): ошибка аутентификации '
                f'(AuthenticationError / ProbableAuthenticationError), проверьте credentials: {exc} '
                f'pid={self._pid}',
            )
            raise
        except CONNECTION_EXCEPTIONS as exc:
            self._logger.error(
                f'RabbitMQ (inbox): ошибка подключения (CONNECTION_EXCEPTIONS), '
                f'проверьте broker_url / network: {exc} pid={self._pid}',
            )
            raise
        except Exception as exc:
            self._logger.error(
                f'RabbitMQ (inbox): неожиданная ошибка при подключении: {exc} pid={self._pid}',
            )
            raise

        self._logger.info(
            f'RabbitMQ (inbox): подключение установлено. Subscriber: {self._consumer_tag} pid={self._pid}.',
        )

        async with self._connection:
            self._channel = await self._connection.channel()
            await self._channel.set_qos(prefetch_count=self._prefetch_count)
            self._exchange = await self._channel.declare_exchange(
                self._exchange_name,
                self._exchange_type,
                durable=self._exchange_durable,
            )
            self._queue = await self._channel.declare_queue(
                name=self.queue_definition.name,
                durable=True,
            )
            for routing_key in self.queue_definition.routing_keys:
                await self._queue.bind(self._exchange, routing_key=routing_key)

            self._logger.info(
                f'RabbitMQ (inbox): очередь {self.queue_definition.name} объявлена и привязана к exchange '
                f'{self._exchange_name} pid={self._pid}.',
            )

            await self._queue.consume(
                callback=self._handle_message,
                consumer_tag=self._consumer_tag,
                no_ack=False,
            )
            try:
                await asyncio.Future()
            except asyncio.CancelledError:
                self._logger.info(
                    f'RabbitMQ (inbox): отключение. Subscriber: {self._consumer_tag} pid={self._pid}.',
                )

    async def _handle_message(self, message: AbstractIncomingMessage) -> None:
        try:
            envelope = self._parse_envelope(message)
            if envelope is None:
                await message.nack(requeue=False)
                return

            schema_cls = self.schema_for_routing_key(message.routing_key or '')
            if schema_cls is None:
                self._logger.warning(
                    f'RabbitMQ (inbox): нет схемы для routing_key={message.routing_key!r}, '
                    f'сообщение отклонено pid={self._pid}.',
                )
                await message.nack(requeue=False)
                return

            domain_schema = self._parse_domain_schema(message, schema_cls, envelope)
            if domain_schema is None:
                await message.nack(requeue=False)
                return

            if await self._is_duplicate_processed(envelope):
                self._logger.info(
                    f'Inbox: дубликат уже PROCESSED event={envelope.event!r} '
                    f'correlation_id={envelope.correlation_id}, ack pid={self._pid}.',
                )
                await message.ack()
                return

            inbox_id = await self._persist_received(envelope, domain_schema)
            if inbox_id is None:
                await message.nack(requeue=False)
                return
        except Exception:
            self._logger.error(
                f'RabbitMQ (inbox): ошибка до ack, routing_key={message.routing_key!r} pid={self._pid}.',
            )
            await message.nack(requeue=False)
            return

        self._logger.info(
            f'Inbox: запись id={inbox_id} создана со статусом RECEIVED, отправляем ack в RabbitMQ pid={self._pid}.',
        )
        try:
            await message.ack()
        except Exception as exc:
            self._logger.error(f'Inbox: ошибка ack для inbox id={inbox_id}: {exc} pid={self._pid}')
            return

        # TODO: переделать в https://tracker.yandex.ru/LGS-142
        try:
            await self._mark_processing(inbox_id)

            cmd: Command = domain_schema.to_command()
            try:
                await self.handle(cmd)
            except Exception as exc:
                self._logger.error(
                    f'Inbox: ошибка handle(cmd) для inbox id={inbox_id}: {exc}. '
                    f'Лог: {traceback.format_exc()[:10_000]} pid={self._pid}',
                )
                await self._mark_failed(inbox_id, exc)
                return

            await self._mark_processed(inbox_id)
            self._logger.info(f'Inbox: запись id={inbox_id} переведена в PROCESSED pid={self._pid}.')
        except Exception:
            self._logger.error(
                f'Inbox: ошибка после ack (inbox id={inbox_id}); сообщение в брокере уже подтверждено pid={self._pid}.',
            )

    def _parse_envelope(self, message: AbstractIncomingMessage) -> InboxRmqEnvelope | None:
        try:
            return InboxRmqEnvelope.model_validate_json(message.body)
        except Exception as exc:
            self._logger.warning(
                f'RabbitMQ (inbox): тело сообщения не прошло валидацию InboxRmqEnvelope: {exc} pid={self._pid}.',
            )
            return None

    def schema_for_routing_key(self, message_routing_key: str) -> type[AbstractInboxSubscriberSchema] | None:
        for route in self.queue_definition.route_map:
            for routing_key in route.routing_keys:
                if fnmatch.fnmatch(message_routing_key, routing_key):
                    return route.schema
        return None

    def _parse_domain_schema(
        self,
        message: AbstractIncomingMessage,
        schema_cls: type[AbstractInboxSubscriberSchema],
        envelope: InboxRmqEnvelope,
    ) -> AbstractInboxSubscriberSchema | None:
        try:
            return schema_cls.model_validate(envelope.payload)
        except Exception as exc:
            self._logger.warning(
                f'RabbitMQ (inbox): payload не прошёл валидацию схемой {schema_cls.__name__}: {exc}. '
                f'routing_key={message.routing_key!r} pid={self._pid}.',
            )
            return None

    async def _is_duplicate_processed(self, envelope: InboxRmqEnvelope) -> bool:
        # todo: Пока что заглушка, нужно будет реализовать после согласования требований проверки
        return False

    async def _persist_received(
        self,
        envelope: InboxRmqEnvelope,
        domain_schema: AbstractInboxSubscriberSchema,
    ) -> int | None:
        payload_dict = domain_schema.model_dump(mode='json', serialize_as_any=True)
        dto = CreateInboxEventRepoInput(
            type=envelope.event_type,
            name=envelope.event,
            source=envelope.source,
            version=envelope.event_version,
            payload=payload_dict,
            received_at=dt.datetime.now(),
            correlation_id=envelope.correlation_id,
            trace_id=envelope.trace_id,
        )
        try:
            async with self._uow.use_session() as session, self._uow.use_transaction(session):
                inbox_id = await self._inbox.add(event=dto)
        except Exception as exc:
            self._logger.error(f'Inbox: не удалось сохранить RECEIVED: {exc} pid={self._pid}')
            return None

        self._logger.info(
            f'Inbox: сохранена запись id={inbox_id} (RECEIVED) для event={envelope.event!r} pid={self._pid}.',
        )
        return inbox_id

    async def _mark_processing(self, inbox_id: int) -> None:
        dto = UpdateInboxEventRepoInput(
            id=inbox_id,
            status=InboxEventStatusesEnum.PROCESSING,
        )
        async with self._uow.use_session() as session, self._uow.use_transaction(session):
            await self._inbox.update(events=[dto])
        self._logger.info(f'Inbox: запись id={inbox_id} переведена в PROCESSING pid={self._pid}.')

    async def _mark_processed(self, inbox_id: int) -> None:
        dto = UpdateInboxEventRepoInput(
            id=inbox_id,
            status=InboxEventStatusesEnum.PROCESSED,
            processed_at=dt.datetime.now(tz=dt.UTC),
        )
        async with self._uow.use_session() as session, self._uow.use_transaction(session):
            await self._inbox.update(events=[dto])

    async def _mark_failed(self, inbox_id: int, exc: BaseException) -> None:
        dto = UpdateInboxEventRepoInput(
            id=inbox_id,
            status=InboxEventStatusesEnum.FAILED,
            retry_count=0,
            last_error=str(exc),
            last_failed_at=dt.datetime.now(tz=dt.UTC),
        )
        async with self._uow.use_session() as session, self._uow.use_transaction(session):
            await self._inbox.update(events=[dto])
        self._logger.warning(f'Inbox: запись id={inbox_id} переведена в FAILED pid={self._pid}.')

    def _build_stored_headers(self, message: AbstractIncomingMessage, envelope: InboxRmqEnvelope) -> dict[str, Any]:
        base = self._normalize_amqp_headers(message.headers)
        base['routing_key'] = message.routing_key
        if message.message_id:
            base['amqp_message_id'] = message.message_id
        if envelope.trace_id:
            base.setdefault('trace_id', envelope.trace_id)
        return base

    def _normalize_amqp_headers(self, raw: Any) -> dict[str, Any]:
        if not raw:
            return {}
        out: dict[str, Any] = {}
        for key, value in dict(raw).items():
            str_key = key.decode('utf-8') if isinstance(key, bytes) else str(key)
            out[str_key] = self._normalize_header_value(value)
        return out

    def _normalize_header_value(self, value: Any) -> Any:
        if isinstance(value, UUID):
            return str(value)
        if isinstance(value, Enum):
            return value.value
        if isinstance(value, bytes):
            return value.decode('utf-8', errors='replace')
        if isinstance(value, dict):
            return {str(k): self._normalize_header_value(v) for k, v in value.items()}
        if isinstance(value, list):
            return [self._normalize_header_value(v) for v in value]
        return value
