from src.shared_kernel.adapters.scheduler.scheduler import Scheduler
from src.tariffication.adapters.db.models.scheduler import TarifficationSchedulerJobStore


class TarifficationScheduler(Scheduler[TarifficationSchedulerJobStore]):
    job_store = TarifficationSchedulerJobStore
