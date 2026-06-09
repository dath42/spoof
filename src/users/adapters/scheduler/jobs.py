import datetime

from apscheduler.triggers.cron import CronTrigger

from src.shared_kernel.application.scheduler.abstract_scheduler import SchedulerJob
from src.users.application.actions.cleanup_sessions.command import CleanupSessionsCommand


JOBS: list[SchedulerJob] = [
    SchedulerJob(
        identifier='users.cleanup_sessions',
        command=CleanupSessionsCommand(),
        trigger=CronTrigger.from_crontab('0 0 * * *', timezone=datetime.UTC),
    ),
]
