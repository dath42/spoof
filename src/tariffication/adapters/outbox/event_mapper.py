from __future__ import annotations

from src.shared_kernel.adapters.outbox.event_mapper import EventMapper
from src.tariffication.adapters.outbox.events.additional_transport_expense_created import (
    AdditionalTransportExpenseCreatedOutboxEventSchema,
)
from src.tariffication.adapters.outbox.events.additional_transport_expense_parent_created import (
    AdditionalTransportExpenseParentCreatedOutboxEventSchema,
)
from src.tariffication.adapters.outbox.events.additional_transport_expense_parent_updated import (
    AdditionalTransportExpenseParentUpdatedOutboxEventSchema,
)
from src.tariffication.adapters.outbox.events.additional_transport_expense_updated import (
    AdditionalTransportExpenseUpdatedOutboxEventSchema,
)
from src.tariffication.adapters.outbox.events.delivery_rate_created import DeliveryRateCreatedOutboxEventSchema
from src.tariffication.adapters.outbox.events.delivery_rate_expired import DeliveryRateExpiredOutboxEventSchema
from src.tariffication.adapters.outbox.events.delivery_rate_status_changed import (
    DeliveryRateStatusChangedOutboxEventSchema,
)
from src.tariffication.adapters.outbox.events.delivery_rate_updated import DeliveryRateUpdatedOutboxEventSchema
from src.tariffication.adapters.outbox.events.product_group_created import ProductGroupCreatedOutboxEventSchema
from src.tariffication.adapters.outbox.events.product_group_parent_created import (
    ProductGroupParentCreatedOutboxEventSchema,
)
from src.tariffication.adapters.outbox.events.product_group_parent_updated import (
    ProductGroupParentUpdatedOutboxEventSchema,
)
from src.tariffication.adapters.outbox.events.product_group_updated import ProductGroupUpdatedOutboxEventSchema
from src.tariffication.domain.additional_transport_expenses.services.create.domain_event import (
    AdditionalTransportExpenseCreatedDomainEvent,
)
from src.tariffication.domain.additional_transport_expenses.services.create_parent.domain_event import (
    AdditionalTransportExpenseParentCreatedDomainEvent,
)
from src.tariffication.domain.additional_transport_expenses.services.update.domain_event import (
    AdditionalTransportExpenseUpdatedDomainEvent,
)
from src.tariffication.domain.additional_transport_expenses.services.update_parent.domain_event import (
    AdditionalTransportExpenseParentUpdatedDomainEvent,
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
from src.tariffication.domain.product_groups.services.create.domain_event import ProductGroupCreatedDomainEvent
from src.tariffication.domain.product_groups.services.create_parent.domain_event import (
    ProductGroupParentCreatedDomainEvent,
)
from src.tariffication.domain.product_groups.services.update.domain_event import ProductGroupUpdatedDomainEvent
from src.tariffication.domain.product_groups.services.update_parent.domain_event import (
    ProductGroupParentUpdatedDomainEvent,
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
    event=ProductGroupCreatedDomainEvent,
    schemas=[ProductGroupCreatedOutboxEventSchema],
)
event_mapper.register_event(
    event=ProductGroupUpdatedDomainEvent,
    schemas=[ProductGroupUpdatedOutboxEventSchema],
)
event_mapper.register_event(
    event=ProductGroupParentCreatedDomainEvent,
    schemas=[ProductGroupParentCreatedOutboxEventSchema],
)
event_mapper.register_event(
    event=ProductGroupParentUpdatedDomainEvent,
    schemas=[ProductGroupParentUpdatedOutboxEventSchema],
)
event_mapper.register_event(
    event=AdditionalTransportExpenseCreatedDomainEvent,
    schemas=[AdditionalTransportExpenseCreatedOutboxEventSchema],
)
event_mapper.register_event(
    event=AdditionalTransportExpenseUpdatedDomainEvent,
    schemas=[AdditionalTransportExpenseUpdatedOutboxEventSchema],
)
event_mapper.register_event(
    event=AdditionalTransportExpenseParentCreatedDomainEvent,
    schemas=[AdditionalTransportExpenseParentCreatedOutboxEventSchema],
)
event_mapper.register_event(
    event=AdditionalTransportExpenseParentUpdatedDomainEvent,
    schemas=[AdditionalTransportExpenseParentUpdatedOutboxEventSchema],
)
