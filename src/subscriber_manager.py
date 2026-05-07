from __future__ import annotations

import asyncio

import click

from src.app_pool import AppPool
from src.config import settings
from src.shared_kernel.adapters.db.regex import DOMAIN_RE
from src.shared_kernel.adapters.inbox.failed_handler import InboxEventFailedHandler
from src.shared_kernel.adapters.inbox.subscriber import InboxRmqSubscriber
from src.shared_kernel.adapters.logger import get_json_logger
from src.tariffication.adapters.inbox.inbox import TarifficationInbox


class SubscriberManager:
    def __init__(self) -> None:
        self.logger = get_json_logger()
        self.app_pool = AppPool(logger=self.logger)
        self.subscribers: list[InboxRmqSubscriber] = []
        self.failed_handler: InboxEventFailedHandler | None = None

    def start_failed_handler(self, domain: str) -> None:
        self._run_register_method(domain=domain)
        self.logger.info('Запуск failed-events-handler.')
        self._register_failed_handler(domain=domain)
        try:
            asyncio.run(self._run_failed_handler())
        except KeyboardInterrupt:
            self.logger.info('Завершен failed-events-handler.')

    async def _run_failed_handler(self) -> None:
        if not self.failed_handler:
            raise ValueError('Отсутствует InboxEventFailedHandler')
        await self.app_pool.startup()
        try:
            await self.failed_handler.start()
        finally:
            await self.app_pool.shutdown()

    def start(self, domain: str) -> None:
        self._run_register_method(domain=domain)
        self.logger.info('Запуск SubscriberManager.')
        try:
            asyncio.run(self._start())
        except KeyboardInterrupt:
            self.logger.info('Завершен SubscriberManager.')

    def _run_register_method(self, domain: str):
        if not DOMAIN_RE.match(domain):
            msg = 'Имя домена: только латиница в нижнем регистре, цифры и подчёркивание, начало с буквы.'
            raise ValueError(msg)
        method_name = f'_register_{domain}_subscribers'
        register = getattr(self, method_name, None)
        if not callable(register):
            raise ValueError(
                f'Для домена {domain} отсутствует метод регистрации (ожидается метод {method_name}).',
            )
        register()

    async def _start(self) -> None:
        await self.app_pool.startup()
        try:
            subscribers = [subscriber.start() for subscriber in self.subscribers]
            await asyncio.gather(*subscribers, return_exceptions=True)
        finally:
            await self.app_pool.shutdown()

    def _register_failed_handler(self, domain: str):
        if not self.subscribers:
            raise ValueError('Отсутствуют подписчики')
        if not DOMAIN_RE.match(domain):
            msg = 'Имя домена: только латиница в нижнем регистре, цифры и подчёркивание, начало с буквы.'
            raise ValueError(msg)
        method_name = f'_register_{domain}_failed_handler'
        register = getattr(self, method_name, None)
        if not callable(register):
            raise ValueError(
                f'Для домена {domain} отсутствует метод регистрации обработчика ошибок'
                f' (ожидается метод {method_name}).',
            )
        register()

    def _register_tariffication_failed_handler(self):
        self.failed_handler = InboxEventFailedHandler(
            inbox=TarifficationInbox(session_manager=self.app_pool.session_manager),
            uow=self.app_pool.uow,
            subscribers=self.subscribers,
            logger=self.logger,
            max_retry_count=settings.tariffication_inbox.max_retry_count,
            idle_timeout_ms=settings.tariffication_inbox.idle_timeout_ms,
            chunk_size=settings.tariffication_inbox.chunk_size,
            idle_backoff_batch_threshold=settings.tariffication_inbox.idle_backoff_batch_threshold,
        )

    def _register_subscriber(self, subscriber: InboxRmqSubscriber) -> None:
        self.subscribers.append(subscriber)

    def _register_subscribers(self, subscribers: list[InboxRmqSubscriber]) -> None:
        self.subscribers.extend(subscribers)


@click.command(
    'subscribers',
    help='Запуск RMQ inbox-подписчиков: subscribers <домен> (каталог src/<домен>/).',
)
@click.argument(
    'domain',
    type=str,
    required=True,
)
def start_subscribers(domain: str) -> None:
    """Первый аргумент — имя домена; для него должен существовать метод _register_<домен>_subscribers."""
    try:
        SubscriberManager().start(domain)
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc


@click.command(
    'failed-subscribers',
    help='Повторная обработка FAILED InboxEvent: вызываются все методы _register_*_subscribers.',
)
@click.argument(
    'domain',
    type=str,
    required=True,
)
def start_failed_subscribers(domain: str) -> None:
    SubscriberManager().start_failed_handler(domain=domain)
