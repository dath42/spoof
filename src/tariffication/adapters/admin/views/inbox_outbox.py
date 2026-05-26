from __future__ import annotations

from src.shared_kernel.adapters.admin.base import InboxEventAdminModelView, OutboxEventAdminModelView
from src.tariffication.adapters.db.models.inbox import InboxEvent
from src.tariffication.adapters.db.models.outbox import OutboxEvent


class InboxEventAdmin(InboxEventAdminModelView, model=InboxEvent):
    pass


class OutboxEventAdmin(OutboxEventAdminModelView, model=OutboxEvent):
    pass
