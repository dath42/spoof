from __future__ import annotations

import asyncio
import os

import click

from src.app_pool import AppPool
from src.config import settings
from src.shared_kernel.adapters.db.regex import DOMAIN_RE
from src.shared_kernel.adapters.inbox.inbox import Inbox
from src.shared_kernel.adapters.inbox.subscriber import InboxEventSubscriber
from src.shared_kernel.adapters.logger import get_logger
from src.tariffication.adapters.inbox.queue_mapper import queue_mapper as tariffication_inbox_queue_mapper
from src.tariffication.adapters.inbox.repo import (
    FailedTarifficationInboxAlchemyRepo,
    ReceivedTarifficationInboxAlchemyRepo,
)
from src.tariffication.application.app import TarifficationApplication


class InboxManager:
    def __init__(self) -> None:
        self.logger = get_logger()
        self.app_pool = AppPool(logger=self.logger)
        self.inbox: Inbox | None = None
        self.subscriber: InboxEventSubscriber | None = None
        self._pid: int | None = None

    def start_inbox(self, action_names: list[str], domain: str) -> None:
        self._pid = os.getpid()
        self.logger.info(f'Запуск Inbox pid={self._pid}')
        self._register(domain, '_register_{}_inbox')
        try:
            asyncio.run(self._start_inbox(action_names=action_names, domain=domain))
        except KeyboardInterrupt:
            self.logger.info(f'Завершен Inbox pid={self._pid}')

    def start_failed_inbox(self, action_names: list[str], domain: str) -> None:
        self._pid = os.getpid()
        self.logger.info(f'Запуск Inbox (DLQ) pid={self._pid}')
        self._register(domain, '_register_{}_failed_inbox')
        try:
            asyncio.run(self._start_inbox(action_names=action_names, domain=domain))
        except KeyboardInterrupt:
            self.logger.info(f'Завершен Inbox (DLQ) pid={self._pid}')

    def start_subscriber(self, action_names: list[str], domain: str) -> None:
        self._pid = os.getpid()
        self.logger.info(f'Запуск InboxEventSubscriber pid={self._pid}')
        self._register(domain, '_register_{}_subscriber')
        try:
            asyncio.run(self._start_subscriber(action_names=action_names))
        except KeyboardInterrupt:
            self.logger.info(f'Завершен InboxEventSubscriber pid={self._pid}')

    def start_failed_subscriber(self, action_names: list[str], domain: str) -> None:
        self._pid = os.getpid()
        self.logger.info(f'Запуск InboxEventSubscriber в режиме обработки failed событий pid={self._pid}')
        self._register(domain, '_register_{}_failed_subscriber')
        try:
            asyncio.run(self._start_subscriber(action_names=action_names))
        except KeyboardInterrupt:
            self.logger.info(f'Завершен InboxEventSubscriber pid={self._pid}')

    async def _start_inbox(self, action_names: list[str], domain: str) -> None:
        if not self.inbox:
            raise ValueError('Отсутствует Inbox')
        await self.app_pool.startup()
        try:
            await self.inbox.start(action_names=action_names, domain=domain)
        finally:
            await self.app_pool.shutdown()

    async def _start_subscriber(self, action_names: list[str]) -> None:
        if not self.subscriber:
            raise ValueError('Отсутствует InboxEventSubscriber')
        await self.app_pool.startup()
        try:
            await self.subscriber.start(action_names=action_names)
        finally:
            await self.app_pool.shutdown()

    def _register(self, domain: str, method_pattern: str) -> None:
        if not DOMAIN_RE.match(domain):
            msg = 'Имя домена: только латиница в нижнем регистре, цифры и подчёркивание, начало с буквы.'
            raise ValueError(msg)
        method_name = method_pattern.format(domain)
        register = getattr(self, method_name, None)
        if not callable(register):
            raise ValueError(
                f'Для домена {domain} не зарегистрированы inbox-компоненты (ожидается метод {method_name}).',
            )
        register()

    def _register_tariffication_inbox(self) -> None:
        self.inbox = Inbox(
            logger=self.logger,
            uow=self.app_pool.uow,
            repo=ReceivedTarifficationInboxAlchemyRepo(session_manager=self.app_pool.session_manager),
            queue_mapper=tariffication_inbox_queue_mapper,
            broker_url=settings.rmq.broker_url,
            exchange_name=settings.rmq.exchange_name,
            exchange_type=settings.rmq.aio_pika_exchange_type(),
            exchange_durable=settings.rmq.exchange_durable,
            prefetch_count=settings.tariffication_inbox.prefetch_count,
            max_retries=settings.tariffication_inbox.max_retries,
            is_dlq_mode=False,
        )

    def _register_tariffication_failed_inbox(self) -> None:
        self.inbox = Inbox(
            logger=self.logger,
            uow=self.app_pool.uow,
            repo=ReceivedTarifficationInboxAlchemyRepo(session_manager=self.app_pool.session_manager),
            queue_mapper=tariffication_inbox_queue_mapper,
            broker_url=settings.rmq.broker_url,
            exchange_name=settings.rmq.exchange_name,
            exchange_type=settings.rmq.aio_pika_exchange_type(),
            exchange_durable=settings.rmq.exchange_durable,
            prefetch_count=settings.tariffication_inbox.prefetch_count,
            max_retries=settings.tariffication_inbox.max_retries,
            is_dlq_mode=True,
        )

    def _register_tariffication_subscriber(self) -> None:
        self.subscriber = InboxEventSubscriber(
            repo=ReceivedTarifficationInboxAlchemyRepo(session_manager=self.app_pool.session_manager),
            queue_mapper=tariffication_inbox_queue_mapper,
            app=self.app_pool[TarifficationApplication],
            uow=self.app_pool.uow,
            logger=self.logger,
            chunk_size=settings.tariffication_inbox.chunk_size,
            idle_timeout_ms=settings.tariffication_inbox.idle_timeout_ms,
            idle_backoff_batch_threshold=settings.tariffication_inbox.idle_backoff_batch_threshold,
            max_retries=settings.tariffication_inbox.max_retries,
        )

    def _register_tariffication_failed_subscriber(self) -> None:
        self.subscriber = InboxEventSubscriber(
            repo=FailedTarifficationInboxAlchemyRepo(session_manager=self.app_pool.session_manager),
            queue_mapper=tariffication_inbox_queue_mapper,
            app=self.app_pool[TarifficationApplication],
            uow=self.app_pool.uow,
            logger=self.logger,
            chunk_size=settings.tariffication_inbox.failed_chunk_size,
            idle_timeout_ms=settings.tariffication_inbox.failed_idle_timeout_ms,
            idle_backoff_batch_threshold=settings.tariffication_inbox.failed_idle_backoff_batch_threshold,
            max_retries=settings.tariffication_inbox.max_retries,
            max_processing_duration=settings.tariffication_inbox.max_processing_duration_min,
        )


