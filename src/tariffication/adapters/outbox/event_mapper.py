from __future__ import annotations

from src.shared_kernel.adapters.outbox.event_mapper import EventMapper
from src.tariffication.adapters.outbox.events import (
    AdditionalTransportExpenseCreatedOutboxEventSchema,
    DeliveryRateCreatedOutboxEventSchema,
    DeliveryRateExpiredOutboxEventSchema,
    DeliveryRateStatusChangedOutboxEventSchema,
    DeliveryRateUpdatedOutboxEventSchema,
)
from src.tariffication.domain.additional_transport_expenses.services.create.domain_event import (
    AdditionalTransportExpenseCreatedDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.change_status.domain_event import (
    DeliveryRateStatusChangedDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.domain_event import (
    DeliveryRateCreatedDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.expire_delivery_rates.domain_event import (
    DeliveryRateExpiredDomainEvent,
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
event_mapper.register_event(
    event=DeliveryRateStatusChangedDomainEvent,
    schemas=[DeliveryRateStatusChangedOutboxEventSchema],
)
event_mapper.register_event(
    event=DeliveryRateExpiredDomainEvent,
    schemas=[DeliveryRateExpiredOutboxEventSchema],
)
event_mapper.register_event(
    event=AdditionalTransportExpenseCreatedDomainEvent,
    schemas=[AdditionalTransportExpenseCreatedOutboxEventSchema],
)
