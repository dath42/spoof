from src.shared_kernel.adapters.db.models.scheduler import SchedulerJobStoreBase


class UsersSchedulerJobStore(SchedulerJobStoreBase):
    __table_args__ = ({'schema': 'users'},)
