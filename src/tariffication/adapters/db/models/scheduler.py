from src.shared_kernel.adapters.db.models.scheduler import SchedulerJobStoreBase


class TarifficationSchedulerJobStore(SchedulerJobStoreBase):
    __table_args__ = ({'schema': 'tariffication'},)
