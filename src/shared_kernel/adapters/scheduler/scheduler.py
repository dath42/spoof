import os
import sys
from contextvars import ContextVar
from datetime import UTC, datetime

from apscheduler.events import (
    EVENT_JOB_ERROR,
    EVENT_JOB_EXECUTED,
    EVENT_JOB_SUBMITTED,
    JobExecutionEvent,
    JobSubmissionEvent,
)
from apscheduler.executors.asyncio import AsyncIOExecutor
from apscheduler.executors.base import run_coroutine_job, run_job
from apscheduler.job import Job
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.date import DateTrigger
from apscheduler.util import iscoroutinefunction_partial
from sqlalchemy import Engine

from src.shared_kernel.adapters.db.models.scheduler import SchedulerJobStoreBase
from src.shared_kernel.application.abstract_app import AbstractApplication
from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.command import Command
from src.shared_kernel.application.scheduler.abstract_scheduler import AbstractScheduler, SchedulerJob


_current_application: ContextVar[AbstractApplication] = ContextVar('current_scheduler_execution_context_application')


async def _execute_scheduled_command(command: Command) -> None:
    try:
        app = _current_application.get()
    except LookupError as exc:
        raise ValueError('В контексте исполнения не задано приложение') from exc

    await app.call_command_action(cmd=command)


class _ApplicationContextAsyncIOExecutor(AsyncIOExecutor):
    """Executor, который обеспечивает заполнение текущего приложения в контексте выполнения."""

    def __init__(self, application: AbstractApplication) -> None:
        super().__init__()
        self._app = application

    def _do_submit_job(self, job, run_times):
        def callback(f):
            self._pending_futures.discard(f)
            try:
                events = f.result()
            except BaseException:
                self._run_job_error(job.id, *sys.exc_info()[1:])
            else:
                self._run_job_success(job.id, events)

        if iscoroutinefunction_partial(job.func):
            inner = run_coroutine_job(job, job._jobstore_alias, run_times, self._logger.name)

            async def run_with_application_context():
                token = _current_application.set(self._app)
                try:
                    return await inner
                finally:
                    _current_application.reset(token)

            f = self._eventloop.create_task(run_with_application_context())
        else:
            f = self._eventloop.run_in_executor(None, run_job, job, job._jobstore_alias, run_times, self._logger.name)

        f.add_done_callback(callback)
        self._pending_futures.add(f)


