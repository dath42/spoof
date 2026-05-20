from src.shared_kernel.adapters.inbox.repo import InboxAlchemyRepo, InboxInMemoryRepo
from src.shared_kernel.application.enums import InboxEventStatusesEnum
from src.tariffication.adapters.db.models.inbox import InboxEvent


class ReceivedTarifficationInboxAlchemyRepo(InboxAlchemyRepo[InboxEvent]):
    model = InboxEvent
    status_for_retrieval = InboxEventStatusesEnum.RECEIVED


class FailedTarifficationInboxAlchemyRepo(InboxAlchemyRepo[InboxEvent]):
    model = InboxEvent
    status_for_retrieval = InboxEventStatusesEnum.FAILED


class ReceivedTarifficationInboxInMemoryRepo(InboxInMemoryRepo):
    status_for_retrieval = InboxEventStatusesEnum.RECEIVED


class FailedTarifficationInboxInMemoryRepo(InboxInMemoryRepo):
    status_for_retrieval = InboxEventStatusesEnum.FAILED
