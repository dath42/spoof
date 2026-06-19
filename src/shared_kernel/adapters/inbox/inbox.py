from __future__ import annotations

import asyncio
import datetime as dt
import os
from enum import Enum
from typing import Any
from uuid import UUID

import aio_pika
import orjson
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
from pydantic import ValidationError

from src.shared_kernel.adapters.inbox.exceptions import InboxEventAlreadyExistsException
from src.shared_kernel.adapters.inbox.queue import QueueDefinition
from src.shared_kernel.adapters.inbox.queue_mapper import QueueMapper
from src.shared_kernel.adapters.inbox.schemas import InboxRMQMessage
from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork
from src.shared_kernel.application.inbox.dto import CreateInboxEventRepoInput
from src.shared_kernel.application.inbox.repo import InboxAbstractRepo
from src.shared_kernel.domain.exceptions import RepoException


class Inbox:
    RETRY_COUNT_HEADER = 'retry_count'
    DLQ_NAME_SUFFIX = '.dlq'

    def __init__(
        self,
        *,
        logger: AbstractLogger,
        uow: AbstractUnitOfWork,
        repo: InboxAbstractRepo,
        queue_mapper: QueueMapper,
        broker_url: str,
        exchange_name: str,
        exchange_type: ExchangeType = ExchangeType.TOPIC,
        exchange_durable: bool = True,
        prefetch_count: int = 1,
        max_retries: int = 5,
        dlx_exchange_name: str | None = None,
        is_dlq_mode: bool = False,
    ) -> None:
        if prefetch_count < 1:
            raise ValueError('prefetch_count < 1')
        if max_retries < 0:
            raise ValueError('max_retries < 0')
        self._broker_url = broker_url
        self._exchange_name = exchange_name
        self._dlx_exchange_name = dlx_exchange_name or f'{exchange_name}.dlx'
        self._logger = logger
        self._exchange_type = exchange_type
        self._exchange_durable = exchange_durable
        self._prefetch_count = prefetch_count
        self._max_retries = max_retries
        self._queue_mapper = queue_mapper
        self._repo = repo
        self._uow = uow

        self._connection: AbstractRobustConnection | None = None
        self._channel: AbstractChannel | None = None
        self._exchange: AbstractExchange | None = None
        self._dlx_exchange: AbstractExchange | None = None
        self._queue_definitions: list[type[QueueDefinition]] = []
        self._pid: int | None = None
        self._is_dlq_mode = is_dlq_mode

    async def start(self, action_names: list[str], domain: str) -> None:
        await self._run(action_names=action_names, domain=domain)

    async def _run(self, action_names: list[str], domain: str) -> None:
        self._pid = os.getpid()
        mode_label = '(DLQ)' if self._is_dlq_mode else ''
        self._logger.info(f'Inbox {mode_label}: запуск pid={self._pid}')
        self._define_queues(action_names)
        try:
            self._connection = await connect_robust(self._broker_url)
        except (AuthenticationError, ProbableAuthenticationError) as exc:
            self._logger.error(
                f'Inbox (RabbitMQ): Ошибка аутентификации. Проверьте данные для подключения pid={self._pid}: {exc} '
            )
            raise
        except CONNECTION_EXCEPTIONS as exc:
            self._logger.error(
                f'Inbox (RabbitMQ): Ошибка подключения. Проверьте данные для подключения pid={self._pid}: {exc}'
            )
            raise
        except Exception as exc:
            self._logger.error(
                f'Inbox (RabbitMQ): Неожиданная ошибка при подключении pid={self._pid}: {exc}',
            )
            raise

        self._logger.info(
            f'Inbox (RabbitMQ): Подключение установлено pid={self._pid}.',
        )
        dlq_consumer_tag = '_dlq' if self._is_dlq_mode else ''
        consumer_tag_prefix = f'{domain}_inbox{dlq_consumer_tag}_{self._pid}'
        async with self._connection:
            self._channel = await self._connection.channel()
            await self._channel.set_qos(prefetch_count=self._prefetch_count)
            self._exchange = await self._channel.declare_exchange(
                self._exchange_name,
                self._exchange_type,
                durable=self._exchange_durable,
            )
            self._dlx_exchange = await self._channel.declare_exchange(
                self._dlx_exchange_name,
                self._exchange_type,
                durable=self._exchange_durable,
            )

            for queue_definition in self._queue_definitions:
                queue = await self._declare_queue(queue_definition=queue_definition)
                await queue.consume(
                    callback=self._handle_message,
                    consumer_tag=f'{consumer_tag_prefix}:{queue.name}',
                    no_ack=False,
                )
                self._logger.info(
                    f'Inbox (RabbitMQ): очередь {queue.name} объявлена и привязана к exchange '
                    f'{self._dlx_exchange_name if self._is_dlq_mode else self._exchange_name}.',
                    f' (routing_keys={queue_definition.routing_keys}) pid={self._pid}.',
                )

            try:
                await asyncio.Future()
            except asyncio.CancelledError:
                self._logger.info('Inbox: Завершение работы.')

    async def _declare_queue(self, queue_definition: type[QueueDefinition]) -> AbstractQueue:
        queue_name = queue_definition.get_name()
        if self._is_dlq_mode:
            queue = await self._channel.declare_queue(name=self._get_dlq_name(queue_name), durable=True)
            exchange = self._dlx_exchange
        else:
            queue = await self._channel.declare_queue(
                name=queue_name,
                durable=True,
                arguments={'x-dead-letter-exchange': self._dlx_exchange_name},
            )
            exchange = self._exchange
        for routing_key in queue_definition.routing_keys:
            await queue.bind(exchange, routing_key=routing_key)
        return queue

    @classmethod
    def _get_dlq_name(cls, queue_name: str) -> str:
        return f'{queue_name}{cls.DLQ_NAME_SUFFIX}'

    def _define_queues(self, action_names: list[str]):
        if action_names:
            for action_name in action_names:
                queue_definition = self._queue_mapper.get_queue(action_name)
                self._queue_definitions.append(queue_definition)
        else:
            self._queue_definitions.extend(self._queue_mapper.mapping.values())
        if not self._queue_definitions:
            raise ValueError('Нет очередей для обработки')

    async def _handle_message(self, message: AbstractIncomingMessage):
        mode_label = 'DLQ' if self._is_dlq_mode else 'основной'
        retry_count = self._get_retry_count(message)
        self._logger.info(
            f'Inbox (RabbitMQ, {mode_label}): обработка сообщения routing_key={message.routing_key!r} '
            f'retry_count={retry_count} pid={self._pid}.',
        )
        try:
            await self._process_message(message)
        except RepoException as exc:
            # Если мы получили ошибку базы, то отправляем событие для повтора обработки
            # Управление сообщением передается в _handle_repo_failure
            self._logger.error(
                f'Inbox (RabbitMQ, {mode_label}): ошибка сохранения события в базу, '
                f'routing_key={message.routing_key!r} pid={self._pid}: {exc} ',
            )
            await self._handle_repo_failure(message=message, retry_count=retry_count)
            return
        except InboxEventAlreadyExistsException as exc:
            # Если событие уже существует, то просто пропускаем его
            self._logger.warning(
                f'Inbox (RabbitMQ, {mode_label}): событие уже существует routing_key={message.routing_key!r} '
                f'pid={self._pid}: {exc} ',
            )
            await message.nack(requeue=False)
            return
        except Exception as exc:
            # Ошибка произойдет, если сообщение сломано, по этому мы убиваем сообщение
            self._logger.error(
                f'Inbox (RabbitMQ, {mode_label}): ошибка обработки, routing_key={message.routing_key!r} '
                f'pid={self._pid}: {exc} ',
            )
            await message.nack(requeue=False)
            return

        await message.ack()
        self._logger.info(
            f'Inbox (RabbitMQ, {mode_label}): обработка сообщения routing_key={message.routing_key!r} '
            f'выполнена успешно pid={self._pid}.',
        )

    async def _handle_repo_failure(self, message: AbstractIncomingMessage, retry_count: int) -> None:
        if retry_count > self._max_retries:
            self._logger.error(
                f'Inbox (RabbitMQ): retry_count={retry_count} превышает max_retries={self._max_retries}, '
                f'routing_key={message.routing_key!r} pid={self._pid}, событие умирает.',
            )
            await message.nack(requeue=False)
            return
        try:
            await self._publish_to_dlx(message=message, retry_count=retry_count)
            await message.ack()
            self._logger.info(
                f'Inbox (RabbitMQ): сообщение routing_key={message.routing_key!r} отправлено в DLX '
                f'retry_count={retry_count} pid={self._pid}.',
            )
        except Exception as exc:
            self._logger.error(
                f'Inbox (RabbitMQ): ошибка публикации в DLX, routing_key={message.routing_key!r} '
                f'pid={self._pid}: {exc}',
            )
            await message.nack(requeue=True)

    async def _publish_to_dlx(self, message: AbstractIncomingMessage, retry_count: int) -> None:
        if self._dlx_exchange is None:
            raise RuntimeError('DLX exchange не инициализирован')
        if not message.routing_key:
            raise ValueError('Пустой routing_key')
        new_message = aio_pika.Message(
            body=message.body,
            headers=self._build_dlx_headers(message.headers, retry_count=retry_count),
            content_type=message.content_type,
            correlation_id=message.correlation_id,
        )
        await self._dlx_exchange.publish(new_message, routing_key=message.routing_key)

    def _build_dlx_headers(self, headers: dict[str, Any] | None, retry_count: int) -> dict[str, Any]:
        normalized_headers = self._normalize_amqp_headers(headers)
        normalized_headers[self.RETRY_COUNT_HEADER] = retry_count
        return normalized_headers

    def _get_retry_count(self, message: AbstractIncomingMessage) -> int:
        headers = self._normalize_amqp_headers(message.headers)
        retry_count = headers.get(self.RETRY_COUNT_HEADER, None)
        return int(retry_count) + 1 if retry_count else 0

    async def _process_message(self, incoming_message: AbstractIncomingMessage):
        message = self._build_message(incoming_message=incoming_message)

        dto = CreateInboxEventRepoInput(
            event_id=message.event_id,
            name=message.event,
            source=message.source,
            action=self._get_action_by_routing_key(incoming_message.routing_key),
            version=message.event_version,
            payload=message.payload,
            correlation_id=message.correlation_id,
            trace_id=message.trace_id,
            type=message.event_type,
            received_at=dt.datetime.now(tz=dt.UTC),
        )

        try:
            async with self._uow.use_session() as session:
                await self._check_exists(dto=dto)
                async with self._uow.use_transaction(session=session):
                    await self._repo.add(dto=dto)
        except InboxEventAlreadyExistsException as exc:
            raise exc
        except Exception as exc:
            raise RepoException(f'Ошибка при сохранении события в базу exc={exc}') from exc

    async def _check_exists(self, dto: CreateInboxEventRepoInput):
        if await self._repo.exists(event_id=dto.event_id, action=dto.action):
            raise InboxEventAlreadyExistsException(f'Событие id={dto.event_id} является дубликатом.')

    def _build_message(self, incoming_message: AbstractIncomingMessage) -> InboxRMQMessage:
        try:
            body = orjson.loads(incoming_message.body)
        except orjson.JSONDecodeError as exc:
            raise ValueError('Невалидное JSON-тело сообщения') from exc

        headers = self._normalize_amqp_headers(incoming_message.headers)
        correlation_id = headers.get('correlation_id', None)
        trace_id = headers.get('trace_id', None)
        prepared_message = {
            **body,
            'correlation_id': correlation_id,
            'trace_id': trace_id,
        }
        try:
            return InboxRMQMessage.model_validate(prepared_message)
        except ValidationError as exc:
            raise ValueError(
                f'Inbox (RabbitMQ): сообщение не соответствует схеме. Сообщение: {prepared_message}',
            ) from exc

    def _normalize_amqp_headers(self, headers: dict[str, Any] | None) -> dict[str, Any]:
        if not headers:
            return {}
        out: dict[str, Any] = {}
        for key, value in headers.items():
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

    def _get_action_by_routing_key(self, routing_key: str | None) -> str:
        if not routing_key:
            raise ValueError('Пустой routing_key')
        for queue_definition in self._queue_definitions:
            if routing_key in queue_definition.routing_keys:
                return queue_definition.get_name()
        raise ValueError(f'Для {routing_key} нет ни одного обработчика')
