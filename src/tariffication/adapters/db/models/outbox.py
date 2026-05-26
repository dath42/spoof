from src.shared_kernel.adapters.db.models.outbox import OutboxEventBase


class OutboxEvent(OutboxEventBase):
    __table_args__ = OutboxEventBase.get_table_args(domain='tariffication')
