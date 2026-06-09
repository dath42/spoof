from src.shared_kernel.adapters.outbox.event_mapper import EventMapper
from src.tariffication.adapters.outbox.events import (
    DeliveryRateCreatedOutboxEventSchema,
    DeliveryRateUpdatedOutboxEventSchema,
)
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.domain_event import (
    DeliveryRateCreatedDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.update_delivery_rate.domain_event import (
    DeliveryRateUpdatedDomainEvent,
)


event_mapper = EventMapper()
event_mapper.register_event(
    event=DeliveryRateCreatedDomainEvent,
    schemas=[DeliveryRateCreatedOutboxEventSchema],
)
event_mapper.register_event(
    event=DeliveryRateUpdatedDomainEvent,
    schemas=[DeliveryRateUpdatedOutboxEventSchema],
)