@click.command(
    'inbox',
    help='Запуск Inbox: inbox <домен> [--action-name ...] (каталог src/<домен>/).',
)
@click.argument(
    'domain',
    type=str,
    required=True,
)
@click.option(
    '--action-name',
    'action_names',
    multiple=True,
    help='Имена action для фильтрации; без опции передаётся пустой список.',
)
def start_inbox(domain: str, action_names: tuple[str, ...]) -> None:
    """Первый аргумент — имя домена; для него должен существовать метод _register_<домен>_inbox."""
    try:
        InboxManager().start_inbox(list(action_names), domain)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc


@click.command(
    'subscriber',
    help='Запуск InboxEventSubscriber: subscriber <домен> [--action-name ...] (каталог src/<домен>/).',
)
@click.argument(
    'domain',
    type=str,
    required=True,
)
@click.option(
    '--action-name',
    'action_names',
    multiple=True,
    help='Имена action для фильтрации; без опции передаётся пустой список.',
)
def start_subscriber(domain: str, action_names: tuple[str, ...]) -> None:
    """Первый аргумент — имя домена; для него должен существовать метод _register_<домен>_subscriber."""
    try:
        InboxManager().start_subscriber(list(action_names), domain)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc


@click.command(
    'failed-subscriber',
    help=(
        'Запуск InboxEventSubscriber в режиме failed: '
        'failed-subscriber <домен> [--action-name ...] (каталог src/<домен>/).'
    ),
)
@click.argument(
    'domain',
    type=str,
    required=True,
)
@click.option(
    '--action-name',
    'action_names',
    multiple=True,
    help='Имена action для фильтрации; без опции передаётся пустой список.',
)
def start_failed_subscriber(domain: str, action_names: tuple[str, ...]) -> None:
    """Первый аргумент — имя домена; для него должен существовать метод _register_<домен>_failed_subscriber."""
    try:
        InboxManager().start_failed_subscriber(list(action_names), domain)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc


@click.command(
    'failed-inbox',
    help='Запуск Inbox (DLQ): failed-inbox <домен> [--action-name ...] (каталог src/<домен>/).',
)
@click.argument(
    'domain',
    type=str,
    required=True,
)
@click.option(
    '--action-name',
    'action_names',
    multiple=True,
    help='Имена action для фильтрации; без опции передаётся пустой список.',
)
def start_failed_inbox(domain: str, action_names: tuple[str, ...]) -> None:
    """Первый аргумент — имя домена; для него должен существовать метод _register_<домен>_failed_inbox."""
    try:
        InboxManager().start_failed_inbox(list(action_names), domain)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
