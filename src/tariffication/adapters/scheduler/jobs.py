import datetime as dt

from apscheduler.triggers.cron import CronTrigger

from src.shared_kernel.application.scheduler.abstract_scheduler import SchedulerJob
from src.tariffication.application.delivery_rate.actions.expire_delivery_rates.command import ExpireDeliveryRatesCommand


JOBS: list[SchedulerJob] = [
    SchedulerJob(
        identifier='tariffication.expire_delivery_rates',
        command=ExpireDeliveryRatesCommand(),
        trigger=CronTrigger.from_crontab('0 * * * *', timezone=dt.UTC),
    ),
]
