from __future__ import annotations

import asyncio
from typing import ClassVar

import click
from sqlalchemy import create_engine

from src.app_pool import AppPool
from src.config import settings as app_settings
from src.shared_kernel.adapters.logger import get_logger
from src.shared_kernel.application.scheduler.abstract_scheduler import AbstractScheduler
from src.tariffication.adapters.scheduler.jobs import JOBS as TARIFFICATION_JOBS
from src.tariffication.adapters.scheduler.scheduler import TarifficationScheduler
from src.tariffication.application.app import TarifficationApplication
from src.users.adapters.scheduler.jobs import JOBS as USERS_JOBS
from src.users.adapters.scheduler.scheduler import UsersScheduler
from src.users.application.app import UsersApplication


class SchedulerManager:
    """Точка входа фонового планировщика по доменам.

    Запуск: ``scheduler <домен>`` (скрипт ``src.scheduler_manager:main``).
    Имя домена должно совпадать с каталогом ``src/<домен>/``.

    При старте поднимается ``AppPool`` (async-подключение к БД для команд), синхронный engine
    (для хранилища задач APScheduler) и планировщики, зарегистрированные для переданного домена.
    Каждая задача — ``SchedulerJob`` (идентификатор, ``Command``, триггер
    ``CronTrigger`` или ``DateTrigger``); при ``start`` планировщика список ``JOBS`` синхронизируется
    с таблицей ``<схема>.scheduler_jobs`` (добавление, обновление команды/расписания, удаление лишних).

    Добавление планировщика для нового домена:

    1. **Хранилище задач в БД** — модель job store в ``src/<домен>/adapters/db/models/scheduler.py``:
       наследник ``SchedulerJobStoreBase`` с ``__table_args__ = ({'schema': '<домен>'},)``;
       миграция Alembic домена, создающая таблицу ``scheduler_jobs`` в схеме домена.
    2. **Класс планировщика** — ``src/<домен>/adapters/scheduler/scheduler.py``:
       класс ``<Домен>Scheduler(Scheduler[<Хранилище задач в БД>])``.
    3. **Список задач** — ``src/<домен>/adapters/scheduler/jobs.py``:
       константа ``JOBS: list[SchedulerJob]`` с командами домена и триггерами.
    4. **Регистрация в менеджере** — создать метод ``_register_<домен>_scheduler``:
       создать объект нужного планировщика и добавить в ``self._schedulers``.
       Добавить название домена в множество ``ALL_DOMAINS``.

    Пример (тарификация): ``TarifficationSchedulerJobStore``, ``TarifficationScheduler``, ``JOBS``,
    ``_register_tariffication_scheduler`` → ``TarifficationApplication`` из ``AppPool``.
    """

    ALL_DOMAINS: ClassVar[set[str]] = {'users', 'tariffication'}

    def __init__(self) -> None:
        self._logger = get_logger()
        self._sync_db_engine = create_engine(url=app_settings.db.sync_dsn)
        self._app_pool = AppPool(logger=self._logger)
        self._schedulers: list[AbstractScheduler] = []

    def register_scheduler(self, domain: str):
        if domain not in self.ALL_DOMAINS:
            raise ValueError(f'Домен {domain} не найден в списке доменов, доступных для создания планировщика')

        method_name = f'_register_{domain}_scheduler'
        register = getattr(self, method_name, None)
        if not callable(register):
            raise ValueError(
                f'Для домена {domain} отсутствует метод регистрации (ожидается метод {method_name}).',
            )

        register()

    def register_all_schedulers(self):
        for domain in self.ALL_DOMAINS:
            self.register_scheduler(domain)

    def _register_tariffication_scheduler(self):
        self._schedulers.append(
            TarifficationScheduler(
                logger=self._logger,
                application=self._app_pool.applications[TarifficationApplication],
                jobs=TARIFFICATION_JOBS,
                db=self._sync_db_engine,
            )
        )

    def start(self) -> None:
        self._logger.info('Запуск SchedulerManager.')
        try:
            asyncio.run(self._start())
        finally:
            self._logger.info('Завершен SchedulerManager.')

    def _register_users_scheduler(self):
        self._schedulers.append(
            UsersScheduler(
                logger=self._logger,
                application=self._app_pool.applications[UsersApplication],
                jobs=USERS_JOBS,
                db=self._sync_db_engine,
            ),
        )

    async def _start(self) -> None:
        await self._app_pool.startup()
        for scheduler in self._schedulers:
            scheduler.start()

        try:
            await asyncio.Event().wait()
        finally:
            for scheduler in self._schedulers:
                scheduler.stop()
            await self._app_pool.shutdown()


@click.command(
    'scheduler-manager',
    help=(
        'Запуск планировщика: scheduler-manager <домен(ы)> '
        '(брать из src/<домен>/, передавать можно несколько) или `all`.',
    ),
)
@click.argument(
    'domains',
    type=str,
    required=True,
    nargs=-1,
)
def main(domains: tuple[str, ...]) -> None:
    try:
        scheduler_manager = SchedulerManager()

        if 'all' in domains:
            scheduler_manager.register_all_schedulers()
        else:
            for domain in domains:
                scheduler_manager.register_scheduler(domain)
        scheduler_manager.start()
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc


if __name__ == '__main__':
    main()