class Scheduler[SchedulerJobStore: SchedulerJobStoreBase](AbstractScheduler):
    """Реализация планировщика для запуска периодических задач через apscheduler"""

    job_store: type[SchedulerJobStore]

    def __init__(self, logger: AbstractLogger, application: AbstractApplication, jobs: list[SchedulerJob], db: Engine):
        super().__init__(logger=logger, application=application, jobs=jobs)
        self._db = db
        self._pid: int | None = None
        self._scheduler = AsyncIOScheduler()
        self._configure_scheduler()

    def start(self) -> None:
        self._pid = os.getpid()
        self._scheduler.start()
        self._sync_jobs_with_job_store()
        self._logger.info('Планировщик {}(pid={}) запустил задачи', self.__class__.__name__, self._pid)

    def stop(self) -> None:
        self._scheduler.shutdown(wait=True)
        self._logger.info('Планировщик {}(pid={}) остановлен', self.__class__.__name__, self._pid)

    def _is_job_valid(self, scheduler_job: SchedulerJob) -> bool:
        """Проверка корректности добавляемой задачи планировщика"""
        if not isinstance(scheduler_job.trigger, (DateTrigger, CronTrigger)):
            self._logger.warning(
                'Неизвестный тип триггера {} для задачи {}',
                type(scheduler_job.trigger).__name__,
                scheduler_job.identifier,
            )
            return False

        return True

    def _is_job_misfire_pending(self, job_in_job_store: Job) -> bool:
        """Проверить, просрочен ли запуск задачи планировщика"""
        if job_in_job_store.next_run_time is None:
            return False
        return job_in_job_store.next_run_time.astimezone() < datetime.now(UTC)

    def _is_job_command_modified(self, job_in_job_store: Job, scheduler_job: SchedulerJob) -> bool:
        """Проверить, изменена ли команда для задачи планировщика"""
        stored_command: Command | None = job_in_job_store.kwargs.get('command') if job_in_job_store.kwargs else None
        return stored_command != scheduler_job.command

    def _is_job_trigger_modified(self, job_in_job_store: Job, scheduler_job: SchedulerJob) -> bool:
        """Проверить, изменено ли расписание у задачи планировщика"""
        return str(job_in_job_store.trigger) != str(scheduler_job.trigger)

    def _sync_jobs_with_job_store(self) -> None:
        if not self._scheduler.running:
            raise RuntimeError('Планировщик не запущен, нет доступа к хранилищу задач')

        actual_job_ids = set()
        for scheduler_job in self._jobs:
            if not self._is_job_valid(scheduler_job):
                continue

            actual_job_ids.add(scheduler_job.identifier)
            if job_in_job_store := self._scheduler.get_job(job_id=scheduler_job.identifier):
                # Такая задача уже есть в хранилище и её надо по необходимости обновить
                changes = {}

                if self._is_job_command_modified(job_in_job_store=job_in_job_store, scheduler_job=scheduler_job):
                    changes['kwargs'] = {'command': scheduler_job.command}

                if self._is_job_trigger_modified(job_in_job_store=job_in_job_store, scheduler_job=scheduler_job):
                    changes['trigger'] = scheduler_job.trigger

                    if not self._is_job_misfire_pending(job_in_job_store=job_in_job_store):
                        # Обновляем время запуска только если время выполнения задачи не было пропущено,
                        # в случае пропуска новое расписание применится после выполнения пропущенной задачи
                        changes['next_run_time'] = scheduler_job.trigger.get_next_fire_time(
                            previous_fire_time=None,
                            now=datetime.now(UTC),
                        )

                if changes:
                    self._scheduler.modify_job(job_id=scheduler_job.identifier, **changes)

            else:
                # Такая задача в хранилище отсутствует и можно безопасно добавить новую
                self._scheduler.add_job(
                    id=scheduler_job.identifier,
                    name=scheduler_job.identifier,
                    executor='default',
                    jobstore='default',
                    func=_execute_scheduled_command,
                    kwargs={'command': scheduler_job.command},
                    trigger=scheduler_job.trigger,
                )

        # Удаляем неактуальные задачи из хранилища
        for job in self._scheduler.get_jobs():
            if job.id not in actual_job_ids:
                self._scheduler.remove_job(job_id=job.id)

    def _configure_scheduler(self) -> None:
        self._scheduler.configure(
            job_defaults={
                # Позволяет запустить просроченную задачу вне зависимости от времени просрочки
                'misfire_grace_time': None,
                # Запускает просроченную задачу только раз, если просроченных запусков было больше одного
                'coalesce': True,
            },
            executors={'default': _ApplicationContextAsyncIOExecutor(self._app)},
            jobstores={
                'default': SQLAlchemyJobStore(
                    engine=self._db,
                    tablename=self.job_store.__tablename__,
                    tableschema=self.job_store.__table__.schema,
                ),
            },
        )
        self._scheduler.add_listener(
            callback=self._log_job_submission,
            mask=EVENT_JOB_SUBMITTED,
        )
        self._scheduler.add_listener(
            callback=self._log_job_execution,
            mask=EVENT_JOB_EXECUTED | EVENT_JOB_ERROR,
        )

    def _log_job_submission(self, event: JobSubmissionEvent):
        """Логгирует информацию о запуске задачи."""
        job = self._scheduler.get_job(event.job_id)
        self._logger.info('Задача {} запущена', job)

    def _log_job_execution(self, event: JobExecutionEvent):
        """Логгирует информацию о завершении задачи."""
        job = self._scheduler.get_job(event.job_id)

        scheduled_time = str(event.scheduled_run_time.astimezone())
        if event.code == EVENT_JOB_EXECUTED:
            msg = 'Задача {} от {} завершена успешно'
            args = (job, scheduled_time)

        else:
            msg = 'Во время выполнения задачи {} от {} возникла ошибка: {}'
            args = (job, scheduled_time, str(event.exception))

        self._logger.info(msg, *args)
