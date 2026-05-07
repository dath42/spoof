from src.shared_kernel.adapters.db.models.outbox import OutboxEventBase


class OutboxEvent(OutboxEventBase):
    __table_args__ = (
        *OutboxEventBase.__table_args__,
        {'schema': 'tariffication'},
    )
