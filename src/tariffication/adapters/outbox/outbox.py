from src.shared_kernel.adapters.outbox.outbox import AlchemyOutbox
from src.shared_kernel.application.enums import OutboxEventStatusesEnum
from src.tariffication.adapters.db.models.outbox import OutboxEvent
from src.tariffication.adapters.outbox.event_mapper import event_mapper


class TarifficationOutbox(AlchemyOutbox[OutboxEvent]):
    model = OutboxEvent
    status_for_retrieval = OutboxEventStatusesEnum.NEW
    event_mapper = event_mapper


class TarifficationFailedOutbox(AlchemyOutbox[OutboxEvent]):
    model = OutboxEvent
    status_for_retrieval = OutboxEventStatusesEnum.FAILED
    event_mapper = event_mapper
