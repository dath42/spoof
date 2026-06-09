from src.shared_kernel.adapters.scheduler.scheduler import Scheduler
from src.users.adapters.db.models.scheduler import UsersSchedulerJobStore


class UsersScheduler(Scheduler[UsersSchedulerJobStore]):
    job_store = UsersSchedulerJobStore
