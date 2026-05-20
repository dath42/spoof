from __future__ import annotations

import asyncio
import datetime as dt
import os
from enum import Enum
from typing import Any
from uuid import UUID

import orjson
from aio_pika import ExchangeType, connect_robust
from aio_pika.abc import (
    AbstractChannel,
    AbstractExchange,
    AbstractIncomingMessage,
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
    ) -> None:
        if prefetch_count < 1:
            raise ValueError('prefetch_count < 1')
        self._broker_url = broker_url
        self._exchange_name = exchange_name
        self._logger = logger
        self._exchange_type = exchange_type
        self._exchange_durable = exchange_durable
        self._prefetch_count = prefetch_count
        self._queue_mapper = queue_mapper
        self._repo = repo
        self._uow = uow

        self._connection: AbstractRobustConnection | None = None
        self._channel: AbstractChannel | None = None
        self._exchange: AbstractExchange | None = None
        self._queue_definitions: list[type[QueueDefinition]] = []
        self._pid: int | None = None

    async def start(self, action_names: list[str], domain: str) -> None:
        self._pid = os.getpid()
        self._logger.info(f'Inbox: запуск pid={self._pid}')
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

        consumer_tag = f'{domain}_inbox_{self._pid}'
        async with self._connection:
            self._channel = await self._connection.channel()
            await self._channel.set_qos(prefetch_count=self._prefetch_count)
            self._exchange = await self._channel.declare_exchange(
                self._exchange_name,
                self._exchange_type,
                durable=self._exchange_durable,
            )

            for queue_definition in self._queue_definitions:
                queue_name = queue_definition.get_name()
                queue = await self._channel.declare_queue(name=queue_name, durable=True)
                for routing_key in queue_definition.routing_keys:
                    await queue.bind(self._exchange, routing_key=routing_key)
                await queue.consume(
                    callback=self._handle_message,
                    consumer_tag=f'{consumer_tag}:{queue_name}',
                    no_ack=False,
                )
                self._logger.info(
                    f'Inbox (RabbitMQ): очередь {queue_name} объявлена и привязана к exchange {self._exchange_name}'
                    f' (routing_keys={queue_definition.routing_keys}) pid={self._pid}.'
                )

            try:
                await asyncio.Future()
            except asyncio.CancelledError:
                self._logger.info('Inbox: Завершение работы.')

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
        self._logger.info(f'Inbox (RabbitMQ): Обработка сообщения routing_key={message.routing_key!r} pid={self._pid}.')
        try:
            await self._process_message(message)
        except RepoException as exc:
            # Ловим ошибку репозитория чтобы не убить сообщение из кролика.
            # Если возникает ошибка репозитория, сообщение валидно, и нам нужно сообщение отправить обратно в rmq,
            # чтобы оно не пропало до фикса коннекта либо ошибки в репе
            self._logger.error(
                f'Inbox (RabbitMQ): ошибка сохранения события в базу, routing_key={message.routing_key!r} '
                f'pid={self._pid}: {exc} '
            )
            # todo: сделать обработку через retry_count https://tracker.yandex.ru/LGS-226
            await message.nack(requeue=True)
            return
        except InboxEventAlreadyExistsException as exc:
            # Если событие уже существует, то просто пропускаем его
            self._logger.warning(
                f'Inbox (RabbitMQ): событие уже существует routing_key={message.routing_key!r} pid={self._pid}: {exc} '
            )
            await message.nack(requeue=False)
            return
        except Exception as exc:
            # Ошибка произойдет, если сообщение сломано, по этому мы убиваем сообщение
            self._logger.error(
                f'Inbox (RabbitMQ): ошибка обработки, routing_key={message.routing_key!r} pid={self._pid}: {exc} '
            )
            await message.nack(requeue=False)
            return

        await message.ack()
        self._logger.info(
            f'Inbox (RabbitMQ): Обработка сообщения routing_key={message.routing_key!r} выполнена успешно '
            f'pid={self._pid}.'
        )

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
            raise RepoException('Ошибка при сохранении события в базу') from exc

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
        try:
            return InboxRMQMessage.model_validate(
                {
                    **body,
                    'correlation_id': correlation_id,
                    'trace_id': trace_id,
                },
            )
        except ValidationError as exc:
            raise ValueError('Inbox (RabbitMQ): сообщение не соответствует схеме') from exc

    def _normalize_amqp_headers(self, headers: dict[str, Any]) -> dict[str, Any]:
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
