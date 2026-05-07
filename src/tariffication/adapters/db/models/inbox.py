from src.shared_kernel.adapters.db.models.inbox import InboxEventBase


class InboxEvent(InboxEventBase):
    __table_args__ = (
        *InboxEventBase.__table_args__,
        {'schema': 'tariffication'},
    )
