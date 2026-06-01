from __future__ import annotations

import asyncio

import click

from src.config import settings
from src.shared_kernel.adapters.db.connection import AsyncAlchemyConnection
from src.shared_kernel.adapters.db.regex import DOMAIN_RE
from src.shared_kernel.adapters.db.session_manager import AbstractSessionManager, AsyncAlchemySessionManager
from src.shared_kernel.adapters.db.unit_of_work import AsyncAlchemyUnitOfWork
from src.shared_kernel.adapters.logger import get_logger
from src.shared_kernel.adapters.outbox.rmq_publisher import OutboxRmqPublisher
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork
from src.tariffication.adapters.outbox.outbox import TarifficationFailedOutbox, TarifficationOutbox
from src.users.adapters.outbox.outbox import UsersFailedOutbox, UsersOutbox


class PublisherManager:
    def __init__(self):
        self.logger = get_logger()
        self.db: AsyncAlchemyConnection = AsyncAlchemyConnection(
            dsn=settings.db.dsn,
            connect_attempts=settings.db.connect_max_attempts,
            wait_min_s=settings.db.retry_wait_min_s,
            wait_max_s=settings.db.retry_wait_max_s,
            wait_multiplier=settings.db.retry_multiplier,
            pool_size=settings.db.pool_size,
            max_overflow=settings.db.max_overflow,
            pool_recycle=settings.db.pool_recycle,
            pool_pre_ping=settings.db.pool_pre_ping,
            pool_timeout=settings.db.pool_timeout,
            echo=settings.db.echo,
        )
        self.session_manager: AbstractSessionManager = AsyncAlchemySessionManager()
        self.uow: AbstractUnitOfWork = AsyncAlchemyUnitOfWork(connection=self.db)
        self.tariffication_outbox_publisher: OutboxRmqPublisher | None = None

    def start_publisher(self, domain: str) -> None:
        self.logger.info('Запуск OutboxRmqPublisher')
        self._register_publisher(domain, '_register_{}_publisher')
        stop_event = asyncio.Event()
        try:
            asyncio.run(self._start_publisher(stop_event))
        except KeyboardInterrupt:
            self.logger.info('Завершен OutboxRmqPublisher')

    def start_failed_publisher(self, domain: str) -> None:
        self.logger.info('Запуск OutboxRmqPublisher в режиме обработки failed событий')
        self._register_publisher(domain, '_register_{}_failed_publisher')
        stop_event = asyncio.Event()
        try:
            asyncio.run(self._start_publisher(stop_event))
        except KeyboardInterrupt:
            self.logger.info('Завершен OutboxRmqPublisher')

    async def _start_publisher(self, stop_event: asyncio.Event) -> None:
        if not self.tariffication_outbox_publisher:
            raise ValueError('Отсутствует OutboxRmqPublisher')
        await self.db.connect()
        try:
            await self.tariffication_outbox_publisher.start(stop=stop_event)
        finally:
            await self.db.disconnect()

    def _register_publisher(self, domain: str, method_pattern: str):
        if not DOMAIN_RE.match(domain):
            msg = 'Имя домена: только латиница в нижнем регистре, цифры и подчёркивание, начало с буквы.'
            raise ValueError(msg)
        method_name = method_pattern.format(domain)
        register = getattr(self, method_name, None)
        if not callable(register):
            raise ValueError(
                f'Для домена {domain} не зарегистрированы outbox-publishers (ожидается метод {method_name}).',
            )
        register()

    def _register_tariffication_failed_publisher(self):
        self.tariffication_outbox_publisher = OutboxRmqPublisher(
            outbox=TarifficationFailedOutbox(logger=self.logger, session_manager=self.session_manager),
            uow=self.uow,
            logger=self.logger,
            broker_url=settings.rmq.broker_url,
            exchange_name=settings.rmq.exchange_name,
            exchange_type=settings.rmq.aio_pika_exchange_type(),
            exchange_durable=settings.rmq.exchange_durable,
            chunk_size=settings.tariffication_outbox.failed_chunk_size,
            idle_timeout_ms=settings.tariffication_outbox.failed_idle_timeout_ms,
            idle_backoff_batch_threshold=settings.tariffication_outbox.failed_idle_backoff_batch_threshold,
            max_retries=settings.tariffication_outbox.max_retries,
        )

    def _register_tariffication_publisher(self):
        self.tariffication_outbox_publisher = OutboxRmqPublisher(
            outbox=TarifficationOutbox(logger=self.logger, session_manager=self.session_manager),
            uow=self.uow,
            logger=self.logger,
            broker_url=settings.rmq.broker_url,
            exchange_name=settings.rmq.exchange_name,
            exchange_type=settings.rmq.aio_pika_exchange_type(),
            exchange_durable=settings.rmq.exchange_durable,
            chunk_size=settings.tariffication_outbox.chunk_size,
            idle_timeout_ms=settings.tariffication_outbox.idle_timeout_ms,
            idle_backoff_batch_threshold=settings.tariffication_outbox.idle_backoff_batch_threshold,
            max_retries=settings.tariffication_outbox.max_retries,
        )

    def _register_users_failed_publisher(self):
        self.users_outbox_publisher = OutboxRmqPublisher(
            outbox=UsersFailedOutbox(logger=self.logger, session_manager=self.session_manager),
            uow=self.uow,
            logger=self.logger,
            broker_url=settings.rmq.broker_url,
            exchange_name=settings.rmq.exchange_name,
            exchange_type=settings.rmq.aio_pika_exchange_type(),
            exchange_durable=settings.rmq.exchange_durable,
            chunk_size=settings.users_outbox.failed_chunk_size,
            idle_timeout_ms=settings.users_outbox.failed_idle_timeout_ms,
            idle_backoff_batch_threshold=settings.users_outbox.failed_idle_backoff_batch_threshold,
            max_retries=settings.users_outbox.max_retries,
        )

    def _register_users_publisher(self):
        self.users_outbox_publisher = OutboxRmqPublisher(
            outbox=UsersOutbox(logger=self.logger, session_manager=self.session_manager),
            uow=self.uow,
            logger=self.logger,
            broker_url=settings.rmq.broker_url,
            exchange_name=settings.rmq.exchange_name,
            exchange_type=settings.rmq.aio_pika_exchange_type(),
            exchange_durable=settings.rmq.exchange_durable,
            chunk_size=settings.users_outbox.chunk_size,
            idle_timeout_ms=settings.users_outbox.idle_timeout_ms,
            idle_backoff_batch_threshold=settings.users_outbox.idle_backoff_batch_threshold,
            max_retries=settings.users_outbox.max_retries,
        )


@click.command(
    'publisher',
    help='Запуск RMQ outbox-публикатора: publisher <домен> (каталог src/<домен>/).',
)
@click.argument(
    'domain',
    type=str,
    required=True,
)
def start_publisher(domain: str) -> None:
    """Первый аргумент — имя домена; для него должен существовать метод _register_<домен>_publisher."""
    try:
        PublisherManager().start_publisher(domain)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc


@click.command(
    'failed-publisher',
    help='Запуск RMQ outbox-публикатора в режиме failed: failed-publisher <домен> (каталог src/<домен>/).',
)
@click.argument(
    'domain',
    type=str,
    required=True,
)
def start_failed_publisher(domain: str) -> None:
    """Первый аргумент — имя домена; для него должен существовать метод _register_<домен>_publisher."""
    try:
        PublisherManager().start_failed_publisher(domain)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
