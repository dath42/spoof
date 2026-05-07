from src.shared_kernel.adapters.inbox.inbox import AlchemyInbox
from src.shared_kernel.application.enums import InboxEventStatusesEnum
from src.tariffication.adapters.db.models.inbox import InboxEvent


class TarifficationInbox(AlchemyInbox[InboxEvent]):
    model = InboxEvent
    status_for_retrieval = InboxEventStatusesEnum.FAILED
